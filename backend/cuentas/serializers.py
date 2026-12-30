from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import exceptions, serializers

from nucleo.models import Negocio

from .models import Usuario


class NegocioResumenSerializer(serializers.ModelSerializer):
    class Meta:
        model = Negocio
        fields = ("id", "nombre", "subdominio", "estado_cuenta", "estado_suscripcion")


class UsuarioSerializer(serializers.ModelSerializer):
    negocio = NegocioResumenSerializer(read_only=True)

    class Meta:
        model = Usuario
        fields = ("id", "nombre", "email", "rol", "email_verificado", "negocio")


class RegistroSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    # Solo se exige (en el servicio) si REGISTRO_REQUIERE_INVITACION está activo.
    codigo_invitacion = serializers.CharField(max_length=20, required=False, allow_blank=True)
    acepta_terminos = serializers.BooleanField()

    def validate_email(self, valor):
        valor = valor.lower()
        if Usuario.objects.filter(email__iexact=valor).exists():
            raise serializers.ValidationError("Ya existe una cuenta con ese email.")
        return valor

    def validate_acepta_terminos(self, valor):
        if not valor:
            raise serializers.ValidationError("Tenés que aceptar los términos y condiciones.")
        return valor

    def validate(self, datos):
        usuario_temporal = Usuario(email=datos["email"], nombre=datos["nombre"])
        try:
            validate_password(datos["password"], user=usuario_temporal)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": list(error.messages)})
        return datos


class TokenSerializer(serializers.Serializer):
    token = serializers.CharField()


class RecuperarPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()


class RestablecerPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class CambiarPasswordSerializer(serializers.Serializer):
    password_actual = serializers.CharField(write_only=True, trim_whitespace=False)
    password_nueva = serializers.CharField(write_only=True, trim_whitespace=False)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, datos):
        usuario = authenticate(
            request=self.context.get("request"),
            email=datos["email"].lower(),
            password=datos["password"],
        )
        # Mismo mensaje para email inexistente, clave incorrecta, cuenta inactiva
        # o superadmin (que entra por otro acceso): no revelamos qué falló.
        if usuario is None or usuario.rol != Usuario.Rol.DUENO:
            raise exceptions.AuthenticationFailed("Email o contraseña incorrectos.")
        datos["usuario"] = usuario
        return datos
