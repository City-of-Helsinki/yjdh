import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework.permissions import BasePermission

LOGGER = logging.getLogger(__name__)


class DenyAll(BasePermission):
    """
    Deny all access (the opposite of AllowAny).
    """

    def has_permission(self, request, view):
        return False


class HandlerPermission(BasePermission):
    """
    Does the user have permission to act as a handler for youth applications /
    youth summer vouchers?

    NOTE: This depends on the user's staff status being equal to its controller status
    which should have been updated by HelsinkiAdfsAuthCodeBackend.authenticate function.
    """

    @staticmethod
    def get_handler_users_queryset():
        """
        Queryset of the users who have permission to act as handlers for youth
        applications / youth summer vouchers.

        :return: Active users who are staff or superuser users.
        """
        return get_user_model().objects.filter(
            Q(is_active=True) & (Q(is_staff=True) | Q(is_superuser=True))
        )

    @staticmethod
    def has_user_permission(user):
        """
        Does the user have permission to act as a handler for youth
        applications / youth summer vouchers?

        :return: True if user is an authenticated, active staff or superuser
            user, otherwise False.
        """
        if not (user and user.is_authenticated):
            LOGGER.debug("User is not authenticated")
            return False

        has_permission = bool(user.is_active and (user.is_staff or user.is_superuser))
        LOGGER.debug(
            f"User has permission: {has_permission} (is_active={user.is_active}, "
            f"is_staff={user.is_staff}, is_superuser={user.is_superuser})"
        )
        return has_permission

    def has_permission(self, request, view):
        """
        Does the request's user have permission to the given view?

        :return: True if request has an authenticated, active staff or superuser
            user, otherwise False.
        """
        return HandlerPermission.has_user_permission(request.user)


class ApproverPermission(BasePermission):
    """
    Is the user an approver, e.g. can they accept employer applications for payment?
    """

    @staticmethod
    def get_approver_group_names() -> list[str]:
        return [
            # Shared backend's HelsinkiAdfsAuthCodeBackend synchronizes group UUIDs
            # to Django group names with an "adfs-" prefix:
            f"adfs-{group_uuid}"
            for group_uuid in getattr(settings, "ADFS_APPROVER_GROUP_UUIDS", [])
        ]

    @staticmethod
    def has_user_permission(user) -> bool:
        """
        Does the user have permission to act as an approver, e.g. can they
        accept employer applications for payment?

        :return: True if user is active, authenticated and either
            a superuser or belongs to any AD group listed in
            ADFS_APPROVER_GROUP_UUIDS setting, otherwise False.
        """
        if not (user and user.is_active and user.is_authenticated):
            LOGGER.debug("User is not authenticated")
            return False

        if user.is_superuser:
            LOGGER.info("Superuser status granted approver permission")
            return True

        has_approver_ad_group = user.groups.filter(
            name__in=ApproverPermission.get_approver_group_names()
        ).exists()
        LOGGER.debug(f"User is approver by AD group: {has_approver_ad_group}")
        return has_approver_ad_group

    def has_permission(self, request, view):
        """
        Does the request's user have approver permission to the given view?

        :return: True if request's user is active, authenticated and either
            a superuser or belongs to any AD group listed in
            ADFS_APPROVER_GROUP_UUIDS setting, otherwise False.
        """
        return ApproverPermission.has_user_permission(request.user)
