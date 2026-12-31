from django.core.exceptions import ImproperlyConfigured

from kesaseteli.constants import MIN_API_KEY_LENGTH

SMTP_EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"


def validate_api_key(key_name: str, key_value: str):
    if key_value and len(key_value) < MIN_API_KEY_LENGTH:
        raise ImproperlyConfigured(
            f"{key_name} must be at least {MIN_API_KEY_LENGTH} characters long."
        )


def validate_local_dev_login_settings(
    *,
    enable_local_dev_login: bool,
    debug: bool,
    password_login_disabled: bool,
    email_backend: str,
) -> None:
    if enable_local_dev_login and (
        not debug or password_login_disabled or email_backend == SMTP_EMAIL_BACKEND
    ):
        raise ImproperlyConfigured(
            "ENABLE_LOCAL_DEV_LOGIN may only be enabled when DEBUG=True, "
            "PASSWORD_LOGIN_DISABLED=False, and EMAIL_BACKEND is not SMTP."
        )
