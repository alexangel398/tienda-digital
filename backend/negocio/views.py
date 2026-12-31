from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from cuentas.permisos import EsDueno
from cuentas.serializers import ErrorSerializer
from nucleo.servicios import (
    actualizar_negocio,
    dar_de_baja,
    pasar_a_borrador,
    publicar_negocio,
)

from .serializers import (
    ActualizarNegocioSerializer,
    DarDeBajaSerializer,
    NegocioActualizadoSerializer,
    NegocioSerializer,
)

TAG = ["Negocio"]
ERRORES = {401: ErrorSerializer, 403: ErrorSerializer}


class NegocioView(APIView):
    permission_classes = [EsDueno]

    @extend_schema(
        tags=TAG,
        summary="Datos de la tienda",
        responses={200: NegocioSerializer, **ERRORES},
    )
    def get(self, request):
        return Response(NegocioSerializer(request.user.negocio).data)

    @extend_schema(
        tags=TAG,
        summary="Editar la tienda",
        description=(
            "Edición parcial: se envía solo lo que cambia. Si cambia el `subdominio`, "
            "el enlace anterior deja de funcionar y la respuesta trae `advertencia`."
        ),
        request=ActualizarNegocioSerializer,
        responses={
            200: NegocioActualizadoSerializer,
            400: ErrorSerializer,
            409: ErrorSerializer,
            **ERRORES,
        },
    )
    def patch(self, request):
        serializer = ActualizarNegocioSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        negocio, advertencia = actualizar_negocio(request.user.negocio, serializer.validated_data)
        return Response({**NegocioSerializer(negocio).data, "advertencia": advertencia})


class PublicarView(APIView):
    permission_classes = [EsDueno]

    @extend_schema(
        tags=TAG,
        summary="Publicar la tienda",
        description=(
            "Pasa de borrador a publicada. Exige email verificado y los datos mínimos "
            "(nombre, rubro y WhatsApp)."
        ),
        request=None,
        responses={200: NegocioSerializer, 400: ErrorSerializer, 409: ErrorSerializer, **ERRORES},
    )
    def post(self, request):
        negocio = publicar_negocio(request.user, request.user.negocio)
        return Response(NegocioSerializer(negocio).data)


class PasarABorradorView(APIView):
    permission_classes = [EsDueno]

    @extend_schema(
        tags=TAG,
        summary="Ocultar la tienda",
        description="Pasa de publicada a borrador sin borrar datos.",
        request=None,
        responses={200: NegocioSerializer, 409: ErrorSerializer, **ERRORES},
    )
    def post(self, request):
        negocio = pasar_a_borrador(request.user.negocio)
        return Response(NegocioSerializer(negocio).data)


class DarDeBajaView(APIView):
    permission_classes = [EsDueno]

    @extend_schema(
        tags=TAG,
        summary="Dar de baja la tienda",
        description="Exige escribir el nombre exacto de la tienda. Los datos se conservan 30 días.",
        request=DarDeBajaSerializer,
        responses={200: NegocioSerializer, 400: ErrorSerializer, 409: ErrorSerializer, **ERRORES},
    )
    def post(self, request):
        serializer = DarDeBajaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        negocio = dar_de_baja(request.user.negocio, serializer.validated_data["confirmacion"])
        return Response(NegocioSerializer(negocio).data)
