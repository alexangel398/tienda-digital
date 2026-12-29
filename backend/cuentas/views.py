from django.conf import settings
from rest_framework import exceptions, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .permisos import EsDuenoAutenticado
from .serializers import (
    LoginSerializer,
    RegistroSerializer,
    TokenSerializer,
    UsuarioSerializer,
)
from .servicios import enviar_verificacion, registrar_dueno, verificar_email

COOKIE_REFRESH = "refresh_token"
RUTA_COOKIE = "/api/v1/auth/"


def _poner_cookie_refresh(respuesta, refresh):
    respuesta.set_cookie(
        COOKIE_REFRESH,
        str(refresh),
        max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()),
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        path=RUTA_COOKIE,
    )


def _borrar_cookie_refresh(respuesta):
    respuesta.delete_cookie(COOKIE_REFRESH, path=RUTA_COOKIE, samesite="Lax")


class RegistroView(APIView):
    """Alta de la cuenta del dueño (no crea el negocio). La invitación es opcional."""

    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "registro"

    def post(self, request):
        serializer = RegistroSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        usuario = registrar_dueno(
            nombre=datos["nombre"],
            email=datos["email"],
            password=datos["password"],
            codigo=datos.get("codigo_invitacion"),
        )
        return Response(UsuarioSerializer(usuario).data, status=status.HTTP_201_CREATED)


class VerificarEmailView(APIView):
    """Confirma el email con el token del enlace. Es idempotente."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = TokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        verificar_email(serializer.validated_data["token"])
        return Response({"email_verificado": True})


class ReenviarVerificacionView(APIView):
    """Reenvía el mail de verificación (máximo 1 por minuto)."""

    permission_classes = [EsDuenoAutenticado]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "reenviar_verificacion"

    def post(self, request):
        if not request.user.email_verificado:
            enviar_verificacion(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class LoginView(APIView):
    """Login del dueño. El access va en el cuerpo; el refresh, en cookie HttpOnly."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        usuario = serializer.validated_data["usuario"]

        refresh = RefreshToken.for_user(usuario)
        respuesta = Response(
            {
                "access": str(refresh.access_token),
                "usuario": UsuarioSerializer(usuario).data,
            }
        )
        _poner_cookie_refresh(respuesta, refresh)
        return respuesta


class RefreshView(APIView):
    """Renueva el access leyendo el refresh de la cookie (y lo rota)."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.COOKIES.get(COOKIE_REFRESH)
        if not token:
            raise exceptions.AuthenticationFailed("Sesión vencida.")

        serializer = TokenRefreshSerializer(data={"refresh": token})
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as error:
            raise InvalidToken(error.args[0])

        respuesta = Response({"access": serializer.validated_data["access"]})
        nuevo_refresh = serializer.validated_data.get("refresh")
        if nuevo_refresh:
            _poner_cookie_refresh(respuesta, nuevo_refresh)
        return respuesta


class LogoutView(APIView):
    """Invalida el refresh y borra la cookie. Es idempotente: siempre responde 204."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.COOKIES.get(COOKIE_REFRESH)
        if token:
            try:
                RefreshToken(token).blacklist()
            except TokenError:
                pass  # ya vencido o invalidado: no hay nada más que hacer
        respuesta = Response(status=status.HTTP_204_NO_CONTENT)
        _borrar_cookie_refresh(respuesta)
        return respuesta


class YoView(APIView):
    """Datos del usuario autenticado (dueño o superadmin)."""

    def get(self, request):
        return Response(UsuarioSerializer(request.user).data)
