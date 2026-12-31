from django.contrib import auth
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from rest_framework import status

from common.permissions import ApproverPermission
from kesaseteli.auth.browser_test_jwt.exceptions import BrowserTestJwtAuthError
from kesaseteli.auth.browser_test_jwt.services import BrowserTestJwtAuthService

MODEL_AUTH_BACKEND = "django.contrib.auth.backends.ModelBackend"


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(ensure_csrf_cookie, name="dispatch")
class BrowserTestJwtLoginView(View):
    """
    Exchange a short-lived HS256 JWT signed with BROWSER_TESTS_JWT_SIGN_SECRET
    for a least-privilege Django session cookie + CSRF cookie.
    """

    http_method_names = ["post"]

    def post(self, request: HttpRequest) -> HttpResponse:
        try:
            user = BrowserTestJwtAuthService.authenticate_authorization_header(
                request.headers.get("Authorization", "")
            )
        except BrowserTestJwtAuthError as exc:
            return JsonResponse({"detail": exc.detail}, status=exc.status_code)

        auth.login(request, user, backend=MODEL_AUTH_BACKEND)

        return JsonResponse(
            {
                "id": user.pk,
                "username": user.username,
                "is_staff": user.is_staff,
                "is_approver": ApproverPermission.has_user_permission(user),
            },
            status=status.HTTP_200_OK,
        )
