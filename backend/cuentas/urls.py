from django.urls import path

from . import views

urlpatterns = [
    path("registro/", views.RegistroView.as_view(), name="auth-registro"),
    path("login/", views.LoginView.as_view(), name="auth-login"),
    path("refresh/", views.RefreshView.as_view(), name="auth-refresh"),
    path("logout/", views.LogoutView.as_view(), name="auth-logout"),
    path("yo/", views.YoView.as_view(), name="auth-yo"),
    path(
        "recuperar-password/",
        views.RecuperarPasswordView.as_view(),
        name="auth-recuperar-password",
    ),
    path(
        "restablecer-password/",
        views.RestablecerPasswordView.as_view(),
        name="auth-restablecer-password",
    ),
    path(
        "cambiar-password/",
        views.CambiarPasswordView.as_view(),
        name="auth-cambiar-password",
    ),
    path("verificar-email/", views.VerificarEmailView.as_view(), name="auth-verificar-email"),
    path(
        "reenviar-verificacion/",
        views.ReenviarVerificacionView.as_view(),
        name="auth-reenviar-verificacion",
    ),
]
