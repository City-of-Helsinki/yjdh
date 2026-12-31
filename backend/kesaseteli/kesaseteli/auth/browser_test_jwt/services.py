from typing import Any

import jwt
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction

from common.permissions import ApproverPermission
from kesaseteli.auth.browser_test_jwt.exceptions import (
    BrowserTestJwtDisabledError,
    BrowserTestJwtInvalidTokenError,
    BrowserTestJwtRoleError,
)
from kesaseteli.auth.browser_test_jwt.roles import BrowserTestRole, ROLE_USER_DEFAULTS
from kesaseteli.constants import MIN_API_KEY_LENGTH
from kesaseteli.utils import SMTP_EMAIL_BACKEND

BROWSER_TESTS_JWT_ISSUER = "kesaseteli-browser-tests"
BROWSER_TESTS_JWT_AUDIENCE = "kesaseteli-api"
BROWSER_TESTS_JWT_ALGORITHM = "HS256"
BROWSER_TESTS_JWT_MAX_TTL_SECONDS = 60
BROWSER_TESTS_JWT_LEEWAY_SECONDS = 10


class BrowserTestJwtAuthService:
    """
    Validate short-lived HS256 browser-test JWTs and provision deterministic,
    least-privilege Django users for automated E2E sessions.
    """

    @staticmethod
    def is_enabled() -> bool:
        """Return True only when all browser-test JWT auth runtime guards hold."""
        secret = getattr(settings, "BROWSER_TESTS_JWT_SIGN_SECRET", "")
        return bool(
            getattr(settings, "ENABLE_BROWSER_TESTS_JWT_AUTH", False)
            and isinstance(secret, str)
            and len(secret) >= MIN_API_KEY_LENGTH
            and settings.EMAIL_BACKEND != SMTP_EMAIL_BACKEND
        )

    @classmethod
    def authenticate_authorization_header(cls, auth_header: str):
        cls.ensure_enabled()
        token = cls.extract_bearer_token(auth_header)
        claims = cls.decode_and_validate_claims(token)
        role, approver_group_names = cls.resolve_role_and_approver_groups(claims)
        return cls.provision_least_privilege_user(role, approver_group_names)

    @classmethod
    def ensure_enabled(cls) -> None:
        if not cls.is_enabled():
            raise BrowserTestJwtDisabledError(
                "Browser-test JWT authentication is disabled."
            )

    @staticmethod
    def extract_bearer_token(auth_header: str) -> str:
        scheme, _, token = auth_header.partition(" ")
        stripped_token = token.strip()
        if scheme != "Bearer" or not stripped_token:
            raise BrowserTestJwtInvalidTokenError(
                "Missing Bearer token in Authorization header."
            )
        return stripped_token

    @staticmethod
    def decode_and_validate_claims(token: str) -> dict[str, Any]:
        try:
            claims = jwt.decode(
                token,
                settings.BROWSER_TESTS_JWT_SIGN_SECRET,
                algorithms=[BROWSER_TESTS_JWT_ALGORITHM],
                audience=BROWSER_TESTS_JWT_AUDIENCE,
                issuer=BROWSER_TESTS_JWT_ISSUER,
                leeway=BROWSER_TESTS_JWT_LEEWAY_SECONDS,
                options={
                    "require": ["exp", "iat", "iss", "aud", "sub", "role"],
                },
            )
        except jwt.PyJWTError as exc:
            raise BrowserTestJwtInvalidTokenError("Invalid or expired JWT.") from exc

        iat = claims.get("iat")
        exp = claims.get("exp")
        if (
            not isinstance(iat, int)
            or not isinstance(exp, int)
            or isinstance(iat, bool)
            or isinstance(exp, bool)
            or not (0 < (exp - iat) <= BROWSER_TESTS_JWT_MAX_TTL_SECONDS)
        ):
            raise BrowserTestJwtInvalidTokenError(
                "JWT lifetime must be between 1 and 60 seconds."
            )

        return claims

    @staticmethod
    def resolve_role_and_approver_groups(
        claims: dict[str, Any],
    ) -> tuple[BrowserTestRole, list[str]]:
        role_raw = claims.get("role")
        try:
            role = BrowserTestRole(role_raw)
        except ValueError as exc:
            raise BrowserTestJwtRoleError("Unsupported browser-test role.") from exc

        approver_group_names = ApproverPermission.get_approver_group_names()
        if role == BrowserTestRole.APPROVER and not approver_group_names:
            raise BrowserTestJwtRoleError(
                "Cannot grant approver role when ADFS_APPROVER_GROUP_UUIDS is empty."
            )

        return role, approver_group_names

    @staticmethod
    @transaction.atomic
    def provision_least_privilege_user(
        role: BrowserTestRole, approver_group_names: list[str]
    ):
        defaults = ROLE_USER_DEFAULTS[role]
        user_model = get_user_model()
        user, created = user_model.objects.get_or_create(
            username=defaults.username,
            defaults={
                "first_name": defaults.first_name,
                "last_name": defaults.last_name,
                "is_active": True,
                "is_staff": defaults.is_staff,
                "is_superuser": False,
            },
        )
        if created:
            user.set_unusable_password()

        # Always enforce strict least privilege on every login, neutralizing any
        # post_save signals (such as AUTO_ASSIGN_ADMIN_TO_STAFF) or prior state.
        user.first_name = defaults.first_name
        user.last_name = defaults.last_name
        user.is_active = True
        user.is_staff = defaults.is_staff
        user.is_superuser = False
        user.save()

        user.user_permissions.clear()
        if role == BrowserTestRole.APPROVER:
            approver_group, _ = Group.objects.get_or_create(
                name=approver_group_names[0]
            )
            user.groups.set([approver_group])
        else:
            user.groups.clear()

        return user
