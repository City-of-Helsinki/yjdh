import importlib
import sys
import time
from uuid import uuid4

import jwt
import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ImproperlyConfigured
from django.test import override_settings
from django.urls import clear_url_caches, reverse
from rest_framework import status

from kesaseteli.auth.browser_test_jwt.services import (
    BROWSER_TESTS_JWT_ALGORITHM,
    BROWSER_TESTS_JWT_AUDIENCE,
    BROWSER_TESTS_JWT_ISSUER,
)
from kesaseteli.auth.browser_test_jwt.utils import validate_browser_tests_jwt_settings
from kesaseteli.auth.oidc_views import OIDC_AUTH_BACKEND
from kesaseteli.utils import SMTP_EMAIL_BACKEND
from shared.common.tests.factories import UserFactory

TEST_SIGN_SECRET = "a" * 48
CONSOLE_EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
LOCMEM_EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"


def _reload_urls() -> None:
    if "kesaseteli.urls" in sys.modules:
        importlib.reload(sys.modules["kesaseteli.urls"])
    clear_url_caches()


def _make_jwt(
    *,
    secret: str = TEST_SIGN_SECRET,
    algorithm: str = BROWSER_TESTS_JWT_ALGORITHM,
    role: str | None = "handler",
    sub: str | None = "playwright-e2e",
    iss: str | None = BROWSER_TESTS_JWT_ISSUER,
    aud: str | None = BROWSER_TESTS_JWT_AUDIENCE,
    iat: int | None = None,
    exp: int | None = None,
) -> str:
    now = int(time.time())
    payload: dict = {}
    if iss is not None:
        payload["iss"] = iss
    if aud is not None:
        payload["aud"] = aud
    if sub is not None:
        payload["sub"] = sub
    if role is not None:
        payload["role"] = role
    payload["iat"] = now if iat is None else iat
    payload["exp"] = (now + 60) if exp is None else exp
    return jwt.encode(payload, secret, algorithm=algorithm)


@pytest.fixture
def enable_browser_test_jwt_urls(settings):
    settings.ENABLE_BROWSER_TESTS_JWT_AUTH = True
    settings.BROWSER_TESTS_JWT_SIGN_SECRET = TEST_SIGN_SECRET
    settings.EMAIL_BACKEND = LOCMEM_EMAIL_BACKEND
    _reload_urls()
    yield
    settings.ENABLE_BROWSER_TESTS_JWT_AUTH = False
    settings.BROWSER_TESTS_JWT_SIGN_SECRET = ""
    _reload_urls()


@pytest.mark.parametrize(
    "sign_secret,email_backend",
    [
        ("", CONSOLE_EMAIL_BACKEND),
        ("too-short-secret", CONSOLE_EMAIL_BACKEND),
        ("x" * 31, CONSOLE_EMAIL_BACKEND),
        (TEST_SIGN_SECRET, SMTP_EMAIL_BACKEND),
    ],
)
def test_validate_browser_tests_jwt_settings_raises_when_misconfigured(
    sign_secret, email_backend
):
    """Confirm startup validation raises ImproperlyConfigured when JWT browser-test
    auth is enabled with a missing/short (<32 char) secret or SMTP EMAIL_BACKEND."""
    with pytest.raises(ImproperlyConfigured):
        validate_browser_tests_jwt_settings(
            enable_browser_tests_jwt_auth=True,
            sign_secret=sign_secret,
            email_backend=email_backend,
        )


@pytest.mark.parametrize(
    "enable,sign_secret,email_backend",
    [
        (False, "", SMTP_EMAIL_BACKEND),
        (False, "short", SMTP_EMAIL_BACKEND),
        (True, TEST_SIGN_SECRET, CONSOLE_EMAIL_BACKEND),
        (True, TEST_SIGN_SECRET, LOCMEM_EMAIL_BACKEND),
    ],
)
def test_validate_browser_tests_jwt_settings_allows_valid_combinations(
    enable, sign_secret, email_backend
):
    """Confirm startup validation passes when JWT browser-test auth is disabled or
    enabled with a >=32-char signing secret and a non-SMTP email backend."""
    validate_browser_tests_jwt_settings(
        enable_browser_tests_jwt_auth=enable,
        sign_secret=sign_secret,
        email_backend=email_backend,
    )


@pytest.mark.django_db
def test_jwt_login_endpoint_is_unmounted_by_default(client, settings):
    """Confirm /test-auth/jwt-login/ returns 404 when ENABLE_BROWSER_TESTS_JWT_AUTH
    is False, ensuring the route is not exposed in production or default configs."""
    settings.ENABLE_BROWSER_TESTS_JWT_AUTH = False
    settings.BROWSER_TESTS_JWT_SIGN_SECRET = ""
    _reload_urls()

    response = client.post(
        "/test-auth/jwt-login/",
        headers={"Authorization": f"Bearer {_make_jwt()}"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
def test_jwt_login_endpoint_excluded_from_openapi_schema(
    client, enable_browser_test_jwt_urls
):
    """Confirm the internal JWT test-login endpoint is hidden from the generated
    OpenAPI schema even when mounted."""
    response = client.get(reverse("schema"), headers={"Accept": "application/json"})
    assert response.status_code == status.HTTP_200_OK
    assert "/test-auth/jwt-login/" not in response.json().get("paths", {})


@pytest.mark.django_db
def test_jwt_login_rejects_get_and_missing_bearer_header(
    client, enable_browser_test_jwt_urls
):
    """Confirm /test-auth/jwt-login/ only accepts POST requests carrying a non-empty
    Authorization Bearer token (405 for GET, 401 for missing/malformed headers)."""
    url = reverse("browser-test-jwt-login")

    assert client.get(url).status_code == status.HTTP_405_METHOD_NOT_ALLOWED
    assert client.post(url).status_code == status.HTTP_401_UNAUTHORIZED
    assert (
        client.post(url, headers={"Authorization": "Basic abc123"}).status_code
        == status.HTTP_401_UNAUTHORIZED
    )
    assert (
        client.post(url, headers={"Authorization": "Bearer   "}).status_code
        == status.HTTP_401_UNAUTHORIZED
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "token_kwargs",
    [
        {"secret": "b" * 32},
        {"algorithm": "HS384"},
        {"iat": int(time.time()) - 120, "exp": int(time.time()) - 60},
        {"iat": int(time.time()), "exp": int(time.time()) + 61},
        {"iat": int(time.time()), "exp": int(time.time())},
        {"iss": "wrong-issuer"},
        {"aud": "wrong-audience"},
        {"sub": None},
        {"role": None},
    ],
)
def test_jwt_login_rejects_invalid_tokens(
    client, enable_browser_test_jwt_urls, token_kwargs
):
    """Confirm tokens with a wrong secret, disallowed algorithm, expired or overly
    long (>60s) TTL, non-positive lifetime, wrong iss/aud, or missing sub/role are
    rejected with 401 and never create a session."""
    token = _make_jwt(**token_kwargs)
    response = client.post(
        reverse("browser-test-jwt-login"),
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_jwt_login_rejects_alg_none(client, enable_browser_test_jwt_urls):
    """Confirm unsigned alg=none JWTs are rejected with 401 and cannot establish a
    session."""
    now = int(time.time())
    unsigned_token = jwt.encode(
        {
            "iss": BROWSER_TESTS_JWT_ISSUER,
            "aud": BROWSER_TESTS_JWT_AUDIENCE,
            "sub": "playwright-e2e",
            "role": "handler",
            "iat": now,
            "exp": now + 30,
        },
        key=None,
        algorithm="none",
    )
    response = client.post(
        reverse("browser-test-jwt-login"),
        headers={"Authorization": f"Bearer {unsigned_token}"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
@pytest.mark.parametrize("bad_role", ["superuser", "admin", "unknown"])
def test_jwt_login_rejects_unsupported_roles(
    client, enable_browser_test_jwt_urls, bad_role
):
    """Confirm privileged or unknown role claims (such as superuser or admin) are
    rejected with 400 and never create a session."""
    token = _make_jwt(role=bad_role)
    response = client.post(
        reverse("browser-test-jwt-login"),
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_jwt_login_approver_requires_configured_approver_group(
    client, settings, enable_browser_test_jwt_urls
):
    """Confirm requesting the approver role fails with 400 and creates no session
    when ADFS_APPROVER_GROUP_UUIDS is empty."""
    settings.ADFS_APPROVER_GROUP_UUIDS = []
    token = _make_jwt(role="approver")

    response = client.post(
        reverse("browser-test-jwt-login"),
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_jwt_login_handler_enforces_least_privilege_and_neutralizes_admin_auto_assign(
    client, settings, enable_browser_test_jwt_urls
):
    """Confirm handler JWT login provisions a deterministic, least-privilege staff
    user (no superuser, no usable password, no groups or permissions) even when
    AUTO_ASSIGN_ADMIN_TO_STAFF is enabled, reuses the same user on re-login, sets the
    CSRF cookie, and grants access to handler API endpoints."""
    settings.AUTO_ASSIGN_ADMIN_TO_STAFF = True
    settings.AD_ADMIN_GROUP_NAME = "kesaseteli-admin"
    settings.ADFS_APPROVER_GROUP_UUIDS = [str(uuid4())]
    admin_group, _ = Group.objects.get_or_create(name="kesaseteli-admin")
    admin_group.permissions.set(Permission.objects.all()[:5])

    token = _make_jwt(role="handler")
    response = client.post(
        reverse("browser-test-jwt-login"),
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["username"] == "e2e_handler"
    assert body["is_staff"] is True
    assert body["is_approver"] is False
    assert settings.CSRF_COOKIE_NAME in response.cookies

    user_model = get_user_model()
    user = user_model.objects.get(username="e2e_handler")
    assert user.is_active is True
    assert user.is_staff is True
    assert user.is_superuser is False
    assert user.has_usable_password() is False
    assert list(user.groups.all()) == []
    assert list(user.user_permissions.all()) == []
    assert user.get_all_permissions() == set()

    # Re-login reuses the deterministic user without duplicating rows
    second_response = client.post(
        reverse("browser-test-jwt-login"),
        headers={"Authorization": f"Bearer {_make_jwt(role='handler')}"},
    )
    assert second_response.status_code == status.HTTP_200_OK
    assert user_model.objects.filter(username="e2e_handler").count() == 1

    # Can access handler API endpoints and /v1/users/me/
    me_response = client.get(reverse("users-me"))
    assert me_response.status_code == status.HTTP_200_OK
    assert me_response.json()["is_staff"] is True
    assert me_response.json()["is_approver"] is False

    list_response = client.get(
        reverse("v1:youthapplication-list"),
        headers={"Accept": "application/json"},
    )
    assert list_response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_jwt_login_approver_and_non_staff_roles(
    client, settings, enable_browser_test_jwt_urls
):
    """Confirm the approver role assigns only the configured ADFS approver group
    (without superuser or admin auto-assign) and the non_staff role creates a
    non-staff session that receives 403 from handler-only API endpoints."""
    approver_uuid = str(uuid4())
    settings.ADFS_APPROVER_GROUP_UUIDS = [approver_uuid]
    settings.AUTO_ASSIGN_ADMIN_TO_STAFF = True
    settings.AD_ADMIN_GROUP_NAME = "kesaseteli-admin"
    Group.objects.get_or_create(name="kesaseteli-admin")

    # Approver role
    approver_response = client.post(
        reverse("browser-test-jwt-login"),
        headers={"Authorization": f"Bearer {_make_jwt(role='approver')}"},
    )
    assert approver_response.status_code == status.HTTP_200_OK
    assert approver_response.json()["is_staff"] is True
    assert approver_response.json()["is_approver"] is True

    approver_user = get_user_model().objects.get(username="e2e_approver")
    assert approver_user.is_superuser is False
    assert list(approver_user.groups.values_list("name", flat=True)) == [
        f"adfs-{approver_uuid}"
    ]

    # Non-staff role
    non_staff_response = client.post(
        reverse("browser-test-jwt-login"),
        headers={"Authorization": f"Bearer {_make_jwt(role='non_staff')}"},
    )
    assert non_staff_response.status_code == status.HTTP_200_OK
    assert non_staff_response.json()["is_staff"] is False
    assert non_staff_response.json()["is_approver"] is False

    forbidden_response = client.get(
        reverse("v1:youthapplication-list"),
        headers={"Accept": "application/json"},
    )
    assert forbidden_response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_ENABLE_SUOMIFI=False,
)
def test_oidc_userinfo_supports_jwt_and_non_oidc_sessions_in_review_config(
    client, enable_browser_test_jwt_urls
):
    """Confirm Kesäseteli's /oidc/userinfo/ override returns 401 for anonymous
    requests and returns user info without logging out JWT-authenticated Handler
    sessions when NEXT_PUBLIC_MOCK_FLAG and NEXT_PUBLIC_ENABLE_SUOMIFI are False."""
    # Anonymous request still returns 401
    assert (
        client.get(reverse("oidc_userinfo")).status_code == status.HTTP_401_UNAUTHORIZED
    )

    # JWT-authenticated Handler session returns userinfo without logging out
    login_response = client.post(
        reverse("browser-test-jwt-login"),
        headers={"Authorization": f"Bearer {_make_jwt(role='handler')}"},
    )
    assert login_response.status_code == status.HTTP_200_OK

    userinfo_response = client.get(reverse("oidc_userinfo"))
    assert userinfo_response.status_code == status.HTTP_200_OK
    assert userinfo_response.json() == {
        "id": "e2e_handler",
        "given_name": "E2E",
        "family_name": "Handler",
        "name": "E2E Handler",
    }
    assert "_auth_user_id" in client.session


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    NEXT_PUBLIC_ENABLE_SUOMIFI=False,
    AUTHENTICATION_BACKENDS=[
        OIDC_AUTH_BACKEND,
        "django.contrib.auth.backends.ModelBackend",
    ],
)
def test_oidc_userinfo_still_validates_oidc_sessions_strictly(client):
    """Confirm /oidc/userinfo/ still delegates OIDC-authenticated sessions to
    HelsinkiOIDCUserInfoView so sessions missing oidc_access_token are logged out and
    rejected with 401."""
    oidc_user = UserFactory(username="oidc-employer-user", is_staff=False)
    client.force_login(oidc_user, backend=OIDC_AUTH_BACKEND)

    # Without oidc_access_token in session, HelsinkiOIDCUserInfoView logs out and returns 401
    response = client.get(reverse("oidc_userinfo"))
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "_auth_user_id" not in client.session
