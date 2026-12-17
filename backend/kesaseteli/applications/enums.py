from typing import Tuple

from django.db import models
from django.utils.translation import gettext_lazy as _

ATTACHMENT_CONTENT_TYPE_CHOICES = (
    ("application/pdf", "pdf"),
    ("image/png", "png"),
    ("image/jpeg", "jpeg"),
)


APPLICATION_LANGUAGE_CHOICES = (
    ("fi", "suomi"),
    ("sv", "svenska"),
    ("en", "english"),
)


def get_supported_languages() -> Tuple[str]:
    """
    Get tuple of supported languages.

    :return: Tuple of the supported languages' codes, e.g. ('fi', 'sv', 'en')
    """
    return list(zip(*APPLICATION_LANGUAGE_CHOICES))[0]


class ExcelColumns(models.TextChoices):
    """
    Excel export output column set choices.
    """

    DOWNLOAD = "download", _("Download")
    REPORTING = "reporting", _("Reporting")
    TALPA = "talpa", _("Talpa")


class EmployerExcelExportKind(models.TextChoices):
    """
    Employer summer voucher Excel export sets for handler downloads.
    """

    UNHANDLED = "unhandled", _("Unhandled applications")
    ANNUAL = "annual", _("Current year applications")
    ANNUAL_PREVIOUS = "annual-previous", _("Previous year applications")


class EmployerApplicationStatus(models.TextChoices):
    """
    Employer application's possible statuses.

    Please SYNC with:
        /backend/kesaseteli/docs/diagrams/employer-application-status-changes.mmd
    """

    DRAFT = "draft", _("Draft")
    SUBMITTED = "submitted", _("Submitted")
    ADDITIONAL_INFORMATION_REQUESTED = (
        "additional_information_requested",
        _("Additional information requested"),
    )
    ADDITIONAL_INFORMATION_PROVIDED = (
        "additional_information_provided",
        _("Additional information provided"),
    )
    APPLICATION_HANDLING = "application_handling", _("Application handling")
    PAYMENT_REVIEW = "payment_review", _("Payment review")
    ACCEPTED_FOR_PAYMENT = "accepted_for_payment", _("Accepted for payment")
    RECEIVED_BY_PAYMENT_SYSTEM = (
        "received_by_payment_system",
        _("Received by payment system"),
    )
    ERROR_IN_PAYMENT = "error_in_payment", _("Error in payment")
    REJECTED = "rejected", _("Rejected")
    CANCELLED = "cancelled", _("Cancelled")

    @staticmethod
    def pending_payment_values():
        """
        Employer application statuses that have not yet been sent to payment.
        Used by the Excel "unhandled" export.
        """
        return [
            EmployerApplicationStatus.SUBMITTED,
            EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
            EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
            EmployerApplicationStatus.APPLICATION_HANDLING,
            EmployerApplicationStatus.PAYMENT_REVIEW,
        ]

    @staticmethod
    def handled_values():
        """
        Employer application statuses which have been handled.
        """
        return [
            EmployerApplicationStatus.PAYMENT_REVIEW,
            EmployerApplicationStatus.ACCEPTED_FOR_PAYMENT,
            EmployerApplicationStatus.RECEIVED_BY_PAYMENT_SYSTEM,
            EmployerApplicationStatus.REJECTED,
            EmployerApplicationStatus.CANCELLED,
        ]


class EmployerApplicationRejectionReason(models.TextChoices):
    """
    Structured rejection reasons for employer applications.
    Used in handler/approver rejection flows and exported to reporting / Power BI.
    """

    EMPLOYMENT_CRITERIA_NOT_MET = (
        "employment_criteria_not_met",
        _(
            "Employment criteria not met: salary or work hours did not reach "
            "the required minimum"
        ),
    )
    REQUESTED_INFO_NOT_PROVIDED_IN_TIME = (
        "requested_info_not_provided_in_time",
        _("Requested information was not provided by the deadline"),
    )
    TAX_DEBT = (
        "tax_debt",
        _("Employer has tax debt"),
    )
    RESTRICTED_COUNTRY_CONNECTION = (
        "restricted_country_connection",
        _(
            "Application was rejected due to a legally defined connection to a "
            "country that prevents granting the benefit"
        ),
    )
    PAYMENT_ERROR = (
        "payment_error",
        _("Payment could not be completed due to a payment system error"),
    )
    OTHER = (
        "other",
        _("Other reason (see handler notes)"),
    )


class YouthApplicationStatus(models.TextChoices):
    SUBMITTED = "submitted", _("Submitted")
    # Deprecated: AWAITING_MANUAL_PROCESSING is no longer actively used; unassigned
    # applications now go to ADDITIONAL_INFORMATION_PROVIDED.
    AWAITING_MANUAL_PROCESSING = (
        "awaiting_manual_processing",
        _("Awaiting manual processing"),
    )
    ADDITIONAL_INFORMATION_REQUESTED = (
        "additional_information_requested",
        _("Additional information requested"),
    )
    ADDITIONAL_INFORMATION_PROVIDED = (
        "additional_information_provided",
        _("Additional information provided"),
    )
    APPLICATION_HANDLING = "application_handling", _("Application handling")
    ACCEPTED = "accepted", _("Accepted")
    REJECTED = "rejected", _("Rejected")

    @staticmethod
    def active_values():
        """
        Youth application statuses for youth application that have been
        activated.
        """
        return [
            YouthApplicationStatus.AWAITING_MANUAL_PROCESSING.value,
            YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value,
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
            YouthApplicationStatus.APPLICATION_HANDLING.value,
            YouthApplicationStatus.ACCEPTED.value,
            YouthApplicationStatus.REJECTED.value,
        ]

    @staticmethod
    def can_have_additional_info_values():
        """
        Youth application statuses in which additional info may have been
        provided.
        """
        return [
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
            YouthApplicationStatus.APPLICATION_HANDLING.value,
            YouthApplicationStatus.ACCEPTED.value,
            YouthApplicationStatus.REJECTED.value,
        ]

    @staticmethod
    def must_have_additional_info_values():
        """
        Youth application statuses in which additional info must have been
        provided.
        """
        return [
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
        ]

    @staticmethod
    def acceptable_values():
        """
        Youth application statuses from which the youth application can be
        accepted.
        """
        return [
            YouthApplicationStatus.AWAITING_MANUAL_PROCESSING.value,
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
            YouthApplicationStatus.APPLICATION_HANDLING.value,
        ]

    @staticmethod
    def rejectable_values():
        """
        Youth application statuses from which the youth application can be
        rejected.
        """
        return [
            YouthApplicationStatus.AWAITING_MANUAL_PROCESSING.value,
            YouthApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED.value,
            YouthApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED.value,
            YouthApplicationStatus.APPLICATION_HANDLING.value,
        ]

    @staticmethod
    def handled_values():
        """
        Youth application statuses which have been handled and require a
        handler.
        """
        return [YouthApplicationStatus.ACCEPTED, YouthApplicationStatus.REJECTED]

    @staticmethod
    def unhandled_values():
        """
        Youth application statuses which have not been handled.
        """
        return sorted(
            set(YouthApplicationStatus.values)
            - set(YouthApplicationStatus.handled_values())
        )

    @staticmethod
    def active_unhandled_values():
        """
        Active youth application statuses which have not been handled.
        """
        return sorted(
            set(YouthApplicationStatus.unhandled_values())
            - {YouthApplicationStatus.SUBMITTED.value}
        )


class AdditionalInfoUserReason(models.TextChoices):
    STUDENT_IN_HELSINKI_BUT_NOT_RESIDENT = (
        "student_in_helsinki_but_not_resident",
        _("Student in Helsinki but not resident"),
    )
    MOVING_TO_HELSINKI = "moving_to_helsinki", _("Moving to Helsinki")
    UNDERAGE_OR_OVERAGE = "underage_or_overage", _("Underage or overage")
    PERSONAL_INFO_DIFFERS_FROM_VTJ = (
        "personal_info_differs_from_vtj",
        _("Personal info differs from VTJ"),
    )
    UNLISTED_SCHOOL = "unlisted_school", _("Unlisted school")
    OTHER = "other", _("Other")


class AttachmentType(models.TextChoices):
    EMPLOYMENT_CONTRACT = "employment_contract", _("employment contract")
    PAYSLIP = "payslip", _("payslip")
    UNCLASSIFIED = "unclassified", _("unclassified")


EMPLOYER_REQUIRED_ATTACHMENT_TYPES = [
    AttachmentType.EMPLOYMENT_CONTRACT,
    AttachmentType.PAYSLIP,
]


class OrganizationType(models.TextChoices):
    COMPANY = "company", _("Company")
    ASSOCIATION = "association", _("Association")
    PARISH = "parish", _("Parish")
    OTHER = "other", _("Other")


class JobType(models.TextChoices):
    SPORTS_AND_LEISURE = "sports_and_leisure", _("Sports and leisure")
    MAINTENANCE_AND_CONSTRUCTION = (
        "maintenance_and_construction",
        _("Maintenance and construction"),
    )
    RESTAURANT_AND_CAFE = "restaurant_and_cafe", _("Restaurant and cafe sector")
    RETAIL = "retail", _("Retail sector")
    OFFICE_AND_MEDIA = "office_and_media", _("Office and media")
    GARDENING_AND_AGRICULTURE = (
        "gardening_and_agriculture",
        _("Gardening and agricultural work"),
    )
    SERVICE = "service", _("Service sector")
    OTHER = "other", _("Other")


class HiredWithoutVoucherAssessment(models.TextChoices):
    YES = "yes", _("yes")
    NO = "no", _("no")
    MAYBE = "maybe", _("maybe")


class YouthApplicationRejectedReason(models.TextChoices):
    EMAIL_IN_USE = "email_in_use", _("Email in use")
    ALREADY_ASSIGNED = "already_assigned", _("Already assigned")
    INADMISSIBLE_DATA = "inadmissible_data", _("Inadmissible data")
    PLEASE_RECHECK_DATA = "please_recheck_data", _("Please recheck data")

    def json(self):
        return {
            "code": str(self.value),
            "message": str(self.label),
        }


class VtjTestCase(models.TextChoices):
    DEAD = "Kuollut", _("Kuollut")
    WRONG_LAST_NAME = "Väärä sukunimi", _("Väärä sukunimi")
    NOT_FOUND = "Ei löydy", _("Ei löydy")
    NO_ANSWER = "Ei vastaa", _("Ei vastaa")
    HOME_MUNICIPALITY_HELSINKI = "Kotikunta Helsinki", _("Kotikunta Helsinki")
    HOME_MUNICIPALITY_UTSJOKI = "Kotikunta Utsjoki", _("Kotikunta Utsjoki")
    RESTRICTED = "Turvakielto", _("Turvakielto")

    @staticmethod
    def first_name():
        return "VTJ-testi"


class EmailTemplateType(models.TextChoices):
    ACTIVATION = "activation", _("Activation")
    ADDITIONAL_INFO_REQUEST = (
        "additional_info_request",
        _("Additional information request"),
    )
    ADDITIONAL_INFO_VERIFICATION = (
        "additional_info_verification",
        _("Additional information verification"),
    )
    PROCESSING = "processing", _("Processing")
    YOUTH_SUMMER_VOUCHER = "youth_summer_voucher", _("Youth summer voucher")
    YOUTH_EXTERNAL_MESSAGE = "youth_external_message", _("Youth external message")
    EMPLOYER_EXTERNAL_MESSAGE = (
        "employer_external_message",
        _("Employer external message"),
    )


class TimelineItemType(models.TextChoices):
    """
    Specifies the type of an item displayed on the application timeline.
    """

    NOTE = "note", _("Note")
    ACTIVITY = "activity", _("Activity")


class ActionType(models.TextChoices):
    """
    Identifies the specific action performed on a tracked model instance.
    Used to categorize audit log activities on the timeline.
    """

    APPLICATION_STATUS_CHANGE = (
        "application_status_change",
        _("Application status change"),
    )
    ASSIGNEE_CHANGE = ("assignee_change", _("Assignee change"))
    ATTACHMENT_ADDED = ("attachment_added", _("Attachment added"))
    ATTACHMENT_DELETED = ("attachment_deleted", _("Attachment deleted"))
