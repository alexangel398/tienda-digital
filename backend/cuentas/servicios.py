"""Lógica de negocio de cuentas (separada de las vistas para poder probarla y reutilizarla)."""

import logging

from django.conf import settings
from django.core import signing
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import serializers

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
