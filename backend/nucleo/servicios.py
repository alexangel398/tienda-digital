"""Lógica de negocio del núcleo multi-tenant (alta de tiendas y estado del onboarding)."""

import re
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


def normalizar_whatsapp(valor):
    """Quita espacios y guiones y exige formato internacional (+5491112345678)."""
    limpio = re.sub(r"[\s-]", "", valor or "")
    if not re.fullmatch(r"\+[1-9]\d{7,14}", limpio):
        raise ValidationError("Usá el formato internacional, por ejemplo +5491112345678.")
    return limpio


def motivo_subdominio_no_disponible(subdominio, excluir_negocio=None):
    """Devuelve None si está libre; si no, el motivo: 'formato', 'reservado' o 'en_uso'.

    `excluir_negocio` ignora a esa tienda (para que pueda conservar su propio subdominio).
    """
    subdominio = (subdominio or "").strip().lower()
    try:
        validar_formato_subdominio(subdominio)
    except ValidationError:
        return "formato"
    try:
        validar_subdominio_no_reservado(subdominio)
    except ValidationError:
        return "reservado"
    en_uso = Negocio.objects.filter(subdominio=subdominio)
    if excluir_negocio is not None:
        en_uso = en_uso.exclude(pk=excluir_negocio.pk)
    if en_uso.exists():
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


CAMPOS_EDITABLES = ("nombre", "rubro", "whatsapp", "instagram", "minimo_compra", "subdominio")
DIAS_CONSERVACION_BAJA = 30


def _bloquear(negocio):
    return Negocio.objects.select_for_update().get(pk=negocio.pk)


@transaction.atomic
def actualizar_negocio(negocio, datos):
    """Edita los datos de la tienda. Devuelve (negocio, advertencia o None)."""
    negocio = _bloquear(negocio)
    if negocio.estado_cuenta == Negocio.EstadoCuenta.DADA_DE_BAJA:
        raise ErrorDeNegocio("negocio_dado_de_baja", "La tienda está dada de baja.", status=409)

    advertencia = None
    nuevo = datos.get("subdominio")
    if nuevo is not None:
        nuevo = nuevo.strip().lower()
        if nuevo != negocio.subdominio:
            motivo = motivo_subdominio_no_disponible(nuevo, excluir_negocio=negocio)
            if motivo:
                raise _error_subdominio(motivo)
            advertencia = (
                "Cambiaste el subdominio: el enlace anterior de tu tienda dejó de funcionar."
            )
        datos = {**datos, "subdominio": nuevo}

    for campo in CAMPOS_EDITABLES:
        if campo in datos:
            setattr(negocio, campo, datos[campo])
    try:
        with transaction.atomic():
            negocio.save()
    except IntegrityError:
        raise _error_subdominio("en_uso")
    return negocio, advertencia


@transaction.atomic
def publicar_negocio(usuario, negocio):
    """Pasa la tienda de borrador a publicada si cumple los requisitos."""
    negocio = _bloquear(negocio)
    if negocio.estado_cuenta != Negocio.EstadoCuenta.BORRADOR:
        raise ErrorDeNegocio(
            "estado_invalido",
            "Solo se puede publicar una tienda en borrador.",
            status=409,
        )
    if not usuario.email_verificado:
        raise ErrorDeNegocio(
            "email_no_verificado", "Verificá tu email antes de publicar.", status=403
        )
    faltantes = [c for c in ("nombre", "rubro", "whatsapp") if not getattr(negocio, c)]
    if faltantes:
        raise ErrorDeNegocio(
            "datos_incompletos",
            "Completá los datos de la tienda antes de publicar.",
            detalles={c: ["Este dato es obligatorio para publicar."] for c in faltantes},
        )
    # TODO G10 / G06: exigir estilo elegido y al menos 1 producto activo.
    negocio.estado_cuenta = Negocio.EstadoCuenta.PUBLICADA
    negocio.save(update_fields=["estado_cuenta", "actualizado"])
    return negocio


@transaction.atomic
def pasar_a_borrador(negocio):
    """Oculta la tienda pública sin borrar datos."""
    negocio = _bloquear(negocio)
    if negocio.estado_cuenta != Negocio.EstadoCuenta.PUBLICADA:
        raise ErrorDeNegocio(
            "estado_invalido",
            "Solo se puede pasar a borrador una tienda publicada.",
            status=409,
        )
    negocio.estado_cuenta = Negocio.EstadoCuenta.BORRADOR
    negocio.save(update_fields=["estado_cuenta", "actualizado"])
    return negocio


@transaction.atomic
def dar_de_baja(negocio, confirmacion):
    """Da de baja la tienda; los datos se conservan 30 días."""
    negocio = _bloquear(negocio)
    if negocio.estado_cuenta == Negocio.EstadoCuenta.DADA_DE_BAJA:
        raise ErrorDeNegocio(
            "estado_invalido", "La tienda ya está dada de baja.", status=409
        )
    if (confirmacion or "").strip() != negocio.nombre:
        raise ErrorDeNegocio(
            "confirmacion_incorrecta",
            "Escribí el nombre exacto de la tienda para confirmar.",
            detalles={"confirmacion": ["No coincide con el nombre de la tienda."]},
        )
    negocio.estado_cuenta = Negocio.EstadoCuenta.DADA_DE_BAJA
    negocio.fecha_baja = timezone.now()
    negocio.save(update_fields=["estado_cuenta", "fecha_baja", "actualizado"])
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
