import json
import logging
import secrets
from datetime import date, datetime, timedelta
from email.mime.image import MIMEImage
from pathlib import Path
from typing import Optional, Self
from urllib.parse import quote, urljoin

import base32_lib
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.contrib.postgres.fields import ArrayField
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.core.validators import MinValueValidator
from django.db import IntegrityError, models, transaction
from django.db.models import CharField, F, Q, Value, Window
from django.db.models.functions import Concat, RowNumber, Trim
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext
from encrypted_fields.fields import EncryptedCharField, SearchField
from localflavor.generic.models import IBANField

from applications.api.v1.validators import validate_additional_info_user_reasons
from applications.enums import (
    ActionType,
    APPLICATION_LANGUAGE_CHOICES,
    ATTACHMENT_CONTENT_TYPE_CHOICES,
    AttachmentType,
    EmailTemplateType,
    EmployerApplicationRejectionReason,
    EmployerApplicationStatus,
    HiredWithoutVoucherAssessment,
    JobType,
    YouthApplicationStatus,
)
from applications.exceptions import OptimisticLockError
from applications.target_groups import get_target_group_choices
from applications.validators import validate_template_syntax
from common.permissions import HandlerPermission
from common.urls import handler_youth_application_processing_url
from common.utils import (
    are_same_texts,
    html_to_text,
    validate_optional_finnish_social_security_number,
)
from companies.models import Company
from shared.common.utils import MatchesAnyOfQuerySet, social_security_number_birthdate
from shared.common.validators import (
    validate_json,
    validate_name,
    validate_optional_json,
    validate_phone_number,
    validate_postcode,
)
from shared.models.abstract_models import TimeStampedModel, UUIDModel
from shared.models.mixins import LockForUpdateMixin

LOGGER = logging.getLogger(__name__)

# Optimization. When assigning or unassigning, we only need to update and refresh
# these fields to handle locked rows correctly when using select_for_update.
_ASSIGNEE_UPDATE_FIELDS = ("assignee", "status", "modified_at")
_EMPLOYER_HANDLE_UPDATE_FIELDS = (
    "status",
    "assignee",
    "handler",
    "handled_at",
    "rejection_reason",
    "modified_at",
)


class School(TimeStampedModel, UUIDModel):
    """
    List of active schools.
    """

    name = models.CharField(
        max_length=256, unique=True, db_index=True, validators=[validate_name]
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _("school")
        verbose_name_plural = _("schools")
        ordering = ["name"]


class SummerVoucherConfiguration(TimeStampedModel, UUIDModel):
    year = models.IntegerField(
        unique=True, verbose_name=_("year"), validators=[MinValueValidator(2020)]
    )
    target_group = ArrayField(
        models.CharField(
            max_length=256,
            choices=get_target_group_choices(),
        ),
        verbose_name=_("target group"),
        blank=False,
    )
    voucher_value_in_euros = models.PositiveIntegerField(
        verbose_name=_("voucher value in euros"),
    )
    min_work_compensation_in_euros = models.PositiveIntegerField(
        verbose_name=_("minimum work compensation in euros"),
    )
    min_work_hours = models.PositiveIntegerField(
        verbose_name=_("minimum work hours"),
    )

    def __str__(self):
        return f"{self.year} ({', '.join(self.target_group)})"

    class Meta:
        verbose_name = _("summer voucher configuration")
        verbose_name_plural = _("summer voucher configurations")
        ordering = ["-year"]


class YouthApplicationQuerySet(MatchesAnyOfQuerySet, models.QuerySet):
    def _active_q_filter(self) -> Q:
        """
        Return Q filter for active youth applications.
        """
        return Q(receipt_confirmed_at__isnull=False)

    def _unexpired_q_filter(self) -> Q:
        """
        Return Q filter for unexpired youth applications.
        """
        return Q(created_at__gt=timezone.now() - YouthApplication.expiration_duration())

    def matches_email_or_social_security_number(self, email, social_security_number):
        """
        Return youth applications that match given email or social security
        number.
        """
        return self.matches_any_of(
            email=email, social_security_number=social_security_number
        )

    def expired(self):
        """
        Return youth applications that are expired.
        """
        return self.filter(~self._unexpired_q_filter())

    def unexpired(self):
        """
        Return youth applications that are unexpired.
        """
        return self.filter(self._unexpired_q_filter())

    def unexpired_or_active(self):
        """
        Return youth applications that are unexpired or active.
        """
        return self.filter(self._unexpired_q_filter() | self._active_q_filter())

    def active(self):
        """
        Return active youth applications.
        """
        return self.filter(self._active_q_filter())

    def non_rejected(self):
        """
        Return non-rejected youth applications.
        """
        return self.exclude(status=YouthApplicationStatus.REJECTED.value)

    def accepted(self):
        """
        Return accepted youth applications.
        """
        return self.filter(status=YouthApplicationStatus.ACCEPTED.value)

    def created_this_year(self):
        """
        Return youth applications created this year.
        """
        return self.filter(created_at__year=timezone.localdate().year)

    def is_email_or_social_security_number_active_this_year(
        self, email, social_security_number
    ) -> bool:
        """
        Is there an active non-rejected youth application created this year
        present in this queryset that uses the given email and/or social
        security number?

        :return: True if there is at least one active non-rejected youth
            application created this year present in this queryset that uses
            the given email and/or social security number, otherwise False.
        """
        return (
            self.matches_email_or_social_security_number(email, social_security_number)
            .created_this_year()
            .active()
            .non_rejected()
            .exists()
        )

    def is_email_used_this_year(self, email) -> bool:
        """
        Is the given email used by an unexpired non-rejected or active non-
        rejected youth application created this year present in this queryset?

        :return: True if the given email is used by an unexpired non-rejected
            or active non-rejected youth application created this year present
            in this queryset, otherwise False.
        """
        return (
            self.filter(email=email)
            .created_this_year()
            .unexpired_or_active()
            .non_rejected()
            .exists()
        )

    def with_full_name(self) -> Self:
        """
        Return queryset with full_name field containing the concatenated trimmed
        first_name and last_name.

        :return: QuerySet with an additional full_name field containing the
            concatenated trimmed first and last names, e.g. "John Doe" if
            first_name=" John  " and last_name=" Doe  ".
        """
        return self.annotate(
            full_name=Concat(
                Trim("first_name"),
                Value(" "),
                Trim("last_name"),
                output_field=CharField(),
            )
        )


def get_social_security_number_hash_key():
    """
    Return the hash key for the YouthApplication.social_security_number SearchField.

    Passing a function to SearchField keeps the secret out of migration files,
    see related django-searchable-encrypted-fields PRs & work items:
    - "Values of hash_keys are visible in migrations" (Resolved in v0.2.1 release):
      https://gitlab.com/guywillett/django-searchable-encrypted-fields/-/work_items/18
    - "Allow a string or callable for SearchField.hash_key":
      https://gitlab.com/guywillett/django-searchable-encrypted-fields/-/merge_requests/15
    - "Add tests for callable hash_key":
      https://gitlab.com/guywillett/django-searchable-encrypted-fields/-/merge_requests/16
    """
    return settings.SOCIAL_SECURITY_NUMBER_HASH_KEY


class TalpaIntegrationMixin(models.Model):
    """
    Tracks export and invoicing lifecycle for models consumed by external
    integrations (Talpa, reporting tools, etc.).

    Audit logging note
    ------------------
    Bulk updates via QuerySet.update() bypass Django's post_save signal, so
    django-auditlog will NOT generate per-row UPDATE entries when these fields
    are updated in bulk. Views that use QuerySet.update() on these fields must
    write an explicit ACCESS log entry via AuditAccessLogService before the
    update to preserve a complete audit trail. See TalpaWebhookView for the
    established pattern.
    """

    is_exported = models.BooleanField(
        default=False,
        verbose_name=_("is exported"),
        help_text=_("Has been exported to Excel or JSON"),
    )
    invoiced_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("timestamp when sent to invoicing"),
    )
    talpa_request_id = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name=_("external request ID"),
    )

    class Meta:
        abstract = True


class YouthApplication(LockForUpdateMixin, TimeStampedModel, UUIDModel):
    notes = GenericRelation("handler_notes.Note")
    verification_tokens = GenericRelation("verification_tokens.VerificationToken")

    first_name = models.CharField(
        max_length=128,
        verbose_name=_("first name"),
        validators=[validate_name],
    )
    last_name = models.CharField(
        max_length=128,
        verbose_name=_("last name"),
        validators=[validate_name],
    )
    encrypted_social_security_number = EncryptedCharField(
        max_length=11,
        verbose_name=_("social security number"),
    )
    social_security_number = SearchField(
        hash_key=get_social_security_number_hash_key,
        encrypted_field_name="encrypted_social_security_number",
        validators=[validate_optional_finnish_social_security_number],
    )
    non_vtj_birthdate = models.DateField(
        null=True,
        blank=True,
        default=None,
        verbose_name=_("non-vtj birthdate"),
        help_text=_(
            "Birthdate of person who has no permanent Finnish personal identity code, "
            "and thus no data obtainable through the VTJ integration"
        ),
    )
    non_vtj_home_municipality = models.CharField(
        blank=True,
        default="",
        max_length=64,
        verbose_name=_("non-vtj home municipality"),
        help_text=_(
            "Home municipality of person who has no permanent Finnish personal identity"
            " code, and thus no data obtainable through the VTJ integration"
        ),
    )
    school = models.CharField(
        max_length=256,
        verbose_name=_("school"),
        validators=[validate_name],
    )
    is_unlisted_school = models.BooleanField()
    email = models.EmailField(
        verbose_name=_("email"),
    )
    phone_number = models.CharField(
        max_length=64,
        verbose_name=_("phone number"),
        validators=[validate_phone_number],
    )
    postcode = models.CharField(
        max_length=5,
        verbose_name=_("postcode"),
        validators=[validate_postcode],
    )
    language = models.CharField(
        choices=APPLICATION_LANGUAGE_CHOICES,
        default=APPLICATION_LANGUAGE_CHOICES[0][0],  # fi
        max_length=2,
    )
    receipt_confirmed_at = models.DateTimeField(
        null=True, blank=True, verbose_name=_("timestamp of receipt confirmation")
    )
    encrypted_original_vtj_json = EncryptedCharField(
        null=True,
        blank=True,
        max_length=1024 * 1024,
        verbose_name=_("original vtj json"),
        help_text=_("VTJ JSON used for automatic processing of new youth application"),
        validators=[validate_optional_json],
    )
    encrypted_handler_vtj_json = EncryptedCharField(
        null=True,
        blank=True,
        max_length=1024 * 1024,
        verbose_name=_("handler vtj json"),
        help_text=_("VTJ JSON used for accepting/rejecting by human or machine"),
        validators=[validate_optional_json],
    )
    target_group = models.CharField(
        max_length=256,
        blank=True,
        verbose_name=_("target group"),
        choices=get_target_group_choices(),
    )
    status = models.CharField(
        max_length=64,
        verbose_name=_("status"),
        choices=YouthApplicationStatus.choices,
        default=YouthApplicationStatus.SUBMITTED,
    )
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="created_youth_applications",
        verbose_name=_("creator"),
        blank=True,
        null=True,
    )
    handler = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="handled_youth_applications",
        verbose_name=_("handler"),
        help_text=_("The handler who made the final accept/reject decision."),
        blank=True,
        null=True,
    )
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="assigned_youth_applications",
        verbose_name=_("assignee"),
        blank=True,
        null=True,
    )
    handled_at = models.DateTimeField(
        null=True, blank=True, verbose_name=_("time handled")
    )
    additional_info_provided_at = models.DateTimeField(
        null=True, blank=True, verbose_name=_("time additional info was provided")
    )
    additional_info_user_reasons = models.JSONField(
        blank=True,  # Allow empty list i.e. []
        default=list,
        verbose_name=_("additional info user reasons"),
        validators=[validate_additional_info_user_reasons],
    )
    additional_info_description = models.CharField(
        blank=True,
        default="",
        max_length=4096,
        verbose_name=_("additional info description"),
    )
    is_vtj_data_restricted = models.BooleanField(
        default=False,
        verbose_name=_("is vtj data restricted"),
        help_text=_(
            "The Population Information System (VTJ) has restricted data disclosure "
            "(a non-disclosure of personal data / turvakielto). This prevents "
            "automatic retrieval of municipality and address data, requiring manual "
            "application processing."
        ),
    )
    objects = YouthApplicationQuerySet.as_manager()

    @property
    def is_vtj_test_case(self) -> bool:
        from applications.services import VTJService

        return VTJService.is_vtj_test_case(self.first_name, self.last_name)

    @property
    def vtj_test_case(self) -> str:
        from applications.services import VTJService

        return VTJService.get_vtj_test_case(self.last_name)

    def update_vtj_restriction_status(self, vtj_json: str):
        """
        Update is_vtj_data_restricted field based on given VTJ JSON.
        """
        from applications.services import VTJService

        if vtj_json is None:
            return

        try:
            vtj_json_dict = json.loads(vtj_json)
        except (json.decoder.JSONDecodeError, TypeError):
            self.is_vtj_data_restricted = False
        else:
            self.is_vtj_data_restricted = VTJService.is_response_restricted(
                vtj_json_dict
            )

    def handler_processing_url(self):
        return handler_youth_application_processing_url(self.pk)

    def _localized_frontend_page_url(self, page_name, id_query_param=None):
        result = urljoin(
            settings.YOUTH_URL, f"/{quote(self.language)}/{quote(page_name)}"
        )
        if id_query_param is not None:
            result += f"?id={quote(str(id_query_param))}"
        return result

    def additional_info_page_url(self, pk):
        return self._localized_frontend_page_url("additional_info", id_query_param=pk)

    def additional_info_verification_page_url(self):
        return self._localized_frontend_page_url("confirm", id_query_param=self.pk)

    def activated_page_url(self):
        return self._localized_frontend_page_url("activated")

    def accepted_page_url(self):
        return self._localized_frontend_page_url("accepted")

    def expired_page_url(self):
        return self._localized_frontend_page_url("expired")

    def already_activated_page_url(self):
        return self._localized_frontend_page_url("already_activated")

    def _activation_link(self, request):
        return request.build_absolute_uri(
            reverse("v1:youthapplication-activate", kwargs={"pk": self.id})
        )

    def _processing_link(self, request):
        return request.build_absolute_uri(
            reverse("v1:youthapplication-process", kwargs={"pk": self.id})
        )

    @staticmethod
    def expiration_duration() -> timedelta:
        return timedelta(
            seconds=settings.NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS
        )

    @property
    def seconds_elapsed(self) -> int:
        return int((timezone.now() - self.created_at) / timedelta(seconds=1))

    @property
    def has_activation_link_expired(self) -> bool:
        return (
            self.seconds_elapsed
            >= settings.NEXT_PUBLIC_ACTIVATION_LINK_EXPIRATION_SECONDS
        )

    def send_additional_info_request_email(self, request, language) -> bool:
        """
        Send youth application's additional info request email with given
        language to the applicant.

        :param request: Request used for generating the activation link
        :param language: The language to be used in the email
        :return: True if email was sent, otherwise False.
        """
        from applications.services import EmailTemplateService

        return EmailTemplateService.send_email_from_db_template(
            template_type=EmailTemplateType.ADDITIONAL_INFO_REQUEST,
            language=language,
            context={"activation_link": self._activation_link(request)},
            recipient_list=[self.email],
            error_message=_(
                "Unable to send youth application's additional info request email"
            ),
        )

    def send_additional_info_verification_email(
        self, verification_code, language
    ) -> bool:
        from applications.services import EmailTemplateService

        return EmailTemplateService.send_email_from_db_template(
            template_type=EmailTemplateType.ADDITIONAL_INFO_VERIFICATION,
            language=language,
            context={
                "verification_code": verification_code,
                "language": language,
                "valid_minutes": settings.VERIFICATION_TOKEN_VALID_MINUTES,
            },
            recipient_list=[self.email],
            error_message=_(
                "Unable to send youth application's additional info verification email"
            ),
        )

    def send_activation_email(self, request, language) -> bool:
        """
        Send youth application's activation email with given language to the
        applicant.

        :param request: Request used for generating the activation link
        :param language: The activation email language to be used
        :return: True if email was sent, otherwise False.
        """
        from applications.services import EmailTemplateService

        return EmailTemplateService.send_email_from_db_template(
            template_type=EmailTemplateType.ACTIVATION,
            language=language,
            context={"activation_link": self._activation_link(request)},
            recipient_list=[self.email],
            error_message=_("Unable to send youth application's activation email"),
        )

    def send_processing_email_to_handler(self, request) -> bool:
        """
        Send youth application's manual processing email to the handler.

        :param request: Request used for generating the processing link
        :return: True if email was sent, otherwise False.
        """
        from applications.services import EmailTemplateService

        return EmailTemplateService.send_email_from_db_template(
            template_type=EmailTemplateType.PROCESSING,
            language="fi",
            context={
                "first_name": self.first_name,
                "last_name": self.last_name,
                "postcode": self.postcode,
                "school": self.school,
                "phone_number": self.phone_number,
                "email": self.email,
                "processing_link": self._processing_link(request),
            },
            recipient_list=[settings.HANDLER_EMAIL],
            error_message=_(
                "Unable to send youth application's processing email to handler"
            ),
        )

    @property
    def is_active(self) -> bool:
        return self.receipt_confirmed_at is not None

    @property
    def can_activate(self) -> bool:
        return not self.is_active and not self.has_activation_link_expired

    @transaction.atomic
    def activate(self) -> bool:
        """
        Activate this youth application if possible.

        :return: self.is_active
        """
        if self.can_activate:
            self.receipt_confirmed_at = timezone.now()
            self.save()
        return self.is_active

    def _set_handler(self, handler, automatic_handling):
        try:
            self.handler = handler
        except ValueError:  # e.g. cannot assign AnonymousUser: Must be a User instance
            self.handler = None
        if self.handler is None:
            if not (automatic_handling or HandlerPermission.allow_empty_handler()):
                raise ValueError("Forbidden empty handler")

    @transaction.atomic
    def _handle(
        self,
        status: YouthApplicationStatus,
        handler,
        encrypted_handler_vtj_json,
        automatic_handling,
    ):
        """
        Handle the youth application by setting the status,
        encrypted_handler_vtj_json, handler and handled_at.

        :param status: The target status
        :type status: YouthApplicationStatus
        :param encrypted_handler_vtj_json: The VTJ JSON the handler used for
            handling
        :type encrypted_handler_vtj_json: str
        :param handler: Handler user
        :type handler: None | AnonymousUser | User
        """
        if status not in YouthApplicationStatus.handled_values():
            raise ValueError(f"Invalid handle status: {status}")
        self.status = status
        self.assignee = None
        self._set_handler(handler, automatic_handling)
        self.encrypted_handler_vtj_json = encrypted_handler_vtj_json
        self.handled_at = timezone.now()
        self.save()

    @property
    def has_youth_summer_voucher(self) -> bool:
        try:
            _ = self.youth_summer_voucher
        except ObjectDoesNotExist:
            return False
        return True

    def create_youth_summer_voucher(self) -> "YouthSummerVoucher":
        """
        Creates youth summer voucher for this youth application if it doesn't have one.
        :return: New youth summer voucher for this youth application, or existing one if
            it already has one.
        :raises RuntimeError: if unable to allocate a serial number for the voucher
        """
        if self.has_youth_summer_voucher:
            return self.youth_summer_voucher
        for _i in range(YouthSummerVoucher.SERIAL_NUM_ALLOCATION_TRY_COUNT_LIMIT):
            try:
                with transaction.atomic():
                    return YouthSummerVoucher.objects.create(
                        youth_application=self,
                        summer_voucher_serial_number=YouthSummerVoucher.get_random_serial_number(),
                    )
            except IntegrityError:
                continue  # Serial number collision → retry with new number
        raise RuntimeError("Unable to allocate serial number for youth summer voucher")

    @property
    def is_handled(self) -> bool:
        return self.status in YouthApplicationStatus.handled_values()

    @property
    def is_accepted(self) -> bool:
        return self.status == YouthApplicationStatus.ACCEPTED

    def can_accept_manually(self, handler, encrypted_handler_vtj_json) -> bool:
        return (
            self.status in YouthApplicationStatus.acceptable_values()
            and HandlerPermission.has_user_permission(handler)
            and (
                encrypted_handler_vtj_json is None
                or self.is_valid_encrypted_handler_vtj_json(encrypted_handler_vtj_json)
            )
            and (
                settings.NEXT_PUBLIC_DISABLE_VTJ
                or not self.has_social_security_number
                or self.is_valid_encrypted_handler_vtj_json(encrypted_handler_vtj_json)
            )
            and not self.has_youth_summer_voucher
        )

    @transaction.atomic
    def accept_automatically(self) -> bool:
        """
        Accept this youth application automatically without handler if
        possible. Create related YouthSummerVoucher if changed to accepted.

        :return: self.is_accepted
        """
        if self.can_accept_automatically:
            self._handle(
                status=YouthApplicationStatus.ACCEPTED,
                handler=None,
                encrypted_handler_vtj_json=self.encrypted_original_vtj_json,
                automatic_handling=True,
            )
            self.create_youth_summer_voucher()
        return self.is_accepted

    @classmethod
    def is_valid_encrypted_handler_vtj_json(cls, encrypted_handler_vtj_json):
        try:
            validate_json(encrypted_handler_vtj_json)
        except ValidationError:
            return False
        vtj_json_dict = json.loads(encrypted_handler_vtj_json)
        return "@xmlns" in vtj_json_dict and "vtjkysely" in vtj_json_dict["@xmlns"]

    @transaction.atomic
    def accept_manually(self, handler, encrypted_handler_vtj_json) -> bool:
        """
        Accept this youth application manually using given handler user and
        handler VTJ JSON if possible. Create related YouthSummerVoucher if
        changed to accepted.

        :return: self.is_accepted
        """
        if self.can_accept_manually(
            handler=handler, encrypted_handler_vtj_json=encrypted_handler_vtj_json
        ):
            self._handle(
                status=YouthApplicationStatus.ACCEPTED,
                handler=handler,
                encrypted_handler_vtj_json=encrypted_handler_vtj_json,
                automatic_handling=False,
            )
            self.create_youth_summer_voucher()
        return self.is_accepted

    @property
    def is_rejected(self) -> bool:
        return self.status == YouthApplicationStatus.REJECTED

    def can_reject(self, handler, encrypted_handler_vtj_json) -> bool:
        return (
            self.status in YouthApplicationStatus.rejectable_values()
            and HandlerPermission.has_user_permission(handler)
            and (
                encrypted_handler_vtj_json is None
                or self.is_valid_encrypted_handler_vtj_json(encrypted_handler_vtj_json)
            )
            and (
                settings.NEXT_PUBLIC_DISABLE_VTJ
                or not self.has_social_security_number
                or self.is_valid_encrypted_handler_vtj_json(encrypted_handler_vtj_json)
            )
        )

    @transaction.atomic
    def reject(self, handler, encrypted_handler_vtj_json) -> bool:
        """
        Reject youth application using given handler user and handler VTJ JSON
        if possible.

        :return: self.is_rejected
        """
        if self.can_reject(
            handler=handler, encrypted_handler_vtj_json=encrypted_handler_vtj_json
        ):
            self._handle(
                status=YouthApplicationStatus.REJECTED,
                handler=handler,
                encrypted_handler_vtj_json=encrypted_handler_vtj_json,
                automatic_handling=False,
            )
        return self.is_rejected

    @staticmethod
    def resolve_birthdate(
        social_security_number: str, non_vtj_birthdate: Optional[date]
    ) -> Optional[date]:
        """
        Resolve the applicant's birthdate using the social security number or a
        fallback birthdate field.
        """
        return (
            social_security_number_birthdate(social_security_number)
            if social_security_number
            else non_vtj_birthdate
        )

    @property
    def birthdate(self) -> date:
        """
        Applicant's birthdate based on their social security number, or on
        their provided birthdate through other means as a fallback.
        """
        return self.resolve_birthdate(
            self.social_security_number, self.non_vtj_birthdate
        )

    @property
    def vtj_json(self) -> Optional[dict]:
        """
        Return the decrypted VTJ JSON data as a dictionary.
        """
        vtj_json = self.encrypted_handler_vtj_json or self.encrypted_original_vtj_json
        try:
            return json.loads(vtj_json)
        except (json.decoder.JSONDecodeError, TypeError):
            return None

    @property
    def is_social_security_number_valid_according_to_vtj(self) -> bool:
        from applications.services import VTJService

        return VTJService.is_ssn_valid(self.vtj_json, self.social_security_number)

    @property
    def is_applicant_dead_according_to_vtj(self) -> bool:
        from applications.services import VTJService

        return VTJService.is_dead(self.vtj_json)

    @property
    def vtj_first_name(self) -> str:
        """Get applicant's first name(s) from VTJ data."""
        from applications.services import VTJService

        return VTJService.get_first_names(self.vtj_json)

    @property
    def vtj_last_name(self) -> str:
        """Get applicant's last name from VTJ data."""
        from applications.services import VTJService

        return VTJService.get_last_name(self.vtj_json)

    @staticmethod
    def resolve_full_name(*, first_name: str, last_name: str) -> str:
        """
        Resolve the full name from given first name and last name.

        :param first_name: First name(s)
        :param last_name: Last name
        :return: Full name in the format "<first name> <last name>".
        """
        return "{} {}".format(first_name.strip(), last_name.strip()).strip()

    @staticmethod
    def resolve_most_official_name(*, vtj_name: str, non_vtj_name: str) -> str:
        """
        Resolve the most official available name from given VTJ name and non-VTJ name.

        :param vtj_name: Name or name part from VTJ (Väestötietojärjestelmä).
        :param non_vtj_name: Name or name part from a non-VTJ source.
        :return: Stripped VTJ name if it is truthy, otherwise the stripped non-VTJ name.
        """
        return vtj_name.strip() or non_vtj_name.strip()

    @property
    def most_official_first_name(self) -> str:
        return YouthApplication.resolve_most_official_name(
            vtj_name=self.vtj_first_name, non_vtj_name=self.first_name
        )

    @property
    def most_official_last_name(self) -> str:
        return YouthApplication.resolve_most_official_name(
            vtj_name=self.vtj_last_name, non_vtj_name=self.last_name
        )

    @property
    def most_official_name(self) -> str:
        return YouthApplication.resolve_full_name(
            first_name=self.most_official_first_name,
            last_name=self.most_official_last_name,
        )

    @property
    def attends_helsinkian_school(self) -> bool:
        return not self.is_unlisted_school

    @property
    def vtj_home_municipality(self) -> Optional[str]:
        from applications.services import VTJService

        return VTJService.get_home_municipality(self.vtj_json)

    @property
    def home_municipality(self) -> Optional[str]:
        return (
            self.vtj_home_municipality
            if self.has_social_security_number
            else self.non_vtj_home_municipality
        )

    @property
    def is_helsinkian(self) -> bool:
        return are_same_texts(self.home_municipality, "Helsinki")

    @property
    def is_last_name_as_in_vtj(self) -> bool:
        return are_same_texts(self.last_name, self.vtj_last_name)

    @property
    def is_applicant_in_target_group(self) -> bool:
        from applications.services import TargetGroupValidationService

        return TargetGroupValidationService.is_applicant_in_target_group(self)

    @property
    def can_accept_automatically(self) -> bool:
        return (
            self.is_active
            and not self.is_handled
            and not self.need_additional_info
            and not self.has_youth_summer_voucher
        )

    @property
    def has_social_security_number(self) -> bool:
        return bool(self.social_security_number)

    @property
    def need_additional_info(self) -> bool:
        """
        Does the youth application initially need additional info to be
        processed?

        :return: True if youth application initially needs additional info be
            processed, otherwise False. Note that this value does NOT change
            based on whether additional info has been provided or not.
        """
        return (
            settings.NEXT_PUBLIC_DISABLE_VTJ
            or not self.has_social_security_number
            or self.is_applicant_dead_according_to_vtj
            or not self.is_social_security_number_valid_according_to_vtj
            or not self.is_last_name_as_in_vtj
            or not self.is_applicant_in_target_group
            or self.is_vtj_data_restricted
        )

    @property
    def has_additional_info(self) -> bool:
        """
        Has additional info been provided for this youth application?

        :return: True if additional info has been provided, otherwise False.
        """
        return self.additional_info_provided_at is not None

    @property
    def can_set_additional_info(self) -> bool:
        """
        Can additional info be set for this youth application?

        :return: True if status is
                 YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED, otherwise
                 False.
        """
        return self.status == YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED

    def set_additional_info(
        self, additional_info_user_reasons, additional_info_description
    ):
        """
        Sets additional_info_user_reasons and additional_info_description to
        given values, status to
        YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
        additional_info_provided_at to current time and saves the youth
        application.
        """
        self.additional_info_provided_at = timezone.now()
        self.additional_info_user_reasons = additional_info_user_reasons
        self.additional_info_description = additional_info_description
        self.status = YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED
        self.save()

    @property
    def name(self):
        return YouthApplication.resolve_full_name(
            first_name=self.first_name,
            last_name=self.last_name,
        )

    def assign(self, user, payload_modified_at):
        """
        Assign the application to a handler user with optimistic concurrency control.

        :param user: Handler user to assign to the application.
        :param payload_modified_at: Datetime from request for optimistic lock check.
        :raises OptimisticLockError: If the application was modified concurrently.
        :raises ValueError: If the application status does not allow assignment.
        """
        with transaction.atomic():
            locked = self.lock_for_update()

            if locked.modified_at != payload_modified_at:
                raise OptimisticLockError(
                    "The application has been modified by someone else."
                )

            if locked.status not in YouthApplicationStatus.active_unhandled_values():
                raise ValueError(
                    f"Cannot assign youth application with status {locked.status}"
                )

            locked.assignee = user
            locked.status = YouthApplicationStatus.APPLICATION_HANDLING
            locked.save(update_fields=_ASSIGNEE_UPDATE_FIELDS)
            self.refresh_from_db(fields=_ASSIGNEE_UPDATE_FIELDS)

    def unassign(self, user):
        """
        Unassign the application from the current handler user.

        :param user: Handler user requesting to unassign the application.
        :raises ValueError: If the user is not the assignee or status is not
            APPLICATION_HANDLING.
        """
        with transaction.atomic():
            locked = self.lock_for_update()

            if (
                locked.assignee_id != user.pk
                or locked.status != YouthApplicationStatus.APPLICATION_HANDLING
            ):
                raise ValueError(
                    f"Cannot unassign youth application with status {locked.status} "
                    f"for user {user.pk}"
                )

            locked.assignee = None
            locked.status = (
                YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED
                if locked.has_additional_info
                else YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
            )
            locked.save(update_fields=_ASSIGNEE_UPDATE_FIELDS)
            self.refresh_from_db(fields=_ASSIGNEE_UPDATE_FIELDS)

    def __str__(self):
        return f"{self.created_at}: {self.name} ({self.email})"

    class Meta:
        verbose_name = _("youth application")
        verbose_name_plural = _("youth applications")
        indexes = [
            models.Index(fields=["created_at"]),
            models.Index(fields=["email"]),
            models.Index(fields=["receipt_confirmed_at"]),
            models.Index(fields=["social_security_number"]),
        ]
        ordering = ["-created_at"]


class YouthSummerVoucherQuerySet(models.QuerySet):
    def get_by_serial_number(self, serial_number) -> "YouthSummerVoucher | None":
        """
        Get the youth summer voucher with the given serial number, which can be a
        previously used sequential serial number or a user-showable serial number in
        base32 encoding with checksum.

        :return: Youth summer voucher with given serial number, or None if not found.
        """
        try:
            decoded_num: int = YouthSummerVoucher.decode_user_showable_serial_number(
                serial_number
            )
        except ValueError:
            return None  # Invalid format or checksum
        try:
            return self.get(summer_voucher_serial_number=decoded_num)
        except YouthSummerVoucher.DoesNotExist:
            return None

    def select_youth_application(self):
        return self.select_related("youth_application")


class YouthSummerVoucherManager(models.Manager):
    def get_queryset(self):
        return YouthSummerVoucherQuerySet(
            self.model, using=self._db
        ).select_youth_application()


class YouthSummerVoucher(TimeStampedModel, UUIDModel):
    objects = YouthSummerVoucherManager.from_queryset(YouthSummerVoucherQuerySet)()

    # Inclusive lower limit for randomly generated serial numbers,
    # existing sequential values in production were in range [1, 30k) in May 2026.
    MIN_RAND_SERIAL_NUM = 100_000

    # Minimum string length of encoded randomly generated serial numbers,
    MIN_RAND_SERIAL_NUMBER_STR_LEN = 7  # Length of encoded MIN_RAND_SERIAL_NUM

    # Inclusive upper limit for randomly generated serial numbers,
    # using maximum value that fits base32 encoded with checksum & dashes in 15 chars:
    # >>> base32_lib.encode(2**50-1, split_every=3, checksum=True) == "zzz-zzz-zzz-z89"
    # >>> base32_lib.encode(2**50, split_every=3, checksum=True) == "100-000-000-008-6"
    MAX_RAND_SERIAL_NUM = (2**50) - 1

    # The maximum count of randomly generated serial numbers
    RAND_SERIAL_NUM_RANGE_LEN = MAX_RAND_SERIAL_NUM - MIN_RAND_SERIAL_NUM + 1

    # How many times at maximum to try to allocate a new serial number
    # until give up and raise an exception instead?
    #
    # Needed because of possible collisions when randomly selecting serial numbers.
    #
    # Basically this is completely safe with 10 retries. Why? Read below:
    #
    # If 1% of the random serial number range RAND_SERIAL_NUMBER_RANGE_LEN is used,
    # which is ~10**13 ~= 1000 times the people on Earth in May 2026 (~=8_300M),
    # the probability that a new randomly selected serial number collides
    # with an existing one is 1%. Trying 10 times with such probability gives
    # 0.01**10 = (10**-2)**10 = 10**-20 probability that all 10 tries collide.
    # This is practically impossible given enough entropy in the random generation
    # (The secrets library used generates cryptographically strong random numbers).
    SERIAL_NUM_ALLOCATION_TRY_COUNT_LIMIT = 10

    youth_application = models.OneToOneField(
        YouthApplication,
        on_delete=models.CASCADE,
        related_name="youth_summer_voucher",
        verbose_name=_("youth application"),
    )
    summer_voucher_serial_number = models.PositiveBigIntegerField(
        unique=True,
        validators=[MinValueValidator(1)],
        verbose_name=_("summer voucher id"),
    )

    @property
    def target_group(self):
        return self.youth_application.target_group

    def get_target_group_display(self):
        return self.youth_application.get_target_group_display()

    @staticmethod
    def get_random_serial_number() -> int:
        """
        Get a randomly generated summer voucher serial number.
        :return: A randomly generated summer voucher serial number.
        """
        return YouthSummerVoucher.MIN_RAND_SERIAL_NUM + secrets.randbelow(
            YouthSummerVoucher.RAND_SERIAL_NUM_RANGE_LEN
        )

    @staticmethod
    def get_user_showable_serial_number(serial_number: int) -> str:
        """
        Get a user-showable version of the given serial number by encoding it
        using base32 encoding with checksum and splitting it every 3 chars with dash,
        except for old sequential serial numbers that are returned as-is as strings.

        Example with new randomly generated serial number:
        >>> YouthSummerVoucher.get_user_showable_serial_number(123456) == "3rj-076"

        Example with old sequentially generated serial number (<_MIN_RAND_SERIAL_NUM):
        >>> YouthSummerVoucher.get_user_showable_serial_number(98_765) == "98765"
        """
        if serial_number < YouthSummerVoucher.MIN_RAND_SERIAL_NUM:
            # Return previously used sequentially generated serial numbers
            # without encoding for backwards compatibility
            return str(serial_number)
        # Return current randomly generated serial numbers base32 encoded with checksum
        return base32_lib.encode(serial_number, split_every=3, checksum=True)

    @property
    def user_showable_serial_number(self) -> str:
        """
        A user-showable version of this youth summer voucher's serial number.
        """
        return YouthSummerVoucher.get_user_showable_serial_number(
            self.summer_voucher_serial_number
        )

    @staticmethod
    def decode_user_showable_serial_number(serial_number) -> int:
        """
        Decode the given user-showable serial number back to an integer by
        removing dashes and decoding using base32 encoding with checksum,
        or parsing it as an integer if it's a previously used sequential serial number.

        Example with new randomly generated serial number:
        >>> YouthSummerVoucher.decode_user_showable_serial_number("3rj-076") == 123456

        Example with old sequentially generated serial number (<_MIN_RAND_SERIAL_NUM):
        >>> YouthSummerVoucher.decode_user_showable_serial_number("98765") == 98765

        :raises ValueError: if base32 format is incorrect or its checksum is invalid
        """
        cleaned_num: str = str(serial_number).strip()
        if (
            cleaned_num.isdigit()
            and int(cleaned_num) < YouthSummerVoucher.MIN_RAND_SERIAL_NUM
        ):
            return int(cleaned_num)
        return base32_lib.decode(cleaned_num, checksum=True)

    @property
    def year(self) -> int:
        return self.youth_application.created_at.year

    @staticmethod
    def _template_image(filename, content_id) -> MIMEImage:
        source_folder = Path(__file__).resolve().parent / "templates" / "images"
        with open(source_folder / filename, "rb") as file:
            data = file.read()
            image = MIMEImage(data)
            image.add_header("Content-ID", f"<{content_id}>")
            return image

    def youth_summer_voucher_logo(self, language) -> MIMEImage:
        try:
            return YouthSummerVoucher._template_image(
                filename=f"youth_summer_voucher-{self.voucher_value_in_euros}e-{language}.png",
                content_id="youth_summer_voucher_logo",
            )
        except FileNotFoundError:
            # Use fallback image without specific price
            return YouthSummerVoucher._template_image(
                filename=f"youth_summer_voucher-{language}.png",
                content_id="youth_summer_voucher_logo",
            )

    def helsinki_logo(self, language) -> MIMEImage:
        return YouthSummerVoucher._template_image(
            filename=("helsingfors.png" if language == "sv" else "helsinki.png"),
            content_id="helsinki_logo",
        )

    @staticmethod
    def _value_with_euro_sign(value_in_euros: int) -> str:
        """
        Given value with euro sign.

        Example:
            _value_with_euro_sign(350) -> "350€" with Finnish translation active
        """
        return _("%(value_in_currency)d%(currency_sign)s") % {
            "value_in_currency": value_in_euros,
            "currency_sign": "€",
        }

    @staticmethod
    def voucher_value_in_euros_in_year(year: int) -> int:
        """
        Voucher value in euros in given year.

        NOTE: API view raises an error if configuration is missing while creating
        youth application.
        """
        try:
            return SummerVoucherConfiguration.objects.get(
                year=year
            ).voucher_value_in_euros
        except SummerVoucherConfiguration.DoesNotExist:
            LOGGER.warning(
                "No SummerVoucherConfiguration found for year %s",
                year,
            )
            return settings.SUMMER_VOUCHER_DEFAULT_VOUCHER_VALUE

    @property
    def voucher_value_in_euros(self) -> int:
        """
        Voucher value in euros in youth summer voucher's year.
        """
        return YouthSummerVoucher.voucher_value_in_euros_in_year(self.year)

    @property
    def voucher_value_with_euro_sign(self) -> str:
        """
        Voucher value with euro sign in youth summer voucher's year.
        """
        return self._value_with_euro_sign(self.voucher_value_in_euros)

    @property
    def summer_job_period_localized_string(self) -> str:
        """
        Summer job period as a string.
        """
        return pgettext(
            "Summer job period in youth summer voucher email (d.m.–d.m.y)",
            "1.6.–15.8.%(year)d",
        ) % {"year": self.year}

    @property
    def employer_summer_voucher_application_end_date_localized_string(self) -> str:
        """
        Employer summer voucher application end date as a localized string.
        """
        return pgettext(
            "Employer summer voucher application end date in youth summer voucher email"
            " (d.m.y)",
            "30.11.%(year)d",
        ) % {"year": self.year}

    @property
    def min_work_hours(self) -> int:
        """
        Minimum work hours for summer job in youth summer voucher's year.
        If configuration is missing for the year, returns default from settings.

        NOTE: API view raises an error if configuration is missing while creating
        youth application.
        """
        try:
            return SummerVoucherConfiguration.objects.get(year=self.year).min_work_hours
        except SummerVoucherConfiguration.DoesNotExist:
            LOGGER.warning(
                "No SummerVoucherConfiguration found for year %s",
                self.year,
            )
            return settings.SUMMER_VOUCHER_DEFAULT_MIN_WORK_HOURS

    @staticmethod
    def min_work_compensation_in_euros_in_year(year: int) -> int:
        """
        Minimum work compensation for summer job in euros in given year.
        If configuration is missing for the year, returns default from settings.

        NOTE: API view raises an error if configuration is missing while creating
        youth application.
        """
        try:
            return SummerVoucherConfiguration.objects.get(
                year=year
            ).min_work_compensation_in_euros
        except SummerVoucherConfiguration.DoesNotExist:
            LOGGER.warning(
                "No SummerVoucherConfiguration found for year %s",
                year,
            )
            return settings.SUMMER_VOUCHER_DEFAULT_MIN_WORK_COMPENSATION

    @property
    def min_work_compensation_in_euros(self) -> int:
        """
        Minimum work compensation for summer job in euros in youth summer
        voucher's year.
        """
        return YouthSummerVoucher.min_work_compensation_in_euros_in_year(self.year)

    @property
    def min_work_compensation_with_euro_sign(self) -> str:
        """
        Minimum work compensation for summer job with euro sign in youth summer
        voucher's year.
        """
        return self._value_with_euro_sign(self.min_work_compensation_in_euros)

    def send_youth_summer_voucher_email(
        self, language, send_to_youth=True, send_to_handler=True
    ) -> bool:
        """
        Send youth summer voucher email with given language to the applicant.

        :param language: The language to be used in the email
        :param send_to_youth: Send the voucher to youth's email
        :param send_to_handler: Send a copy of the voucher to the handler email
        :return: True if email was sent, otherwise False.
        """
        recipient_list = [self.youth_application.email] if send_to_youth else None
        bcc = [settings.HANDLER_EMAIL] if send_to_handler else None

        if not (recipient_list or bcc):
            return False

        with translation.override(language):
            context = {
                "first_name": self.youth_application.first_name,
                "last_name": self.youth_application.last_name,
                "summer_voucher_serial_number": self.user_showable_serial_number,
                "postcode": self.youth_application.postcode,
                "school": self.youth_application.school,
                "phone_number": self.youth_application.phone_number,
                "email": self.youth_application.email,
                "year": self.year,
                "voucher_value_with_euro_sign": self.voucher_value_with_euro_sign,
                "summer_job_period_localized_string": (
                    self.summer_job_period_localized_string
                ),
                "employer_summer_voucher_application_end_date_localized_string": (
                    self.employer_summer_voucher_application_end_date_localized_string
                ),
                "min_work_hours": self.min_work_hours,
                "min_work_compensation_with_euro_sign": (
                    self.min_work_compensation_with_euro_sign
                ),
            }
            from applications.services import EmailTemplateService

            return EmailTemplateService.send_email_from_db_template(
                template_type=EmailTemplateType.YOUTH_SUMMER_VOUCHER,
                language=language,
                context=context,
                recipient_list=recipient_list,
                bcc=bcc,
                error_message=_("Unable to send youth summer voucher email"),
                images=[
                    self.helsinki_logo(language=language),
                    self.youth_summer_voucher_logo(language=language),
                ],
            )

    def __str__(self):
        return self.user_showable_serial_number

    class Meta:
        verbose_name = _("youth summer voucher")
        verbose_name_plural = _("youth summer vouchers")
        ordering = ["summer_voucher_serial_number"]


class EmployerApplicationQuerySet(models.QuerySet):
    def with_youth_full_name_alias(self) -> Self:
        """
        Return queryset with youth_full_name alias field containing the concatenated
        trimmed youth's first_name and last_name.

        See https://docs.djangoproject.com/en/5.2/ref/models/querysets/#alias

        :return: QuerySet with an additional youth_full_name alias field containing
            the concatenated trimmed youth's first and last names, e.g.
            "John Doe" if youth's first_name=" John  " and last_name=" Doe  ".
        """
        return self.alias(
            youth_full_name=Concat(
                Trim(
                    "summer_vouchers__youth_summer_voucher__youth_application__first_name"
                ),
                Value(" "),
                Trim(
                    "summer_vouchers__youth_summer_voucher__youth_application__last_name"
                ),
                output_field=CharField(),
            )
        )

    def with_user_full_name(self) -> Self:
        """
        Return queryset with user_full_name field containing the concatenated
        trimmed user's first_name and last_name.

        :return: QuerySet with an additional user_full_name field containing
            the concatenated trimmed user's first and last names, e.g.
            "John Doe" if user's first_name=" John  " and last_name=" Doe  ".
        """
        return self.annotate(
            user_full_name=Concat(
                Trim("user__first_name"),
                Value(" "),
                Trim("user__last_name"),
                output_field=CharField(),
            )
        )


class EmployerApplicationManager(models.Manager):
    def get_queryset(self):
        return EmployerApplicationQuerySet(self.model, using=self._db)


class EmployerApplication(LockForUpdateMixin, TimeStampedModel, UUIDModel):
    objects = EmployerApplicationManager.from_queryset(EmployerApplicationQuerySet)()

    notes = GenericRelation("handler_notes.Note")

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="employer_applications",
        verbose_name=_("company"),
    )
    office = models.CharField(max_length=50, blank=True, verbose_name=_("office"))
    cost_center = models.CharField(
        max_length=50, blank=True, verbose_name=_("cost center")
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="employer_applications",
        verbose_name=_("user"),
    )
    status = models.CharField(
        max_length=64,
        verbose_name=_("status"),
        choices=EmployerApplicationStatus.choices,
        default=EmployerApplicationStatus.DRAFT,
    )
    rejection_reason = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        default=None,
        choices=EmployerApplicationRejectionReason.choices,
        verbose_name=_("rejection reason"),
        help_text=_("Structured reason why the employer application was rejected."),
    )
    submitted_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("timestamp when employer application was submitted"),
    )
    additional_info_provided_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("timestamp when additional info was last provided by employer"),
    )
    handled_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("timestamp when last handled by handler or approver"),
    )
    accepted_for_payment_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("timestamp when last accepted for payment by approver"),
    )
    # Historically street address, but now meant to be a full postal address.
    # Production database may contain both types, or since this is a free text,
    # it may contain anything.
    street_address = models.CharField(
        max_length=256,
        blank=True,
        verbose_name=_("company postal address"),
        help_text=_(
            "Enter the whole company postal address including street address, postcode "
            "and city."
        ),
    )
    bank_account_number = IBANField(
        verbose_name=_("bank account number"),
        blank=True,
    )
    # Fields for a foreign IBAN account transactions.
    payee_name = models.CharField(
        max_length=256, blank=True, verbose_name=_("payee name")
    )
    payee_address = models.CharField(
        max_length=512, blank=True, verbose_name=_("payee address")
    )
    bank_swift_bic_code = models.CharField(
        max_length=11, blank=True, verbose_name=_("bank SWIFT/BIC code")
    )
    bank_name = models.CharField(
        max_length=256, blank=True, verbose_name=_("bank name")
    )
    bank_address = models.CharField(
        max_length=512, blank=True, verbose_name=_("bank address")
    )

    # contact information
    contact_person_name = models.CharField(
        blank=True,
        max_length=256,
        verbose_name=_("contact person name"),
    )
    contact_person_email = models.EmailField(
        blank=True, verbose_name=_("contact person email")
    )
    contact_person_phone_number = models.CharField(
        max_length=64,
        blank=True,
        verbose_name=_("contact person phone number"),
    )

    # invoicer information
    is_separate_invoicer = models.BooleanField(
        default=False,
        verbose_name=_("is separate invoicer"),
        help_text=_("invoicing is not handled by the contact person"),
    )
    invoicer_name = models.CharField(
        blank=True,
        max_length=256,
        verbose_name=_("invoicer name"),
    )
    invoicer_email = models.EmailField(blank=True, verbose_name=_("invoicer email"))
    invoicer_phone_number = models.CharField(
        max_length=64,
        blank=True,
        verbose_name=_("invoicer phone number"),
    )
    language = models.CharField(
        choices=APPLICATION_LANGUAGE_CHOICES,
        default=APPLICATION_LANGUAGE_CHOICES[0][0],  # fi
        max_length=2,
    )
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="assigned_employer_applications",
        verbose_name=_("assignee"),
        blank=True,
        null=True,
    )
    handler = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="handled_employer_applications",
        verbose_name=_("handler"),
        help_text=_("The handler who made the final accept/reject decision."),
        blank=True,
        null=True,
    )
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        # Prevent deleting the approver because they are essential for the payment trail
        on_delete=models.PROTECT,
        related_name="approved_employer_applications",
        verbose_name=_("approver"),
        help_text=_(
            "The user who accepted employer application for payment i.e. approved it"
        ),
        blank=True,
        null=True,
    )

    @staticmethod
    def get_handler_queue_return_status(
        app: "EmployerApplication",
    ) -> EmployerApplicationStatus:
        """
        Determine status for the employer application when returned to handler queue
        """
        # If additional info was provided, return to that status
        if app.additional_info_provided_at is not None:
            return EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED

        # Otherwise, return to SUBMITTED (the default initial status)
        return EmployerApplicationStatus.SUBMITTED

    @property
    def handler_queue_return_status(self) -> EmployerApplicationStatus:
        """
        The status for this employer application when returned to handler queue
        """
        return EmployerApplication.get_handler_queue_return_status(self)

    def assign(self, user, payload_modified_at):
        """
        Assign the application to a handler user with optimistic concurrency control.

        :param user: Handler user to assign to the application.
        :param payload_modified_at: Datetime from request for optimistic lock check.
        :raises OptimisticLockError: If the application was modified concurrently.
        :raises ValueError: If the application status does not allow assignment.
        """
        with transaction.atomic():
            locked = self.lock_for_update()

            if locked.modified_at != payload_modified_at:
                raise OptimisticLockError(
                    "The application has been modified by someone else."
                )

            # Inline import to prevent circular dependency with applications.models
            from applications.api.v1.serializers import (
                EmployerApplicationStatusValidator,
            )

            allowed_transitions = (
                EmployerApplicationStatusValidator.APPLICATION_STATUS_TRANSITIONS.get(
                    locked.status, ()
                )
            )
            target_status = EmployerApplicationStatus.APPLICATION_HANDLING
            if (
                locked.status != target_status
                and target_status not in allowed_transitions
            ):
                raise ValueError(
                    f"Cannot assign employer application with status {locked.status}"
                )

            locked.assignee = user
            locked.status = EmployerApplicationStatus.APPLICATION_HANDLING
            locked.save(update_fields=_ASSIGNEE_UPDATE_FIELDS)
            self.refresh_from_db(fields=_ASSIGNEE_UPDATE_FIELDS)

    def unassign(self, user):
        """
        Unassign the application from the current handler user.

        :param user: Handler user requesting to unassign the application.
        :raises ValueError: If the user is not the assignee or status is not valid
            for unassignment.
        """
        with transaction.atomic():
            locked = self.lock_for_update()

            # Allow unassignment from APPLICATION_HANDLING or
            # ADDITIONAL_INFORMATION_REQUESTED
            valid_statuses = [
                EmployerApplicationStatus.APPLICATION_HANDLING,
            ]

            if locked.assignee_id != user.pk or locked.status not in valid_statuses:
                raise ValueError(
                    f"Cannot unassign employer application with status {locked.status} "
                    f"for user {user.pk}"
                )

            locked.assignee = None
            locked.status = locked.handler_queue_return_status
            locked.save(update_fields=_ASSIGNEE_UPDATE_FIELDS)
            self.refresh_from_db(fields=_ASSIGNEE_UPDATE_FIELDS)

    @property
    def is_accepted(self) -> bool:
        return self.status == EmployerApplicationStatus.PAYMENT_REVIEW

    @property
    def is_rejected(self) -> bool:
        return self.status == EmployerApplicationStatus.REJECTED

    def _handle(
        self,
        status: str,
        handler,
        rejection_reason: str | None = None,
    ):
        """
        Handle the employer application by setting the status,
        handler, handled_at timestamp, rejection_reason and clearing the assignee.
        """
        if status not in EmployerApplicationStatus.handled_values():
            raise ValueError(f"Invalid handle status: {status}")
        self.status = status
        self.assignee = None
        self.handler = handler
        self.handled_at = timezone.now()
        self.rejection_reason = (
            rejection_reason if status == EmployerApplicationStatus.REJECTED else None
        )
        self.save(update_fields=_EMPLOYER_HANDLE_UPDATE_FIELDS)

    def can_accept(self, handler) -> bool:
        return (
            self.status == EmployerApplicationStatus.APPLICATION_HANDLING
            and HandlerPermission.has_user_permission(handler)
        )

    @transaction.atomic
    def accept(self, handler) -> bool:
        """
        Accept this employer application using given handler user.

        :return: self.is_accepted
        """
        if self.can_accept(handler=handler):
            self._handle(
                status=EmployerApplicationStatus.PAYMENT_REVIEW,
                handler=handler,
            )
        return self.is_accepted

    def can_reject(self, handler) -> bool:
        return self.status in [
            EmployerApplicationStatus.APPLICATION_HANDLING,
            EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
            EmployerApplicationStatus.ERROR_IN_PAYMENT,
        ] and HandlerPermission.has_user_permission(handler)

    @transaction.atomic
    def reject(self, handler, rejection_reason: str) -> bool:
        """
        Reject this employer application using given handler user.

        :return: self.is_rejected
        """
        if self.can_reject(handler=handler):
            self._handle(
                status=EmployerApplicationStatus.REJECTED,
                handler=handler,
                rejection_reason=rejection_reason,
            )
        return self.is_rejected

    class Meta:
        verbose_name = _("employer application")
        verbose_name_plural = _("employer applications")
        ordering = ["-created_at", "id"]
        indexes = [
            models.Index(fields=["created_at"], name="employer_app_created_at_idx"),
            models.Index(fields=["modified_at"], name="employer_app_modified_at_idx"),
            models.Index(fields=["status"], name="employer_app_status_idx"),
        ]


class EmployerSummerVoucherQuerySet(models.QuerySet):
    def select_youth_voucher(self):
        return self.select_related(
            "youth_summer_voucher", "youth_summer_voucher__youth_application"
        )

    def for_export(self):
        """Load all relations, filter out unsubmitted applications, and add a stable
        row number annotation.

        This is the base queryset for all Excel and JSON exports.
        It excludes any applications missing a ``submitted_at`` date to ensure
        the row_number window annotation and ordering remain consistent. It also
        applies the required select_related, prefetch_related, and ordering.

        Returns:
            QuerySet with unsubmitted applications filtered out and all export-related
            relations eager-loaded.
        """
        return (
            self.select_related(
                "application",
                "application__company",
                "application__user",
                "application__handler",
                "application__approver",
                "youth_summer_voucher",
                "youth_summer_voucher__youth_application",
            )
            .filter(application__submitted_at__isnull=False)
            .prefetch_related("attachments")
            .order_by("application__submitted_at", "created_at", "pk")
            .annotate(
                row_number=Window(
                    expression=RowNumber(),
                    order_by=[
                        F("application__submitted_at"),
                        F("created_at"),
                        F("pk"),
                    ],
                )
            )
        )

    def unhandled(self):
        """Return vouchers that have not yet been exported.

        Includes only vouchers on pending payment applications that have not been
        marked as exported (``is_exported=False``). Used exclusively by the Excel
        "unhandled" export. For Talpa JSON export, see ``talpa_exportable()``.

        Returns:
            QuerySet filtered to unexported pending payment vouchers.
        """
        return self.filter(
            is_exported=False,
            application__status__in=EmployerApplicationStatus.pending_payment_values(),
        )

    def talpa_exportable(self):
        """Return vouchers eligible for Talpa JSON export.

        Includes only unexported vouchers (``is_exported=False``) on applications
        that a handler has accepted for payment (``status=ACCEPTED_FOR_PAYMENT``).
        Used exclusively by ``TalpaExportView`` — not by Excel exports.

        Returns:
            QuerySet filtered to unexported ACCEPTED_FOR_PAYMENT vouchers.
        """
        return self.filter(
            is_exported=False,
            application__status=EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT,
        )

    def annual(self, year: int):
        """Return all non-DRAFT vouchers whose application was created in ``year``.

        Used by the Excel annual export and the Reporting JSON export endpoint,
        which need a broad view of activity for a given calendar year without
        the is_exported restriction applied by ``unhandled()``.

        Args:
            year: The calendar year to filter by (e.g. 2026).

        Returns:
            QuerySet filtered to non-DRAFT vouchers for the given year.
        """
        return self.filter(application__created_at__year=year).exclude(
            application__status=EmployerApplicationStatus.DRAFT
        )


class EmployerSummerVoucherManager(models.Manager):
    def get_queryset(self):
        return EmployerSummerVoucherQuerySet(
            self.model, using=self._db
        ).select_youth_voucher()

    def for_export(self):
        return self.get_queryset().for_export()

    def unhandled(self):
        return self.get_queryset().unhandled()

    def talpa_exportable(self):
        return self.get_queryset().talpa_exportable()

    def annual(self, year: int):
        return self.get_queryset().annual(year)


class EmployerSummerVoucher(TalpaIntegrationMixin, TimeStampedModel, UUIDModel):
    objects = EmployerSummerVoucherManager()

    application = models.ForeignKey(
        EmployerApplication,
        on_delete=models.CASCADE,
        related_name="summer_vouchers",
        verbose_name=_("employer application"),
    )
    youth_summer_voucher = models.ForeignKey(
        # ForeignKey instead of OneToOneField because of historical duplicates.
        YouthSummerVoucher,
        # Prevent deleting the linked youth summer voucher because
        # it is the basis for the possible compensation given to the employer.
        # If it must be deleted, the employer summer voucher has to be deleted first.
        on_delete=models.PROTECT,
        related_name="employer_summer_vouchers",
        verbose_name=_("youth summer voucher"),
        db_column="summer_voucher_serial_number",  # Name db column for clarity
        # Link to YouthSummerVoucher.summer_voucher_serial_number, not primary key:
        to_field="summer_voucher_serial_number",
        null=True,  # Allow null only because of historical data having null
        blank=True,  # So form validation will allow entry of an empty value (→null)
    )
    _obsolete_unclean_serial_number = models.CharField(
        max_length=256,
        blank=True,
        verbose_name=_("obsolete unclean summer voucher serial number"),
        help_text=_(
            "Old obsolete unclean summer_voucher_serial_number values "
            "before data migration in early 2026. Can be used for manual data cleaning "
            "and as fallback summer_voucher_serial_number values in historical data."
        ),
    )

    employee_phone_number = models.CharField(
        max_length=64,
        blank=True,
        verbose_name=_("employee phone number"),
    )

    @property
    def employee_name(self) -> str:
        return (
            self.youth_summer_voucher.youth_application.most_official_name
            if self.youth_summer_voucher
            else ""
        )

    @property
    def employee_school(self) -> str:
        return (
            self.youth_summer_voucher.youth_application.school
            if self.youth_summer_voucher
            else ""
        )

    @property
    def employee_ssn(self) -> str:
        return (
            self.youth_summer_voucher.youth_application.social_security_number
            if self.youth_summer_voucher
            else ""
        )

    @property
    def employee_birthdate(self) -> date | None:
        """Return the employee's birthdate from the linked youth application."""
        return (
            self.youth_summer_voucher.youth_application.birthdate
            if self.youth_summer_voucher
            else None
        )

    @property
    def employee_home_city(self) -> str:
        return (
            self.youth_summer_voucher.youth_application.home_municipality
            if self.youth_summer_voucher
            else ""
        )

    @property
    def employee_postcode(self) -> str:
        return (
            self.youth_summer_voucher.youth_application.postcode
            if self.youth_summer_voucher
            else ""
        )

    @property
    def is_vtj_data_restricted(self) -> bool:
        return (
            self.youth_summer_voucher.youth_application.is_vtj_data_restricted
            if self.youth_summer_voucher
            else False
        )

    @property
    def status(self) -> str:
        return self.application.status if self.application else ""

    employment_postcode = models.CharField(
        max_length=256,
        blank=True,
        verbose_name=_("employment postcode"),
    )
    employment_start_date = models.DateField(
        verbose_name=_("employment start date"), null=True, blank=True
    )
    employment_end_date = models.DateField(
        verbose_name=_("employment end date"), null=True, blank=True
    )
    employment_work_hours = models.DecimalField(
        verbose_name=_("employment work hours"),
        decimal_places=2,
        max_digits=8,
        null=True,
        blank=True,
    )
    employment_salary_paid = models.DecimalField(
        verbose_name=_("employment salary paid"),
        decimal_places=2,
        max_digits=8,
        null=True,
        blank=True,
    )
    employment_description = models.TextField(
        verbose_name=_("employment description"), blank=True
    )
    job_type = models.CharField(
        max_length=64,
        verbose_name=_("job type"),
        blank=True,
        choices=JobType.choices,
    )
    hired_without_voucher_assessment = models.CharField(
        max_length=32,
        verbose_name=_("hired without voucher assessment"),
        null=True,
        blank=True,
        help_text=_(
            "Whether the employee would have been hired without a summer voucher."
        ),
        choices=HiredWithoutVoucherAssessment.choices,
    )

    ordering = models.IntegerField(default=0)

    @property
    def target_group(self):
        """
        Get the target group of the youth summer voucher.
        NOTE: This is mostly for backward compatibility with the old target_group field.
        """
        return (
            self.youth_summer_voucher.target_group if self.youth_summer_voucher else ""
        )

    # Mimicking Django's standard API. ChoiceField's magic is gone
    # since target_group is now migrated to a custom property.
    def get_target_group_display(self):
        return (
            self.youth_summer_voucher.get_target_group_display()
            if self.youth_summer_voucher
            else ""
        )

    @property
    def summer_voucher_serial_number(self) -> str:
        """
        Backward compatibility for reading summer_voucher_serial_number
        when it was a CharField, now reads from the real foreign key relation
        to YouthSummerVoucher.

        :return: Value of youth_summer_voucher_id as a user-showable serial number,
            if it is not None, otherwise value of _obsolete_unclean_serial_number
            (This may be non-empty string in historical data, but should be empty string
            in newer data).
        """
        if self.youth_summer_voucher_id is None:
            # Fallback to obsolete unclean serial number for historical data,
            # and for newer data this should be an empty string.
            return self._obsolete_unclean_serial_number
        return YouthSummerVoucher.get_user_showable_serial_number(
            self.youth_summer_voucher_id
        )

    @summer_voucher_serial_number.setter
    def summer_voucher_serial_number(self, value) -> None:
        """
        Backward compatibility setter for setting summer_voucher_serial_number
        like when it was a CharField (also supports int and None),
        but now sets the real foreign key relation based on the given value.

        Sets youth_summer_voucher to the YouthSummerVoucher instance found
        with the given summer_voucher_serial_number value decoded with
        YouthSummerVoucher.objects.get_by_serial_number function.

        If no match is found, or value is None or not decoded successfully,
        sets youth_summer_voucher to None.

        :param value: Value to use to set the youth_summer_voucher_id foreign key.
            Can be base32 encoded integer value with checksum or previously used
            sequential serial number integer value as an int or string, or None.
        :raises TypeError: if value is not str, int or None
        """
        # Explicitly disallow bool, which is a subclass of int
        if not isinstance(value, (str, int, type(None))) or isinstance(value, bool):
            raise TypeError(
                f"summer_voucher_serial_number must be str/int/None, not {type(value)}"
            )
        self.youth_summer_voucher = (
            None
            if value is None
            else YouthSummerVoucher.objects.get_by_serial_number(value)
        )

    @property
    def value_in_euros(self) -> int:
        created_date = self.created_at.date()
        year, month, day = created_date.year, created_date.month, created_date.day
        if (month, day) < (2, 14):
            # Use previous year's value for late coming employer applications before the
            # youths' period for applying for summer vouchers starts on Feb 14
            return YouthSummerVoucher.voucher_value_in_euros_in_year(year - 1)
        else:
            return YouthSummerVoucher.voucher_value_in_euros_in_year(year)

    @property
    def submitted_at(self) -> Optional[datetime]:
        return self.application.submitted_at

    class Meta:
        verbose_name = _("employer summer voucher")
        verbose_name_plural = _("employer summer vouchers")
        ordering = ["-application__created_at", "ordering"]


class Attachment(UUIDModel, TimeStampedModel):
    """
    created_at field from TimeStampedModel provides the upload timestamp.
    """

    notes = GenericRelation("handler_notes.Note")

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name=_("author"),
        on_delete=models.SET_NULL,
        related_name="uploaded_attachments",
        blank=True,
        null=True,
    )

    summer_voucher = models.ForeignKey(
        EmployerSummerVoucher,
        verbose_name=_("employer summer voucher"),
        related_name="attachments",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    youth_application = models.ForeignKey(
        YouthApplication,
        verbose_name=_("youth application"),
        related_name="attachments",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    attachment_type = models.CharField(
        max_length=64,
        verbose_name=_("attachment type in business rules"),
        choices=AttachmentType.choices,
    )
    content_type = models.CharField(
        max_length=100,
        choices=ATTACHMENT_CONTENT_TYPE_CHOICES,
        verbose_name=_("technical content type of the attachment"),
    )
    attachment_file = models.FileField(verbose_name=_("application attachment content"))

    def delete(self, using=None, keep_parents=False):
        self._deleted_attachment_name = (
            getattr(self.attachment_file, "name", None) or ""
        )
        super().delete(using=using, keep_parents=keep_parents)

    class Meta:
        verbose_name = _("attachment")
        verbose_name_plural = _("attachments")
        ordering = ["-created_at", "pk"]
        constraints = [
            models.CheckConstraint(
                check=(
                    models.Q(
                        summer_voucher__isnull=False, youth_application__isnull=True
                    )
                    | models.Q(
                        summer_voucher__isnull=True, youth_application__isnull=False
                    )
                ),
                name="attachment_must_belong_to_exactly_one_application_type",
            )
        ]


class EmailTemplate(TimeStampedModel, UUIDModel):
    type = models.CharField(
        max_length=64,
        verbose_name=_("template type"),
        choices=EmailTemplateType.choices,
    )
    language = models.CharField(
        max_length=2,
        verbose_name=_("language"),
        choices=APPLICATION_LANGUAGE_CHOICES,
    )
    subject = models.CharField(
        max_length=255,
        verbose_name=_("subject"),
        validators=[validate_template_syntax],
    )
    html_body = models.TextField(
        verbose_name=_("HTML body"),
        validators=[validate_template_syntax],
    )
    text_body = models.TextField(
        verbose_name=_("text body"),
        blank=True,
        help_text=_("Text body will be auto-generated from HTML body."),
        validators=[validate_template_syntax],
    )

    class Meta:
        verbose_name = _("email template")
        verbose_name_plural = _("email templates")
        unique_together = ("type", "language")
        ordering = ["type", "language"]

    def __str__(self):
        return f"{self.get_type_display()} ({self.get_language_display()})"

    def save(self, *args, **kwargs):
        # Always regenerate text body from HTML body
        self.text_body = html_to_text(self.html_body)
        super().save(*args, **kwargs)


class TimelineActivityLog(TimeStampedModel, UUIDModel):
    """
    Record of application timeline events.

    This model serves as a unified audit log for an application's lifecycle,
    capturing both top-level events (like status changes) and sub-entity events
    (like adding/deleting attachments). It is used to render the application's
    activity timeline in the handler UI.
    """

    # These fields act as the parent grouping keys. They link every activity
    # log back to the root application (e.g., YouthApplication or EmployerApplication),
    # allowing us to fetch the entire timeline for an application page efficiently.
    application_type = models.CharField(
        max_length=64,
        verbose_name=_("application type"),
    )
    application_id = models.UUIDField(
        verbose_name=_("application id"),
    )

    action_type = models.CharField(
        max_length=64,
        choices=ActionType.choices,
        default=ActionType.APPLICATION_STATUS_CHANGE,
        verbose_name=_("action type"),
    )

    # These fields store the state transition data.
    # - For status changes: old_value is the previous status, new_value is the
    #   new status.
    # - For attachment additions: old_value is empty, new_value is the filename.
    # - For attachment deletions: old_value is the filename, new_value is empty.
    old_value = models.CharField(
        max_length=256,
        blank=True,
        verbose_name=_("old value"),
    )
    new_value = models.CharField(
        max_length=256,
        blank=True,
        verbose_name=_("new value"),
    )

    # Optional link to the specific sub-entity (e.g., Attachment) this event is about.
    # Null for application-level events like status changes.
    target_content_type = models.ForeignKey(
        ContentType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("target content type"),
    )
    target_object_id = models.UUIDField(
        null=True,
        blank=True,
        verbose_name=_("target object id"),
    )
    target = GenericForeignKey("target_content_type", "target_object_id")
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("actor"),
    )
    actor_name = models.CharField(
        max_length=256,
        blank=True,
        verbose_name=_("actor name snapshot"),
        help_text=_('actor name snapshot or "Deleted User"'),
    )

    class Meta:
        db_table = "applications_timelineactivitylog"
        verbose_name = _("timeline activity log")
        verbose_name_plural = _("timeline activity logs")
        indexes = [
            models.Index(
                fields=["application_type", "application_id", "created_at"],
                name="tl_activity_app_type_id_ts_idx",
            ),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return (
            f"{self.application_type}:{self.application_id} | "
            f"{self.action_type} | "
            f"{self.old_value or '-'} -> {self.new_value or '-'}"
        )
