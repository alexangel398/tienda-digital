from django.conf import settings
from django.core.cache import cache
from rest_framework import exceptions, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import BaseThrottle, ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from config.errores import ErrorDeNegocio

from .permisos import EsDuenoAutenticado
from .serializers import (
    CambiarPasswordSerializer,
    LoginSerializer,
    RecuperarPasswordSerializer,
    RegistroSerializer,
    RestablecerPasswordSerializer,
    TokenSerializer,
    UsuarioSerializer,
)
from .servicios import (
    cambiar_password,
    enviar_verificacion,
    registrar_dueno,
    restablecer_password,
    solicitar_recuperacion,
    verificar_email,
)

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


def _claves_intentos_login(request):
    """Contadores de intentos fallidos: [por IP, por email]."""
    ip = BaseThrottle().get_ident(request)
    email = ""
    if hasattr(request.data, "get"):
        email = str(request.data.get("email") or "").strip().lower()
    return [f"login-fallos:ip:{ip}", f"login-fallos:email:{email}"]


def _sumar_intento_fallido(clave):
    # add() fija la ventana en el primer fallo; los siguientes no la extienden.
    cache.add(clave, 0, timeout=settings.LOGIN_BLOQUEO_SEGUNDOS)
    try:
        cache.incr(clave)
    except ValueError:
        cache.set(clave, 1, timeout=settings.LOGIN_BLOQUEO_SEGUNDOS)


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
        claves = _claves_intentos_login(request)
        if any(cache.get(clave, 0) >= settings.LOGIN_MAX_INTENTOS for clave in claves):
            raise ErrorDeNegocio(
                "demasiadas_solicitudes",
                "Demasiados intentos fallidos. Probá de nuevo en unos minutos.",
                status=429,
            )

        serializer = LoginSerializer(data=request.data, context={"request": request})
        try:
            serializer.is_valid(raise_exception=True)
        except exceptions.AuthenticationFailed:
            for clave in claves:
                _sumar_intento_fallido(clave)
            raise
        cache.delete(claves[1])  # entró bien: se borra el contador de ese email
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


class RecuperarPasswordView(APIView):
    """Pide el enlace de recuperación. Responde igual exista o no el email."""

    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "recuperar_password"

    def post(self, request):
        serializer = RecuperarPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        solicitar_recuperacion(serializer.validated_data["email"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class RestablecerPasswordView(APIView):
    """Cambia la contraseña con el token del mail y cierra todas las sesiones."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RestablecerPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        restablecer_password(datos["token"], datos["password"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class CambiarPasswordView(APIView):
    """Cambia la contraseña conociendo la actual. Cierra las demás sesiones, no esta."""

    permission_classes = [EsDuenoAutenticado]

    def post(self, request):
        serializer = CambiarPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data

        jti_actual = None
        token = request.COOKIES.get(COOKIE_REFRESH)
        if token:
            try:
                jti_actual = RefreshToken(token)["jti"]
            except TokenError:
                pass

        cambiar_password(
            request.user, datos["password_actual"], datos["password_nueva"], jti_actual
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class YoView(APIView):
    """Datos del usuario autenticado (dueño o superadmin)."""

    def get(self, request):
        return Response(UsuarioSerializer(request.user).data)
