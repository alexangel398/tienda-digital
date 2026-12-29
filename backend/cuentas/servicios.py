"""Lógica de negocio de cuentas (separada de las vistas para poder probarla y reutilizarla)."""

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import serializers

from config.errores import ErrorDeNegocio

from .models import Invitacion, Usuario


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
    return usuario
