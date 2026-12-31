from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views import View

from shared.common.views import MockEnabledProxyView
from shared.oidc.views.hki_views import HelsinkiOIDCUserInfoView
from shared.oidc.views.mock_views import MockUserInfoView

OIDC_AUTH_BACKEND = "shared.oidc.auth.HelsinkiOIDCAuthenticationBackend"


class KesaseteliUserInfoView(View):
    """
    Serve /oidc/userinfo/ directly from request.user for authenticated non-OIDC
    sessions (ADFS, local dev login, browser-test JWT sessions) so Handler UI
    works even when NEXT_PUBLIC_MOCK_FLAG=False and NEXT_PUBLIC_ENABLE_SUOMIFI=False
    (e.g. PR Review environments), while delegating OIDC and anonymous requests
    to shared.oidc's existing view unchanged.
    """

    http_method_names = ["get"]
    _shared_userinfo_view = MockEnabledProxyView(
        real_view_class=HelsinkiOIDCUserInfoView,
        mock_view_class=MockUserInfoView,
    )

    def get(self, request: HttpRequest, *args, **kwargs) -> HttpResponse:
        if (
            request.user.is_authenticated
            and request.session.get("_auth_user_backend") != OIDC_AUTH_BACKEND
        ):
            return JsonResponse(
                {
                    "id": request.user.username,
                    "given_name": request.user.first_name,
                    "family_name": request.user.last_name,
                    "name": request.user.get_full_name(),
                }
            )
        return self._shared_userinfo_view(request, *args, **kwargs)
