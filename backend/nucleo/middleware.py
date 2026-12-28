from django.conf import settings

from .models import Negocio


def extraer_subdominio(host: str, base_domain: str) -> str | None:
    """Devuelve el subdominio de un host, o None si no corresponde a una tienda."""
    host = host.split(":")[0].lower()
    sufijo = "." + base_domain.lower()
    if not host.endswith(sufijo):
        return None
    prefijo = host[: -len(sufijo)]
    if not prefijo or "." in prefijo:
        return None
    return prefijo


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.negocio = None
        subdominio = extraer_subdominio(request.get_host(), settings.BASE_DOMAIN)
        if subdominio:
            request.negocio = Negocio.objects.filter(subdominio=subdominio).first()
        return self.get_response(request)
