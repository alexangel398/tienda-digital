from rest_framework import serializers

from nucleo.models import Negocio
from nucleo.servicios import RUBROS, normalizar_whatsapp


class NegocioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Negocio
        fields = (
            "id",
            "nombre",
            "subdominio",
            "rubro",
            "whatsapp",
            "instagram",
            "minimo_compra",
            "estado_cuenta",
            "estado_suscripcion",
            "dias_prueba",
            "fecha_vencimiento_prueba",
            "fecha_baja",
        )
        read_only_fields = fields


class ActualizarNegocioSerializer(serializers.Serializer):
    """Edición parcial: solo se cambia lo que viene en el pedido."""

    nombre = serializers.CharField(max_length=120)
    # Formato, reservados y disponibilidad los valida el servicio.
    subdominio = serializers.CharField()
    rubro = serializers.ChoiceField(choices=RUBROS)
    whatsapp = serializers.CharField()
    instagram = serializers.CharField(max_length=60, allow_blank=True)
    minimo_compra = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0)

    def validate_whatsapp(self, valor):
        return normalizar_whatsapp(valor)


class DarDeBajaSerializer(serializers.Serializer):
    confirmacion = serializers.CharField()


# --- Solo para documentar la respuesta en /api/docs/ ---


class NegocioActualizadoSerializer(NegocioSerializer):
    advertencia = serializers.CharField(
        allow_null=True,
        help_text="Viene con texto solo si cambió el subdominio; si no, es null.",
    )

    class Meta(NegocioSerializer.Meta):
        fields = NegocioSerializer.Meta.fields + ("advertencia",)
        read_only_fields = fields
