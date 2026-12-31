from urllib.parse import urljoin

from django.conf import settings
from django.contrib import auth
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect
from django.views import View
from django_auth_adfs.views import OAuth2LoginView

from shared.azure_adfs.views import HelsinkiOAuth2LogoutView
from shared.common.utils import is_safe_redirect_url

SMTP_EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
ADFS_AUTH_BACKEND = "shared.azure_adfs.auth.HelsinkiAdfsAuthCodeBackend"


def is_local_dev_login_enabled() -> bool:
    """
    Allow interactive Django password login/logout on /oauth2/login and
    /oauth2/logout ONLY for local development.

    All four guards must hold:
    1. DEBUG is True
    2. PASSWORD_LOGIN_DISABLED is False
    3. ENABLE_LOCAL_DEV_LOGIN is True (explicit opt-in, defaults to False)
    4. EMAIL_BACKEND is not Django's SMTP backend (cannot send real emails)
    """
    return bool(
        settings.DEBUG
        and not settings.PASSWORD_LOGIN_DISABLED
        and getattr(settings, "ENABLE_LOCAL_DEV_LOGIN", False)
        and settings.EMAIL_BACKEND != SMTP_EMAIL_BACKEND
    )


class LocalDevLoginView(auth_views.LoginView):
    """Interactive username/password login for local Handler UI development."""

    template_name = "kesaseteli/local_dev_login.html"
    redirect_authenticated_user = True

    def get_redirect_url(self) -> str:
        redirect_to = self.request.POST.get(
            self.redirect_field_name,
            self.request.GET.get(self.redirect_field_name, ""),
        )
        return redirect_to if is_safe_redirect_url(self.request, redirect_to) else ""

    def get_default_redirect_url(self) -> str:
        return settings.ADFS_LOGIN_REDIRECT_URL or "/"


class KesaseteliOAuth2LoginView(View):
    def dispatch(self, request, *args, **kwargs):
        if is_local_dev_login_enabled():
            return LocalDevLoginView.as_view()(request, *args, **kwargs)
        return OAuth2LoginView.as_view()(request, *args, **kwargs)


class KesaseteliOAuth2LogoutView(View):
    http_method_names = ["get", "post"]

    def _local_logout(self, request):
        auth.logout(request)
        next_url = request.GET.get("next") or request.POST.get("next")
        if next_url and is_safe_redirect_url(request, next_url):
            return redirect(next_url)
        return redirect(urljoin(settings.ADFS_LOGIN_REDIRECT_URL, "/login?logout=true"))

    def dispatch(self, request, *args, **kwargs):
        if (
            is_local_dev_login_enabled()
            and request.session.get("_auth_user_backend") != ADFS_AUTH_BACKEND
        ):
            return self._local_logout(request)
        return HelsinkiOAuth2LogoutView.as_view()(request, *args, **kwargs)
