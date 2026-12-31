from django.urls import path

from . import views

urlpatterns = [
    path(
        "subdominio-disponible/",
        views.SubdominioDisponibleView.as_view(),
        name="onboarding-subdominio-disponible",
    ),
    path("negocio/", views.CrearNegocioView.as_view(), name="onboarding-negocio"),
    path("estado/", views.EstadoOnboardingView.as_view(), name="onboarding-estado"),
]
