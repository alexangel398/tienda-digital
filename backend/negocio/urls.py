from django.urls import path

from . import views

urlpatterns = [
    path("", views.NegocioView.as_view(), name="negocio"),
    path("publicar/", views.PublicarView.as_view(), name="negocio-publicar"),
    path(
        "pasar-a-borrador/",
        views.PasarABorradorView.as_view(),
        name="negocio-pasar-a-borrador",
    ),
    path("dar-de-baja/", views.DarDeBajaView.as_view(), name="negocio-dar-de-baja"),
]
