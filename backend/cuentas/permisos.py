from rest_framework.permissions import BasePermission

from .models import Usuario


def _autenticado(request):
    usuario = request.user
    return bool(usuario and usuario.is_authenticated)


class EsDuenoAutenticado(BasePermission):
    """Dueño con sesión iniciada, tenga o no negocio creado."""

    message = "Necesitás una cuenta de dueño."

    def has_permission(self, request, view):
        return _autenticado(request) and request.user.rol == Usuario.Rol.DUENO


class EsDueno(BasePermission):
    """Dueño con un negocio asociado."""

    message = "Necesitás crear tu tienda primero."

    def has_permission(self, request, view):
        return (
            _autenticado(request)
            and request.user.rol == Usuario.Rol.DUENO
            and request.user.negocio_id is not None
        )


class EsSuperadmin(BasePermission):
    message = "Solo para el equipo de Tienda Digital."

    def has_permission(self, request, view):
        return _autenticado(request) and request.user.rol == Usuario.Rol.SUPERADMIN
