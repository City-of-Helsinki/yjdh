from django.core.exceptions import ImproperlyConfigured

from kesaseteli.constants import MIN_API_KEY_LENGTH
from kesaseteli.utils import SMTP_EMAIL_BACKEND


def validate_browser_tests_jwt_settings(
    *,
    enable_browser_tests_jwt_auth: bool,
    sign_secret: str,
    email_backend: str,
) -> None:
    if not enable_browser_tests_jwt_auth:
        return
    if not sign_secret or len(sign_secret) < MIN_API_KEY_LENGTH:
        raise ImproperlyConfigured(
            f"BROWSER_TESTS_JWT_SIGN_SECRET must be at least "
            f"{MIN_API_KEY_LENGTH} characters long when "
            "ENABLE_BROWSER_TESTS_JWT_AUTH is enabled."
        )
    if email_backend == SMTP_EMAIL_BACKEND:
        raise ImproperlyConfigured(
            "ENABLE_BROWSER_TESTS_JWT_AUTH cannot be enabled when "
            "EMAIL_BACKEND is SMTP."
        )
