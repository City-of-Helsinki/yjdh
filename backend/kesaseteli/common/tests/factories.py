import random
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import List, Optional

import factory
import factory.fuzzy
from django.db.models.signals import post_save
from django.utils import timezone
from django.utils.timezone import get_current_timezone

from applications.enums import (
    AdditionalInfoUserReason,
    ATTACHMENT_CONTENT_TYPE_CHOICES,
    AttachmentType,
    EmployerApplicationRejectionReason,
    EmployerApplicationStatus,
    get_supported_languages,
    HiredWithoutVoucherAssessment,
    JobType,
    OrganizationType,
    VtjTestCase,
    YouthApplicationStatus,
)
from applications.models import (
    Attachment,
    EmployerApplication,
    EmployerSummerVoucher,
    YouthApplication,
    YouthSummerVoucher,
)
from applications.target_groups import (
    get_target_group_class_by_age,
    NinthGraderTargetGroup,
)
from applications.tests.data.mock_vtj import (
    mock_vtj_person_id_query_found_content,
)
from common.tests.faker import get_faker
from common.tests.mixins import SaveAfterPostGenerationMixin
from common.tests.utils import get_random_social_security_number_for_year
from common.utils import get_age
from companies.models import Company, Office
from shared.common.tests.factories import (
    DuplicateAllowingUserFactory,
    HandlerUserFactory,
    StaffSuperuserFactory,
)

MINIMAL_PDF_BYTES = (
    b"%PDF-1.4\n"
    b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
    b"2 0 obj<</Type/Pages/Count 1/Kids[3 0 R]>>endobj\n"
    b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R>>endobj\n"
    b"xref\n"
    b"0 4\n"
    b"0000000000 65535 f \n"
    b"0000000009 00000 n \n"
    b"0000000052 00000 n \n"
    b"0000000101 00000 n \n"
    b"trailer<</Size 4/Root 1 0 R>>\n"
    b"startxref\n"
    b"164\n"
    b"%%EOF\n"
)


class CompanyFactory(SaveAfterPostGenerationMixin, factory.django.DjangoModelFactory):
    name = factory.Faker("company")
    business_id = factory.Faker("numerify", text="#######-#")
    company_form = "oy"
    industry = factory.Faker("job")

    street_address = factory.Faker("street_address")
    postcode = factory.Faker("postcode")
    city = factory.Faker("city")
    organization_type = factory.Faker(
        "random_element", elements=OrganizationType.values
    )
    ytj_json = factory.Faker("json")

    class Meta:
        model = Company


class OfficeFactory(SaveAfterPostGenerationMixin, factory.django.DjangoModelFactory):
    name = factory.Faker("city")
    company = factory.SubFactory(CompanyFactory)

    class Meta:
        model = Office


class AttachmentFactory(
    SaveAfterPostGenerationMixin, factory.django.DjangoModelFactory
):
    attachment_type = factory.Faker("random_element", elements=AttachmentType.values)
    content_type = factory.Faker(
        "random_element", elements=[val[0] for val in ATTACHMENT_CONTENT_TYPE_CHOICES]
    )
    attachment_file = factory.django.FileField(filename="file.pdf")
    summer_voucher = factory.SubFactory(
        "common.tests.factories.EmployerSummerVoucherFactory"
    )

    class Meta:
        model = Attachment


class PdfAttachmentFactory(AttachmentFactory):
    """Employer voucher attachment with valid minimal PDF bytes."""

    content_type = "application/pdf"
    attachment_file = factory.django.FileField(
        filename="file.pdf", data=MINIMAL_PDF_BYTES
    )


class YouthAttachmentFactory(
    SaveAfterPostGenerationMixin, factory.django.DjangoModelFactory
):
    attachment_type = AttachmentType.UNCLASSIFIED
    content_type = factory.Faker(
        "random_element", elements=[val[0] for val in ATTACHMENT_CONTENT_TYPE_CHOICES]
    )
    attachment_file = factory.django.FileField(filename="file.pdf")
    youth_application = factory.SubFactory(
        "common.tests.factories.YouthApplicationFactory"
    )

    class Meta:
        model = Attachment


class YouthPdfAttachmentFactory(YouthAttachmentFactory):
    """Youth application attachment with valid minimal PDF bytes."""

    content_type = "application/pdf"
    attachment_file = factory.django.FileField(
        filename="file.pdf", data=MINIMAL_PDF_BYTES
    )


class EmployerSummerVoucherFactory(
    SaveAfterPostGenerationMixin, factory.django.DjangoModelFactory
):
    application = factory.SubFactory(
        "common.tests.factories.EmployerApplicationFactory"
    )
    youth_summer_voucher = factory.SubFactory(
        "common.tests.factories.YouthSummerVoucherFactory"
    )

    employee_phone_number = factory.Faker("phone_number")

    employment_postcode = factory.Faker("postcode")
    employment_start_date = factory.Faker(
        "date_between_dates",
        date_start=date(date.today().year, 1, 1),
        date_end=date.today() + timedelta(days=100),
    )
    employment_end_date = factory.LazyAttribute(
        lambda o: o.employment_start_date + timedelta(days=random.randint(31, 364))
    )
    employment_work_hours = factory.Faker(
        "pydecimal", left_digits=2, right_digits=1, min_value=1
    )
    employment_salary_paid = factory.Faker(
        "pydecimal", left_digits=4, right_digits=2, min_value=1
    )
    employment_description = factory.Faker("sentence")
    job_type = factory.Faker("random_element", elements=JobType.values)
    hired_without_voucher_assessment = factory.Faker(
        "random_element", elements=HiredWithoutVoucherAssessment.values
    )
    is_exported = False

    class Meta:
        model = EmployerSummerVoucher


def determine_submitted_at(employer_application):
    if employer_application.status != EmployerApplicationStatus.DRAFT:
        return get_faker().date_time(tzinfo=get_current_timezone())
    return None


class EmployerApplicationFactory(
    SaveAfterPostGenerationMixin, factory.django.DjangoModelFactory
):
    company = factory.SubFactory(CompanyFactory)
    user = factory.SubFactory(DuplicateAllowingUserFactory)
    status = factory.Faker("random_element", elements=EmployerApplicationStatus.values)
    submitted_at = factory.LazyAttribute(determine_submitted_at)
    street_address = factory.Faker("street_address")
    bank_account_number = factory.Faker("iban")
    contact_person_name = factory.Faker("name")
    contact_person_email = factory.Faker("safe_email")
    contact_person_phone_number = factory.Faker("phone_number")

    is_separate_invoicer = factory.Faker("boolean")
    invoicer_name = factory.Faker("name")
    invoicer_email = factory.Faker("safe_email")
    invoicer_phone_number = factory.Faker("phone_number")

    # foreign iban fields
    payee_name = factory.Faker("name")
    payee_address = factory.Faker("address")
    bank_swift_bic_code = factory.Faker("swift")
    bank_name = factory.Faker("company")
    bank_address = factory.Faker("address")

    class Meta:
        model = EmployerApplication


class AbstractStatusEmployerApplicationFactory(EmployerApplicationFactory):
    """Base factory for status-specific ``EmployerApplication`` factories.

    Auto-creates 1 qualifying ``EmployerSummerVoucher`` by default (overridable
    via ``vouchers__count=N`` or disabled with ``vouchers__count=0``), each
    linked to an accepted ``YouthApplication`` and its ``YouthSummerVoucher``.
    """

    class Meta:
        abstract = True
        model = EmployerApplication

    @factory.post_generation
    def vouchers(self, create, extracted, **kwargs):
        if not create:
            return

        count = kwargs.pop("count", 1)
        if count <= 0:
            return

        year = kwargs.pop("year", timezone.localdate().year)
        youth_handler = kwargs.pop("handler", None) or self.handler
        first_name_prefix = kwargs.pop("first_name_prefix", "")
        is_exported = kwargs.pop(
            "is_exported",
            self.status == EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM.value,
        )
        invoiced_at = kwargs.pop("invoiced_at", timezone.now() if is_exported else None)
        if self.status == EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM.value:
            default_talpa_id = f"sample-talpa-{self.pk}"
        elif self.status == EmployerApplicationStatus.ERROR_IN_PAYMENT.value:
            default_talpa_id = f"sample-talpa-err-{self.pk}"
        else:
            default_talpa_id = ""
        talpa_request_id = kwargs.pop("talpa_request_id", default_talpa_id)

        for idx in range(count):
            youth_kwargs: dict = {"is_unlisted_school": False}
            if youth_handler is not None:
                youth_kwargs["handler"] = youth_handler
            if first_name_prefix:
                raw_name = f"{first_name_prefix} {get_faker().first_name()}"
                youth_kwargs["first_name"] = raw_name[:128].strip()
            youth_app = AcceptedYouthApplicationFactory(**youth_kwargs)
            EmployerSummerVoucherFactory(
                application=self,
                youth_summer_voucher=youth_app.youth_summer_voucher,
                ordering=idx,
                employment_start_date=date(year, 6, 1),
                employment_end_date=date(year, 7, 31),
                employment_work_hours=Decimal("80.00"),
                employment_salary_paid=Decimal("950.00"),
                is_exported=is_exported,
                invoiced_at=invoiced_at,
                talpa_request_id=talpa_request_id,
                **kwargs,
            )


class DraftEmployerApplicationFactory(AbstractStatusEmployerApplicationFactory):
    status = EmployerApplicationStatus.DRAFT.value
    submitted_at = None


class SubmittedEmployerApplicationFactory(AbstractStatusEmployerApplicationFactory):
    status = EmployerApplicationStatus.SUBMITTED.value


class AdditionalInfoRequestedEmployerApplicationFactory(
    AbstractStatusEmployerApplicationFactory
):
    status = EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value


class AdditionalInfoProvidedEmployerApplicationFactory(
    AbstractStatusEmployerApplicationFactory
):
    status = EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value
    additional_info_provided_at = factory.LazyFunction(timezone.now)


class ApplicationHandlingEmployerApplicationFactory(
    AbstractStatusEmployerApplicationFactory
):
    status = EmployerApplicationStatus.APPLICATION_HANDLING.value
    assignee = factory.SubFactory(HandlerUserFactory)


class PaymentReviewEmployerApplicationFactory(AbstractStatusEmployerApplicationFactory):
    status = EmployerApplicationStatus.PAYMENT_REVIEW.value
    handler = factory.SubFactory(HandlerUserFactory)
    handled_at = factory.LazyFunction(timezone.now)


class AcceptedForPaymentEmployerApplicationFactory(
    AbstractStatusEmployerApplicationFactory
):
    status = EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT.value
    handler = factory.SubFactory(HandlerUserFactory)
    handled_at = factory.LazyFunction(timezone.now)
    approver = factory.SubFactory(StaffSuperuserFactory)
    accepted_for_payment_at = factory.LazyFunction(timezone.now)


class ReceivedByPaymentSystemEmployerApplicationFactory(
    AcceptedForPaymentEmployerApplicationFactory
):
    status = EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM.value


class ErrorInPaymentEmployerApplicationFactory(
    AcceptedForPaymentEmployerApplicationFactory
):
    status = EmployerApplicationStatus.ERROR_IN_PAYMENT.value


class RejectedEmployerApplicationFactory(AbstractStatusEmployerApplicationFactory):
    status = EmployerApplicationStatus.REJECTED.value
    handler = factory.SubFactory(HandlerUserFactory)
    handled_at = factory.LazyFunction(timezone.now)
    rejection_reason = (
        EmployerApplicationRejectionReason.EMPLOYMENT_CRITERIA_NOT_MET.value
    )


class CancelledEmployerApplicationFactory(AbstractStatusEmployerApplicationFactory):
    status = EmployerApplicationStatus.CANCELLED.value
    handler = factory.SubFactory(HandlerUserFactory)
    handled_at = factory.LazyFunction(timezone.now)


def get_listed_test_schools() -> List[str]:
    return [
        "Aleksis Kiven peruskoulu",
        "Alppilan lukio",
        "Ammattiopisto Luovi, Helsingin yksikkö",
        "Apollon yhteiskoulu",
        "Arabian peruskoulu",
        "Aurinkolahden peruskoulu",
        "Botby grundskola",
        "Brändö gymnasium",
        "Business College Helsinki",
        "Crusellin peruskoulu",
        "Elias-koulu",
        "Elias-koulun lukio",
        "Etu-Töölön lukio",
        "Grundskolan Norsen",
        "Gymnasiet Lärkan",
        "Haagan peruskoulu",
        "Helsingin Juutalainen yhteiskoulu",
        "Helsingin Konservatorio",
        "Helsingin Kristillinen koulu",
        "Helsingin Saksalainen koulu",
        "Helsingin Suomalainen Yhteiskoulu",
        "Helsingin Uusi Yhteiskoulu",
        "Helsingin kielilukio",
        "Helsingin kuvataidelukio",
        "Helsingin luonnontiedelukio",
        "Helsingin maalariammattikoulu",
        "Helsingin medialukio",
        "Helsingin normaalilyseo",
        "Helsingin ranskalais-suomalainen koulu",
        "Helsingin yhteislyseo",
        "Helsingin yliopiston Viikin normaalikoulu",
        "Herttoniemen yhteiskoulu",
        "Hiidenkiven peruskoulu",
        "Hoplaxskolan",
        "Itäkeskuksen peruskoulu",
        "Jätkäsaaren peruskoulu",
        "Kalasataman peruskoulu",
        "Kallion lukio",
        "Kankarepuiston peruskoulu",
        "Kannelmäen peruskoulu",
        "Karviaistien koulu",
        "Konepajan lukio, Pälkäneentien toimipaikka",
        "Konepajan lukio, Töysänkadun toimipaikka",
        "Kottby grundskola",
        "Kruununhaan yläasteen koulu",
        "Kruunuvuorenrannan peruskoulu",
        "Kulosaaren yhteiskoulu",
        "Käpylän peruskoulu",
        "Laajasalon peruskoulu",
        "Latokartanon peruskoulu",
        "Lauttasaaren yhteiskoulu",
        "Lauttasaaren yhteiskoulu, Kansainvälisen liiketoiminnan lukio",
        "Maatullin peruskoulu",
        "Malmin peruskoulu",
        "Maunulan yhteiskoulu ja Helsingin matematiikkalukio",
        "Meilahden yläasteen koulu",
        "Merilahden peruskoulu",
        "Munkkiniemen yhteiskoulu",
        "Myllypuron peruskoulu",
        "Mäkelänrinteen lukio",
        "Oulunkylän yhteiskoulu",
        "Pakilan peruskoulu",
        "Pasilan peruskoulu",
        "Perho Liiketalousopisto",
        "Pitäjänmäen peruskoulu",
        "Pohjois-Haagan yhteiskoulu",
        "Pohjoismainen yhtenäiskoulu",
        "Pop & Jazz Konservatorio",
        "Porolahden peruskoulu",
        "Puistolan peruskoulu",
        "Puistopolun peruskoulu",
        "Pukinmäenkaaren peruskoulu",
        "Ressun lukio",
        "Ressun peruskoulu",
        "SKY-Opisto",
        "Sakarinmäen peruskoulu",
        "Sibelius-lukio",
        "Solakallion koulu",
        "Sophie Mannerheimin koulu",
        "Stadin ammattiopisto",
        "Stadin ammattiopisto, Abraham Wetterin tien toimipaikka",
        "Stadin ammattiopisto, Hattulantien toimipaikka",
        "Stadin ammattiopisto, Ilkantien toimipaikka",
        "Stadin ammattiopisto, Kullervonkadun toimipaikka",
        "Stadin ammattiopisto, Meritalon toimipaikka",
        "Stadin ammattiopisto, Muotoilijankadun toimipaikka",
        "Stadin ammattiopisto, Myllypuron toimipaikka",
        "Stadin ammattiopisto, Nilsiänkadun toimipaikka",
        "Stadin ammattiopisto, Prinsessantien toimipaikka",
        "Stadin ammattiopisto, Roihupellon toimipaikka",
        "Stadin ammattiopisto, Savonkadun toimipaikka",
        "Stadin ammattiopisto, Teollisuuskadun toimipaikka",
        "Stadin ammattiopisto, Vilppulantien toimipaikka",
        "Stadin ammattiopisto, Vuokkiniemenkadun toimipaikka",
        "Steinergymnasiet (Rudolf Steinerskolan i Helsingfors)",
        "Suomalais-venäläinen koulu",
        "Suomalais-venäläisen koulun lukio",
        "Suomen Diakoniaopisto",
        "Suomen kansallisoopperan ja -baletin balettioppilaitos",
        "Suutarilan peruskoulu",
        "Taivallahden peruskoulu",
        "The English School High School",
        "The English School",
        "Toivolan koulu",
        "Torpparinmäen peruskoulu",
        "Tölö gymnasium",
        "Töölön yhteiskoulu",
        "Töölön yhteiskoulun lukio",
        "Vartiokylän yläasteen koulu",
        "Vesalan peruskoulu",
        "Vuoniityn peruskoulu",
        "Vuosaaren lukio",
        "Zacharias Topeliusskolan",
    ]


def get_unlisted_test_schools() -> List[str]:
    return [
        "Jokin muu koulu",
        "Testikoulu",
    ]


def determine_school(youth_application) -> str:
    return get_faker().random_element(
        get_unlisted_test_schools()
        if youth_application.is_unlisted_school
        else get_listed_test_schools()
    )


def get_test_phone_number() -> str:
    # TODO: PHONE_NUMBER_REGEX should support international phone numbers.

    # PHONE_NUMBER_REGEX didn't accept phone numbers starting with (+358) but did with
    # +358 so removing the parentheses to make the generated phone numbers fit it
    return get_faker().phone_number().replace("(+358)", "+358")


def determine_modified_at(youth_application) -> Optional[datetime]:
    return get_faker().date_time_between_dates(
        youth_application.created_at + timedelta(days=10),
        youth_application.created_at + timedelta(days=20),
        tzinfo=get_current_timezone(),
    )


def copy_encrypted_original_vtj_json(youth_application) -> Optional[str]:
    return youth_application.encrypted_original_vtj_json


def determine_handler(youth_application):
    if youth_application.status in YouthApplicationStatus.handled_values():
        return HandlerUserFactory()
    return None


def determine_handled_at(youth_application):
    if youth_application.status in YouthApplicationStatus.handled_values():
        return get_faker().date_time_between_dates(
            youth_application.created_at + timedelta(days=3),
            youth_application.created_at + timedelta(days=10),
            tzinfo=get_current_timezone(),
        )
    return None


def determine_receipt_confirmed_at(youth_application):
    if youth_application.status in YouthApplicationStatus.active_values():
        return get_faker().date_time_between_dates(
            youth_application.created_at,
            youth_application.created_at + timedelta(days=1),
            tzinfo=get_current_timezone(),
        )
    return None


def determine_is_unlisted_school(youth_application):
    # Used for changing return value of youth_application.need_additional_info
    if youth_application._has_additional_info or youth_application.status in [
        YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
        YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
    ]:
        return True
    elif (
        youth_application.status
        in YouthApplicationStatus.can_have_additional_info_values()
    ):
        return get_faker().boolean()
    else:
        return False


def determine_is_accepted(youth_application):
    return youth_application.status == YouthApplicationStatus.ACCEPTED.value


def determine_youth_application_has_additional_info(youth_application):
    if (
        youth_application.status
        in YouthApplicationStatus.can_have_additional_info_values()
    ):
        if (
            youth_application.status
            in YouthApplicationStatus.must_have_additional_info_values()
        ):
            return True
        return get_faker().boolean()
    return False


def determine_additional_info_provided_at(youth_application):
    if youth_application._has_additional_info:
        return get_faker().date_time_between_dates(
            youth_application.created_at + timedelta(days=1),
            youth_application.created_at + timedelta(days=3),
            tzinfo=get_current_timezone(),
        )
    return None


def determine_additional_info_user_reasons(youth_application):
    if youth_application._has_additional_info:
        return list(
            get_faker().random_elements(AdditionalInfoUserReason.values, unique=True)
        )
    return []


def determine_additional_info_description(youth_application):
    if youth_application._has_additional_info:
        return get_faker().sentence()
    return ""


def determine_vtj_json_for_vtj_test_case(youth_application):
    from applications.services import VTJService

    vtj_test_case = youth_application.last_name
    if vtj_test_case not in VtjTestCase.values:
        raise ValueError(f"Invalid VtjTestCase value {vtj_test_case}")

    return VTJService.get_mocked_json_for_test_case(
        vtj_test_case=vtj_test_case,
        first_name=youth_application.first_name,
        last_name=youth_application.last_name,
        social_security_number=youth_application.social_security_number,
    )


def determine_automatically_acceptable_vtj_json(youth_application):
    return mock_vtj_person_id_query_found_content(
        first_name=youth_application.first_name,
        last_name=youth_application.last_name,
        social_security_number=youth_application.social_security_number,
        is_alive=True,
        is_home_municipality_helsinki=True,
    )


def determine_need_additional_info_vtj_json(youth_application):
    return mock_vtj_person_id_query_found_content(
        first_name=youth_application.first_name,
        last_name=youth_application.last_name,
        social_security_number=youth_application.social_security_number,
        is_alive=True,
        is_home_municipality_helsinki=False,
    )


def determine_target_group_social_security_number(youth_application):
    return get_random_social_security_number_for_year(
        date.today().year - random.choice([16, 17])
    )


# The (target group) identifier might not match to applicant's age,
# but that might also be a real marginal case in real usage, because a youth
# can self decide the target group in the youth application. In that case
# additional information is requested from the applicant.
FALLBACK_TARGET_GROUP_IDENTIFIER: str = NinthGraderTargetGroup.identifier


@factory.django.mute_signals(post_save)
class AbstractYouthApplicationFactory(
    SaveAfterPostGenerationMixin, factory.django.DjangoModelFactory
):
    class Params:
        # We define birthdate in Params so it can be used for other factory
        # attributes (like target_group) but is NOT passed to the model constructor.
        # This is necessary because:
        # 1. factory_boy's Resolver ('o') doesn't have access to model properties.
        # 2. YouthApplication.birthdate is a read-only property and would
        #    raise AttributeError if factory_boy tried to set it during creation.
        @factory.lazy_attribute
        def birthdate(self):
            try:
                return YouthApplication.resolve_birthdate(
                    self.social_security_number, self.non_vtj_birthdate
                )
            except Exception:
                # Handle cases where SSN is invalid (masked, short, etc.)
                return self.non_vtj_birthdate

    creator = (
        None  # For most cases there's no creator, only non-VTJ applications have one
    )
    created_at = factory.LazyFunction(timezone.now)
    modified_at = factory.LazyAttribute(determine_modified_at)
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    social_security_number = factory.Faker("ssn", locale="fi")  # Must be Finnish
    non_vtj_birthdate = None
    school = factory.LazyAttribute(determine_school)
    is_unlisted_school = factory.LazyAttribute(determine_is_unlisted_school)
    email = factory.Faker("safe_email")
    phone_number = factory.LazyFunction(get_test_phone_number)
    postcode = factory.Faker("postcode", locale="fi")
    language = factory.Faker("random_element", elements=get_supported_languages())
    receipt_confirmed_at = factory.LazyAttribute(determine_receipt_confirmed_at)
    handler = factory.LazyAttribute(determine_handler)
    handled_at = factory.LazyAttribute(determine_handled_at)
    additional_info_provided_at = factory.LazyAttribute(
        determine_additional_info_provided_at
    )
    additional_info_user_reasons = factory.LazyAttribute(
        determine_additional_info_user_reasons
    )
    additional_info_description = factory.LazyAttribute(
        determine_additional_info_description
    )

    @factory.lazy_attribute
    def target_group(self):
        try:
            year = self.created_at.year
            if not self.birthdate:
                return FALLBACK_TARGET_GROUP_IDENTIFIER

            age = get_age(self.birthdate, year)
            calculated_class = get_target_group_class_by_age(age)
            return (
                calculated_class.identifier
                if calculated_class
                else FALLBACK_TARGET_GROUP_IDENTIFIER
            )
        except Exception:
            return FALLBACK_TARGET_GROUP_IDENTIFIER

    youth_summer_voucher = factory.Maybe(
        "_is_accepted",
        # We pass in "youth_application" to link the generated YouthSummerVoucher to our
        # just-generated YouthApplication. This will call
        # YouthSummerVoucherFactory(youth_application=<generated youth application>),
        # thus skipping the SubFactory.
        factory.RelatedFactory(
            "common.tests.factories.YouthSummerVoucherFactory",
            factory_related_name="youth_application",
        ),
        None,
    )

    # Excluded parameters
    _has_additional_info = factory.LazyAttribute(
        determine_youth_application_has_additional_info
    )
    _is_accepted = factory.LazyAttribute(determine_is_accepted)

    class Meta:
        abstract = True
        model = YouthApplication
        exclude = ["_has_additional_info", "_is_accepted"]


class YouthApplicationFactory(AbstractYouthApplicationFactory):
    status = factory.Faker("random_element", elements=YouthApplicationStatus.values)


class AbstractNonVtjYouthApplicationFactory(AbstractYouthApplicationFactory):
    """
    An abstract base class for youth applications created using
    YouthApplicationViewSet.create_without_ssn endpoint.

    These youth applications don't have a social security number or VTJ data.
    """

    # Non-VTJ youth applications always have empty social security number and no VTJ
    # data:
    social_security_number = ""
    encrypted_original_vtj_json = None
    encrypted_handler_vtj_json = None

    # Fields that are only applicable to non-VTJ youth applications:
    non_vtj_birthdate = factory.Faker("date_of_birth", minimum_age=1, maximum_age=99)
    non_vtj_home_municipality = factory.Faker(
        "random_element",
        elements=[
            "Helsinki",
            "Espoo",
            "Vantaa",
            "Utsjoki",
            "Stockholm",
            "Tallinn",
            "",  # Not a required field so may be empty
        ],
    )

    # Non-VTJ youth applications should always have a creator
    # as they are created by a handler user:
    creator = factory.SubFactory(HandlerUserFactory)

    # Non-VTJ youth applications should always have additional info:
    additional_info_description = factory.Faker("text", max_nb_chars=80)

    # All non-VTJ youth applications are created into a state from whence they can
    # directly be approved/rejected. Thus, all their timestamps should be set to
    # the same value i.e. the time of creation:
    created_at = factory.LazyFunction(timezone.now)
    modified_at = factory.LazyFunction(timezone.now)
    receipt_confirmed_at = factory.LazyFunction(timezone.now)
    additional_info_provided_at = factory.LazyFunction(timezone.now)

    # Fields that always have the same values in all non-VTJ youth applications:
    is_unlisted_school = True
    additional_info_user_reasons = [AdditionalInfoUserReason.OTHER.value]

    class Meta:
        abstract = True


class AcceptableNonVtjYouthApplicationFactory(AbstractNonVtjYouthApplicationFactory):
    """
    A youth application created using
    YouthApplicationViewSet.create_without_ssn endpoint.
    """

    status = YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value


class AcceptedNonVtjYouthApplicationFactory(AbstractNonVtjYouthApplicationFactory):
    """
    A youth application created using
    YouthApplicationViewSet.create_without_ssn endpoint and then accepted.
    """

    status = YouthApplicationStatus.ACCEPTED.value


class RejectedNonVtjYouthApplicationFactory(AbstractNonVtjYouthApplicationFactory):
    """
    A youth application created using
    YouthApplicationViewSet.create_without_ssn endpoint and then rejected.
    """

    status = YouthApplicationStatus.REJECTED.value


class UnhandledYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = factory.Faker(
        "random_element", elements=YouthApplicationStatus.unhandled_values()
    )


class ActiveYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = factory.Faker(
        "random_element", elements=YouthApplicationStatus.active_values()
    )


class ActiveUnhandledYouthApplicationFactory(ActiveYouthApplicationFactory):
    status = factory.Faker(
        "random_element", elements=YouthApplicationStatus.active_unhandled_values()
    )


class InactiveYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = YouthApplicationStatus.SUBMITTED.value


class InactiveNoNeedAdditionalInfoYouthApplicationFactory(
    InactiveYouthApplicationFactory
):
    social_security_number = factory.LazyAttribute(
        determine_target_group_social_security_number
    )
    is_unlisted_school = False
    encrypted_original_vtj_json = factory.LazyAttribute(
        determine_automatically_acceptable_vtj_json
    )
    encrypted_handler_vtj_json = factory.LazyAttribute(copy_encrypted_original_vtj_json)


class InactiveNeedAdditionalInfoYouthApplicationFactory(
    InactiveYouthApplicationFactory
):
    social_security_number = factory.LazyAttribute(
        determine_target_group_social_security_number
    )
    is_unlisted_school = True
    encrypted_original_vtj_json = factory.LazyAttribute(
        determine_need_additional_info_vtj_json
    )
    encrypted_handler_vtj_json = factory.LazyAttribute(copy_encrypted_original_vtj_json)


class VtjTestCaseYouthApplicationFactory(YouthApplicationFactory):
    first_name = VtjTestCase.first_name()
    last_name = factory.Faker("random_element", elements=VtjTestCase.values)
    encrypted_original_vtj_json = factory.LazyAttribute(
        determine_vtj_json_for_vtj_test_case
    )
    encrypted_handler_vtj_json = factory.LazyAttribute(copy_encrypted_original_vtj_json)


class InactiveVtjTestCaseYouthApplicationFactory(VtjTestCaseYouthApplicationFactory):
    status = YouthApplicationStatus.SUBMITTED.value


class ActiveVtjTestCaseYouthApplicationFactory(VtjTestCaseYouthApplicationFactory):
    status = factory.Faker(
        "random_element", elements=YouthApplicationStatus.active_values()
    )


class AcceptableYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = factory.Faker(
        "random_element", elements=YouthApplicationStatus.acceptable_values()
    )


class AcceptedYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = YouthApplicationStatus.ACCEPTED.value


class AdditionalInfoRequestedYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value


class AdditionalInfoProvidedYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value


class ApplicationHandlingYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = YouthApplicationStatus.APPLICATION_HANDLING.value
    assignee = factory.SubFactory(HandlerUserFactory)
    _has_additional_info = True


class AwaitingManualProcessingYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = YouthApplicationStatus.AWAITING_MANUAL_PROCESSING.value


class RejectableYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = factory.Faker(
        "random_element", elements=YouthApplicationStatus.rejectable_values()
    )


class RejectedYouthApplicationFactory(AbstractYouthApplicationFactory):
    status = YouthApplicationStatus.REJECTED.value


@factory.django.mute_signals(post_save)
class YouthSummerVoucherFactory(
    SaveAfterPostGenerationMixin, factory.django.DjangoModelFactory
):
    # Passing in youth_summer_voucher=None here disables RelatedFactory in
    # AcceptedYouthApplicationFactory and prevents it from creating another
    # YouthSummerVoucher.
    youth_application = factory.SubFactory(
        AcceptedYouthApplicationFactory, youth_summer_voucher=None
    )
    # NOTE: Difference from production use:
    # - This does not generate a gapless sequence for old sequential values
    summer_voucher_serial_number = factory.Faker(
        "pyint", min_value=1, max_value=YouthSummerVoucher.MAX_RAND_SERIAL_NUM
    )

    class Meta:
        model = YouthSummerVoucher
