from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from cuentas.permisos import EsDuenoAutenticado
from cuentas.serializers import ErrorSerializer
from nucleo.servicios import crear_negocio, estado_onboarding, motivo_subdominio_no_disponible

from .serializers import (
    CrearNegocioSerializer,
    EstadoOnboardingSerializer,
    NegocioCreadoSerializer,
    SubdominioDisponibleSerializer,
)

TAG = ["Onboarding"]


class SubdominioDisponibleView(APIView):
    permission_classes = [EsDuenoAutenticado]

    @extend_schema(
        tags=TAG,
        summary="¿Está libre este subdominio?",
        description="Valida formato (3 a 30 caracteres), nombres reservados y disponibilidad.",
        parameters=[OpenApiParameter("subdominio", str, required=True)],
        responses={
            200: SubdominioDisponibleSerializer,
            401: ErrorSerializer,
            403: ErrorSerializer,
        },
    )
    def get(self, request):
        motivo = motivo_subdominio_no_disponible(request.query_params.get("subdominio", ""))
        if motivo is None:
            return Response({"disponible": True})
        return Response({"disponible": False, "motivo": motivo})


class CrearNegocioView(APIView):
    permission_classes = [EsDuenoAutenticado]

    @extend_schema(
        tags=TAG,
        summary="Crear la tienda",
        description=(
            "Crea el negocio, lo asocia al usuario y empieza la prueba gratuita. "
            "La tienda arranca en borrador."
        ),
        request=CrearNegocioSerializer,
        responses={
            201: NegocioCreadoSerializer,
            400: ErrorSerializer,
            401: ErrorSerializer,
            403: ErrorSerializer,
            409: ErrorSerializer,
        },
    )
    def post(self, request):
        serializer = CrearNegocioSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        negocio = crear_negocio(request.user, **serializer.validated_data)
        return Response(NegocioCreadoSerializer(negocio).data, status=status.HTTP_201_CREATED)


class EstadoOnboardingView(APIView):
    permission_classes = [EsDuenoAutenticado]

    @extend_schema(
        tags=TAG,
        summary="Checklist del asistente",
        description="Qué pasos están hechos y si ya se puede publicar la tienda.",
        responses={200: EstadoOnboardingSerializer, 401: ErrorSerializer, 403: ErrorSerializer},
    )
    def get(self, request):
        return Response(estado_onboarding(request.user))
