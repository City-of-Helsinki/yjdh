from django.urls import include, path, re_path

from kesaseteli.auth.adfs_views import (
    KesaseteliOAuth2LoginView,
    KesaseteliOAuth2LogoutView,
)
from shared.azure_adfs.views import HelsinkiOAuth2CallbackView

app_name = "django_auth_adfs"

urlpatterns = [
    re_path(
        r"^callback/?$",
        HelsinkiOAuth2CallbackView.as_view(),
        name="callback",
    ),
    re_path(
        r"^login/?$",
        KesaseteliOAuth2LoginView.as_view(),
        name="login",
    ),
    re_path(
        r"^logout/?$",
        KesaseteliOAuth2LogoutView.as_view(),
        name="logout",
    ),
    path("", include("django_auth_adfs.urls")),
]
