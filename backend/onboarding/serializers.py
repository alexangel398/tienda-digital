import re

from rest_framework import serializers

from nucleo.models import Negocio
from nucleo.servicios import RUBROS


class CrearNegocioSerializer(serializers.Serializer):
    nombre = serializers.CharField(max_length=120)
    # El formato, los reservados y la disponibilidad los valida el servicio.
    subdominio = serializers.CharField()
    rubro = serializers.ChoiceField(choices=RUBROS)
    whatsapp = serializers.CharField()

    def validate_whatsapp(self, valor):
        limpio = re.sub(r"[\s-]", "", valor)
        if not re.fullmatch(r"\+[1-9]\d{7,14}", limpio):
            raise serializers.ValidationError(
                "Usá el formato internacional, por ejemplo +5491112345678."
            )
        return limpio


class NegocioCreadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Negocio
        fields = (
            "id",
            "nombre",
            "subdominio",
            "estado_cuenta",
            "estado_suscripcion",
            "dias_prueba",
            "fecha_vencimiento_prueba",
        )


# --- Solo para documentar las respuestas en /api/docs/ ---


class SubdominioDisponibleSerializer(serializers.Serializer):
    disponible = serializers.BooleanField()
    motivo = serializers.ChoiceField(
        choices=["formato", "reservado", "en_uso"],
        required=False,
        help_text="Solo viene si `disponible` es false.",
    )


class PasosOnboardingSerializer(serializers.Serializer):
    cuenta = serializers.BooleanField()
    negocio = serializers.BooleanField()
    plantilla = serializers.BooleanField()
    primer_producto = serializers.BooleanField()
    email_verificado = serializers.BooleanField()


class EstadoOnboardingSerializer(serializers.Serializer):
    pasos = PasosOnboardingSerializer()
    puede_publicar = serializers.BooleanField()
