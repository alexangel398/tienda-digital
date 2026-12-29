from types import SimpleNamespace

from django.contrib.auth.models import AnonymousUser
from django.db import IntegrityError
from django.test import TestCase
from rest_framework.test import APIClient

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


CLAVE = "clave-segura-123"
LOGIN = "/api/v1/auth/login/"
REFRESH = "/api/v1/auth/refresh/"
LOGOUT = "/api/v1/auth/logout/"
YO = "/api/v1/auth/yo/"


class AuthApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.negocio = Negocio.objects.create(nombre="Zairux", subdominio="zairux")
        cls.dueno = Usuario.objects.create_user(
            "dueno@email.com", CLAVE, nombre="Ana", negocio=cls.negocio
        )
        cls.superadmin = Usuario.objects.create_superuser("root@email.com", CLAVE)

    def setUp(self):
        self.client = APIClient()

    def _login(self, email="dueno@email.com", password=CLAVE):
        return self.client.post(LOGIN, {"email": email, "password": password}, format="json")

    def test_login_correcto_devuelve_access_y_cookie_refresh(self):
        r = self._login()
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)
        self.assertNotIn("refresh", r.data)
        self.assertTrue(r.cookies["refresh_token"]["httponly"])
        self.assertEqual(r.data["usuario"]["negocio"]["subdominio"], "zairux")

    def test_login_con_clave_incorrecta(self):
        r = self._login(password="incorrecta-123")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.data["error"]["code"], "no_autenticado")

    def test_login_con_email_inexistente_da_el_mismo_error(self):
        r = self._login(email="nadie@email.com")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.data["error"]["code"], "no_autenticado")

    def test_superadmin_no_entra_por_el_login_de_duenos(self):
        r = self._login(email="root@email.com")
        self.assertEqual(r.status_code, 401)

    def test_login_sin_datos_da_error_de_validacion(self):
        r = self.client.post(LOGIN, {}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "validation_error")
        self.assertIn("email", r.data["error"]["details"])

    def test_yo_sin_token_da_401(self):
        r = self.client.get(YO)
        self.assertEqual(r.status_code, 401)

    def test_yo_con_token_devuelve_el_usuario_y_su_negocio(self):
        access = self._login().data["access"]
        r = self.client.get(YO, HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["email"], "dueno@email.com")
        self.assertEqual(r.data["rol"], "dueno")
        self.assertEqual(r.data["negocio"]["nombre"], "Zairux")

    def test_refresh_con_cookie_devuelve_nuevo_access_y_rota_la_cookie(self):
        self._login()
        viejo = self.client.cookies["refresh_token"].value
        r = self.client.post(REFRESH)
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)
        self.assertNotEqual(self.client.cookies["refresh_token"].value, viejo)

    def test_refresh_sin_cookie_da_401(self):
        r = self.client.post(REFRESH)
        self.assertEqual(r.status_code, 401)

    def test_logout_invalida_el_refresh(self):
        self._login()
        viejo = self.client.cookies["refresh_token"].value
        r = self.client.post(LOGOUT)
        self.assertEqual(r.status_code, 204)

        self.client.cookies["refresh_token"] = viejo
        r = self.client.post(REFRESH)
        self.assertEqual(r.status_code, 401)

    def test_logout_sin_sesion_no_falla(self):
        r = self.client.post(LOGOUT)
        self.assertEqual(r.status_code, 204)
