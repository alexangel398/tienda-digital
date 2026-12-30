from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth.models import AnonymousUser
from django.core import mail
from django.core.cache import cache
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from nucleo.models import Negocio

from .models import Invitacion, Usuario
from .permisos import EsDueno, EsDuenoAutenticado, EsSuperadmin
from .servicios import crear_token_recuperacion, crear_token_verificacion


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
        cache.clear()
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

    def test_bloqueo_tras_5_intentos_fallidos(self):
        for _ in range(5):
            self.assertEqual(self._login(password="mala-clave-123").status_code, 401)
        # Con 5 fallos, ni siquiera la clave correcta pasa hasta que termine el bloqueo.
        r = self._login()
        self.assertEqual(r.status_code, 429)
        self.assertEqual(r.data["error"]["code"], "demasiadas_solicitudes")

    def test_los_primeros_fallos_no_bloquean(self):
        for _ in range(4):
            self._login(password="mala-clave-123")
        self.assertEqual(self._login().status_code, 200)


class InvitacionTests(TestCase):
    def test_codigo_tiene_el_formato_esperado(self):
        inv = Invitacion.objects.create()
        self.assertRegex(inv.codigo, r"^TD-[A-HJ-NP-Z2-9]{4}-[A-HJ-NP-Z2-9]{4}$")

    def test_los_codigos_son_distintos(self):
        codigos = {Invitacion.objects.create().codigo for _ in range(20)}
        self.assertEqual(len(codigos), 20)

    def test_vence_a_los_14_dias_por_defecto(self):
        inv = Invitacion.objects.create()
        dias = (inv.vence - timezone.now()).total_seconds() / 86400
        self.assertAlmostEqual(dias, 14, delta=0.01)

    def test_estado_disponible(self):
        self.assertEqual(Invitacion.objects.create().estado, Invitacion.Estado.DISPONIBLE)

    def test_estado_vencida(self):
        inv = Invitacion.objects.create(vence=timezone.now() - timedelta(minutes=1))
        self.assertEqual(inv.estado, Invitacion.Estado.VENCIDA)

    def test_estado_revocada(self):
        inv = Invitacion.objects.create(revocada=True)
        self.assertEqual(inv.estado, Invitacion.Estado.REVOCADA)

    def test_estado_usada_tiene_prioridad(self):
        inv = Invitacion.objects.create(revocada=True, usada_en=timezone.now())
        self.assertEqual(inv.estado, Invitacion.Estado.USADA)


REGISTRO = "/api/v1/auth/registro/"


@override_settings(REGISTRO_REQUIERE_INVITACION=True)
class RegistroConInvitacionTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.invitacion = Invitacion.objects.create()

    def _datos(self, **cambios):
        datos = {
            "nombre": "Juan",
            "email": "juan@email.com",
            "password": "clave-segura-123",
            "codigo_invitacion": self.invitacion.codigo,
            "acepta_terminos": True,
        }
        datos.update(cambios)
        return datos

    def _registrar(self, **cambios):
        return self.client.post(REGISTRO, self._datos(**cambios), format="json")

    def test_registro_correcto_crea_el_usuario_y_consume_la_invitacion(self):
        r = self._registrar()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["email"], "juan@email.com")
        self.assertEqual(r.data["rol"], "dueno")
        self.assertFalse(r.data["email_verificado"])
        self.assertIsNone(r.data["negocio"])
        self.invitacion.refresh_from_db()
        self.assertEqual(self.invitacion.estado, Invitacion.Estado.USADA)
        self.assertEqual(self.invitacion.usada_por.email, "juan@email.com")

    def test_registro_no_inicia_sesion(self):
        r = self._registrar()
        self.assertNotIn("access", r.data)
        self.assertNotIn("refresh_token", r.cookies)

    def test_el_codigo_se_acepta_en_minusculas_y_con_espacios(self):
        r = self._registrar(codigo_invitacion=f"  {self.invitacion.codigo.lower()} ")
        self.assertEqual(r.status_code, 201)

    def test_codigo_inexistente(self):
        r = self._registrar(codigo_invitacion="TD-AAAA-BBBB")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "invitacion_invalida")
        self.assertFalse(Usuario.objects.filter(email="juan@email.com").exists())

    def test_codigo_usado_no_se_puede_reusar(self):
        self.assertEqual(self._registrar().status_code, 201)
        r = self._registrar(email="otro@email.com")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "invitacion_invalida")

    def test_codigo_vencido(self):
        self.invitacion.vence = timezone.now() - timedelta(minutes=1)
        self.invitacion.save()
        r = self._registrar()
        self.assertEqual(r.data["error"]["code"], "invitacion_invalida")

    def test_codigo_revocado(self):
        self.invitacion.revocada = True
        self.invitacion.save()
        r = self._registrar()
        self.assertEqual(r.data["error"]["code"], "invitacion_invalida")

    @override_settings(PILOTO_MAX_TIENDAS=1)
    def test_cupo_del_piloto_completo(self):
        Usuario.objects.create_user("existente@email.com", CLAVE)
        r = self._registrar()
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.data["error"]["code"], "cupo_piloto_completo")

    def test_email_repetido_no_consume_la_invitacion(self):
        Usuario.objects.create_user("juan@email.com", "clave-segura-123")
        r = self._registrar(email="Juan@Email.com")
        self.assertEqual(r.status_code, 400)
        self.assertIn("email", r.data["error"]["details"])
        self.invitacion.refresh_from_db()
        self.assertEqual(self.invitacion.estado, Invitacion.Estado.DISPONIBLE)

    def test_hay_que_aceptar_los_terminos(self):
        r = self._registrar(acepta_terminos=False)
        self.assertEqual(r.status_code, 400)
        self.assertIn("acepta_terminos", r.data["error"]["details"])

    def test_contrasena_debil(self):
        r = self._registrar(password="12345678")
        self.assertEqual(r.status_code, 400)
        self.assertIn("password", r.data["error"]["details"])
        self.invitacion.refresh_from_db()
        self.assertEqual(self.invitacion.estado, Invitacion.Estado.DISPONIBLE)

    def test_se_puede_entrar_con_la_cuenta_recien_creada(self):
        self._registrar()
        r = self.client.post(
            LOGIN, {"email": "juan@email.com", "password": "clave-segura-123"}, format="json"
        )
        self.assertEqual(r.status_code, 200)

    def test_sin_codigo_no_se_puede_registrar(self):
        r = self._registrar(codigo_invitacion="")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "invitacion_invalida")


class RegistroAbiertoTests(TestCase):
    """Registro sin invitación (configuración por defecto)."""

    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def _registrar(self, **cambios):
        datos = {
            "nombre": "Juan",
            "email": "juan@email.com",
            "password": CLAVE,
            "acepta_terminos": True,
        }
        datos.update(cambios)
        return self.client.post(REGISTRO, datos, format="json")

    def test_registro_sin_codigo(self):
        r = self._registrar()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["rol"], "dueno")

    def test_un_codigo_enviado_no_se_consume(self):
        inv = Invitacion.objects.create()
        r = self._registrar(codigo_invitacion=inv.codigo)
        self.assertEqual(r.status_code, 201)
        inv.refresh_from_db()
        self.assertEqual(inv.estado, Invitacion.Estado.DISPONIBLE)

    @override_settings(PILOTO_MAX_TIENDAS=1)
    def test_cupo_completo(self):
        Usuario.objects.create_user("existente@email.com", CLAVE)
        r = self._registrar()
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.data["error"]["code"], "cupo_piloto_completo")

    @override_settings(PILOTO_MAX_TIENDAS=1)
    def test_el_superadmin_no_cuenta_en_el_cupo(self):
        Usuario.objects.create_superuser("root@email.com", CLAVE)
        r = self._registrar()
        self.assertEqual(r.status_code, 201)

    def test_limite_de_registros_por_ip(self):
        for _ in range(10):
            self.assertEqual(self.client.post(REGISTRO, {}, format="json").status_code, 400)
        r = self.client.post(REGISTRO, {}, format="json")
        self.assertEqual(r.status_code, 429)
        self.assertEqual(r.data["error"]["code"], "demasiadas_solicitudes")


VERIFICAR = "/api/v1/auth/verificar-email/"
REENVIAR = "/api/v1/auth/reenviar-verificacion/"


class VerificacionEmailTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.usuario = Usuario.objects.create_user("ana@email.com", CLAVE, nombre="Ana")

    def _verificar(self, token):
        return self.client.post(VERIFICAR, {"token": token}, format="json")

    def _access(self):
        r = self.client.post(LOGIN, {"email": "ana@email.com", "password": CLAVE}, format="json")
        return r.data["access"]

    def test_el_registro_envia_el_mail_de_verificacion(self):
        datos = {
            "nombre": "Juan",
            "email": "juan@email.com",
            "password": CLAVE,
            "acepta_terminos": True,
        }
        with self.captureOnCommitCallbacks(execute=True):
            r = self.client.post(REGISTRO, datos, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["juan@email.com"])
        self.assertIn("/verificar-email?token=", mail.outbox[0].body)

    def test_token_valido_verifica_el_email(self):
        r = self._verificar(crear_token_verificacion(self.usuario))
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.data["email_verificado"])
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.email_verificado)

    def test_verificar_dos_veces_no_falla(self):
        token = crear_token_verificacion(self.usuario)
        self.assertEqual(self._verificar(token).status_code, 200)
        self.assertEqual(self._verificar(token).status_code, 200)

    def test_token_invalido(self):
        r = self._verificar("esto-no-es-un-token")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "token_invalido")
        self.usuario.refresh_from_db()
        self.assertFalse(self.usuario.email_verificado)

    def test_token_vencido(self):
        token = crear_token_verificacion(self.usuario)
        with patch("cuentas.servicios.HORAS_VALIDEZ_TOKEN_EMAIL", -1):
            r = self._verificar(token)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "token_invalido")

    def test_token_de_un_email_anterior_no_sirve(self):
        token = crear_token_verificacion(self.usuario)
        self.usuario.email = "nuevo@email.com"
        self.usuario.save()
        r = self._verificar(token)
        self.assertEqual(r.status_code, 400)

    def test_sin_token_da_error_de_validacion(self):
        r = self.client.post(VERIFICAR, {}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "validation_error")

    def test_reenviar_manda_un_mail(self):
        access = self._access()
        r = self.client.post(REENVIAR, HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(r.status_code, 204)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ana@email.com"])

    def test_reenviar_dos_veces_seguidas_da_429(self):
        access = self._access()
        self.client.post(REENVIAR, HTTP_AUTHORIZATION=f"Bearer {access}")
        r = self.client.post(REENVIAR, HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(r.status_code, 429)
        self.assertEqual(len(mail.outbox), 1)

    def test_reenviar_con_el_email_ya_verificado_no_manda_nada(self):
        self.usuario.email_verificado = True
        self.usuario.save()
        access = self._access()
        r = self.client.post(REENVIAR, HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(r.status_code, 204)
        self.assertEqual(len(mail.outbox), 0)

    def test_reenviar_sin_sesion_da_401(self):
        r = self.client.post(REENVIAR)
        self.assertEqual(r.status_code, 401)


RECUPERAR = "/api/v1/auth/recuperar-password/"
RESTABLECER = "/api/v1/auth/restablecer-password/"
CAMBIAR = "/api/v1/auth/cambiar-password/"
NUEVA = "otra-clave-segura-456"


class RecuperarPasswordTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.usuario = Usuario.objects.create_user("ana@email.com", CLAVE, nombre="Ana")

    def _recuperar(self, email):
        return self.client.post(RECUPERAR, {"email": email}, format="json")

    def _restablecer(self, token, password=NUEVA):
        return self.client.post(RESTABLECER, {"token": token, "password": password}, format="json")

    def _login(self, password):
        return self.client.post(LOGIN, {"email": "ana@email.com", "password": password}, format="json")

    def test_recuperar_con_email_existente_manda_el_mail(self):
        r = self._recuperar("ana@email.com")
        self.assertEqual(r.status_code, 204)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ana@email.com"])
        self.assertIn("/restablecer-password?token=", mail.outbox[0].body)

    def test_recuperar_con_email_inexistente_responde_igual_y_no_manda_nada(self):
        r = self._recuperar("nadie@email.com")
        self.assertEqual(r.status_code, 204)
        self.assertEqual(len(mail.outbox), 0)

    def test_recuperar_no_aplica_a_superadmin(self):
        Usuario.objects.create_superuser("root@email.com", CLAVE)
        self.assertEqual(self._recuperar("root@email.com").status_code, 204)
        self.assertEqual(len(mail.outbox), 0)

    def test_recuperar_dos_veces_seguidas_da_429(self):
        self._recuperar("ana@email.com")
        r = self._recuperar("ana@email.com")
        self.assertEqual(r.status_code, 429)
        self.assertEqual(len(mail.outbox), 1)

    def test_restablecer_cambia_la_contrasena(self):
        r = self._restablecer(crear_token_recuperacion(self.usuario))
        self.assertEqual(r.status_code, 204)
        self.assertEqual(self._login(NUEVA).status_code, 200)
        self.assertEqual(self._login(CLAVE).status_code, 401)

    def test_el_token_se_usa_una_sola_vez(self):
        token = crear_token_recuperacion(self.usuario)
        self.assertEqual(self._restablecer(token).status_code, 204)
        r = self._restablecer(token, password="una-tercera-clave-789")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "token_invalido")

    def test_token_invalido(self):
        for malo in ["basura", "MQ.token-falso", "..", "ÿ.ÿ"]:
            with self.subTest(token=malo):
                r = self._restablecer(malo)
                self.assertEqual(r.status_code, 400)
                self.assertEqual(r.data["error"]["code"], "token_invalido")

    def test_token_vencido(self):
        token = crear_token_recuperacion(self.usuario)
        with override_settings(PASSWORD_RESET_TIMEOUT=-1):
            r = self._restablecer(token)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "token_invalido")

    def test_contrasena_debil_no_gasta_el_token(self):
        token = crear_token_recuperacion(self.usuario)
        r = self._restablecer(token, password="12345678")
        self.assertEqual(r.status_code, 400)
        self.assertIn("password", r.data["error"]["details"])
        self.assertEqual(self._restablecer(token).status_code, 204)

    def test_restablecer_cierra_las_sesiones_abiertas(self):
        self._login(CLAVE)
        refresh_viejo = self.client.cookies["refresh_token"].value
        self._restablecer(crear_token_recuperacion(self.usuario))

        self.client.cookies["refresh_token"] = refresh_viejo
        r = self.client.post("/api/v1/auth/refresh/")
        self.assertEqual(r.status_code, 401)


class CambiarPasswordTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.usuario = Usuario.objects.create_user("ana@email.com", CLAVE, nombre="Ana")

    def _login(self, cliente=None):
        cliente = cliente or self.client
        r = cliente.post(LOGIN, {"email": "ana@email.com", "password": CLAVE}, format="json")
        return r.data["access"]

    def _cambiar(self, access, actual=CLAVE, nueva=NUEVA):
        return self.client.post(
            CAMBIAR,
            {"password_actual": actual, "password_nueva": nueva},
            format="json",
            HTTP_AUTHORIZATION=f"Bearer {access}",
        )

    def test_cambiar_con_la_clave_actual_correcta(self):
        r = self._cambiar(self._login())
        self.assertEqual(r.status_code, 204)
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password(NUEVA))

    def test_clave_actual_incorrecta(self):
        r = self._cambiar(self._login(), actual="no-es-esta-123")
        self.assertEqual(r.status_code, 400)
        self.assertIn("password_actual", r.data["error"]["details"])
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password(CLAVE))

    def test_clave_nueva_debil(self):
        r = self._cambiar(self._login(), nueva="12345678")
        self.assertEqual(r.status_code, 400)
        self.assertIn("password_nueva", r.data["error"]["details"])

    def test_sin_sesion_da_401(self):
        r = self.client.post(
            CAMBIAR, {"password_actual": CLAVE, "password_nueva": NUEVA}, format="json"
        )
        self.assertEqual(r.status_code, 401)

    def test_mantiene_la_sesion_actual_y_cierra_las_otras(self):
        otro_dispositivo = APIClient()
        self._login(otro_dispositivo)
        refresh_otro = otro_dispositivo.cookies["refresh_token"].value

        access = self._login()  # esta es la sesión desde donde se cambia la clave
        self.assertEqual(self._cambiar(access).status_code, 204)

        # La sesión actual sigue viva.
        self.assertEqual(self.client.post("/api/v1/auth/refresh/").status_code, 200)
        # La del otro dispositivo se cerró.
        otro_dispositivo.cookies["refresh_token"] = refresh_otro
        self.assertEqual(otro_dispositivo.post("/api/v1/auth/refresh/").status_code, 401)
