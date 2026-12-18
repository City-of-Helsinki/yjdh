import logging
import os
from itertools import chain

from auditlog_extra.mixins import AuditlogAdminViewAccessLogMixin
from django import forms
from django.apps import apps
from django.conf import settings
from django.contrib import admin
from django.contrib.admin import helpers
from django.http import (
    FileResponse,
    Http404,
    HttpResponse,
    HttpResponseForbidden,
    HttpResponseRedirect,
)
from django.shortcuts import render
from django.urls import path, reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext

from applications.admin_forms import SchoolImportForm
from applications.models import (
    Attachment,
    EmailTemplate,
    EmployerApplication,
    EmployerSummerVoucher,
    School,
    SummerVoucherConfiguration,
    YouthApplication,
    YouthSummerVoucher,
)
from applications.services import (
    AuditAccessLogService,
    EmailTemplateService,
    SchoolService,
)
from applications.target_groups import get_target_group_choices
from common.utils import mask_social_security_number
from companies.models import Office

TARGET_GROUP_CHOICES_DICT = dict(get_target_group_choices())

LOGGER = logging.getLogger(__name__)


class SerialNumberDecodingSearchMixin:
    """
    Mixin for adding decoding of base32 encoded youth summer voucher serial numbers
    before searching with it. The values in the database are decoded values, so
    searching with the decoded values is needed to find something.
    """

    def get_search_results(self, request, queryset, search_term):
        """ """
        search_term = search_term.strip()
        try:
            # If the search term could be a randomly generated encoded serial number,
            # try to decode it and search with the decoded value instead:
            if (
                "-" in search_term
                and len(search_term)
                >= YouthSummerVoucher.MIN_RAND_SERIAL_NUMBER_STR_LEN
            ):
                decoded_search_term = str(
                    YouthSummerVoucher.decode_user_showable_serial_number(search_term)
                )
                return super().get_search_results(
                    request, queryset, decoded_search_term
                )
        except ValueError:  # Invalid checksum or format
            pass
        return super().get_search_results(request, queryset, search_term)


class SummerVoucherConfigurationAdminForm(forms.ModelForm):
    target_group = forms.MultipleChoiceField(
        choices=get_target_group_choices(),
        widget=forms.CheckboxSelectMultiple,
        required=True,
    )

    class Meta:
        model = SummerVoucherConfiguration
        fields = "__all__"


class TargetGroupFilter(admin.SimpleListFilter):
    title = "target group"
    parameter_name = "target_group"

    def lookups(self, _request, _model_admin):
        return get_target_group_choices()

    def queryset(self, _request, queryset):
        value = self.value()
        if value:
            return queryset.filter(target_group__contains=[value])
        return queryset


class ReadOnlyAdminMixin:
    """Mixin that disables add, change, and delete permissions."""

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class SuperuserDeleteAdminMixin:
    """Mixin that disables add/change; only superusers can delete."""

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


class AttachmentDownloadLinkMixin:
    """Mixin that provides a download_link method for Attachment objects."""

    def download_link(self, obj):
        if not obj.pk or not obj.attachment_file:
            return ""
        url = reverse("admin:applications_attachment_download", args=[obj.pk])
        filename = getattr(obj.attachment_file, "name", "")
        if filename:
            filename = os.path.basename(filename)
        else:
            filename = _("Download")
        return format_html(
            '<a href="{}" target="_blank" rel="noopener noreferrer">{}</a>',
            url,
            filename,
        )

    download_link.short_description = _("download link")


class SummerVoucherConfigurationAdmin(
    AuditlogAdminViewAccessLogMixin, admin.ModelAdmin
):
    form = SummerVoucherConfigurationAdminForm
    list_display = [
        "year",
        "get_target_group_names",
        "voucher_value_in_euros",
        "min_work_compensation_in_euros",
        "min_work_hours",
    ]
    list_filter = [
        "year",
        TargetGroupFilter,
    ]
    fieldsets = [
        (
            None,
            {
                "fields": (
                    "year",
                    "target_group",
                    "voucher_value_in_euros",
                    "min_work_compensation_in_euros",
                    "min_work_hours",
                )
            },
        )
    ]

    def get_target_group_names(self, obj):
        return ", ".join(
            str(TARGET_GROUP_CHOICES_DICT.get(group_identifier, group_identifier))
            for group_identifier in obj.target_group
        )

    get_target_group_names.short_description = "Target Group"

    def get_changeform_initial_data(self, request):
        return {
            "year": timezone.now().year,
            "voucher_value_in_euros": settings.SUMMER_VOUCHER_DEFAULT_VOUCHER_VALUE,
            "min_work_compensation_in_euros": (
                settings.SUMMER_VOUCHER_DEFAULT_MIN_WORK_COMPENSATION
            ),
            "min_work_hours": settings.SUMMER_VOUCHER_DEFAULT_MIN_WORK_HOURS,
        }


class SchoolAdmin(AuditlogAdminViewAccessLogMixin, admin.ModelAdmin):
    list_display = [
        "name",
        "created_at",
        "modified_at",
    ]
    list_filter = [
        "created_at",
        "modified_at",
    ]
    date_hierarchy = "created_at"
    search_fields = ["name"]
    change_list_template = "admin/applications/school/change_list.html"
    readonly_fields = [
        "created_at",
        "modified_at",
    ]

    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            path(
                "import-schools/",
                self.admin_site.admin_view(self.import_schools_view),
                name="applications_school_import",
            ),
        ]
        return my_urls + urls

    def import_schools_view(self, request):
        """
        A custom view in the admin interface for importing schools from a textarea.
        """
        if not self.has_add_permission(request):
            return HttpResponseRedirect(reverse("admin:index"))

        if request.method == "POST":
            form = SchoolImportForm(request.POST)
            if form.is_valid():
                # Handle textarea input
                names_text = form.cleaned_data.get("school_names")
                school_names = names_text.splitlines() if names_text else []
                created_count, existing_count = SchoolService.import_schools(
                    school_names
                )

                self.message_user(
                    request,
                    ngettext(
                        "Imported {created_count} new school. "
                        "{existing_count} already existed.",
                        "Imported {created_count} new schools. "
                        "{existing_count} already existed.",
                        created_count,
                    ).format(
                        created_count=created_count, existing_count=existing_count
                    ),
                )
                return HttpResponseRedirect(
                    reverse("admin:applications_school_changelist")
                )
        else:
            form = SchoolImportForm()

        admin_form = helpers.AdminForm(
            form,
            [(None, {"fields": ["school_names"]})],
            {},
            [],
            model_admin=self,
        )

        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "adminform": admin_form,
            "title": _("Import Schools"),
        }
        return render(request, "admin/applications/school/import_form.html", context)


class EmailTemplateAdmin(AuditlogAdminViewAccessLogMixin, admin.ModelAdmin):
    list_display = ["type", "language", "subject", "modified_at", "is_up_to_date"]
    list_filter = ["type", "language"]
    search_fields = ["subject", "html_body", "text_body"]
    readonly_fields = [
        "text_body",
        "created_at",
        "modified_at",
        "is_up_to_date",
    ]
    actions = ["reinitialize_from_file", "send_to_me"]
    change_list_template = "admin/applications/emailtemplate/change_list.html"
    change_form_template = "admin/applications/emailtemplate/change_form.html"

    def is_up_to_date(self, obj: EmailTemplate):
        return EmailTemplateService.is_template_up_to_date(obj)

    is_up_to_date.boolean = True  # i.e. True/False icon
    is_up_to_date.short_description = _("Is up to date with source file?")

    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            # Custom URL for ensuring templates exist
            path(
                "ensure-templates/",
                self.admin_site.admin_view(self.ensure_templates_view),
                name="ensure-templates",
            ),
            path(
                "<path:object_id>/preview/",
                self.admin_site.admin_view(self.preview_email_view),
                name="applications_emailtemplate_preview",
            ),
        ]
        return my_urls + urls

    def ensure_templates_view(self, request):
        """Create missing email templates."""
        count = EmailTemplateService.ensure_templates_exist()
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

        url = reverse("admin:applications_emailtemplate_changelist")
        return HttpResponseRedirect(url)

    def preview_email_view(self, request, object_id):
        template = self.get_object(request, object_id)
        if not template:
            return HttpResponse(_("Template not found"), status=404)

        try:
            rendered = EmailTemplateService.render_template_with_mock_context(template)
            subject = rendered["subject"]
            body = rendered["body"]
        except Exception as e:
            LOGGER.warning(f"Error rendering template: {e}")
            return HttpResponse(_("Error rendering template"), status=500)

        return render(
            request,
            "admin/applications/emailtemplate/preview.html",
            {
                "subject": subject,
                "body": body,
                "template_type": template.get_type_display(),
                "language": template.get_language_display(),
            },
        )

    @admin.action(description=_("Send selected email templates to me"))
    def send_to_me(self, request, queryset):
        """Send selected email templates to the current user's email."""
        if not request.user.email:
            self.message_user(
                request,
                _("You do not have an email address configured."),
                level="ERROR",
            )
            return

        success_count = 0
        failure_count = 0

        for template in queryset:
            try:
                sent = EmailTemplateService.send_template_preview_to_email(
                    template, request.user.email
                )
                if sent:
                    success_count += 1
                else:
                    failure_count += 1
            except Exception as e:
                failure_count += 1
                self.message_user(
                    request,
                    _("Error rendering template {template}: {e}").format(
                        template=template, e=e
                    ),
                    level="ERROR",
                )

        if success_count > 0:
            self.message_user(
                request,
                ngettext(
                    "Successfully sent {count} email to {email}.",
                    "Successfully sent {count} emails to {email}.",
                    success_count,
                ).format(count=success_count, email=request.user.email),
            )
        if failure_count > 0:
            self.message_user(
                request,
                ngettext(
                    "Failed to send {count} email.",
                    "Failed to send {count} emails.",
                    failure_count,
                ).format(count=failure_count),
                level="ERROR",
            )

    @admin.action(description=_("Reinitialize selected templates from file"))
    def reinitialize_from_file(self, request, queryset):
        """Reinitialize selected templates from file."""
        success_count = 0
        for template in queryset:
            if EmailTemplateService.reinitialize_from_file(template):
                success_count += 1

        self.message_user(
            request,
            ngettext(
                "Reinitialized {count} template.",
                "Reinitialized {count} templates.",
                success_count,
            ).format(count=success_count),
        )


class SchoolFilter(admin.SimpleListFilter):
    title = _("school")
    parameter_name = "school"

    def lookups(self, request, model_admin):
        schools = School.objects.values_list("name", flat=True).order_by("name")
        return [(school, school) for school in schools]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(school=self.value())
        return queryset


class YouthSummerVoucherInline(admin.TabularInline):
    """
    Django Admin Inline View for Youth Summer Vouchers.

    Display youth summer vouchers in the YouthApplication admin view.
    Shows related youth summer voucher details in a tabular format
    with a link to the respective admin page.

    Features:
        - Read-only fields to prevent direct modifications
        - Link to youth summer voucher admin
        - No add, change, or delete permissions
    """

    model = YouthSummerVoucher
    verbose_name = _("youth summer voucher")
    verbose_name_plural = _("youth summer vouchers")
    extra = 0
    show_change_link = True
    can_delete = False

    fields = [
        "youth_summer_voucher_link",
        "summer_voucher_serial_number",
        "user_showable_serial_number",
    ]
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def youth_summer_voucher_link(self, obj):
        if not obj.pk or obj._state.adding:
            return ""
        url = reverse(
            "admin:applications_youthsummervoucher_change",
            args=[obj.pk],
        )
        return format_html('<a href="{}">{}</a>', url, obj.pk)

    youth_summer_voucher_link.short_description = _("youth summer voucher")


class IsValidSchoolFilter(admin.SimpleListFilter):
    title = _("is in school list")
    parameter_name = "is_valid_school"

    def lookups(self, request, model_admin):
        return (
            ("yes", _("Yes")),
            ("no", _("No")),
        )

    def queryset(self, request, queryset):
        if self.value() == "yes":
            return queryset.filter(
                school__in=School.objects.values_list("name", flat=True)
            )
        if self.value() == "no":
            return queryset.exclude(
                school__in=School.objects.values_list("name", flat=True)
            )
        return queryset


class YouthApplicationAdmin(AuditlogAdminViewAccessLogMixin, admin.ModelAdmin):
    inlines = [YouthSummerVoucherInline]
    list_display = [
        "id",
        "first_name",
        "last_name",
        "target_group_display",
        "birthdate",
        "masked_social_security_number",
        "status",
        "school",
        "is_valid_school",
        "is_vtj_data_restricted",
        "created_at",
        "modified_at",
    ]
    list_filter = [
        "created_at",
        "modified_at",
        "target_group",
        "status",
        "is_vtj_data_restricted",
        IsValidSchoolFilter,
        SchoolFilter,
    ]
    date_hierarchy = "created_at"
    search_fields = [
        "id",
        "first_name",
        "last_name",
        "school",
    ]
    exclude = [
        "social_security_number",
    ]

    # A custom field to list contact info fields
    # This is used to determine which fields should be readonly
    contact_info_fields = [
        "first_name",
        "last_name",
        "email",
        "phone_number",
        "postcode",
        "school",
        "is_unlisted_school",
        "language",
    ]

    def is_valid_school(self, obj):
        return School.objects.filter(name=obj.school).exists()

    is_valid_school.boolean = True
    # The school list changes in time, so we can test only whether the value is
    # currently in school list.
    is_valid_school.short_description = _("is in current school list")

    def target_group_display(self, obj):
        return obj.get_target_group_display()

    target_group_display.short_description = _("target group")

    def birthdate(self, obj):
        return obj.birthdate

    birthdate.short_description = _("birthdate")

    def birthdate_display(self, obj):
        return date_format(obj.birthdate, format="DATE_FORMAT", use_l10n=True)

    birthdate_display.short_description = _("birthdate")

    def masked_social_security_number(self, obj):
        """Mask social security number for display."""
        return mask_social_security_number(obj.social_security_number)

    masked_social_security_number.short_description = _("social security number")

    def get_readonly_fields(self, request, obj=None):
        """Make contact info fields readonly."""
        custom_readonly_fields = [
            "birthdate_display",
        ]
        if obj:
            return custom_readonly_fields + [
                f.name
                for f in self.model._meta.fields
                if f.name not in self.exclude and f.name not in self.contact_info_fields
            ]
        return super().get_readonly_fields(request, obj)

    def has_add_permission(self, request):
        """
        Disable adding new applications.
        Only superusers can add new applications.
        """
        user = request.user
        if user.is_superuser:
            return True
        return False

    def has_delete_permission(self, request, obj=None):
        """
        Disable deleting applications.
        Only superusers can delete applications.
        """
        user = request.user
        if user.is_superuser:
            return True
        return False

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("youth_summer_voucher")


class YouthEmployerSummerVoucherInline(ReadOnlyAdminMixin, admin.TabularInline):
    """
    Django Admin Inline View for Employer Summer Vouchers

    Display employer summer vouchers in the YouthSummerVoucher admin view.
    Shows related employer application and voucher details in a tabular format
    with links to the respective admin pages.

    Features:
        - Read-only fields to prevent direct modifications
        - Links to employer application and voucher admin
        - Shows key employment information
        - No add/delete permissions
    """

    model = EmployerSummerVoucher
    fk_name = "youth_summer_voucher"
    verbose_name = _("employer summer voucher")
    verbose_name_plural = _("employer summer vouchers")
    extra = 0
    show_change_link = True
    can_delete = False

    fields = [
        "employer_summer_voucher_link",
        "employer_application_link",
        "company_name",
        "employment_start_date",
        "employment_end_date",
    ]
    readonly_fields = fields

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("application", "application__company")
        )

    def employer_summer_voucher_link(self, obj):
        if not obj.pk or obj._state.adding:
            return ""
        url = reverse(
            "admin:applications_employersummervoucher_change",
            args=[obj.pk],
        )
        return format_html('<a href="{}">{}</a>', url, obj.pk)

    employer_summer_voucher_link.short_description = _("employer summer voucher")

    def employer_application_link(self, obj):
        if not obj.application or obj._state.adding:
            return ""
        url = reverse(
            "admin:applications_employerapplication_change",
            args=[obj.application.pk],
        )
        return format_html('<a href="{}">{}</a>', url, obj.application.pk)

    employer_application_link.short_description = _("employer application")

    def company_name(self, obj):
        if not obj.application or not obj.application.company:
            return ""
        return obj.application.company.name

    company_name.short_description = _("company")


class YouthSummerVoucherAdmin(
    AuditlogAdminViewAccessLogMixin, SerialNumberDecodingSearchMixin, admin.ModelAdmin
):
    inlines = [YouthEmployerSummerVoucherInline]
    list_display = [
        "id",
        "summer_voucher_serial_number",
        "user_showable_serial_number",
        "target_group_display",
        "birthdate",
        "youth_application_link",
        "masked_social_security_number",
        "youth_application__email",
        "youth_application__phone_number",
        "created_at",
        "modified_at",
    ]
    list_filter = [
        "youth_application__target_group",
        "created_at",
        "modified_at",
    ]
    date_hierarchy = "created_at"
    search_fields = [
        "youth_application__first_name",
        "youth_application__last_name",
        "youth_application__email",
        "youth_application__phone_number",
        "summer_voucher_serial_number",
        "id",
    ]
    autocomplete_fields = [
        "youth_application",
    ]
    readonly_fields = ["user_showable_serial_number"]
    actions = ["resend_voucher"]

    def has_add_permission(self, request):
        """Disable add permission."""
        return False

    def has_change_permission(self, request, obj=None):
        """Disable change permission."""
        return False

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("youth_application")
            .prefetch_related(
                "employer_summer_vouchers",
                "employer_summer_vouchers__application",
                "employer_summer_vouchers__application__company",
            )
        )

    def target_group_display(self, obj):
        return obj.get_target_group_display()

    target_group_display.short_description = _("target group")

    def birthdate(self, obj):
        return obj.youth_application.birthdate

    birthdate.short_description = _("birthdate")

    def masked_social_security_number(self, obj):
        """Mask social security number for display."""
        return mask_social_security_number(obj.youth_application.social_security_number)

    masked_social_security_number.short_description = _("social security number")

    def youth_application_link(self, obj):
        url = reverse(
            "admin:applications_youthapplication_change",
            args=[obj.youth_application.id],
        )
        link_text = obj.youth_application.name or obj.youth_application.email
        return format_html('<a href="{}">{}</a>', url, link_text)

    youth_application_link.short_description = _("youth application")

    @admin.action(
        description=_("Resend summer voucher to selected applicants and to the handler")
    )
    def resend_voucher(self, request, queryset):
        sent_count = 0
        failed_count = 0
        for youth_summer_voucher in queryset:
            if youth_summer_voucher.send_youth_summer_voucher_email(
                language=youth_summer_voucher.youth_application.language
            ):
                sent_count += 1
            else:
                failed_count += 1

        if sent_count > 0:
            self.message_user(
                request,
                ngettext(
                    "Resent summer voucher to {count} applicant.",
                    "Resent summer voucher to {count} applicants.",
                    sent_count,
                ).format(count=sent_count),
                level=logging.INFO,
            )

        if failed_count > 0:
            self.message_user(
                request,
                ngettext(
                    "Failed to resend summer voucher to {count} applicant.",
                    "Failed to resend summer voucher to {count} applicants.",
                    failed_count,
                ).format(count=failed_count),
                level=logging.ERROR,
            )


class EmployerSummerVoucherInline(ReadOnlyAdminMixin, admin.TabularInline):
    """
    Django Admin Inline View for Employer Summer Vouchers.

    Display employer summer vouchers in the EmployerApplication admin view.
    Shows related youth summer voucher and employee details in a tabular format
    with links to the respective admin pages.

    Features:
        - Read-only fields to prevent direct modifications
        - Links to youth summer voucher and employer summer voucher admin
        - Shows key employee information
        - No add, change, or delete permissions
    """

    model = EmployerSummerVoucher
    verbose_name = _("employer summer voucher")
    verbose_name_plural = _("employer summer vouchers")
    extra = 0
    show_change_link = True
    can_delete = False

    fields = [
        "employer_summer_voucher_link",
        "youth_summer_voucher_link",
        "employee_name",
        "employee_ssn_display",
        "employee_school",
    ]
    readonly_fields = fields

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("youth_summer_voucher__youth_application")
        )

    def employer_summer_voucher_link(self, obj):
        if not obj.pk or obj._state.adding:
            return ""
        url = reverse(
            "admin:applications_employersummervoucher_change",
            args=[obj.pk],
        )
        return format_html('<a href="{}">{}</a>', url, obj.pk)

    employer_summer_voucher_link.short_description = _("employer summer voucher")

    def youth_summer_voucher_link(self, obj):
        if obj._state.adding or not obj.youth_summer_voucher:
            return ""
        url = reverse(
            "admin:applications_youthsummervoucher_change",
            args=[obj.youth_summer_voucher.pk],
        )
        serial = obj.youth_summer_voucher.user_showable_serial_number
        return format_html('<a href="{}">{}</a>', url, serial)

    youth_summer_voucher_link.short_description = _("youth summer voucher")

    def employee_ssn_display(self, obj):
        return mask_social_security_number(obj.employee_ssn)

    employee_ssn_display.short_description = _("employee social security number")


class EmployerApplicationAdmin(AuditlogAdminViewAccessLogMixin, admin.ModelAdmin):
    inlines = [EmployerSummerVoucherInline]
    list_display = [
        "id",
        "company__name",
        "status",
        "user__first_name",
        "user__last_name",
        "created_at",
        "modified_at",
    ]
    list_filter = [
        "status",
        "rejection_reason",
        "created_at",
        "modified_at",
    ]
    date_hierarchy = "created_at"
    search_fields = [
        "company__name",
        "id",
        "user__first_name",
        "user__last_name",
    ]
    autocomplete_fields = ["company", "user"]
    readonly_fields = [
        "company",
        "user",
        "created_at",
        "modified_at",
    ]
    fieldsets = [
        (
            None,
            {
                "fields": (
                    "company",
                    "user",
                    "status",
                    "rejection_reason",
                    "submitted_at",
                    "language",
                )
            },
        ),
        (
            _("Contact Information"),
            {
                "fields": (
                    "contact_person_name",
                    "contact_person_email",
                    "contact_person_phone_number",
                    "street_address",
                    "office",
                    "cost_center",
                )
            },
        ),
        (
            _("Payment Information"),
            {
                "fields": (
                    "bank_account_number",
                    "payee_name",
                    "payee_address",
                    "bank_swift_bic_code",
                    "bank_name",
                    "bank_address",
                )
            },
        ),
        (
            _("Invoicer Information"),
            {
                "fields": (
                    "is_separate_invoicer",
                    "invoicer_name",
                    "invoicer_email",
                    "invoicer_phone_number",
                )
            },
        ),
        (
            _("Timestamps"),
            {
                "fields": (
                    "created_at",
                    "modified_at",
                )
            },
        ),
    ]

    def has_add_permission(self, request):
        """
        Disable adding new applications.
        Only superusers can add new applications.
        """
        user = request.user
        if user.is_superuser:
            return True
        return False

    def has_delete_permission(self, request, obj=None):
        """
        Disable deleting applications.
        Only superusers can delete applications.
        """
        user = request.user
        if user.is_superuser:
            return True
        return False

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("company", "user")
            .prefetch_related(
                "summer_vouchers",
                "summer_vouchers__youth_summer_voucher",
                "summer_vouchers__youth_summer_voucher__youth_application",
            )
        )


class AttachmentInline(
    SuperuserDeleteAdminMixin, AttachmentDownloadLinkMixin, admin.TabularInline
):
    model = Attachment
    verbose_name = _("attachment")
    verbose_name_plural = _("attachments")
    extra = 0
    # Delete from inline needs a save to whole form, which is not desired.
    # Instead, delete should happen from attachemtn admin view with delete permission.
    # Use "attachment_admin_link" to link to attachment admin change page.
    can_delete = False

    fields = [
        "attachment_admin_link",
        "attachment_type",
        "content_type",
        "download_link",
        "created_at",
    ]
    readonly_fields = fields

    def attachment_admin_link(self, obj):
        if not obj.pk:
            return ""
        url = reverse("admin:applications_attachment_change", args=[obj.pk])
        return format_html('<a href="{}">{}</a>', url, obj.pk)

    attachment_admin_link.short_description = _("attachment")


class AttachmentAdmin(
    AuditlogAdminViewAccessLogMixin,
    SuperuserDeleteAdminMixin,
    AttachmentDownloadLinkMixin,
    admin.ModelAdmin,
):
    list_display = [
        "id",
        "summer_voucher_link",
        "employer_application_link",
        "youth_application_link",
        "company_name",
        "author",
        "attachment_type",
        "content_type",
        "download_link",
        "created_at",
    ]
    list_filter = ["attachment_type", "created_at", "content_type"]
    search_fields = [
        "id",
        "summer_voucher__id",
        "summer_voucher__youth_summer_voucher__summer_voucher_serial_number",
        "summer_voucher__application__company__name",
        "summer_voucher__application__company__business_id",
        "youth_application__id",
        "author__email",
        "author__username",
        "author__first_name",
        "author__last_name",
    ]
    readonly_fields = [
        "summer_voucher",
        "youth_application",
        "attachment_type",
        "content_type",
        "attachment_file",
        "author",
        "created_at",
    ]
    date_hierarchy = "created_at"

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related(
                "author",
                "summer_voucher",
                "summer_voucher__application",
                "summer_voucher__application__company",
                "summer_voucher__youth_summer_voucher",
                "youth_application",
            )
        )

    def summer_voucher_link(self, obj):
        if not obj.summer_voucher:
            return ""
        url = reverse(
            "admin:applications_employersummervoucher_change",
            args=[obj.summer_voucher.pk],
        )
        return format_html('<a href="{}">{}</a>', url, obj.summer_voucher.pk)

    summer_voucher_link.short_description = _("employer summer voucher")

    def employer_application_link(self, obj):
        if not obj.summer_voucher or not obj.summer_voucher.application:
            return ""
        app = obj.summer_voucher.application
        url = reverse(
            "admin:applications_employerapplication_change",
            args=[app.pk],
        )
        return format_html('<a href="{}">{}</a>', url, app.pk)

    employer_application_link.short_description = _("employer application")

    def youth_application_link(self, obj):
        if not obj.youth_application:
            return ""
        url = reverse(
            "admin:applications_youthapplication_change",
            args=[obj.youth_application.pk],
        )
        return format_html('<a href="{}">{}</a>', url, obj.youth_application.pk)

    youth_application_link.short_description = _("youth application")

    def company_name(self, obj):
        if (
            not obj.summer_voucher
            or not obj.summer_voucher.application
            or not obj.summer_voucher.application.company
        ):
            return ""
        return obj.summer_voucher.application.company.name

    company_name.short_description = _("company")

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "<uuid:pk>/download/",
                self.admin_site.admin_view(self.download_view),
                name="applications_attachment_download",
            ),
        ]
        return custom_urls + urls

    def download_view(self, request, pk):
        try:
            attachment = Attachment.objects.get(pk=pk)
        except Attachment.DoesNotExist:
            raise Http404(_("Attachment not found"))

        if not self.has_view_permission(request, attachment):
            return HttpResponseForbidden(
                _("You do not have permission to download this file")
            )

        if not attachment.attachment_file:
            raise Http404(_("Attachment file not found"))

        try:
            file_handle = attachment.attachment_file.open("rb")
        except OSError as exc:
            raise Http404(_("Attachment file not found")) from exc

        # Defensive fallback: if os.path.basename returns a falsy value (e.g.,
        # directory/empty path), we fall back to a translated "attachment" to ensure
        # FileResponse has a valid filename string. Explicit str() coercion is used
        # because gettext_lazy (_) returns a proxy object that can cause
        # TypeError/serialization issues when formatted into response headers.
        filename = os.path.basename(attachment.attachment_file.name) or str(
            _("attachment")
        )
        try:
            response = FileResponse(
                file_handle,
                as_attachment=True,
                filename=filename,
                content_type=attachment.content_type,
            )
            response["X-Content-Type-Options"] = "nosniff"
        except OSError as exc:
            file_handle.close()
            raise Http404(_("Attachment file not found")) from exc

        AuditAccessLogService.create_access_log_entry_with_related_object_and_additional_data(
            accessed_instance=attachment,
            actor=request.user,
            actor_email=request.user.email,
            additional_data={
                "method": "AttachmentAdmin.download_view",
                "request_path": request.path,
            },
        )

        return response


class EmployerSummerVoucherAdmin(
    AuditlogAdminViewAccessLogMixin, SerialNumberDecodingSearchMixin, admin.ModelAdmin
):
    inlines = [AttachmentInline]
    list_display = [
        "id",
        "youth_summer_voucher_id",
        "summer_voucher_serial_number",
        "job_type",
        "_obsolete_unclean_serial_number",
        "has_migrated_obsolete_serial_number",
        "target_group_display",
        "application__company__name",
        "created_at",
        "modified_at",
    ]
    list_filter = [
        "job_type",
        "youth_summer_voucher__youth_application__target_group",
        ("youth_summer_voucher_id", admin.EmptyFieldListFilter),
        ("_obsolete_unclean_serial_number", admin.EmptyFieldListFilter),
        "created_at",
        "modified_at",
    ]
    date_hierarchy = "created_at"
    search_fields = [
        "youth_summer_voucher__summer_voucher_serial_number",
        "_obsolete_unclean_serial_number",
        "id",
        "application__company__name",
    ]
    autocomplete_fields = [
        "application",
        "youth_summer_voucher",
    ]
    readonly_fields = [
        "target_group_display",
        "application",
        "masked_employee_ssn",
        "employee_name",
        "employee_school",
        "employee_home_city",
        "employee_postcode",
        "created_at",
        "modified_at",
    ]
    exclude = ["employee_ssn"]

    # custom property to list employee related fields.
    employee_fields = [
        "masked_employee_ssn",
        "employee_name",
        "employee_school",
        "employee_phone_number",
        "employee_home_city",
        "employee_postcode",
    ]
    # custom property to list timestamp base model fields
    time_fields = ["created_at", "modified_at"]

    @admin.display(
        description=_("target group"), ordering="youth_summer_voucher__target_group"
    )
    def target_group_display(self, obj):
        return obj.get_target_group_display()

    def get_fieldsets(self, request, obj=None):
        """
        Custom fieldsets to group fields.

        This method groups fields into three sections:
        1. First section: All fields that are not excluded, employee related,
        or timestamp related.
        2. Employee section: All employee related fields.
        3. Timestamp section: All timestamp related fields.
        """
        admin_fields = self.get_fields(request, obj)
        first_section_fields = [
            field
            for field in admin_fields
            if field
            not in list(chain(self.exclude, self.employee_fields, self.time_fields))
        ]
        return [
            (
                None,
                {"fields": first_section_fields},
            ),
            (_("Employee"), {"fields": self.employee_fields}),
            (_("Timestamps"), {"fields": self.time_fields}),
        ]

    def has_add_permission(self, request):
        """
        Disable adding new employer summer vouchers.
        Only superusers can add new employer summer vouchers.
        """
        user = request.user
        if user.is_superuser:
            return True
        return False

    def has_delete_permission(self, request, obj=None):
        """
        Disable deleting employer summer vouchers.
        Only superusers can delete employer summer vouchers.
        """
        user = request.user
        if user.is_superuser:
            return True
        return False

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("application")
            .select_related("application__company")
            .select_related("youth_summer_voucher")
            .prefetch_related("attachments")
        )

    def has_migrated_obsolete_serial_number(self, obj):
        old_serial = obj._obsolete_unclean_serial_number.strip()
        # Either the old serial is empty, or it matches the current
        # youth summer voucher ID
        return not old_serial or (
            old_serial.isdigit()
            and obj.youth_summer_voucher
            and int(old_serial) == obj.youth_summer_voucher.summer_voucher_serial_number
        )

    has_migrated_obsolete_serial_number.boolean = True  # i.e. True/False icon
    has_migrated_obsolete_serial_number.short_description = _(
        "Has obsolete serial number been migrated?"
    )

    def masked_employee_ssn(self, obj):
        """Mask employee social security number for display."""
        return mask_social_security_number(obj.employee_ssn)

    masked_employee_ssn.short_description = _("employee social security number")


if apps.is_installed("django.contrib.admin"):
    admin.site.register(SummerVoucherConfiguration, SummerVoucherConfigurationAdmin)
    admin.site.register(School, SchoolAdmin)
    admin.site.register(EmailTemplate, EmailTemplateAdmin)
    admin.site.register(YouthApplication, YouthApplicationAdmin)
    admin.site.register(YouthSummerVoucher, YouthSummerVoucherAdmin)
    admin.site.register(EmployerApplication, EmployerApplicationAdmin)
    admin.site.register(EmployerSummerVoucher, EmployerSummerVoucherAdmin)
    admin.site.register(Attachment, AttachmentAdmin)
    admin.site.register(Office)
