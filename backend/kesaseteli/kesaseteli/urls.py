from django.conf import settings
from django.contrib import admin
from django.urls import include, path, reverse_lazy
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView
from rest_framework import routers

from applications.api.employer_summer_voucher_reporting_views import (
    AnonymousEmployerSummerVoucherReportingExportView,
    EmployerSummerVoucherReportingExportView,
)
from applications.api.handler_excel_views import (
    EmployerApplicationExcelDownloadView,
    EmployerApplicationExcelExportView,
    YouthApplicationExcelExportViewSet,
)
from applications.api.talpa_views import TalpaExportView, TalpaWebhookView
from applications.api.v1 import views as application_views
from applications.api.v1.dashboard_views import DashboardStatsView
from applications.api.youth_application_views import (
    AnonymousYouthApplicationExportView,
    YouthApplicationExportView,
)
from applications.views import EmployerExcelDownloadPageView
from common.openapi_views import KesaseteliRedocView, KesaseteliSwaggerView
from common.views import healthz, readiness
from companies.api.v1.views import GetCompanyView, OfficeViewSet
from handler_notes.api.v1.views import NoteViewSet, TemplateViewSet
from kesaseteli.auth.browser_test_jwt.services import BrowserTestJwtAuthService
from kesaseteli.auth.browser_test_jwt.views import BrowserTestJwtLoginView
from kesaseteli.auth.oidc_views import KesaseteliUserInfoView
from shared.suomi_fi.views import (
    HelsinkiSaml2LogoutServiceView,
    HelsinkiSaml2LogoutView,
    SuomiFiAssertionConsumerServiceView,
    SuomiFiMetadataView,
)
from users.api.v1.views import CurrentUserView

router = routers.DefaultRouter()
router.register(r"employerapplications", application_views.EmployerApplicationViewSet)
router.register(r"youthapplications", application_views.YouthApplicationViewSet)
router.register(
    r"employersummervouchers", application_views.EmployerSummerVoucherViewSet
)
router.register(r"handlernotes", NoteViewSet, basename="handlernotes")
router.register(r"templates", TemplateViewSet, basename="templates")

urlpatterns = [
    path("v1/", include((router.urls, "v1"), namespace="v1")),
    path("v1/company/", GetCompanyView.as_view(), name="company"),
    path(
        "v1/company/<str:business_id>/offices/",
        OfficeViewSet.as_view(),
        name="company-offices",
    ),
    path(
        "v1/company/<str:company_id>/office/",
        OfficeViewSet.as_view(),
        name="company-office",
    ),
    path("v1/schools/", application_views.SchoolListView.as_view(), name="school-list"),
    path(
        "v1/target_groups/",
        application_views.TargetGroupListView.as_view(),
        name="target-group-list",
    ),
    path(
        "v1/job_types/",
        application_views.JobTypeListView.as_view(),
        name="job-type-list",
    ),
    path(
        "v1/summer_voucher_configuration/",
        application_views.SummerVoucherConfigurationViewSet.as_view(),
        name="summer-voucher-configuration",
    ),
    path("v1/dashboard/stats/", DashboardStatsView.as_view(), name="dashboard-stats"),
    path("v1/users/me/", CurrentUserView.as_view(), name="users-me"),
    path("oidc/userinfo/", KesaseteliUserInfoView.as_view(), name="oidc_userinfo"),
    path("oidc/", include("shared.oidc.urls")),
    path("oauth2/", include("kesaseteli.auth.adfs_urls")),
    path(
        "excel-download/",
        EmployerExcelDownloadPageView.as_view(),
        name="excel-download",
    ),
    path(
        "excel-download/employer-applications/",
        EmployerApplicationExcelDownloadView.as_view(),
        name="employer-excel-download",
    ),
    path(
        "excel-download/employer-applications/<str:export_kind>/<str:columns>/",
        EmployerApplicationExcelExportView.as_view(),
        name="employer-excel-export",
    ),
    path(
        "excel-download/confirmed-youth-applications/",
        YouthApplicationExcelExportViewSet.as_view({"get": "list"}),
        name="youth-excel-download",
    ),
    path(
        "logout/",
        RedirectView.as_view(
            url=reverse_lazy("django_auth_adfs:logout"), query_string=True
        ),
        name="logout",
    ),
    path("openapi/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api_docs/swagger/",
        KesaseteliSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api_docs/redoc/",
        KesaseteliRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
    path("v1/talpa/export/", TalpaExportView.as_view(), name="talpa-export"),
    path("v1/talpa/webhook/", TalpaWebhookView.as_view(), name="talpa-webhook"),
    path(
        "v1/reporting/employer-summer-vouchers/",
        EmployerSummerVoucherReportingExportView.as_view(),
        name="reporting-employer-summer-vouchers",
    ),
    path(
        "v1/reporting/employer-summer-vouchers/anonymous/",
        AnonymousEmployerSummerVoucherReportingExportView.as_view(),
        name="anonymous-reporting-employer-summer-vouchers",
    ),
    path(
        "v1/reporting/youth-applications/",
        YouthApplicationExportView.as_view(),
        name="reporting-youth-applications",
    ),
    path(
        "v1/reporting/youth-applications/anonymous/",
        AnonymousYouthApplicationExportView.as_view(),
        name="anonymous-reporting-youth-applications",
    ),
]

if settings.NEXT_PUBLIC_ENABLE_SUOMIFI:
    urlpatterns.append(
        path(
            "saml2/acs/",
            SuomiFiAssertionConsumerServiceView.as_view(),
            name="saml2_acs",
        )
    )
    urlpatterns.append(
        path(
            "saml2/metadata/",
            SuomiFiMetadataView.as_view(),
            name="saml2_metadata",
        )
    )
    urlpatterns.append(
        path(
            "saml2/logout/",
            HelsinkiSaml2LogoutView.as_view(),
            name="saml2_logout",
        )
    )

    urlpatterns.append(
        path(
            "saml2/ls/",
            HelsinkiSaml2LogoutServiceView.as_view(),
            name="saml2_ls",
        )
    )
    urlpatterns.append(
        path(
            "saml2/ls/post/",
            HelsinkiSaml2LogoutServiceView.as_view(),
            name="saml2_ls_post",
        )
    )
    urlpatterns.append(path("saml2/", include("djangosaml2.urls")))


if settings.ENABLE_ADMIN:
    urlpatterns.append(path("admin/", admin.site.urls))

if BrowserTestJwtAuthService.is_enabled():
    urlpatterns.append(
        path(
            "test-auth/jwt-login/",
            BrowserTestJwtLoginView.as_view(),
            name="browser-test-jwt-login",
        )
    )


#
# Kubernetes liveness & readiness probes
#
urlpatterns += [
    path("healthz", healthz, name="healthz"),
    path("readiness", readiness, name="readiness"),
]
