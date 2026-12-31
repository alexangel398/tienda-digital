from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models

SUBDOMINIOS_RESERVADOS = {
    "www", "api", "admin", "app", "mail", "static", "media",
    "panel", "superadmin", "staging", "dev", "soporte",
}

validar_formato_subdominio = RegexValidator(
    regex=r"^[a-z0-9](?:[a-z0-9-]{1,28})[a-z0-9]$",
    message="Usá de 3 a 30 caracteres: minúsculas, números y guiones, sin guion al inicio ni al final.",
)


def validar_subdominio_no_reservado(valor):
    if valor in SUBDOMINIOS_RESERVADOS:
        raise ValidationError("Ese subdominio está reservado.")


class Negocio(models.Model):
    class EstadoCuenta(models.TextChoices):
        BORRADOR = "borrador", "Borrador"
        PUBLICADA = "publicada", "Publicada"
        SUSPENDIDA = "suspendida", "Suspendida"
        DADA_DE_BAJA = "dada_de_baja", "Dada de baja"

    class EstadoSuscripcion(models.TextChoices):
        PRUEBA = "prueba", "Prueba"
        ACTIVA = "activa", "Activa"
        VENCIDA = "vencida", "Vencida"
        GRACIA = "gracia", "Gracia"
        CANCELADA = "cancelada", "Cancelada"

    nombre = models.CharField(max_length=120)
    subdominio = models.CharField(
        max_length=30,
        unique=True,
        validators=[validar_formato_subdominio, validar_subdominio_no_reservado],
    )
    rubro = models.CharField(max_length=40, blank=True)
    whatsapp = models.CharField(max_length=20, blank=True)
    instagram = models.CharField(max_length=60, blank=True)
    minimo_compra = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    estado_cuenta = models.CharField(
        max_length=20, choices=EstadoCuenta.choices, default=EstadoCuenta.BORRADOR
    )
    estado_suscripcion = models.CharField(
        max_length=20, choices=EstadoSuscripcion.choices, default=EstadoSuscripcion.PRUEBA
    )
    dias_prueba = models.PositiveIntegerField(default=20)
    fecha_vencimiento_prueba = models.DateTimeField(null=True, blank=True)
    fecha_baja = models.DateTimeField(null=True, blank=True)

    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.subdominio})"

    def save(self, *args, **kwargs):
        self.subdominio = self.subdominio.lower()
        super().save(*args, **kwargs)


class TiendaQuerySet(models.QuerySet):
    def de_tienda(self, negocio):
        """Filtra por tienda. Exige un negocio, para no devolver datos de todas."""
        if negocio is None:
            raise ValueError("de_tienda() requiere un negocio.")
        return self.filter(negocio=negocio)


class ModeloDeTienda(models.Model):
    """Base de toda tabla que pertenece a una tienda."""

    negocio = models.ForeignKey(Negocio, on_delete=models.CASCADE, related_name="+")

    objects = TiendaQuerySet.as_manager()

    class Meta:
        abstract = True
