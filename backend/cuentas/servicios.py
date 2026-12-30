"""Lógica de negocio de cuentas (separada de las vistas para poder probarla y reutilizarla)."""

import logging

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core import signing
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from config.errores import ErrorDeNegocio

from .models import Invitacion, Usuario

logger = logging.getLogger(__name__)

SAL_VERIFICAR_EMAIL = "cuentas.verificar-email"
HORAS_VALIDEZ_TOKEN_EMAIL = 48


@transaction.atomic
def registrar_dueno(*, nombre, email, password, codigo=None):
    """Crea la cuenta de un dueño, todo en una transacción.

    Con REGISTRO_REQUIERE_INVITACION=True consume además una invitación válida.
    """
    invitacion = None
    if settings.REGISTRO_REQUIERE_INVITACION:
        codigo = (codigo or "").strip().upper()
        invitacion = Invitacion.objects.select_for_update().filter(codigo=codigo).first()
        if invitacion is None or invitacion.estado != Invitacion.Estado.DISPONIBLE:
            raise ErrorDeNegocio(
                "invitacion_invalida", "El código de invitación no es válido o ya fue usado."
            )

    duenos = Usuario.objects.filter(rol=Usuario.Rol.DUENO).count()
    if duenos >= settings.PILOTO_MAX_TIENDAS:
        raise ErrorDeNegocio(
            "cupo_piloto_completo",
            "El piloto alcanzó el máximo de tiendas.",
            status=403,
        )

    try:
        with transaction.atomic():
            usuario = Usuario.objects.create_user(email, password, nombre=nombre)
    except IntegrityError:
        # Dos registros simultáneos con el mismo email: gana el primero.
        raise serializers.ValidationError({"email": ["Ya existe una cuenta con ese email."]})

    if invitacion is not None:
        invitacion.usada_por = usuario
        invitacion.usada_en = timezone.now()
        invitacion.save(update_fields=["usada_por", "usada_en"])
    # Después del commit, para no mandar un mail de una cuenta que se deshizo.
    transaction.on_commit(lambda: _enviar_verificacion_sin_fallar(usuario))
    return usuario


def crear_token_verificacion(usuario):
    """Token firmado (sin tabla). Incluye el email: si cambia, el token deja de servir."""
    return signing.dumps({"uid": usuario.pk, "email": usuario.email}, salt=SAL_VERIFICAR_EMAIL)


def enviar_verificacion(usuario):
    token = crear_token_verificacion(usuario)
    enlace = f"{settings.FRONTEND_URL.rstrip('/')}/verificar-email?token={token}"
    send_mail(
        subject="Confirmá tu email en Tienda Digital",
        message=(
            f"Hola {usuario.nombre or ''}".strip()
            + ",\n\nPara confirmar tu email, abrí este enlace (vale 48 horas):\n"
            + f"{enlace}\n\nSi no creaste una cuenta, ignorá este mensaje."
        ),
        from_email=None,  # usa DEFAULT_FROM_EMAIL
        recipient_list=[usuario.email],
    )


def _enviar_verificacion_sin_fallar(usuario):
    """Si el mail falla, la cuenta igual existe: se puede pedir el reenvío."""
    try:
        enviar_verificacion(usuario)
    except Exception:
        logger.exception("No se pudo enviar el mail de verificación a usuario %s", usuario.pk)


def verificar_email(token):
    try:
        datos = signing.loads(
            token, salt=SAL_VERIFICAR_EMAIL, max_age=HORAS_VALIDEZ_TOKEN_EMAIL * 3600
        )
    except signing.BadSignature:  # incluye token vencido
        datos = None

    usuario = None
    if datos:
        usuario = Usuario.objects.filter(pk=datos.get("uid"), email=datos.get("email")).first()
    if usuario is None:
        raise ErrorDeNegocio("token_invalido", "El enlace no es válido o ya venció.")

    if not usuario.email_verificado:
        usuario.email_verificado = True
        usuario.save(update_fields=["email_verificado"])
    return usuario


def _validar_password_nueva(password, usuario, campo):
    try:
        validate_password(password, user=usuario)
    except DjangoValidationError as error:
        raise serializers.ValidationError({campo: list(error.messages)})


def cerrar_sesiones(usuario, excepto_jti=None):
    """Invalida los refresh tokens del usuario (menos, opcionalmente, el de la sesión actual)."""
    tokens = OutstandingToken.objects.filter(user=usuario)
    if excepto_jti:
        tokens = tokens.exclude(jti=excepto_jti)
    for token in tokens:
        BlacklistedToken.objects.get_or_create(token=token)


def crear_token_recuperacion(usuario):
    """Token de un solo uso: deja de servir apenas cambia la contraseña."""
    uid = urlsafe_base64_encode(force_bytes(usuario.pk))
    return f"{uid}.{default_token_generator.make_token(usuario)}"


def _enviar_recuperacion(usuario):
    enlace = (
        f"{settings.FRONTEND_URL.rstrip('/')}/restablecer-password"
        f"?token={crear_token_recuperacion(usuario)}"
    )
    send_mail(
        subject="Recuperá tu contraseña de Tienda Digital",
        message=(
            "Recibimos un pedido para cambiar tu contraseña. "
            "Usá este enlace (vale 1 hora y se puede usar una sola vez):\n"
            f"{enlace}\n\nSi no fuiste vos, ignorá este mensaje."
        ),
        from_email=None,
        recipient_list=[usuario.email],
    )


def solicitar_recuperacion(email):
    """Envía el enlace si la cuenta existe. No avisa si no existe (la respuesta es idéntica)."""
    usuario = Usuario.objects.filter(
        email__iexact=email, is_active=True, rol=Usuario.Rol.DUENO
    ).first()
    if usuario is None:
        return
    try:
        _enviar_recuperacion(usuario)
    except Exception:
        logger.exception("No se pudo enviar el mail de recuperación a usuario %s", usuario.pk)


def _usuario_desde_token_recuperacion(token):
    uid_b64, _, clave = token.partition(".")
    try:
        pk = int(urlsafe_base64_decode(uid_b64).decode())
    except (ValueError, TypeError, OverflowError):
        return None
    usuario = Usuario.objects.filter(pk=pk, is_active=True).first()
    if usuario is not None and default_token_generator.check_token(usuario, clave):
        return usuario
    return None


def restablecer_password(token, password):
    usuario = _usuario_desde_token_recuperacion(token)
    if usuario is None:
        raise ErrorDeNegocio("token_invalido", "El enlace no es válido o ya venció.")
    _validar_password_nueva(password, usuario, "password")
    usuario.set_password(password)
    usuario.save(update_fields=["password"])
    cerrar_sesiones(usuario)
    return usuario


def cambiar_password(usuario, password_actual, password_nueva, jti_actual=None):
    if not usuario.check_password(password_actual):
        raise serializers.ValidationError(
            {"password_actual": ["La contraseña actual no es correcta."]}
        )
    _validar_password_nueva(password_nueva, usuario, "password_nueva")
    usuario.set_password(password_nueva)
    usuario.save(update_fields=["password"])
    cerrar_sesiones(usuario, excepto_jti=jti_actual)
    return usuario
