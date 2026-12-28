from auditlog_extra.mixins import AuditlogAdminViewAccessLogMixin
from django.contrib import admin
from django.contrib.admin import SimpleListFilter
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseRedirect
from django.urls import path, reverse
from django.utils.text import capfirst
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext

from handler_notes.models import Note, Template
from handler_notes.services import HandlerMessageTemplateService
from handler_notes.utils import get_note_target_model_names


class NoteTargetContentTypeFilter(SimpleListFilter):
    title = "target content type"
    parameter_name = "content_type"

    def lookups(self, request, model_admin):
        target_model_names = get_note_target_model_names()
        cts = ContentType.objects.filter(model__in=target_model_names)
        return [
            (ct.id, capfirst(ct.model_class()._meta.verbose_name))
            for ct in cts
            if ct.model_class()
        ]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(content_type_id=self.value())
        return queryset


@admin.register(Note)
class NoteAdmin(AuditlogAdminViewAccessLogMixin, admin.ModelAdmin):
    date_hierarchy = "created_at"
    list_display = [
        "id",
        "author",
        "note_type",
        "is_important",
        "created_at",
        "modified_at",
    ]
    list_filter = [
        "created_at",
        "modified_at",
        "note_type",
        "is_important",
        NoteTargetContentTypeFilter,
    ]
    search_fields = [
        "author__first_name",
        "author__last_name",
        "author__email",
        "content",
    ]
    readonly_fields = ["created_at", "modified_at"]
    autocomplete_fields = ["author"]

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """
        Override to limit the queryset of content type to the ones that are allowed.
        By default ContentType model has all ContentType models in its queryset.
        We only want to allow certain models to be target of notes.
        The ones that has generic relation to Note model.
        """
        if db_field.name == "content_type":
            kwargs["queryset"] = db_field.related_model.objects.filter(
                model__in=get_note_target_model_names()
            )
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Template)
class HandlerMessageTemplateAdmin(AuditlogAdminViewAccessLogMixin, admin.ModelAdmin):
    list_display = [
        "heading",
        "tag",
        "target_group",
        "language",
        "modified_at",
        "is_up_to_date",
    ]
    list_filter = ["target_group", "language"]
    search_fields = ["heading", "tag", "text"]
    readonly_fields = ["created_at", "modified_at", "is_up_to_date"]
    actions = ["reinitialize_from_file"]
    change_list_template = "admin/handler_notes/template/change_list.html"

    def is_up_to_date(self, obj: Template) -> bool:
        return HandlerMessageTemplateService.is_template_up_to_date(obj)

    is_up_to_date.boolean = True
    is_up_to_date.short_description = _("Is up to date with source file?")

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "ensure-templates/",
                self.admin_site.admin_view(self.ensure_templates_view),
                name="handler_notes_template_ensure_templates",
            ),
        ]
        return custom_urls + urls

    def ensure_templates_view(self, request):
        """Create missing handler message templates from templates.json."""
        if not self.has_add_permission(request):
            raise PermissionDenied

        count = HandlerMessageTemplateService.ensure_templates_exist()
        if count > 0:
            self.message_user(
                request,
                ngettext(
                    "Created {count} missing template.",
                    "Created {count} missing templates.",
                    count,
                ).format(count=count),
            )
        else:
            self.message_user(request, _("All templates already exist."))

        url = reverse("admin:handler_notes_template_changelist")
        return HttpResponseRedirect(url)

    @admin.action(description=_("Reinitialize selected templates from file"))
    def reinitialize_from_file(self, request, queryset):
        """Overwrite selected templates' heading and text from templates.json."""
        if not self.has_change_permission(request):
            raise PermissionDenied

        success_count = 0
        for template in queryset:
            if HandlerMessageTemplateService.reinitialize_from_file(template):
                success_count += 1

        self.message_user(
            request,
            ngettext(
                "Reinitialized {count} template.",
                "Reinitialized {count} templates.",
                success_count,
            ).format(count=success_count),
        )
