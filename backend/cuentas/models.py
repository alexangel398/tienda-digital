import secrets
from datetime import timedelta

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _crear(self, email, password, **extra):
        if not email:
            raise ValueError("El email es obligatorio.")
        usuario = self.model(email=self.normalize_email(email).lower(), **extra)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._crear(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("rol", Usuario.Rol.SUPERADMIN)
        return self._crear(email, password, **extra)


class Usuario(AbstractUser):
    class Rol(models.TextChoices):
        DUENO = "dueno", "Dueño"
        SUPERADMIN = "superadmin", "Superadmin"

    username = None
    email = models.EmailField(unique=True)
    nombre = models.CharField(max_length=120, blank=True)
    rol = models.CharField(max_length=20, choices=Rol.choices, default=Rol.DUENO)
    negocio = models.ForeignKey(
        "nucleo.Negocio",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="usuarios",
    )
    email_verificado = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UsuarioManager()

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        self.email = self.email.lower()
        super().save(*args, **kwargs)


DIAS_VENCIMIENTO_INVITACION = 14
# Sin 0/O ni 1/I para evitar errores al dictar o copiar el código.
_ALFABETO_CODIGO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generar_codigo_invitacion():
    def bloque():
        return "".join(secrets.choice(_ALFABETO_CODIGO) for _ in range(4))

    return f"TD-{bloque()}-{bloque()}"


def vencimiento_por_defecto():
    return timezone.now() + timedelta(days=DIAS_VENCIMIENTO_INVITACION)


class Invitacion(models.Model):
    """Código de un solo uso para registrarse durante el piloto."""

    class Estado(models.TextChoices):
        DISPONIBLE = "disponible", "Disponible"
        USADA = "usada", "Usada"
        VENCIDA = "vencida", "Vencida"
        REVOCADA = "revocada", "Revocada"

    codigo = models.CharField(
        max_length=20, unique=True, default=generar_codigo_invitacion, editable=False
    )
    email = models.EmailField(blank=True, help_text="Opcional: a quién se le envió.")
    vence = models.DateTimeField(default=vencimiento_por_defecto)
    revocada = models.BooleanField(default=False)
    usada_por = models.OneToOneField(
        Usuario,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="invitacion_usada",
    )
    usada_en = models.DateTimeField(null=True, blank=True)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creada"]
        verbose_name = "invitación"
        verbose_name_plural = "invitaciones"

    def __str__(self):
        return self.codigo

    @property
    def estado(self):
        if self.usada_en is not None:
            return self.Estado.USADA
        if self.revocada:
            return self.Estado.REVOCADA
        if self.vence <= timezone.now():
            return self.Estado.VENCIDA
        return self.Estado.DISPONIBLE
