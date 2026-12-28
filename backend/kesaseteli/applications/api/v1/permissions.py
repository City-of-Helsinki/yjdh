from typing import Optional

from django.http import HttpRequest
from rest_framework.exceptions import NotFound
from rest_framework.permissions import BasePermission

from applications.enums import EmployerApplicationStatus
from applications.models import EmployerApplication
from companies.models import Company
from companies.services import get_or_create_company_using_organization_roles

ALLOWED_APPLICATION_VIEW_STATUSES = [
    EmployerApplicationStatus.DRAFT,
    EmployerApplicationStatus.SUBMITTED,
    EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
]

# Statuses in which an employer may read external messages, query unread counts,
# and mark handler messages as read. Includes DRAFT because the employer
# dashboard and summary view query these read endpoints for draft rows too,
# and includes ADDITIONAL_INFORMATION_PROVIDED / APPLICATION_HANDLING so
# communication remains readable after full application details are hidden.
ALLOWED_APPLICATION_MESSAGING_STATUSES = [
    *ALLOWED_APPLICATION_VIEW_STATUSES,
    EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
    EmployerApplicationStatus.APPLICATION_HANDLING,
]

# Statuses in which an employer may actively send messages (`send-message`) or
# upload post-submission attachments (`additional-attachments`). Excludes DRAFT
# (drafts are edited in the application form before submission) and payment or
# terminal statuses (where handling is complete and records are frozen).
ALLOWED_APPLICATION_EMPLOYER_WRITE_STATUSES = [
    EmployerApplicationStatus.SUBMITTED,
    EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
    EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
    EmployerApplicationStatus.APPLICATION_HANDLING,
]

ALLOWED_APPLICATION_MODIFY_STATUSES = [
    EmployerApplicationStatus.DRAFT,
    EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED,
]

ALLOWED_APPLICATION_DELETE_STATUSES = [
    EmployerApplicationStatus.DRAFT,
]


def get_user_company(request: HttpRequest) -> Optional[Company]:
    try:
        user_company = get_or_create_company_using_organization_roles(request)
    except NotFound:
        user_company = None

    return user_company


def has_employer_application_permission(
    request: HttpRequest,
    employer_application: EmployerApplication,
    allowed_statuses=ALLOWED_APPLICATION_VIEW_STATUSES,
) -> bool:
    """
    Allow access to employer applications.
    - Staff and superusers have full access.
    - Standard users must belong to the same company as the application.
    - For standard users, DRAFT, SUBMITTED and ADDITIONAL_INFORMATION_REQUESTED
      applications are viewable, unless `allowed_statuses` says otherwise.
    """
    if request.user.is_staff or request.user.is_superuser:
        return True

    # It is important to check the company permission, because
    # at some point user might also lose the company permission.
    # User should not be able to access applications of companies they don't belong to.
    user_company = get_user_company(request)
    return bool(
        user_company
        and employer_application.company == user_company
        and employer_application.status in allowed_statuses
    )


class EmployerApplicationPermission(BasePermission):
    """
    Permission check for employer applications.
    """

    def has_object_permission(self, request, view, obj):
        return has_employer_application_permission(request, obj)


class EmployerSummerVoucherPermission(BasePermission):
    """
    Permission check for employer summer vouchers.
    """

    def has_object_permission(self, request, view, obj):
        return has_employer_application_permission(request, obj.application)


class StaffPermission(BasePermission):
    """
    Permission check that allows only staff users.
    """

    def has_object_permission(self, request, view, obj):
        return request.user.is_staff
