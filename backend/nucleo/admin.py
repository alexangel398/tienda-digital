from django.contrib import admin

from .models import Negocio


@admin.register(Negocio)
class NegocioAdmin(admin.ModelAdmin):
    list_display = ("nombre", "subdominio", "estado_cuenta", "estado_suscripcion", "creado")
    list_filter = ("estado_cuenta", "estado_suscripcion")
    search_fields = ("nombre", "subdominio")
