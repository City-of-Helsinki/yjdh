import json
import logging
from pathlib import Path

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.utils.translation import gettext_lazy as _

from applications.enums import (
    EmailTemplateType,
    EmployerApplicationStatus,
    YouthApplicationStatus,
)
from applications.models import EmployerApplication, YouthApplication
from applications.services import EmailTemplateService
from handler_notes.enums import NoteType
from handler_notes.models import Note, Template

LOGGER = logging.getLogger(__name__)

ALLOWED_EMPLOYER_ADDITIONAL_INFO_REQUEST_STATUSES = {
    EmployerApplicationStatus.APPLICATION_HANDLING,
}


def send_external_message_email(note):
    """
    Sends an email notification for a note of type EXTERNAL_MESSAGE.
    """
    if note.note_type != NoteType.EXTERNAL_MESSAGE:
        LOGGER.warning(
            f"Attempted to send email for non-external message note {note.id}"
        )
        return False

    target = note.content_object
    recipient_email = None
    language = "fi"
    template_type = None

    if isinstance(target, YouthApplication):
        recipient_email = target.email
        language = target.language
        template_type = EmailTemplateType.YOUTH_EXTERNAL_MESSAGE
    elif isinstance(target, EmployerApplication):
        recipient_email = target.contact_person_email
        language = target.language
        template_type = EmailTemplateType.EMPLOYER_EXTERNAL_MESSAGE

    if not recipient_email or not template_type:
        LOGGER.error(f"Recipient email not found for the application in note {note.id}")
        return False

    context = {
        "message_content": note.content,
        "language": language,
    }
    if isinstance(target, YouthApplication):
        target.refresh_from_db(fields=["status"])
    if isinstance(target, YouthApplication) and target.can_set_additional_info:
        context["additional_info_link"] = target.additional_info_verification_page_url()

    success = EmailTemplateService.send_email_from_db_template(
        template_type=template_type,
        language=language,
        context=context,
        recipient_list=[recipient_email],
        error_message=_("Unable to send external message email"),
    )

    return success


def _handle_additional_info_request(note, serializer, user):
    mark_as_additional_info_requested = getattr(
        serializer, "mark_as_additional_info_requested", False
    )
    if not mark_as_additional_info_requested:
        return

    target = note.content_object
    if isinstance(target, EmployerApplication):
        target = EmployerApplication.objects.select_for_update().get(pk=target.pk)
    elif isinstance(target, YouthApplication):
        target = YouthApplication.objects.select_for_update().get(pk=target.pk)
    else:
        return

    if target.assignee_id != user.pk:
        return

    if isinstance(target, EmployerApplication):
        if target.status not in ALLOWED_EMPLOYER_ADDITIONAL_INFO_REQUEST_STATUSES:
            return
        target.status = EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
        target.assignee = None
        target.save(update_fields=["status", "assignee", "modified_at"])
    elif isinstance(target, YouthApplication):
        if target.status != YouthApplicationStatus.APPLICATION_HANDLING:
            return
        target.status = YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
        target.assignee = None
        target.save(update_fields=["status", "assignee", "modified_at"])


def _get_employer_application_content_type():
    return ContentType.objects.get_for_model(EmployerApplication)


def _get_employer_application_external_messages_queryset(application_id):
    return Note.objects.filter(
        content_type=_get_employer_application_content_type(),
        object_id=application_id,
        note_type=NoteType.EXTERNAL_MESSAGE,
    )


def _get_unread_handler_messages_queryset(application_id):
    """Messages written by handlers that the employer has not yet seen."""
    return _get_employer_application_external_messages_queryset(application_id).filter(
        from_employer=False
    )


class HandlerMessageTemplateService:
    """Service for seeding and reinitializing handler message templates.

    Mirrors `EmailTemplateService`: automated startup seeding only creates
    missing templates and never overwrites rows edited in Django Admin. Manual
    resets from the repository source file are performed explicitly via the
    Django Admin "Reinitialize selected templates from file" action.

    Because `Template.tag` is intentionally non-unique, existence checks use
    `.filter(...).exists()` instead of `get_or_create()` to avoid
    `MultipleObjectsReturned` when multiple templates share a tag.
    """

    SOURCE_FILE_RELATIVE_PATH = Path("handler_notes") / "templates" / "templates.json"

    @classmethod
    def get_source_file_path(cls) -> Path:
        return Path(settings.BASE_DIR) / cls.SOURCE_FILE_RELATIVE_PATH

    @classmethod
    def load_source_templates(cls) -> list[dict]:
        source_path = cls.get_source_file_path()
        with source_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    @classmethod
    def get_source_template(
        cls, *, tag: str, language: str, target_group: str
    ) -> dict | None:
        for entry in cls.load_source_templates():
            if (
                entry.get("tag") == tag
                and entry.get("language") == language
                and entry.get("target_group") == target_group
            ):
                return entry
        return None

    @classmethod
    def ensure_templates_exist(cls) -> int:
        """Create any source templates not yet present in the database.

        Never updates or overwrites existing rows.

        Returns:
            The number of newly created `Template` records.
        """
        created_count = 0
        for entry in cls.load_source_templates():
            exists = Template.objects.filter(
                tag=entry["tag"],
                language=entry["language"],
                target_group=entry["target_group"],
            ).exists()
            if not exists:
                Template.objects.create(
                    tag=entry["tag"],
                    language=entry["language"],
                    target_group=entry["target_group"],
                    heading=entry["heading"],
                    text=entry["text"],
                )
                created_count += 1
        return created_count

    @classmethod
    def is_template_up_to_date(cls, template: Template) -> bool:
        """Return True iff the template matches its source entry in templates.json."""
        entry = cls.get_source_template(
            tag=template.tag,
            language=template.language,
            target_group=template.target_group,
        )
        if entry is None:
            return False
        return template.heading == entry["heading"] and template.text == entry["text"]

    @classmethod
    def reinitialize_from_file(cls, template: Template) -> bool:
        """Overwrite a template's heading and text from templates.json.

        Returns:
            True if a matching source entry existed and the template was saved,
            False otherwise.
        """
        entry = cls.get_source_template(
            tag=template.tag,
            language=template.language,
            target_group=template.target_group,
        )
        if entry is None:
            return False
        template.heading = entry["heading"]
        template.text = entry["text"]
        template.save(update_fields=["heading", "text", "modified_at"])
        return True
