from types import SimpleNamespace

from django.contrib.auth.models import AnonymousUser
from django.db import IntegrityError
from django.test import TestCase

from nucleo.models import Negocio

from .models import Usuario
from .permisos import EsDueno, EsDuenoAutenticado, EsSuperadmin


def pedido(usuario):
    return SimpleNamespace(user=usuario)


class UsuarioTests(TestCase):
    def test_crea_usuario_con_email_en_minusculas(self):
        u = Usuario.objects.create_user("Juan@Email.com", "clave-segura-123")
        self.assertEqual(u.email, "juan@email.com")
        self.assertTrue(u.check_password("clave-segura-123"))
        self.assertEqual(u.rol, Usuario.Rol.DUENO)
        self.assertFalse(u.email_verificado)

    def test_email_es_obligatorio(self):
        with self.assertRaises(ValueError):
            Usuario.objects.create_user("", "clave-segura-123")

    def test_email_es_unico(self):
        Usuario.objects.create_user("a@email.com", "clave-segura-123")
        with self.assertRaises(IntegrityError):
            Usuario.objects.create_user("a@email.com", "otra-clave-123")

    def test_superusuario_tiene_rol_superadmin(self):
        u = Usuario.objects.create_superuser("root@email.com", "clave-segura-123")
        self.assertEqual(u.rol, Usuario.Rol.SUPERADMIN)
        self.assertTrue(u.is_staff)
        self.assertTrue(u.is_superuser)


class PermisosTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.negocio = Negocio.objects.create(nombre="Zairux", subdominio="zairux")
        cls.dueno = Usuario.objects.create_user(
            "dueno@email.com", "clave-segura-123", negocio=cls.negocio
        )
        cls.dueno_sin_tienda = Usuario.objects.create_user(
            "nuevo@email.com", "clave-segura-123"
        )
        cls.superadmin = Usuario.objects.create_superuser(
            "root@email.com", "clave-segura-123"
        )
        cls.anonimo = AnonymousUser()

    def test_es_dueno(self):
        permiso = EsDueno()
        self.assertTrue(permiso.has_permission(pedido(self.dueno), None))
        self.assertFalse(permiso.has_permission(pedido(self.dueno_sin_tienda), None))
        self.assertFalse(permiso.has_permission(pedido(self.superadmin), None))
        self.assertFalse(permiso.has_permission(pedido(self.anonimo), None))

    def test_es_dueno_autenticado(self):
        permiso = EsDuenoAutenticado()
        self.assertTrue(permiso.has_permission(pedido(self.dueno), None))
        self.assertTrue(permiso.has_permission(pedido(self.dueno_sin_tienda), None))
        self.assertFalse(permiso.has_permission(pedido(self.superadmin), None))
        self.assertFalse(permiso.has_permission(pedido(self.anonimo), None))

    def test_es_superadmin(self):
        permiso = EsSuperadmin()
        self.assertTrue(permiso.has_permission(pedido(self.superadmin), None))
        self.assertFalse(permiso.has_permission(pedido(self.dueno), None))
        self.assertFalse(permiso.has_permission(pedido(self.anonimo), None))
