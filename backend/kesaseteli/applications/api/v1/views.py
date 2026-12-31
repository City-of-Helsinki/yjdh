import logging
import uuid
from collections.abc import Callable
from functools import cached_property

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.core import exceptions
from django.core.exceptions import PermissionDenied
from django.core.files.storage import Storage
from django.db import transaction
from django.db.models import Count, F, Func, Prefetch, Q
from django.db.utils import ProgrammingError
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import translation
from django.utils.decorators import method_decorator
from django.utils.text import format_lazy
from django.utils.translation import gettext_lazy as _
from django.views.decorators.csrf import csrf_protect
from django_filters import rest_framework as filters
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiParameter,
    OpenApiResponse,
    PolymorphicProxySerializer,
)
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from applications.api.integration_views import IntegrationExportPagination
from applications.api.v1.mixins import AttachmentDownloadMixin
from applications.api.v1.permissions import (
    ALLOWED_APPLICATION_DELETE_STATUSES,
    ALLOWED_APPLICATION_EMPLOYER_WRITE_STATUSES,
    ALLOWED_APPLICATION_MODIFY_STATUSES,
    ALLOWED_APPLICATION_VIEW_STATUSES,
    EmployerApplicationPermission,
    EmployerSummerVoucherPermission,
    get_user_company,
)
from applications.api.v1.serializers import (
    ActivityLogItemSerializer,
    ApplicationAssignSerializer,
    ApproverBulkActionResultSerializer,
    ApproverBulkActionSerializer,
    ApproverBulkRejectSerializer,
    AttachmentSerializer,
    EmployerApplicationRejectSerializer,
    EmployerApplicationSerializer,
    EmployerSummerVoucherAttachmentUploadInputSerializer,
    EmployerSummerVoucherSerializer,
    JobTypeSerializer,
    NonVtjYouthApplicationSerializer,
    SchoolSerializer,
    SummerVoucherConfigurationSerializer,
    TargetGroupSerializer,
    validate_timeline_item_types,
    YouthApplicationAdditionalInfoSerializer,
    YouthApplicationAttachmentUploadInputSerializer,
    YouthApplicationFetchEmployeeDataInputSerializer,
    YouthApplicationFetchEmployeeDataOutputSerializer,
    YouthApplicationHandlingSerializer,
    YouthApplicationListSerializer,
    YouthApplicationOutputSerializer,
    YouthApplicationSerializer,
    YouthApplicationStatusSerializer,
    YouthApplicationVerificationSerializer,
)
from applications.enums import (
    AttachmentType,
    EmployerApplicationStatus,
    JobType,
    YouthApplicationRejectedReason,
    YouthApplicationStatus,
)
from applications.exceptions import OptimisticLockError
from applications.models import (
    Attachment,
    EmployerApplication,
    EmployerApplicationQuerySet,
    EmployerSummerVoucher,
    School,
    SummerVoucherConfiguration,
    YouthApplication,
    YouthApplicationQuerySet,
    YouthSummerVoucher,
)
from applications.services import (
    AuditAccessLogService,
    EmployerApplicationApproverService,
    mark_additional_info_provided,
    TimelineService,
    VTJService,
)
from applications.target_groups import (
    AbstractTargetGroup,
    get_target_group_data,
)
from common.decorators import enforce_handler_view_adfs_login
from common.fuzzy_matching import is_last_name_fuzzy_match_in_full_name
from common.permissions import ApproverPermission, HandlerPermission
from companies.models import Company
from handler_notes.api.v1.serializers import NoteSerializer
from shared.vtj.vtj_client import VTJClient
from verification_tokens.models import VerificationToken

LOGGER = logging.getLogger(__name__)

FILE_NOT_FOUND_MESSAGE = "File not found"


@extend_schema(responses=SchoolSerializer(many=True))
class SchoolListView(ListAPIView):
    serializer_class = SchoolSerializer

    # PostgreSQL specific functionality:
    # - Custom sorter for name field to ensure finnish language sorting order.
    # - NOTE: This can be removed if the database is made to use collation fi_FI.utf8
    # TODO: Remove this after fixing related GitHub workflows to use Finnish PostgreSQL
    def get_sorter(self, field_name: str, collation: str | None) -> F | Func:
        if collation is None:
            return F(field_name)
        else:
            return Func(
                field_name,
                function=collation,
                template='(%(expressions)s) COLLATE "%(function)s"',
            )

    def get_collations(self) -> list[str | None]:
        return [
            "fi_FI.utf8",  # PostgreSQL UTF-8 version
            "Finnish_Swedish_CI_AS_UTF8",  # Azure's UTF-8 version
            "fi-FI-x-icu",  # PostgreSQL fallback
            None,  # No collation override
        ]

    def get_sorters(self) -> list[F | Func]:
        return [
            self.get_sorter("name", collation) for collation in self.get_collations()
        ]

    @cached_property
    def preferred_sorter(self):
        for sorter in self.get_sorters():
            # Try out different order by functions until a functional one is found
            try:
                # Use transaction to avoid django.db.utils.InternalError:
                # "current transaction is aborted, commands ignored until end of
                # transaction block"
                with transaction.atomic():
                    # Force evaluation of queryset to test sorting function
                    list(School.objects.order_by(sorter.asc()))
                return sorter
            except ProgrammingError:  # Collation for encoding does not exist
                pass
        raise ProgrammingError("Unable to determine working collation for school list")

    def get_queryset(self):
        return School.objects.order_by(self.preferred_sorter.asc())

    def get_permissions(self):
        permission_classes = [AllowAny]
        return [permission() for permission in permission_classes]


@extend_schema(responses=TargetGroupSerializer(many=True))
class TargetGroupListView(ListAPIView):
    """
    DEPRECATED: This view is preserved for backward compatibility but is no
    longer used by the frontend. New code should use SummerVoucherConfiguration
    instead.
    """

    permission_classes = [AllowAny]
    serializer_class = TargetGroupSerializer

    def get_queryset(self) -> list[dict]:
        identifiers = [
            cls().identifier  # type: ignore
            for cls in AbstractTargetGroup.__subclasses__()
        ]
        return get_target_group_data(identifiers)

    def list(self, request: Request, *args, **kwargs) -> Response:
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@extend_schema(
    responses=JobTypeSerializer(many=True),
    summary="List all available job types",
    description="""
    Returns a list of all available job types. The translated names depend on the
    `Accept-Language` header.
    """,
)
class JobTypeListView(ListAPIView):
    """
    Returns all available job types, translated per Accept-Language header.

    Note on caching:
    We intentionally do not use backend caching (e.g., cache_page) here because
    the frontend caches this aggressively (staleTime: Infinity), evaluating the
    list in memory is extremely fast, and caching varying Accept-Language
    responses introduces unnecessary complexity and risks of serving wrong languages.
    """

    permission_classes = [AllowAny]
    serializer_class = JobTypeSerializer

    def get_queryset(self) -> list[dict]:
        return [{"id": value, "name": str(label)} for value, label in JobType.choices]

    def list(self, request: Request, *args, **kwargs) -> Response:
        """
        Overridden to bypass DRF's default pagination and filtering logic,
        since get_queryset() returns a simple Python list instead of a QuerySet.
        """
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class YouthApplicationFilter(filters.FilterSet):
    status = filters.MultipleChoiceFilter(choices=YouthApplicationStatus.choices)
    year = filters.NumberFilter(field_name="created_at__year")
    start_date = filters.DateFilter(
        field_name="created_at",
        lookup_expr="date__gte",
        input_formats=["%d.%m.%Y", "%Y-%m-%d"],
    )
    end_date = filters.DateFilter(
        field_name="created_at",
        lookup_expr="date__lte",
        input_formats=["%d.%m.%Y", "%Y-%m-%d"],
    )
    search = filters.CharFilter(method="filter_search")

    ordering = filters.OrderingFilter(
        fields=[
            (field_name, field_name)
            for field_name in [
                "created_at",
                "first_name",
                "last_name",
                "status",
                "target_group",
                "id",
            ]
        ],
        method="order_by_with_id_tiebreaker",
    )
    is_assigned_to_me = filters.BooleanFilter(method="filter_is_assigned_to_me")

    class Meta:
        model = YouthApplication
        fields = ["status"]

    def filter_search(self, queryset: YouthApplicationQuerySet, name, value):
        """
        Filter queryset by the search string.

        Find youth applications by any of the following youth's values:
        - full name (substring match)
        - summer voucher serial number (exact match)
        - social security number (exact match)
        """
        value = str(value or "").strip().upper()
        if not value:
            return queryset

        search_filters = Q(full_name__icontains=value) | Q(social_security_number=value)

        try:
            serial_number = YouthSummerVoucher.decode_user_showable_serial_number(value)
        except ValueError:  # Invalid checksum or format
            pass
        else:
            search_filters |= Q(
                youth_summer_voucher__summer_voucher_serial_number=serial_number
            )

        return queryset.with_full_name().filter(search_filters)

    def filter_is_assigned_to_me(self, queryset, name, value):
        if value:
            return queryset.filter(assignee=self.request.user)
        return queryset

    def order_by_with_id_tiebreaker(self, queryset, name, value):
        if not value:
            return queryset

        values = list(value) if isinstance(value, (list, tuple)) else [value]
        ordered_fields = []

        for field in values:
            ordered_fields.append(field)
            if (
                field.lstrip("-")
                in {
                    "created_at",
                    "first_name",
                    "last_name",
                    "status",
                    "target_group",
                }
                and "id" not in ordered_fields
                and "-id" not in ordered_fields
            ):
                ordered_fields.append("id")

        return queryset.order_by(*ordered_fields)


class ApplicationAssignmentViewSetMixin:
    """
    ViewSet mixin providing `assign` and `unassign` actions for application
    viewsets.
    """

    @enforce_handler_view_adfs_login
    @action(
        detail=True,
        methods=["post"],
        url_path="assign",
        permission_classes=[HandlerPermission],
    )
    def assign(self, request, pk=None):
        """
        Assign the application to the current handler user.

        Uses the `modified_at` field from the payload as an optimistic lock.
        Changes the status to `APPLICATION_HANDLING` and assigns the user.
        """
        input_serializer = ApplicationAssignSerializer(data=request.data)
        if not input_serializer.is_valid():
            return Response(input_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        payload_modified_at = input_serializer.validated_data["modified_at"]
        application = self.get_object()

        try:
            application.assign(request.user, payload_modified_at)
        except OptimisticLockError:
            return Response(
                {"detail": _("The application has been modified by someone else.")},
                status=status.HTTP_409_CONFLICT,
            )
        except ValueError:
            return Response(
                {"detail": _("Application cannot be assigned.")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = self.get_serializer(application)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @enforce_handler_view_adfs_login
    @action(
        detail=True,
        methods=["post"],
        url_path="unassign",
        permission_classes=[HandlerPermission],
    )
    def unassign(self, request, pk=None):
        """
        Unassign the application from the current handler user.
        """
        application = self.get_object()

        try:
            application.unassign(request.user)
        except ValueError:
            return Response(
                {"detail": _("Application cannot be unassigned.")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = self.get_serializer(application)
        return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema_view(
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
    timeline=extend_schema(
        description=(
            "Returns a unified chronological timeline for the application. "
            "Aggregates notes linked to the application AND notes linked to any "
            "of its child models (like Attachments)."
        ),
        parameters=[
            OpenApiParameter(
                name="item_types",
                type=str,
                location=OpenApiParameter.QUERY,
                required=False,
                many=True,
                explode=True,
                description=(
                    "Filter timeline items by type. If omitted, all types are returned."
                ),
                enum=["note", "activity"],
            ),
        ],
        responses={
            200: PolymorphicProxySerializer(
                component_name="TimelineItem",
                serializers={
                    "note": NoteSerializer,
                    "activity": ActivityLogItemSerializer,
                },
                resource_type_field_name="item_type",
                many=True,
            ),
        },
    ),
)
class YouthApplicationViewSet(
    ApplicationAssignmentViewSetMixin, AttachmentDownloadMixin, ModelViewSet
):
    """
    ViewSet for handling YouthApplication instances.

    Provides endpoints for handlers to list and retrieve youth applications
    (with full access to sensitive VTJ verification details and associated
    employer applications), and for public users to create youth applications.

    Note that the serialized output changes depending on the user's role:
    - Authenticated handlers receive complete VTJ and linked employer data.
    - Public endpoints (unauthenticated users) strictly receive filtered and
      sanitized payloads with no sensitive data leaked.
    """

    permission_classes = [AllowAny]  # Permissions are handled per function
    queryset = YouthApplication.objects.all()
    serializer_class = YouthApplicationSerializer
    pagination_class = IntegrationExportPagination
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = YouthApplicationFilter

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related("youth_summer_voucher", "assignee")
            .prefetch_related(
                Prefetch(
                    "attachments",
                    queryset=Attachment.objects.select_related("author").annotate(
                        notes_count=Count("notes")
                    ),
                )
            )
            .order_by("-created_at", "id")
        )

    @enforce_handler_view_adfs_login
    @action(detail=True, methods=["get"], pagination_class=None, filter_backends=[])
    def timeline(self, request, pk=None):
        """
        Returns a unified chronological timeline for the application.
        Aggregates notes linked to the application AND notes linked to any
        of its child models (like Attachments).

        This contains sensitive data, so only handlers should be able to read
        the timeline.
        """
        application = self.get_object()
        requested_types = validate_timeline_item_types(
            set(request.query_params.getlist("item_types"))
        )
        combined_data = TimelineService.get_application_timeline_data(
            application, requested_types
        )
        return Response(combined_data)

    @enforce_handler_view_adfs_login
    @action(detail=True, methods=["post"])
    def resend_voucher(self, request, pk=None):
        """
        Resend the youth summer voucher email to the applicant.

        Only accessible by authenticated handlers. This action is only allowed
        for accepted applications.
        """
        youth_application: YouthApplication = self.get_object()

        if not youth_application.is_accepted:
            return Response(
                data={
                    "detail": (
                        _("Invalid status %(status)s for resending voucher email")
                        % {"status": youth_application.status}
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not youth_application.has_youth_summer_voucher:
            return Response(
                data={"detail": _("Youth application does not have a summer voucher")},
                status=status.HTTP_400_BAD_REQUEST,
            )

        was_email_sent = (
            youth_application.youth_summer_voucher.send_youth_summer_voucher_email(
                language=youth_application.language
            )
        )
        if not was_email_sent:
            with translation.override(youth_application.language):
                return HttpResponse(
                    _("Failed to send youth summer voucher email"),
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        return Response(status=status.HTTP_200_OK)

    def get_serializer_class(self):
        """
        Return the serializer class that should be used for the current action.

        Returns NonVtjYouthApplicationSerializer for the 'create_without_ssn'
        action, YouthApplicationFetchEmployeeDataInputSerializer for the
        'fetch_employee_data' action, and falls back to the default serializer
        class for all other actions.
        """
        if self.action == "create_without_ssn":
            return NonVtjYouthApplicationSerializer
        elif self.action == "fetch_employee_data":
            return YouthApplicationFetchEmployeeDataInputSerializer
        elif self.action == "list":
            return YouthApplicationListSerializer
        return super().get_serializer_class()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        request = self.request
        if request and request.user.is_authenticated:
            context["is_handler"] = HandlerPermission.has_user_permission(request.user)
        return context

    @enforce_handler_view_adfs_login
    @extend_schema(responses=YouthApplicationListSerializer(many=True))
    def list(self, request: Request, *args, **kwargs) -> Response:
        return super().list(request, *args, **kwargs)

    def update(self, request: Request, *args, **kwargs) -> Response:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def partial_update(self, request: Request, *args, **kwargs) -> Response:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def destroy(self, request: Request, *args, **kwargs) -> Response:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    @action(methods=["get"], detail=True)
    @extend_schema(responses=YouthApplicationStatusSerializer)
    def status(self, request, *args, **kwargs) -> HttpResponse:
        # Not audit logging anything here as this is open to everyone,
        # also to anonymous users. The returned data is relatively
        # innocuous and only accessible if the youth application's
        # random generated UUID v4 ID is known.
        serializer = YouthApplicationStatusSerializer(
            self.get_object(),
            context=self.get_serializer_context(),
        )
        return Response(serializer.data)

    @extend_schema(
        request=None,
        responses={200: OpenApiResponse(description="Verification code sent")},
    )
    @action(
        methods=["post"],
        detail=True,
        url_path="request-verification",
        authentication_classes=[],
    )
    @transaction.atomic
    def request_verification(self, request, *args, **kwargs) -> Response:
        youth_application: YouthApplication = self.get_object().lock_for_update()
        if not youth_application.can_set_additional_info:
            return Response(
                {
                    "detail": _(
                        "Additional information cannot be requested for "
                        "this application."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        token = VerificationToken.objects.deactivate_and_create_token(
            youth_application,
            VerificationToken.ADDITIONAL_INFO,
            email=youth_application.email,
        )
        if not youth_application.send_additional_info_verification_email(
            token.key, youth_application.language
        ):
            transaction.set_rollback(True)
            return Response(
                {"detail": _("Failed to send verification email.")},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        return Response(status=status.HTTP_200_OK)

    @extend_schema(
        request=YouthApplicationVerificationSerializer,
        responses={200: OpenApiResponse(description="Application verified")},
    )
    @action(
        methods=["post"],
        detail=True,
        url_path="verify",
        authentication_classes=[],
    )
    @transaction.atomic
    def verify(self, request, *args, **kwargs) -> Response:
        youth_application: YouthApplication = self.get_object()
        serializer = YouthApplicationVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = (
            VerificationToken.objects.filter_active_tokens(
                youth_application,
                key=serializer.validated_data["code"],
                verification_type=VerificationToken.ADDITIONAL_INFO,
            )
            .select_for_update()
            .first()
        )
        if token is None:
            return Response(
                {"detail": _("The verification code is invalid or expired.")},
                status=status.HTTP_400_BAD_REQUEST,
            )
        token.consume()
        request.session[f"verified_youth_application_{youth_application.pk}"] = True
        request.session.modified = True
        return Response(status=status.HTTP_200_OK)

    @transaction.atomic
    @enforce_handler_view_adfs_login
    @extend_schema(responses=YouthApplicationSerializer)
    def retrieve(self, request: Request, *args, **kwargs) -> Response | HttpResponse:
        """
        Retrieve a youth application with full details.

        Only accessible by authenticated handlers. Refreshes the VTJ validation
        cache for unhandled applications and includes linked employer applications.
        """
        youth_application: YouthApplication = self.get_object().lock_for_update()
        # Update unhandled youth applications' encrypted_handler_vtj_json so
        # handlers can accept/reject using it
        if (
            youth_application.has_social_security_number
            and not youth_application.is_handled
        ):
            # Fetch VTJ data and update encrypted_handler_vtj_json
            youth_application.encrypted_handler_vtj_json = VTJService.fetch_vtj_json(
                youth_application, end_user=VTJClient.get_end_user(request)
            )

            # Update VTJ data restriction status
            youth_application.update_vtj_restriction_status(
                youth_application.encrypted_handler_vtj_json
            )

            youth_application.save(
                update_fields=["encrypted_handler_vtj_json", "is_vtj_data_restricted"]
            )
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(
        responses={
            302: OpenApiResponse(description="Redirect to handler processing page"),
        },
    )
    @action(methods=["get"], detail=True)
    @enforce_handler_view_adfs_login
    def process(self, request, *args, **kwargs) -> HttpResponse:
        youth_application: YouthApplication = self.get_object()
        return redirect(youth_application.handler_processing_url())

    @extend_schema(
        request=YouthApplicationAdditionalInfoSerializer,
        responses={
            201: YouthApplicationAdditionalInfoSerializer,
            400: OpenApiResponse(description="Invalid input or status"),
            500: OpenApiResponse(description="Failed to send email"),
        },
    )
    @transaction.atomic
    @action(methods=["post"], detail=True)
    def additional_info(self, request, *args, **kwargs) -> HttpResponse:
        youth_application: YouthApplication = self.get_object().lock_for_update()

        is_handler = HandlerPermission.has_user_permission(request.user)
        is_application_verified = request.session.get(
            f"verified_youth_application_{youth_application.pk}", False
        )
        if not is_handler and not is_application_verified:
            return Response(
                {"detail": _("The youth application has not been verified.")},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not youth_application.can_set_additional_info:
            return Response(
                data={
                    "detail": (
                        _("Invalid status %(status)s for setting additional info")
                        % {"status": youth_application.status}
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            serializer = YouthApplicationAdditionalInfoSerializer(
                data=request.data, context=self.get_serializer_context()
            )
            serializer.is_valid(raise_exception=True)

            youth_application.set_additional_info(**serializer.validated_data)

            LOGGER.info(
                f"Set additional info to youth application {youth_application.pk}: "
                "Sending application to be processed by a handler"
            )
            was_email_sent = youth_application.send_processing_email_to_handler(request)
            if not was_email_sent:
                transaction.set_rollback(True)
                with translation.override(youth_application.language):
                    return HttpResponse(
                        _("Failed to send manual processing email to handler"),
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )

            request.session.pop(
                f"verified_youth_application_{youth_application.pk}", None
            )
            request.session.modified = True

            # Return success setting the additional info
            headers = self.get_success_headers(serializer.data)
            return Response(
                serializer.data, status=status.HTTP_201_CREATED, headers=headers
            )
        except ValidationError as e:
            LOGGER.error(
                "Youth application additional info rejected because of "
                f"validation error. Validation error codes: {str(e.get_codes())}"
            )
            raise

    @extend_schema(
        request=YouthApplicationFetchEmployeeDataInputSerializer,
        responses={
            200: YouthApplicationFetchEmployeeDataOutputSerializer,
            400: OpenApiResponse(description="Bad request"),
            403: OpenApiResponse(description="Forbidden"),
            404: OpenApiResponse(description="Employee not found"),
        },
        operation_id="fetch employee data",
    )
    @transaction.atomic
    @method_decorator(csrf_protect)
    @action(methods=["post"], detail=False)
    def fetch_employee_data(self, request, *args, **kwargs) -> HttpResponse:
        """
        Fetch employee data to a particular EmployerSummerVoucher using the
        employee's name and their YouthSummerVoucher's
        summer_voucher_serial_number.
        """
        if not request.user.is_authenticated:
            return Response(status=status.HTTP_403_FORBIDDEN)

        request_serializer = self.get_serializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        validated = request_serializer.validated_data

        employer_voucher = self._get_employer_voucher(
            validated["employer_summer_voucher_id"]
        )
        if not employer_voucher:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        youth_app, youth_voucher = self._resolve_and_match_youth_app(
            validated["summer_voucher_serial_number"], validated["employee_name"]
        )

        audit_params = {
            "employer_summer_voucher_id": str(employer_voucher.id),
            "employee_name": validated["employee_name"],
            "summer_voucher_serial_number": validated["summer_voucher_serial_number"],
        }

        if not youth_app:
            self._log_audit_access(request, None, audit_params)
            LOGGER.warning(
                f"No match for employee name {validated['employee_name']} with voucher"
                f" {validated['summer_voucher_serial_number']} in YouthApplication None"
                f" - Cannot set employee data."
            )
            return Response(status=status.HTTP_404_NOT_FOUND)

        error_code = self._check_voucher_business_rules(
            youth_app, youth_voucher, employer_voucher
        )
        if error_code:
            LOGGER.warning(
                f"YouthApplication {youth_app.pk} check failed: {error_code}"
                f" - Cannot set employee data."
            )
            return Response(
                data={"error_code": error_code}, status=status.HTTP_400_BAD_REQUEST
            )

        self._log_audit_access(request, youth_app, audit_params)
        response_serializer = (
            YouthApplicationFetchEmployeeDataOutputSerializer.from_youth_application(
                employer_voucher.id, youth_app
            )
        )
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def _get_employer_voucher(self, voucher_id) -> EmployerSummerVoucher | None:
        return EmployerSummerVoucher.objects.filter(id=voucher_id).first()

    def _resolve_and_match_youth_app(
        self, serial, name
    ) -> tuple[YouthApplication | None, YouthSummerVoucher | None]:
        youth_voucher = YouthSummerVoucher.objects.get_by_serial_number(serial)
        youth_app = youth_voucher.youth_application if youth_voucher else None

        if youth_app and is_last_name_fuzzy_match_in_full_name(
            last_name=youth_app.last_name, full_name=name
        ):
            return youth_app, youth_voucher
        return None, None

    def _check_voucher_business_rules(
        self, app, youth_voucher, employer_voucher
    ) -> str | None:
        if app.status != YouthApplicationStatus.ACCEPTED:
            return "youth_application_not_accepted"

        # Check if already used in another employer's application
        already_used = (
            EmployerSummerVoucher.objects.filter(youth_summer_voucher=youth_voucher)
            .exclude(application__id=employer_voucher.application_id)
            .exists()
        )

        if already_used:
            return "summer_voucher_already_used"
        return None

    def _log_audit_access(self, request, accessed_instance, parameters):
        audit_data = {
            "method": f"{self.__class__.__name__}.fetch_employee_data",
            "parameters": parameters,
        }
        if accessed_instance:
            AuditAccessLogService.create_access_log_entry_with_related_object_and_additional_data(
                accessed_instance=accessed_instance,
                actor=request.user,
                actor_email=request.user.email,
                additional_data=audit_data,
            )
        else:
            AuditAccessLogService.create_access_log_entry_with_no_related_object_instance(
                actor=request.user,
                actor_email=request.user.email,
                content_type=ContentType.objects.get_for_model(YouthApplication),
                additional_data=audit_data,
            )

    @extend_schema(
        request=YouthApplicationHandlingSerializer,
        responses={
            200: OpenApiResponse(description="Application accepted"),
            400: OpenApiResponse(description="Application was not accepted"),
        },
    )
    @transaction.atomic
    @action(methods=["patch"], detail=True)
    @enforce_handler_view_adfs_login
    def accept(self, request, *args, **kwargs) -> HttpResponse:
        youth_application: YouthApplication = self.get_object().lock_for_update()

        if (
            settings.NEXT_PUBLIC_DISABLE_VTJ
            or not youth_application.has_social_security_number
        ):
            encrypted_handler_vtj_json = None
        else:
            try:
                serializer = YouthApplicationHandlingSerializer(
                    data=request.data, context=self.get_serializer_context()
                )
                serializer.is_valid(raise_exception=True)
            except ValidationError as e:
                LOGGER.error(
                    "Youth application was not changed to accepted state because of "
                    f"validation error. Validation error codes: {str(e.get_codes())}"
                )
                raise

            encrypted_handler_vtj_json = serializer.validated_data[
                "encrypted_handler_vtj_json"
            ]

        if not youth_application.is_accepted and youth_application.accept_manually(
            handler=request.user, encrypted_handler_vtj_json=encrypted_handler_vtj_json
        ):
            was_email_sent = (
                youth_application.youth_summer_voucher.send_youth_summer_voucher_email(
                    language=youth_application.language
                )
            )
            if not was_email_sent:
                transaction.set_rollback(True)
                with translation.override(youth_application.language):
                    return HttpResponse(
                        _("Failed to send youth summer voucher email"),
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )
            return HttpResponse(status=status.HTTP_200_OK)
        else:
            return HttpResponse(status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        request=YouthApplicationHandlingSerializer,
        responses={
            200: OpenApiResponse(description="Application rejected"),
            400: OpenApiResponse(description="Application was not rejected"),
        },
    )
    @transaction.atomic
    @action(methods=["patch"], detail=True)
    @enforce_handler_view_adfs_login
    def reject(self, request, *args, **kwargs) -> HttpResponse:
        youth_application: YouthApplication = self.get_object().lock_for_update()

        if (
            settings.NEXT_PUBLIC_DISABLE_VTJ
            or not youth_application.has_social_security_number
        ):
            encrypted_handler_vtj_json = None
        else:
            try:
                serializer = YouthApplicationHandlingSerializer(
                    data=request.data, context=self.get_serializer_context()
                )
                serializer.is_valid(raise_exception=True)
            except ValidationError as e:
                LOGGER.error(
                    "Youth application was not changed to rejected state because of "
                    f"validation error. Validation error codes: {str(e.get_codes())}"
                )
                raise

            encrypted_handler_vtj_json = serializer.validated_data[
                "encrypted_handler_vtj_json"
            ]

        if not youth_application.is_rejected and youth_application.reject(
            handler=request.user, encrypted_handler_vtj_json=encrypted_handler_vtj_json
        ):
            return HttpResponse(status=status.HTTP_200_OK)
        else:
            return HttpResponse(status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        responses={
            302: OpenApiResponse(
                description="Redirect to the relevant application status page"
            ),
            401: OpenApiResponse(description="Unable to activate application"),
            500: OpenApiResponse(description="Failed to send email"),
        },
        operation_id="activate youth application",
        summary="Activate youth application",
        description="""
        Activate youth application and send email with summer voucher.
        """,
    )
    @transaction.atomic
    @action(methods=["get"], detail=True)
    # TODO: Only POST in "activate" should be allowed, since it has side-effects.
    def activate(self, request, *args, **kwargs) -> HttpResponse:  # noqa: C901
        youth_application: YouthApplication = self.get_object()

        # Lock same person's this year's applications to prevent multiple activations
        same_persons_this_year_apps = (
            YouthApplication.objects.filter(
                social_security_number=youth_application.social_security_number
            )
            .created_this_year()
            .select_for_update()
        )
        list(same_persons_this_year_apps)  # Force evaluation to lock queryset's rows

        if same_persons_this_year_apps.active().non_rejected().exists():
            if (
                youth_application.is_active
                and not youth_application.is_rejected
                and youth_application.can_set_additional_info
            ):
                return HttpResponseRedirect(
                    youth_application.additional_info_verification_page_url()
                )
            else:  # not the active non-rejected one or does not need additional info
                return HttpResponseRedirect(
                    youth_application.already_activated_page_url()
                )
        elif youth_application.has_activation_link_expired:
            return HttpResponseRedirect(youth_application.expired_page_url())
        elif youth_application.activate():
            if youth_application.accept_automatically():
                LOGGER.info(
                    f"Activated youth application {youth_application.pk}: "
                    "Youth application was accepted automatically using data from VTJ"
                )
                was_email_sent = youth_application.youth_summer_voucher.send_youth_summer_voucher_email(  # noqa: E501
                    language=youth_application.language
                )
                if not was_email_sent:
                    transaction.set_rollback(True)
                    with translation.override(youth_application.language):
                        return HttpResponse(
                            _("Failed to send youth summer voucher email"),
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        )
                return HttpResponseRedirect(youth_application.accepted_page_url())
            elif youth_application.need_additional_info:
                return self._set_application_needs_additional_info(
                    youth_application=youth_application
                )

            return HttpResponseRedirect(youth_application.activated_page_url())

        return HttpResponse(
            status=status.HTTP_401_UNAUTHORIZED,
            content="Unable to activate youth application",
        )

    @staticmethod
    def _set_application_needs_additional_info(
        youth_application: YouthApplication,
    ) -> HttpResponse:
        """Move the application into the additional-info flow and redirect."""
        LOGGER.info(
            f"Activated youth application {youth_application.pk}: "
            "Additional info is needed, redirecting user to page to provide it"
        )
        youth_application.status = (
            YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
        )
        youth_application.save()
        return HttpResponseRedirect(
            youth_application.additional_info_verification_page_url()
        )

    @classmethod
    def error_response_with_logging(
        cls, reason: YouthApplicationRejectedReason
    ) -> JsonResponse:
        """Return a logged 400 response with the given rejection reason."""
        response_status = status.HTTP_400_BAD_REQUEST
        response_data = reason.json()
        LOGGER.info(
            "Youth application submission rejected. "
            f"Return HTTP status code: {response_status}. "
            f"YouthApplicationRejectedReason: {response_data.get('code')}."
        )
        return JsonResponse(status=response_status, data=response_data)

    @transaction.atomic
    @extend_schema(
        request=YouthApplicationSerializer,
        responses={
            201: YouthApplicationOutputSerializer,
            400: OpenApiResponse(description="Validation rejected"),
            500: OpenApiResponse(description="Failed to send email"),
        },
    )
    def create(self, request: Request, *args, **kwargs):  # noqa: C901
        """
        Create a VTJ-backed youth application and notify the applicant.

        Public-facing endpoint. The output response contains only non-sensitive
        metadata, strictly excluding any VTJ or linked employer data.
        """
        try:
            # Validate the incoming application payload first.
            serializer = self.get_serializer(data=request.data, hide_vtj_data=True)
            serializer.is_valid(raise_exception=True)

            # Apply the business rules that sit outside serializer validation.
            email = serializer.validated_data["email"]
            social_security_number = serializer.validated_data["social_security_number"]

            if (
                YouthApplication.objects.is_email_or_social_security_number_active_this_year(  # noqa: E501
                    email, social_security_number
                )
                or YouthApplication.objects.is_email_used_this_year(email)
            ):
                return self.error_response_with_logging(
                    YouthApplicationRejectedReason.INADMISSIBLE_DATA
                )

            # Data was valid and other criteria passed too, so let's create the object
            self.perform_create(serializer)

            youth_application = serializer.instance

            # Fetch the VTJ JSON data and save it
            youth_application.encrypted_original_vtj_json = VTJService.fetch_vtj_json(
                youth_application, end_user=""
            )
            youth_application.encrypted_handler_vtj_json = (
                youth_application.encrypted_original_vtj_json
            )
            youth_application.update_vtj_restriction_status(
                youth_application.encrypted_original_vtj_json
            )
            youth_application.save(
                update_fields=[
                    "encrypted_original_vtj_json",
                    "encrypted_handler_vtj_json",
                    "is_vtj_data_restricted",
                ]
            )

            # Send the localized activation or additional-info email.
            if settings.NEXT_PUBLIC_DISABLE_VTJ:
                was_email_sent = youth_application.send_activation_email(
                    request, youth_application.language
                )
            else:  # VTJ integration is enabled
                request_additional_info = serializer.validated_data.get(
                    "request_additional_information", False
                )
                if (
                    request_additional_info
                    and not youth_application.need_additional_info
                ):
                    transaction.set_rollback(True)
                    with translation.override(youth_application.language):
                        return HttpResponse(
                            _("Send anyway was used needlessly"),
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                if not request_additional_info:
                    if (
                        not youth_application.is_social_security_number_valid_according_to_vtj  # noqa: E501
                        or youth_application.is_applicant_dead_according_to_vtj
                    ):
                        transaction.set_rollback(True)
                        return self.error_response_with_logging(
                            YouthApplicationRejectedReason.INADMISSIBLE_DATA
                        )
                    elif not youth_application.is_last_name_as_in_vtj:
                        transaction.set_rollback(True)
                        return self.error_response_with_logging(
                            YouthApplicationRejectedReason.PLEASE_RECHECK_DATA
                        )

                if youth_application.need_additional_info:
                    was_email_sent = (
                        youth_application.send_additional_info_request_email(
                            request, youth_application.language
                        )
                    )
                else:
                    was_email_sent = youth_application.send_activation_email(
                        request, youth_application.language
                    )

            if not was_email_sent:
                transaction.set_rollback(True)
                with translation.override(youth_application.language):
                    return HttpResponse(
                        _("Failed to send activation/additional info request email"),
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )

            # Return success creating the object
            output_data = YouthApplicationOutputSerializer(serializer.instance).data
            headers = self.get_success_headers(output_data)
            return Response(
                output_data, status=status.HTTP_201_CREATED, headers=headers
            )
        except ValidationError as e:
            LOGGER.error(
                "Youth application submission rejected because of validation error. "
                f"Validation error codes: {str(e.get_codes())}"
            )
            raise

    @extend_schema(
        responses={
            201: YouthApplicationOutputSerializer,
            400: OpenApiResponse(description="Validation rejected"),
            500: OpenApiResponse(description="Failed to send email"),
        },
        operation_id="create without SSN",
    )
    @transaction.atomic
    @enforce_handler_view_adfs_login
    @action(methods=["post"], detail=False, url_path="create-without-ssn")
    def create_without_ssn(self, request: Request, *args, **kwargs) -> HttpResponse:
        """
        Create a YouthApplication without a social security number.

        NOTE:
            - Handles request.data conversion from QueryDict to dict to ensure
              JSONField (additional_info_user_reasons) values are handled correctly
              as lists, preventing "Invalid JSON" validation errors.
        """
        try:
            data = request.data.copy()
            if hasattr(data, "dict"):
                data = data.dict()

            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)

            # Create the application and persist its initial state.
            self.perform_create(serializer)
            app: YouthApplication = serializer.instance

            # Trigger the side effect that accompanies successful creation.
            was_email_sent = app.send_processing_email_to_handler(request)
            if not was_email_sent:
                transaction.set_rollback(True)
                with translation.override(app.language):
                    return HttpResponse(
                        _("Failed to send manual processing email to handler"),
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    )

            LOGGER.info(
                f"Created youth application {app.id} without social security number: "
                "Sending application to be processed by a handler"
            )

            # Shape and return the documented success response.
            output_data = YouthApplicationOutputSerializer(app).data
            headers = self.get_success_headers(output_data)
            return Response(
                output_data, status=status.HTTP_201_CREATED, headers=headers
            )
        except ValidationError as e:
            LOGGER.error(
                "Youth application without social security number "
                "submission rejected because of validation error. "
                f"Validation error codes: {str(e.get_codes())}"
            )
            raise

    @extend_schema(
        request=YouthApplicationAttachmentUploadInputSerializer,
        responses={
            201: AttachmentSerializer,
            400: OpenApiResponse(description="Invalid input"),
            403: OpenApiResponse(
                description="You don't have permission to upload this file"
            ),
        },
    )
    @action(
        methods=["post"],
        detail=True,
        parser_classes=(MultiPartParser,),
    )
    @transaction.atomic
    def post_attachment(self, request, *args, **kwargs) -> HttpResponse:
        """
        Upload a single attachment for the Youth Application.
        Does not require authentication because youth users are anonymous.
        """
        youth_application: YouthApplication = self.get_object().lock_for_update()

        is_handler = HandlerPermission.has_user_permission(request.user)

        if not is_handler:
            if not getattr(
                settings, "ENABLE_ANONYMOUS_YOUTH_ATTACHMENT_UPLOADS", False
            ):
                return Response(
                    {
                        "detail": _(
                            "Attachment uploads are currently disabled for youth applications."  # noqa: E501
                        )
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

            if (
                not youth_application.is_active
                or not youth_application.can_set_additional_info
            ):
                return Response(
                    {
                        "detail": _(
                            "Cannot upload attachments to an application in this state"
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        serializer = YouthApplicationAttachmentUploadInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        attachment_data = {
            "youth_application": youth_application.pk,
            "attachment_type": AttachmentType.UNCLASSIFIED,
            "attachment_file": serializer.validated_data["attachment_file"],
            "content_type": serializer.validated_data["attachment_file"].content_type,
        }

        attachment_serializer = AttachmentSerializer(
            data=attachment_data,
            context={"request": request, "is_handler": is_handler},
        )
        attachment_serializer.is_valid(raise_exception=True)
        attachment_serializer.save()

        LOGGER.info(
            f"Uploaded attachment {attachment_serializer.instance.pk} "
            f"for youth application {youth_application.pk}"
        )

        return Response(
            attachment_serializer.data,
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        responses={
            200: AttachmentSerializer,
            204: OpenApiResponse(description="Attachment deleted"),
            404: OpenApiResponse(description="Attachment not found"),
        },
    )
    @action(
        methods=["get", "delete"],
        detail=True,
        url_path=r"attachments/(?P<attachment_pk>[^/.]+)",
    )
    @enforce_handler_view_adfs_login
    def handle_attachment(
        self, request, pk, attachment_pk, *args, **kwargs
    ) -> HttpResponse:
        """
        GET / DELETE a specific attachment belonging to a youth application.
        Strictly restricted to handler users.
        """
        if request.method == "GET":
            youth_application: YouthApplication = self.get_object()
            try:
                attachment = youth_application.attachments.get(pk=attachment_pk)
            except Attachment.DoesNotExist:
                return Response(
                    {"detail": _("Attachment not found.")},
                    status=status.HTTP_404_NOT_FOUND,
                )
            return self.get_attachment_download_response(attachment)
        elif request.method == "DELETE":
            with transaction.atomic():
                youth_application: YouthApplication = (
                    self.get_object().lock_for_update()
                )
                if youth_application.is_handled:
                    raise PermissionDenied(
                        "Attachments cannot be deleted from a fully handled "
                        "application."
                    )
                try:
                    attachment = youth_application.attachments.get(pk=attachment_pk)
                except Attachment.DoesNotExist:
                    return Response(
                        {"detail": _("Attachment not found.")},
                        status=status.HTTP_404_NOT_FOUND,
                    )
                attachment.delete()
                LOGGER.info(
                    f"Deleted youth attachment {attachment_pk} via handle_attachment"
                )
                return Response(status=status.HTTP_204_NO_CONTENT)


class EmployerApplicationFilter(filters.FilterSet):
    """
    Filtering & sorting support for EmployerApplicationViewSet
    """

    only_mine = filters.BooleanFilter(method="filter_only_mine")
    status = filters.MultipleChoiceFilter(choices=EmployerApplicationStatus.choices)
    year = filters.NumberFilter(field_name="submitted_at__year")
    created_at = filters.DateTimeFromToRangeFilter()
    modified_at = filters.DateTimeFromToRangeFilter()
    start_date = filters.DateFilter(
        field_name="submitted_at",
        lookup_expr="date__gte",
        input_formats=["%d.%m.%Y", "%Y-%m-%d"],
    )
    end_date = filters.DateFilter(
        field_name="submitted_at",
        lookup_expr="date__lte",
        input_formats=["%d.%m.%Y", "%Y-%m-%d"],
    )
    search = filters.CharFilter(method="filter_search")
    ordering = filters.OrderingFilter(
        # (Model field name, parameter name) tuples:
        fields=[
            # Present model field names directly as the query parameters:
            (field_name, field_name)
            for field_name in [
                "company__business_id",
                "company__name",
                "company_id",
                "created_at",
                "id",
                "modified_at",
                "status",
                "submitted_at",
                "user__first_name",
                "user__last_name",
                "user_id",
            ]
        ]
    )

    def _filter_by_user(self, queryset):
        """
        Filter queryset by the current user, if they're authenticated,
        otherwise return empty queryset.
        """
        user = self.request.user
        if user and user.is_authenticated:
            return queryset.filter(user=user)
        return queryset.none()

    def filter_search(self, queryset: EmployerApplicationQuerySet, name, value):
        """
        Filter queryset by the search string.

        Find employer applications by any of the following:
        - company name (substring match)
        - contact person name (substring match),
        - bank account number (substring match with all whitespace removed)
        - youth's full name (substring match)
        - employer application's user's full name (substring match)
        - summer voucher serial number (exact match)
        - obsolete unclean summer voucher serial number (substring match)
        """
        value = str(value or "").strip()
        if not value:
            return queryset

        value_without_whitespace = "".join(value.split())

        search_filters = (
            Q(company__name__icontains=value)
            | Q(contact_person_name__icontains=value)
            | Q(bank_account_number__icontains=value_without_whitespace)
            | Q(youth_full_name__icontains=value)
            | Q(user_full_name__icontains=value)
            | Q(summer_vouchers___obsolete_unclean_serial_number__icontains=value)
        )

        try:
            serial_number = YouthSummerVoucher.decode_user_showable_serial_number(value)
        except ValueError:  # Invalid checksum or format
            pass
        else:
            # EmployerSummerVoucher.youth_summer_voucher_id is a foreign key to
            # YouthSummerVoucher.summer_voucher_serial_number:
            search_filters |= Q(summer_vouchers__youth_summer_voucher_id=serial_number)

        return (
            queryset.with_youth_full_name_alias()
            .with_user_full_name()
            .filter(search_filters)
            .distinct()
        )

    def filter_only_mine(self, queryset, name, value):
        """
        Filter to show only current user's employer applications
        """
        if value:
            return self._filter_by_user(queryset)
        return queryset

    is_assigned_to_me = filters.BooleanFilter(method="filter_is_assigned_to_me")

    def filter_is_assigned_to_me(self, queryset, name, value):
        if value:
            return queryset.filter(assignee=self.request.user)
        return queryset

    class Meta:
        model = EmployerApplication
        _timestamp_field_lookups = [
            f"{prefix}{filter}"
            for prefix in ["", "year__", "date__"]
            for filter in ["gte", "lte", "gt", "lt", "exact"]
        ]
        fields = {
            "company__business_id": ["exact", "in"],
            "company_id": ["exact", "in"],
            "created_at": _timestamp_field_lookups,
            "modified_at": _timestamp_field_lookups,
            "status": ["exact", "in"],
            "user_id": ["exact", "in"],
        }


@extend_schema_view(
    list=extend_schema(
        description="List employer summer voucher applications.",
        responses=EmployerApplicationSerializer(many=True),
    ),
    retrieve=extend_schema(
        description="Retrieve a single employer summer voucher application.",
        responses=EmployerApplicationSerializer,
    ),
    create=extend_schema(
        description="Create a new employer summer voucher application.",
        responses=EmployerApplicationSerializer,
    ),
    update=extend_schema(
        description="Update an employer summer voucher application.",
        responses=EmployerApplicationSerializer,
    ),
    partial_update=extend_schema(
        description="Partially update an employer summer voucher application.",
        responses=EmployerApplicationSerializer,
    ),
    destroy=extend_schema(
        description="Delete an employer summer voucher application.",
        responses=OpenApiResponse(description="Application deleted."),
    ),
    timeline=extend_schema(
        description=(
            "Returns a unified chronological timeline for the application. "
            "Aggregates notes linked to the application AND notes linked to any "
            "of its child models (like Attachments)."
        ),
        parameters=[
            OpenApiParameter(
                name="item_types",
                type=str,
                location=OpenApiParameter.QUERY,
                required=False,
                many=True,
                explode=True,
                description=(
                    "Filter timeline items by type. If omitted, all types are returned."
                ),
                enum=["note", "activity"],
            ),
        ],
        responses={
            200: PolymorphicProxySerializer(
                component_name="TimelineItem",
                serializers={
                    "note": NoteSerializer,
                    "activity": ActivityLogItemSerializer,
                },
                resource_type_field_name="item_type",
                many=True,
            ),
        },
    ),
)
class EmployerApplicationViewSet(ApplicationAssignmentViewSetMixin, ModelViewSet):
    _SHARED_APPROVER_ACTION_RESPONSES = {
        200: ApproverBulkActionResultSerializer,
        400: OpenApiResponse(description="Invalid request or bulk limit exceeded"),
    }
    queryset = EmployerApplication.objects.all()
    serializer_class = EmployerApplicationSerializer
    permission_classes = [IsAuthenticated, EmployerApplicationPermission]
    pagination_class = LimitOffsetPagination
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = EmployerApplicationFilter

    def get_serializer_context(self):
        context = super().get_serializer_context()
        request = self.request
        if request and request.user.is_authenticated:
            context["is_handler"] = HandlerPermission.has_user_permission(request.user)
        return context

    @extend_schema(
        request=None,
        responses={
            200: OpenApiResponse(description="Application accepted for payment review"),
            400: OpenApiResponse(description="Application was not accepted"),
        },
    )
    @transaction.atomic
    @action(methods=["patch"], detail=True)
    @enforce_handler_view_adfs_login
    def accept(self, request, *args, **kwargs) -> HttpResponse:
        application: EmployerApplication = self.get_object().lock_for_update()

        if not application.is_accepted and application.accept(handler=request.user):
            return HttpResponse(status=status.HTTP_200_OK)
        return HttpResponse(status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        request=EmployerApplicationRejectSerializer,
        responses={
            200: OpenApiResponse(description="Application rejected"),
            400: OpenApiResponse(description="Application was not rejected"),
        },
    )
    @transaction.atomic
    @action(methods=["patch"], detail=True)
    @enforce_handler_view_adfs_login
    def reject(self, request, *args, **kwargs) -> HttpResponse:
        application: EmployerApplication = self.get_object().lock_for_update()

        input_serializer = EmployerApplicationRejectSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)
        rejection_reason = input_serializer.validated_data["rejection_reason"]

        if not application.is_rejected and application.reject(
            handler=request.user,
            rejection_reason=rejection_reason,
        ):
            return HttpResponse(status=status.HTTP_200_OK)
        return HttpResponse(status=status.HTTP_400_BAD_REQUEST)

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .select_related("company")
            .select_related("user")
            .select_related("assignee")
            .prefetch_related(
                Prefetch(
                    "summer_vouchers",
                    queryset=EmployerSummerVoucher.objects.select_related(
                        "youth_summer_voucher__youth_application"
                    ).prefetch_related(
                        Prefetch(
                            "attachments",
                            queryset=Attachment.objects.select_related(
                                "author"
                            ).annotate(notes_count=Count("notes")),
                        )
                    ),
                )
            )
        )

        user = self.request.user

        if user.is_anonymous:
            return queryset.none()

        if user.is_staff or user.is_superuser:
            return queryset

        # Ensure that visibility is strictly tied to the organization the user
        # currently represents. If the user does not represent an organization
        # (e.g., lost permissions), they should not see any applications,
        # even if they were the creator of some.
        user_company = get_user_company(self.request)

        if user_company:
            return queryset.filter(
                company=user_company,
                status__in=ALLOWED_APPLICATION_VIEW_STATUSES,
            )

        # User is not staff, superuser or company user (not representing any company)
        # Should not be able to see any applications
        LOGGER.warning(
            f"User {user.id} is not staff, superuser or company user "
            "(not representing any company)."
        )
        return queryset.none()

    @enforce_handler_view_adfs_login
    @action(detail=True, methods=["get"], pagination_class=None, filter_backends=[])
    def timeline(self, request, pk=None):
        """
        Returns a unified chronological timeline for the application.
        Aggregates notes linked to the application AND notes linked to any
        of its child models (like Attachments).
        """
        application = self.get_object()
        requested_types = validate_timeline_item_types(
            set(request.query_params.getlist("item_types"))
        )
        combined_data = TimelineService.get_application_timeline_data(
            application, requested_types
        )
        return Response(combined_data)

    def create(self, request: Request, *args, **kwargs) -> Response:
        """
        Allow only 1 (DRAFT) application per user & company.
        """
        if (
            self.get_queryset()
            .filter(status=EmployerApplicationStatus.DRAFT, user=request.user)
            .exists()
        ):
            raise ValidationError("Company & user can have only one draft application")

        return super().create(request, *args, **kwargs)

    def _run_approver_action(self, request: Request, action) -> Response:
        """
        Run an approver action over several employer applications.

        The response is always 200, successful_ids/failed_ids tell which employer
        applications succeeded/failed.
        """
        serializer = ApproverBulkActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = action(
            serializer.validated_data["application_ids"], approver=request.user
        )
        response_serializer = ApproverBulkActionResultSerializer(
            {"successful_ids": result.successful_ids, "failed_ids": result.failed_ids}
        )
        return Response(response_serializer.data)

    @extend_schema(
        request=ApproverBulkActionSerializer,
        responses={**_SHARED_APPROVER_ACTION_RESPONSES},
        description="Accept employer applications for payment as approver",
    )
    @action(
        detail=False,
        methods=["post"],
        permission_classes=[*permission_classes, ApproverPermission],
    )
    def accept_for_payment(self, request: Request, *args, **kwargs) -> Response:
        return self._run_approver_action(
            request,
            EmployerApplicationApproverService.accept_for_payment,
        )

    @extend_schema(
        request=ApproverBulkRejectSerializer,
        responses={**_SHARED_APPROVER_ACTION_RESPONSES},
        description="Reject employer applications as approver",
    )
    @action(
        detail=False,
        methods=["post"],
        permission_classes=[*permission_classes, ApproverPermission],
    )
    def approver_reject(self, request: Request, *args, **kwargs) -> Response:
        serializer = ApproverBulkRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = EmployerApplicationApproverService.reject(
            serializer.validated_data["application_ids"],
            approver=request.user,
            rejection_reason=serializer.validated_data["rejection_reason"],
        )
        response_serializer = ApproverBulkActionResultSerializer(
            {"successful_ids": result.successful_ids, "failed_ids": result.failed_ids}
        )
        return Response(response_serializer.data)

    @extend_schema(
        request=ApproverBulkActionSerializer,
        responses={**_SHARED_APPROVER_ACTION_RESPONSES},
        description="Return employer applications to handler queue as approver",
    )
    @action(
        detail=False,
        methods=["post"],
        permission_classes=[*permission_classes, ApproverPermission],
    )
    def return_to_handler_queue(self, request: Request, *args, **kwargs) -> Response:
        return self._run_approver_action(
            request,
            EmployerApplicationApproverService.return_to_handler_queue,
        )

    @extend_schema(
        request=ApproverBulkActionSerializer,
        responses={**_SHARED_APPROVER_ACTION_RESPONSES},
        description="Return employer applications to payment review as approver",
    )
    @action(
        detail=False,
        methods=["post"],
        permission_classes=[*permission_classes, ApproverPermission],
    )
    def return_to_payment_review(self, request: Request, *args, **kwargs) -> Response:
        return self._run_approver_action(
            request,
            EmployerApplicationApproverService.return_to_payment_review,
        )

    def update(self, request: Request, *args, **kwargs) -> Response:
        """
        Allow to update only DRAFT status applications.
        """
        instance = self.get_object()
        if instance.status != EmployerApplicationStatus.DRAFT:
            raise ValidationError("Only DRAFT applications can be updated")

        # Ensure that visibility and modification are strictly tied to the
        # organization the user currently represents. Even the original creator
        # must have an active organization association to update the application.
        user_company = get_user_company(request)
        if not user_company or instance.company != user_company:
            raise PermissionDenied("Only company members can update it")

        return super().update(request, *args, **kwargs)

    def destroy(self, request: Request, *args, **kwargs) -> Response:
        """
        Allow to delete only DRAFT status applications.
        """
        instance = self.get_object()
        if instance.status not in ALLOWED_APPLICATION_DELETE_STATUSES:
            raise ValidationError("Only DRAFT applications can be deleted")

        # Ensure that visibility and modification are strictly tied to the
        # organization the user currently represents. Even the original creator
        # must have an active organization association to delete the application.
        user_company = get_user_company(request)
        if not user_company or instance.company != user_company:
            raise PermissionDenied("Only company members can delete it")

        return super().destroy(request, *args, **kwargs)


@extend_schema_view(
    create=extend_schema(exclude=True),
    update=extend_schema(exclude=True),
    partial_update=extend_schema(exclude=True),
    retrieve=extend_schema(exclude=True),
    list=extend_schema(exclude=True),
    destroy=extend_schema(exclude=True),
)
class EmployerSummerVoucherViewSet(AttachmentDownloadMixin, ModelViewSet):
    queryset = EmployerSummerVoucher.objects.all()
    serializer_class = EmployerSummerVoucherSerializer
    permission_classes = [
        IsAuthenticated,
        HandlerPermission | EmployerSummerVoucherPermission,
    ]

    def get_queryset(self, *, restrict_status: bool = True):
        """
        Fetch summer vouchers of DRAFT/SUBMITTED status applications
        of the user's company.

        :param restrict_status: If False, the application status filter is not
            applied for the user's company's vouchers.
        """
        queryset = (
            super()
            .get_queryset()
            .select_related("application")
            .select_related("youth_summer_voucher__youth_application")
            .prefetch_related(
                Prefetch(
                    "attachments", queryset=Attachment.objects.select_related("author")
                )
            )
        )

        user = self.request.user
        if user.is_staff or user.is_superuser:
            return queryset
        elif user.is_anonymous:
            return queryset.none()

        user_company = get_user_company(self.request)

        if user_company:
            queryset = queryset.filter(application__company=user_company)
            if restrict_status:
                queryset = queryset.filter(
                    application__status__in=ALLOWED_APPLICATION_VIEW_STATUSES
                )
            return queryset

        # If the user does not represent an organization (e.g. lost permissions),
        # they should not see any summer vouchers.
        return queryset.none()

    def create(self, request: Request, *args, **kwargs) -> Response:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def update(self, request: Request, *args, **kwargs) -> Response:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def retrieve(self, request: Request, *args, **kwargs) -> Response:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def list(self, request: Request, *args, **kwargs) -> Response:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    def destroy(self, request: Request, *args, **kwargs) -> Response:
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    @extend_schema(
        request=EmployerSummerVoucherAttachmentUploadInputSerializer,
        responses={
            201: AttachmentSerializer,
            400: OpenApiResponse(description="Invalid input"),
            403: OpenApiResponse(description="Forbidden"),
            404: OpenApiResponse(description="Voucher not found"),
        },
    )
    @action(
        methods=("POST",),
        detail=True,
        url_path="attachments",
        parser_classes=(MultiPartParser,),
    )
    def post_attachment(self, request: Request, *args, **kwargs) -> Response:
        """
        Upload a single file as attachment.
        """
        return self._create_attachment(
            request, obj=self.get_object(), enforce_status=True
        )

    @extend_schema(
        request=EmployerSummerVoucherAttachmentUploadInputSerializer,
        responses={
            201: AttachmentSerializer,
            400: OpenApiResponse(description="Invalid input"),
            403: OpenApiResponse(
                description=(
                    "Forbidden: caller does not represent the application's company "
                    "or the application status does not allow employer uploads"
                )
            ),
            404: OpenApiResponse(description="Voucher not found"),
        },
    )
    @action(
        methods=("POST",),
        detail=True,
        url_path="additional-attachments",
        parser_classes=(MultiPartParser,),
    )
    def post_additional_attachment(self, request: Request, *args, **kwargs) -> Response:
        """
        Upload a single file as attachment to a submitted application.

        Handlers may upload regardless of application status. Employers may
        upload only while the application is in one of:
        `submitted`, `additional_information_requested`,
        `additional_information_provided`, or `application_handling`
        (`draft`, payment, and terminal statuses return 403).

        The upload is recorded on the application's timeline. When an employer
        member uploads to an application in `additional_information_requested`
        status, the application is moved to `additional_information_provided`.
        """
        saved_file: list[tuple[Storage, str]] = []
        # Bypass the default view-status filter in get_queryset() so employers
        # can still upload in ADDITIONAL_INFORMATION_PROVIDED and
        # APPLICATION_HANDLING (where full application details are hidden).
        # Because self.get_object() would invoke EmployerSummerVoucherPermission
        # (which enforces view statuses), company ownership and write statuses
        # are checked explicitly below for non-handlers.
        obj = get_object_or_404(
            self.filter_queryset(self.get_queryset(restrict_status=False)),
            **{self.lookup_field: self.kwargs[self.lookup_field]},
        )
        is_handler = HandlerPermission.has_user_permission(request.user)
        user_company = None if is_handler else get_user_company(request)

        if not is_handler:
            if not user_company or obj.application.company != user_company:
                raise PermissionDenied("Only company members can post attachment to it")
            if (
                obj.application.status
                not in ALLOWED_APPLICATION_EMPLOYER_WRITE_STATUSES
            ):
                raise PermissionDenied(
                    "Operation not allowed for this application status."
                )

        try:
            with transaction.atomic():
                response = self._create_attachment(
                    request,
                    obj=obj,
                    enforce_status=False,
                    user_company=user_company,
                    on_file_saved=lambda storage, name: saved_file.append(
                        (storage, name)
                    ),
                )
                # Only an employer member's upload fulfills a pending request
                # for additional information; a handler attaching a file must
                # not prematurely transition the application status.
                if (
                    not is_handler
                    and user_company
                    and user_company == obj.application.company
                ):
                    mark_additional_info_provided(obj.application_id)
                return response
        except Exception:
            if saved_file:
                storage, name = saved_file[0]
                try:
                    storage.delete(name)
                except Exception:
                    LOGGER.exception(
                        "Failed to remove attachment after transaction rollback"
                    )
            raise

    def _create_attachment(
        self,
        request: Request,
        *,
        obj: EmployerSummerVoucher,
        enforce_status: bool,
        user_company: Company | None = None,
        on_file_saved: Callable[[Storage, str], None] | None = None,
    ) -> Response:
        is_handler = HandlerPermission.has_user_permission(request.user)

        if not is_handler:
            if (
                enforce_status
                and obj.application.status not in ALLOWED_APPLICATION_MODIFY_STATUSES
            ):
                raise ValidationError(
                    "Attachments can be uploaded only for DRAFT or "
                    "ADDITIONAL_INFORMATION_REQUESTED applications"
                )

            # Ensure that visibility and modification are strictly tied to the
            # organization the user currently represents. Even the original creator
            # must have an active organization association to post an attachment.
            if user_company is None:
                user_company = get_user_company(request)
            if not user_company or obj.application.company != user_company:
                raise PermissionDenied("Only company members can post attachment to it")

        upload_serializer = EmployerSummerVoucherAttachmentUploadInputSerializer(
            data=request.data
        )
        upload_serializer.is_valid(raise_exception=True)
        uploaded = upload_serializer.validated_data

        if not enforce_status:
            EmployerSummerVoucher.objects.select_for_update(of=("self",)).get(pk=obj.pk)

        serializer = AttachmentSerializer(
            data={
                "summer_voucher": obj.id,
                "attachment_file": uploaded["attachment_file"],
                "content_type": uploaded["attachment_file"].content_type,
                "attachment_type": uploaded["attachment_type"],
            },
            context={
                **self.get_serializer_context(),
                "is_handler": is_handler,
                "skip_status_check": not enforce_status,
            },
        )
        serializer.is_valid(raise_exception=True)
        attachment = serializer.save()
        if on_file_saved is not None:
            on_file_saved(
                attachment.attachment_file.storage, attachment.attachment_file.name
            )
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def _get_attachment(
        self, request: Request, obj: EmployerSummerVoucher, attachment_pk: str
    ) -> HttpResponse | Response:
        """Download a single attachment as a file.

        Available only for company members (authors) and handlers.
        """
        is_handler = HandlerPermission.has_user_permission(request.user)

        if not is_handler:
            # Employer path: check company membership and status.
            user_company = get_user_company(request)
            if not user_company or obj.application.company != user_company:
                raise PermissionDenied(
                    "Only company members can read attachment from it"
                )

        attachment = obj.attachments.filter(pk=attachment_pk).first()
        return self.get_attachment_download_response(attachment)

    def _delete_attachment(
        self, request: Request, obj: EmployerSummerVoucher, attachment_pk: str
    ) -> Response:
        """Delete a single attachment.

        Handlers (staff/superuser) may delete from any application status
        except ACCEPTED_FOR_PAYMENT, RECEIVED_BY_PAYMENT_SYSTEM, REJECTED, and CANCELLED
        (which are handled states; attachments serve as proof of handling).
        Employers retain the existing company-ownership + DRAFT-only restriction.
        """
        is_handler = HandlerPermission.has_user_permission(request.user)

        if not is_handler:
            # 1. Visibility Check (404 Not Found):
            # Unauthorized users from different companies are already filtered out
            # by get_queryset() and will receive a 404 from self.get_object() above.

            # 2. Identity Check (403 Permission Denied):
            # Deny if the user is not representing the organization associated
            # with the application. This ensures that even the original creator
            # cannot delete attachments if they no longer represent the company.
            user_company = get_user_company(request)
            if not user_company or obj.application.company != user_company:
                raise PermissionDenied(
                    "Only company members can delete attachment from it"
                )

            # 3. Status Check (403 Permission Denied):
            # Deny if the application is NOT in a DRAFT state. Employers may only
            # delete attachments while the application is still editable.
            if obj.application.status not in ALLOWED_APPLICATION_DELETE_STATUSES:
                raise PermissionDenied(
                    "Operation not allowed for this application status."
                )
        else:
            # Handlers cannot delete attachments once an application is fully handled.
            if obj.application.status in EmployerApplicationStatus.handled_values():
                raise PermissionDenied(
                    "Attachments cannot be deleted from a fully handled application."
                )

        try:
            instance = obj.attachments.get(id=attachment_pk)
        except exceptions.ObjectDoesNotExist:
            return Response(
                {"detail": f"{FILE_NOT_FOUND_MESSAGE}."},
                status=status.HTTP_404_NOT_FOUND,
            )
        instance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(
        methods=["GET"],
        parameters=[
            OpenApiParameter(
                name="attachment_pk",
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description="A UUID string identifying this attachment.",
            ),
        ],
        responses={
            (200, "application/octet-stream"): OpenApiTypes.BINARY,
            404: OpenApiResponse(description=FILE_NOT_FOUND_MESSAGE),
        },
    )
    @extend_schema(
        methods=["DELETE"],
        parameters=[
            OpenApiParameter(
                name="attachment_pk",
                type=OpenApiTypes.UUID,
                location=OpenApiParameter.PATH,
                description="A UUID string identifying this attachment.",
            ),
        ],
        responses={
            204: OpenApiResponse(description="Attachment deleted"),
            404: OpenApiResponse(description=FILE_NOT_FOUND_MESSAGE),
        },
    )
    @action(
        methods=(
            "GET",
            "DELETE",
        ),
        detail=True,
        url_path="attachments/(?P<attachment_pk>[^/.]+)",
    )
    def handle_attachment(
        self, request: Request, attachment_pk: str, *args, **kwargs
    ) -> HttpResponse | Response:
        """Download or delete a single attachment identified by its UUID."""
        try:
            uuid.UUID(attachment_pk)
        except ValueError:
            return Response(
                {"detail": _(FILE_NOT_FOUND_MESSAGE)},
                status=status.HTTP_404_NOT_FOUND,
            )

        obj = self.get_object()

        if request.method == "GET":
            return self._get_attachment(request, obj, attachment_pk)

        if request.method == "DELETE":
            return self._delete_attachment(request, obj, attachment_pk)

        return Response(
            {"detail": format_lazy(_("Method not allowed."))},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )


@extend_schema(responses=SummerVoucherConfigurationSerializer(many=True))
class SummerVoucherConfigurationViewSet(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = SummerVoucherConfigurationSerializer
    queryset = SummerVoucherConfiguration.objects.all()

    def get_queryset(self):
        # We only want to return configuration for current and future years, or all.
        # But commonly we just want to expose all configs so frontend can handle logic.
        return super().get_queryset()
