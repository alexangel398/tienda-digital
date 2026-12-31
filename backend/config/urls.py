"""URL configuration for Tienda Digital."""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from config.views import healthcheck

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", healthcheck, name="health"),
    path("api/health/", healthcheck, name="api-health"),
    path("api/v1/auth/", include("cuentas.urls")),
    path("api/v1/onboarding/", include("onboarding.urls")),
    path("api/v1/negocio/", include("negocio.urls")),
]

if settings.API_DOCS_ACTIVAS:
    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
        path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    ]
