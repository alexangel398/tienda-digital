"""Formato uniforme de errores de la API (ver docs/api/contrato-api.md, sección 4).

    {"error": {"code": "...", "message": "...", "details": {...}}}
"""

from rest_framework import exceptions, status
from rest_framework.views import exception_handler


class ErrorDeNegocio(exceptions.APIException):
    """Error de regla de negocio con código propio (ej. 'stock_insuficiente')."""

    status_code = 400

    def __init__(self, codigo, mensaje, status=400, detalles=None):
        super().__init__(detail=mensaje)
        self.codigo = codigo
        self.status_code = status
        self.detalles = detalles


# Orden importa: las clases más específicas primero.
_CODIGOS = (
    (exceptions.ValidationError, "validation_error", "Los datos enviados no son válidos."),
    (exceptions.NotAuthenticated, "no_autenticado", "Necesitás iniciar sesión."),
    (exceptions.AuthenticationFailed, "no_autenticado", "Credenciales inválidas o sesión vencida."),
    (exceptions.PermissionDenied, "sin_permiso", "No tenés permiso para hacer esto."),
    (exceptions.NotFound, "no_encontrado", "No se encontró lo que buscás."),
    (exceptions.Throttled, "demasiadas_solicitudes", "Hiciste demasiadas solicitudes. Probá más tarde."),
    (exceptions.MethodNotAllowed, "metodo_no_permitido", "Método no permitido."),
)


def manejador_de_errores(exc, context):
    respuesta = exception_handler(exc, context)
    if respuesta is None:
        return None  # error interno: lo maneja Django (500 sin detalle sensible)

    if isinstance(exc, ErrorDeNegocio):
        codigo, mensaje, detalles = exc.codigo, str(exc.detail), exc.detalles
    else:
        codigo, mensaje, detalles = "error", str(getattr(exc, "detail", exc)), None
        for clase, cod, msg in _CODIGOS:
            if isinstance(exc, clase):
                codigo, mensaje = cod, msg
                if isinstance(exc, exceptions.ValidationError):
                    detalles = respuesta.data
                break

    # DRF devuelve 403 si la vista no tiene autenticador; el contrato pide 401.
    if isinstance(exc, (exceptions.NotAuthenticated, exceptions.AuthenticationFailed)):
        respuesta.status_code = status.HTTP_401_UNAUTHORIZED

    respuesta.data = {"error": {"code": codigo, "message": mensaje, "details": detalles or {}}}
    return respuesta
