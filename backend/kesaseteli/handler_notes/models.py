from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.utils.translation import gettext_lazy as _

from applications.enums import APPLICATION_LANGUAGE_CHOICES
from handler_notes.enums import MessageTargetGroup, NoteType
from handler_notes.managers import NoteQuerySet
from shared.models.abstract_models import TimeStampedModel, UUIDModel


class Note(TimeStampedModel, UUIDModel):
    """
    Handler's internal note, e.g., regarding an application or attachment.
    Translated as "Käsittelijän huomautus, esim. hakemuksesta tai liitteestä".
    Uses ContentTypes to flexibly attach to YouthApplication,
    EmployerApplication, Attachment, etc.
    """

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.UUIDField()
    content_object = GenericForeignKey("content_type", "object_id")

    note_type = models.CharField(
        choices=NoteType.choices, max_length=32, default=NoteType.INTERNAL
    )
    is_important = models.BooleanField(default=False, verbose_name=_("is important"))
    content = models.TextField(verbose_name=_("content"))
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name=_("author"),
    )

    from_employer = models.BooleanField(
        default=False,
        verbose_name=_("from employer"),
        help_text=_("True if the message was written by the employer to the handler."),
    )

    objects = NoteQuerySet.as_manager()

    seen_at = models.DateTimeField(null=True, blank=True, verbose_name=_("seen at"))
    seen_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="seen_by_notes",
        verbose_name=_("seen by"),
    )

    class Meta:
        db_table = "handler_notes_note"
        verbose_name = _("note")
        verbose_name_plural = _("notes")
        indexes = [
            models.Index(fields=["content_type", "object_id"]),
        ]
        ordering = ["-created_at"]


class Template(TimeStampedModel, UUIDModel):
    """Reusable message template displayed in the Handler UI.

    `id` is the unique primary key. `tag` is intentionally non-unique so it can
    couple the same logical template across languages (fi, sv, en), link seeded
    templates back to `handler_notes/templates/templates.json`, and allow
    multiple templates in the same language to share a behavioural tag (for
    example `thank_you`).
    """

    language = models.CharField(
        max_length=2, blank=False, choices=APPLICATION_LANGUAGE_CHOICES, default="fi"
    )
    # Intentionally non-unique; see class docstring.
    tag = models.CharField(
        max_length=255, blank=False, verbose_name=_("tag"), default="tag"
    )
    target_group = models.CharField(
        max_length=8,
        blank=False,
        choices=MessageTargetGroup.choices,
        default=MessageTargetGroup.EMPLOYER,
    )
    heading = models.CharField(max_length=255, blank=False, verbose_name=_("heading"))
    text = models.TextField(max_length=4096, blank=False, verbose_name=_("text"))

    def __str__(self):
        return f"{self.heading} ({self.language})"
