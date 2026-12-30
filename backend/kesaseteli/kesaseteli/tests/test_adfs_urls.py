from unittest import mock

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ImproperlyConfigured
from django.test import override_settings
from django.urls import resolve, reverse
from django_auth_adfs.config import ConfigLoadError
from rest_framework import status

from kesaseteli.auth.adfs_views import (
    ADFS_AUTH_BACKEND,
    is_local_dev_login_enabled,
    KesaseteliOAuth2LoginView,
    KesaseteliOAuth2LogoutView,
    SMTP_EMAIL_BACKEND,
)
from kesaseteli.utils import validate_local_dev_login_settings
from shared.azure_adfs.views import HelsinkiOAuth2CallbackView
from shared.common.tests.factories import UserFactory

CONSOLE_EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
LOCMEM_EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"


def test_adfs_urls_resolve_to_kesaseteli_real_views_even_with_mock_flag():
    """Confirm ADFS URLs resolve to Kesäseteli's real callback, login, and logout views
    even when NEXT_PUBLIC_MOCK_FLAG and ENABLE_LOCAL_DEV_LOGIN are enabled, ensuring
    the removed mock ADFS callback view can never be routed."""
    with override_settings(NEXT_PUBLIC_MOCK_FLAG=True, ENABLE_LOCAL_DEV_LOGIN=True):
        assert (
            resolve(reverse("django_auth_adfs:callback")).func.view_class
            is HelsinkiOAuth2CallbackView
        )
        assert (
            resolve(reverse("django_auth_adfs:login")).func.view_class
            is KesaseteliOAuth2LoginView
        )
        assert (
            resolve(reverse("django_auth_adfs:logout")).func.view_class
            is KesaseteliOAuth2LogoutView
        )


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=True,
    DEBUG=True,
    PASSWORD_LOGIN_DISABLED=False,
    ENABLE_LOCAL_DEV_LOGIN=True,
    EMAIL_BACKEND=LOCMEM_EMAIL_BACKEND,
    ADFS_LOGIN_REDIRECT_URL_FAILURE="https://localhost:3200/login?error=true",
)
def test_mock_adfs_callback_never_authenticates_or_creates_user(
    client,
    requests_mock,  # ensure no outbound HTTP calls are made
):
    """Confirm a forged mock_adfs_code callback fails closed: it redirects to the
    ADFS failure URL, creates no user, establishes no session, and grants access to
    neither Django admin nor /v1/users/me/ even when NEXT_PUBLIC_MOCK_FLAG is True."""
    user_model = get_user_model()
    user_count_before = user_model.objects.count()

    with mock.patch(
        "shared.azure_adfs.auth.provider_config.load_config",
        side_effect=ConfigLoadError("ADFS not configured"),
    ):
        response = client.get(
            f"{reverse('django_auth_adfs:callback')}?code=mock_adfs_code&next=/admin/"
        )

    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == "https://localhost:3200/login?error=true"
    assert user_model.objects.count() == user_count_before
    assert "_auth_user_id" not in client.session
    assert "_adfs_user_id" not in client.session

    # Neither Django admin nor /v1/users/me/ is accessible
    admin_response = client.get("/admin/")
    assert admin_response.status_code == status.HTTP_302_FOUND
    assert "/admin/login/" in admin_response.url

    me_response = client.get(reverse("users-me"))
    assert me_response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.parametrize(
    "debug,password_login_disabled,email_backend",
    [
        (False, False, CONSOLE_EMAIL_BACKEND),
        (True, True, CONSOLE_EMAIL_BACKEND),
        (True, False, SMTP_EMAIL_BACKEND),
        (False, True, SMTP_EMAIL_BACKEND),
    ],
)
def test_validate_local_dev_login_settings_raises_when_misconfigured(
    debug, password_login_disabled, email_backend
):
    """Confirm startup validation fails loudly with ImproperlyConfigured if local dev
    password login is enabled without DEBUG=True, PASSWORD_LOGIN_DISABLED=False, and
    a non-SMTP EMAIL_BACKEND."""
    with pytest.raises(ImproperlyConfigured):
        validate_local_dev_login_settings(
            enable_local_dev_login=True,
            debug=debug,
            password_login_disabled=password_login_disabled,
            email_backend=email_backend,
        )


@pytest.mark.parametrize(
    "enable_local_dev_login,debug,password_login_disabled,email_backend",
    [
        (False, False, True, SMTP_EMAIL_BACKEND),
        (False, True, False, SMTP_EMAIL_BACKEND),
        (True, True, False, CONSOLE_EMAIL_BACKEND),
        (True, True, False, LOCMEM_EMAIL_BACKEND),
    ],
)
def test_validate_local_dev_login_settings_allows_valid_combinations(
    enable_local_dev_login, debug, password_login_disabled, email_backend
):
    """Confirm startup validation accepts either disabled local dev login (even with
    SMTP/production settings) or enabled local dev login when all safety guards hold."""
    validate_local_dev_login_settings(
        enable_local_dev_login=enable_local_dev_login,
        debug=debug,
        password_login_disabled=password_login_disabled,
        email_backend=email_backend,
    )


@pytest.mark.parametrize(
    "overrides",
    [
        {"DEBUG": False},
        {"PASSWORD_LOGIN_DISABLED": True},
        {"ENABLE_LOCAL_DEV_LOGIN": False},
        {"EMAIL_BACKEND": SMTP_EMAIL_BACKEND},
    ],
)
def test_oauth2_login_uses_real_adfs_when_any_local_dev_guard_fails(
    client,
    requests_mock,
    overrides,
):
    """Confirm /oauth2/login falls back to real Azure ADFS authorization whenever any
    single local-dev guard (DEBUG, PASSWORD_LOGIN_DISABLED, ENABLE_LOCAL_DEV_LOGIN, or
    non-SMTP EMAIL_BACKEND) is not satisfied."""
    base_settings = {
        "NEXT_PUBLIC_MOCK_FLAG": True,
        "DEBUG": True,
        "PASSWORD_LOGIN_DISABLED": False,
        "ENABLE_LOCAL_DEV_LOGIN": True,
        "EMAIL_BACKEND": LOCMEM_EMAIL_BACKEND,
        **overrides,
    }
    azure_auth_url = "https://login.microsoftonline.com/tenant/oauth2/authorize"

    with override_settings(**base_settings):
        assert is_local_dev_login_enabled() is False
        with mock.patch(
            "django_auth_adfs.views.provider_config.build_authorization_endpoint",
            return_value=azure_auth_url,
        ):
            response = client.get(reverse("django_auth_adfs:login"))

    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == azure_auth_url
    assert "mock_adfs_code" not in response.url


@pytest.mark.django_db
@override_settings(
    DEBUG=True,
    PASSWORD_LOGIN_DISABLED=False,
    ENABLE_LOCAL_DEV_LOGIN=True,
    EMAIL_BACKEND=LOCMEM_EMAIL_BACKEND,
    OIDC_REDIRECT_ALLOWED_HOSTS=["localhost:3200"],
    OIDC_REDIRECT_REQUIRE_HTTPS=True,
    ADFS_LOGIN_REDIRECT_URL="/excel-download/",
)
@pytest.mark.parametrize("is_staff", [True, False])
def test_local_dev_login_requires_valid_password_and_redirects_safely(
    client,
    is_staff,
):
    """Confirm the local dev login form never auto-authenticates on GET, rejects wrong
    passwords on POST, and only creates a session and redirects to an allowlisted next
    URL when valid credentials are submitted."""
    user = UserFactory(username=f"local_user_{is_staff}", is_staff=is_staff)
    user.set_password("local-dev-pass")
    user.save()

    login_url = reverse("django_auth_adfs:login")
    next_url = "https://localhost:3200"

    # GET renders the login form and never auto-authenticates
    get_response = client.get(f"{login_url}?next={next_url}")
    assert get_response.status_code == status.HTTP_200_OK
    assert "_auth_user_id" not in client.session

    # POST with wrong password is rejected
    bad_response = client.post(
        f"{login_url}?next={next_url}",
        {"username": user.username, "password": "wrong", "next": next_url},
    )
    assert bad_response.status_code == status.HTTP_200_OK
    assert "_auth_user_id" not in client.session

    # POST with valid password logs in the user and redirects to authorized host
    ok_response = client.post(
        f"{login_url}?next={next_url}",
        {"username": user.username, "password": "local-dev-pass", "next": next_url},
    )
    assert ok_response.status_code == status.HTTP_302_FOUND
    assert ok_response.url == next_url
    assert client.session.get("_auth_user_id") == str(user.pk)


@pytest.mark.django_db
@override_settings(
    DEBUG=True,
    PASSWORD_LOGIN_DISABLED=False,
    ENABLE_LOCAL_DEV_LOGIN=True,
    EMAIL_BACKEND=LOCMEM_EMAIL_BACKEND,
    OIDC_REDIRECT_ALLOWED_HOSTS=["localhost:3200"],
    OIDC_REDIRECT_REQUIRE_HTTPS=True,
    ADFS_LOGIN_REDIRECT_URL="/excel-download/",
)
def test_local_dev_login_rejects_unsafe_next_url(client):
    """Confirm local dev login prevents open redirects by ignoring an untrusted next
    host and falling back to ADFS_LOGIN_REDIRECT_URL after authentication."""
    user = UserFactory(username="local_redirect_user", is_staff=True)
    user.set_password("local-dev-pass")
    user.save()

    login_url = reverse("django_auth_adfs:login")
    unsafe_next = "https://evil.example/phish"

    response = client.post(
        f"{login_url}?next={unsafe_next}",
        {"username": user.username, "password": "local-dev-pass", "next": unsafe_next},
    )
    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == "/excel-download/"


@pytest.mark.django_db
@override_settings(
    DEBUG=True,
    PASSWORD_LOGIN_DISABLED=False,
    ENABLE_LOCAL_DEV_LOGIN=True,
    EMAIL_BACKEND=LOCMEM_EMAIL_BACKEND,
    OIDC_REDIRECT_ALLOWED_HOSTS=["localhost:3200"],
    OIDC_REDIRECT_REQUIRE_HTTPS=True,
    ADFS_LOGIN_REDIRECT_URL="https://localhost:3200/",
)
def test_local_dev_logout_clears_session_and_redirects_to_safe_next(client):
    """Confirm local dev logout clears the authenticated Django session and redirects
    to an allowlisted next URL for non-ADFS local sessions."""
    user = UserFactory(username="local_logout_user", is_staff=True)
    client.force_login(user)

    next_url = "https://localhost:3200"
    response = client.get(f"{reverse('django_auth_adfs:logout')}?next={next_url}")

    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == next_url
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
@override_settings(
    DEBUG=True,
    PASSWORD_LOGIN_DISABLED=False,
    ENABLE_LOCAL_DEV_LOGIN=True,
    EMAIL_BACKEND=LOCMEM_EMAIL_BACKEND,
)
def test_adfs_session_logout_still_uses_real_adfs_logout_view(client, requests_mock):
    """Confirm sessions authenticated via django_auth_adfs still delegate logout to
    the real Azure ADFS end-session endpoint even when local dev login is enabled."""
    user = UserFactory(username="adfs_logout_user", is_staff=True)
    client.force_login(user, backend=ADFS_AUTH_BACKEND)

    adfs_logout_url = "https://login.microsoftonline.com/tenant/oauth2/logout"
    with mock.patch(
        "django_auth_adfs.views.provider_config.build_end_session_endpoint",
        return_value=adfs_logout_url,
    ):
        response = client.get(reverse("django_auth_adfs:logout"))

    assert response.status_code == status.HTTP_302_FOUND
    assert response.url == adfs_logout_url
    assert "_auth_user_id" not in client.session
