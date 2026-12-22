"""URL configuration for Tienda Digital."""

from django.contrib import admin
from django.urls import path

from config.views import healthcheck

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", healthcheck, name="health"),
    path("api/health/", healthcheck, name="api-health"),
]
