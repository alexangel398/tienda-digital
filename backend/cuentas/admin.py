from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Invitacion, Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    ordering = ("email",)
    list_display = ("email", "nombre", "rol", "negocio", "email_verificado", "is_active")
    list_filter = ("rol", "email_verificado", "is_active")
    search_fields = ("email", "nombre")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Datos", {"fields": ("nombre", "rol", "negocio", "email_verificado")}),
        ("Permisos", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Fechas", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "password1", "password2", "rol", "negocio")}),
    )


@admin.register(Invitacion)
class InvitacionAdmin(admin.ModelAdmin):
    list_display = ("codigo", "email", "estado_actual", "vence", "usada_por")
    readonly_fields = ("codigo", "usada_por", "usada_en", "creada")
    search_fields = ("codigo", "email")

    @admin.display(description="Estado")
    def estado_actual(self, obj):
        return obj.estado.label
