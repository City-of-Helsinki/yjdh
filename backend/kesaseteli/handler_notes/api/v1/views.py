import logging
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiParameter,
    OpenApiResponse,
)
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from applications.api.v1.permissions import (
    ALLOWED_APPLICATION_EMPLOYER_WRITE_STATUSES,
    ALLOWED_APPLICATION_MESSAGING_STATUSES,
    has_employer_application_permission,
)
from applications.models import EmployerApplication
from applications.services import mark_additional_info_provided
from common.permissions import HandlerPermission
from handler_notes.api.v1.serializers import (
    EmployerMessageInputSerializer,
    NoteSerializer,
    TemplateSerializer,
)
from handler_notes.enums import MessageTargetGroup, NoteType
from handler_notes.models import Note, Template
from handler_notes.services import (
    _get_employer_application_content_type,
    _get_employer_application_external_messages_queryset,
    _get_unread_handler_messages_queryset,
    _handle_additional_info_request,
    send_external_message_email,
)

LOGGER = logging.getLogger(__name__)


class NoteModificationPermission(permissions.BasePermission):
    """
    Permission class to only allow the author of a note to edit or delete it.
    Messages written by an employer can not be edited or deleted.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if obj.from_employer:
            self.message = _("Messages sent by an employer cannot be modified.")
            return False
        if obj.author != request.user:
            if request.method == "DELETE":
                self.message = _("You can only delete your own notes.")
            else:
                self.message = _("You can only modify your own notes.")
            return False
        now = timezone.now()
        if now < obj.created_at or now - obj.created_at >= timedelta(hours=24):
            if request.method == "DELETE":
                self.message = _(
                    "You can only delete notes within 24 hours of creation."
                )
            else:
                self.message = _(
                    "You can only modify notes within 24 hours of creation."
                )
            return False
        return True


class IsEmployer(permissions.BasePermission):
    """Allow employer read access to messaging endpoints.

    Permits access in `ALLOWED_APPLICATION_MESSAGING_STATUSES` (including
    DRAFT) because the employer dashboard and summary view query unread counts
    and external messages for draft rows too.
    """

    allowed_statuses = ALLOWED_APPLICATION_MESSAGING_STATUSES

    def has_permission(self, request, view):
        application_id = view.kwargs.get("pk")
        if not application_id:
            return False

        try:
            application = EmployerApplication.objects.get(pk=application_id)
            return has_employer_application_permission(
                request,
                application,
                allowed_statuses=self.allowed_statuses,
            )
        except (EmployerApplication.DoesNotExist, ValidationError):
            return False


class IsEmployerWriteAllowed(IsEmployer):
    """Allow employer write access (sending messages) in active statuses.

    Uses `ALLOWED_APPLICATION_EMPLOYER_WRITE_STATUSES`, excluding DRAFT (edited
    in the application form before submission) as well as payment and terminal
    statuses where handling is complete.
    """

    allowed_statuses = ALLOWED_APPLICATION_EMPLOYER_WRITE_STATUSES


class NoteViewSet(viewsets.ModelViewSet):
    serializer_class = NoteSerializer
    permission_classes = [
        permissions.IsAuthenticated,
        HandlerPermission,
        NoteModificationPermission,
    ]

    def get_queryset(self):
        qs = Note.objects.all().select_related("author", "content_type")

        if getattr(self, "action", None) == "list" and hasattr(self, "request"):
            target_type = self.request.query_params.get("target_type")
            target_id = self.request.query_params.get("target_id")

            if not (target_type and target_id):
                return Note.objects.none()

            try:
                qs = qs.filter(
                    content_type__model=target_type.lower(), object_id=target_id
                )
            except ValidationError:
                qs = qs.none()

        return qs.order_by("-created_at")

    @transaction.atomic
    def perform_create(self, serializer):
        note = serializer.save()
        _handle_additional_info_request(note, serializer, self.request.user)

        if (
            note.note_type == NoteType.EXTERNAL_MESSAGE
            and not send_external_message_email(note)
        ):
            raise serializers.ValidationError(
                {"note_type": _("Unable to send external message email.")}
            )

    def perform_update(self, serializer):
        serializer.save()

    @action(
        methods=["get"],
        detail=True,
        url_path="unread-messages-count",
        url_name="unread-messages-count",
        permission_classes=[permissions.IsAuthenticated, IsEmployer],
    )
    def unread_messages_count(self, request, pk=None):
        count = (
            _get_unread_handler_messages_queryset(pk)
            .filter(
                seen_at__isnull=True,
            )
            .count()
        )

        return Response(status=status.HTTP_200_OK, data={"count": count})

    @action(
        methods=["get"],
        detail=True,
        url_path="external-messages",
        url_name="external-messages",
        permission_classes=[permissions.IsAuthenticated, IsEmployer],
    )
    def external_messages(self, request, pk=None):
        queryset = _get_employer_application_external_messages_queryset(pk).order_by(
            "-created_at"
        )

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(
        methods=["post"],
        detail=True,
        url_path="mark-read",
        url_name="mark-read",
        permission_classes=[permissions.IsAuthenticated, IsEmployer],
    )
    def mark_read(self, request, pk=None):
        LOGGER.debug(f"Marking external messages as read for {pk=}")
        _get_unread_handler_messages_queryset(pk).filter(
            seen_at__isnull=True,
        ).update(seen_at=timezone.now(), seen_by=request.user)

        return Response(status=status.HTTP_200_OK)

    @extend_schema(
        request=EmployerMessageInputSerializer,
        responses={
            201: NoteSerializer,
            400: OpenApiResponse(description="Invalid or blank message content"),
            403: OpenApiResponse(
                description=(
                    "Forbidden: caller is a handler, does not represent the "
                    "application's company, or the application status does not "
                    "allow sending employer messages"
                )
            ),
        },
    )
    @action(
        methods=["post"],
        detail=True,
        url_path="send-message",
        url_name="send-message",
        permission_classes=[permissions.IsAuthenticated, IsEmployerWriteAllowed],
    )
    @transaction.atomic
    def send_message(self, request, pk=None):
        """
        Employer sends an external message to the handler.

        Allowed application statuses for employers: `submitted`,
        `additional_information_requested`, `additional_information_provided`,
        and `application_handling` (`draft`, payment, and terminal statuses
        return 403). Staff/superuser handlers are rejected with 403 because
        they write messages through the regular note endpoints.

        An application in `additional_information_requested` status is moved to
        `additional_information_provided`.
        """
        if request.user.is_active and (
            request.user.is_staff or request.user.is_superuser
        ):
            # Handlers write messages through the regular note endpoints.
            raise PermissionDenied(_("Handlers cannot send messages as an employer."))

        serializer = EmployerMessageInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        note = Note.objects.create(
            content_type=_get_employer_application_content_type(),
            object_id=pk,
            note_type=NoteType.EXTERNAL_MESSAGE,
            content=serializer.validated_data["content"],
            author=request.user,
            from_employer=True,
            # Employer's own message is not "unread" for the employer.
            seen_at=timezone.now(),
            seen_by=request.user,
        )
        mark_additional_info_provided(pk)
        return Response(self.get_serializer(note).data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                name="target_group",
                type=OpenApiTypes.STR,
                enum=[choice.value for choice in MessageTargetGroup],
                description=(
                    "Filter templates by target group (case-insensitive: "
                    "'employer' or 'youth')."
                ),
            ),
            OpenApiParameter(
                name="lang",
                type=OpenApiTypes.STR,
                description=(
                    "Filter templates by ISO 639-1 language code "
                    "(case-insensitive, e.g. 'fi', 'sv', 'en')."
                ),
            ),
        ]
    ),
)
class TemplateViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only REST endpoint for handler message templates.

    Templates are managed exclusively in Django Admin (and seeded via
    `load_handler_message_templates`); handlers only read them from this API.
    """

    queryset = Template.objects.all()
    serializer_class = TemplateSerializer
    permission_classes = [
        permissions.IsAuthenticated,
        HandlerPermission,
    ]

    def get_queryset(self):
        qs = Template.objects.all()

        if hasattr(self, "request"):
            template_type = self.request.query_params.get("target_group")
            template_lang = self.request.query_params.get("lang")
            if template_type:
                qs = qs.filter(target_group=template_type.lower())
            if template_lang:
                qs = qs.filter(language=template_lang.lower())

        return qs
