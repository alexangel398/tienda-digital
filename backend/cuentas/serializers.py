from django.contrib.auth import authenticate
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
