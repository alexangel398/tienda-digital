"""Lógica de negocio del núcleo multi-tenant (alta de tiendas y estado del onboarding)."""

from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from config.errores import ErrorDeNegocio

from .models import Negocio, validar_formato_subdominio, validar_subdominio_no_reservado

RUBROS = (
    ("indumentaria_femenina", "Indumentaria femenina"),
    ("indumentaria_masculina", "Indumentaria masculina"),
    ("indumentaria_infantil", "Indumentaria infantil"),
    ("indumentaria_mixta", "Indumentaria mixta"),
    ("calzado", "Calzado"),
    ("accesorios", "Accesorios"),
    ("otro", "Otro"),
)

MENSAJES_SUBDOMINIO = {
    "formato": "Usá de 3 a 30 caracteres: minúsculas, números y guiones, sin guion al inicio ni al final.",
    "reservado": "Ese subdominio está reservado.",
    "en_uso": "Ese subdominio ya está en uso.",
}


def motivo_subdominio_no_disponible(subdominio):
    """Devuelve None si está libre; si no, el motivo: 'formato', 'reservado' o 'en_uso'."""
    subdominio = (subdominio or "").strip().lower()
    try:
        validar_formato_subdominio(subdominio)
    except ValidationError:
        return "formato"
    try:
        validar_subdominio_no_reservado(subdominio)
    except ValidationError:
        return "reservado"
    if Negocio.objects.filter(subdominio=subdominio).exists():
        return "en_uso"
    return None


def _error_subdominio(motivo):
    return ErrorDeNegocio(
        "subdominio_no_disponible",
        "Ese subdominio no está disponible.",
        detalles={"subdominio": [MENSAJES_SUBDOMINIO[motivo]]},
    )


@transaction.atomic
def crear_negocio(usuario, *, nombre, subdominio, rubro, whatsapp):
    """Crea la tienda del dueño y empieza su período de prueba."""
    # Bloquea al usuario para que dos pedidos simultáneos no creen dos tiendas.
    original = usuario
    usuario = type(usuario).objects.select_for_update().get(pk=usuario.pk)
    if usuario.negocio_id is not None:
        raise ErrorDeNegocio("negocio_ya_existe", "Ya creaste tu tienda.", status=409)

    subdominio = subdominio.strip().lower()
    motivo = motivo_subdominio_no_disponible(subdominio)
    if motivo:
        raise _error_subdominio(motivo)

    dias = settings.DIAS_PRUEBA_DEFAULT
    try:
        with transaction.atomic():
            negocio = Negocio.objects.create(
                nombre=nombre,
                subdominio=subdominio,
                rubro=rubro,
                whatsapp=whatsapp,
                dias_prueba=dias,
                fecha_vencimiento_prueba=timezone.now() + timedelta(days=dias),
            )
    except IntegrityError:
        # Otro dueño se quedó con el subdominio justo en este momento.
        raise _error_subdominio("en_uso")

    usuario.negocio = negocio
    usuario.save(update_fields=["negocio"])
    # Deja al día el objeto que recibió quien llamó (no solo la copia bloqueada).
    original.negocio = negocio
    return negocio


def estado_onboarding(usuario):
    """Checklist para reanudar el asistente y saber si ya se puede publicar.

    `plantilla` y `primer_producto` quedan en False hasta que existan G10 (diseño)
    y G06 (productos); entonces se conectan acá.
    """
    pasos = {
        "cuenta": True,
        "negocio": usuario.negocio_id is not None,
        "plantilla": False,
        "primer_producto": False,
        "email_verificado": usuario.email_verificado,
    }
    return {"pasos": pasos, "puede_publicar": all(pasos.values())}
