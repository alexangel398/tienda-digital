from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from cuentas.models import Usuario
from nucleo.models import Negocio

CLAVE = "clave-segura-123"
DISPONIBLE = "/api/v1/onboarding/subdominio-disponible/"
NEGOCIO = "/api/v1/onboarding/negocio/"
ESTADO = "/api/v1/onboarding/estado/"


def datos_negocio(**cambios):
    datos = {
        "nombre": "Zairux",
        "subdominio": "zairux",
        "rubro": "indumentaria_femenina",
        "whatsapp": "+5491112345678",
    }
    datos.update(cambios)
    return datos


class OnboardingBase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.usuario = Usuario.objects.create_user("ana@email.com", CLAVE, nombre="Ana")
        self.client.force_authenticate(user=self.usuario)

    def _crear(self, **cambios):
        return self.client.post(NEGOCIO, datos_negocio(**cambios), format="json")


class SubdominioDisponibleTests(OnboardingBase):
    def _consultar(self, subdominio):
        return self.client.get(DISPONIBLE, {"subdominio": subdominio})

    def test_subdominio_libre(self):
        r = self._consultar("zairux")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data, {"disponible": True})

    def test_subdominio_en_uso_sin_importar_mayusculas(self):
        Negocio.objects.create(nombre="Otra", subdominio="zairux")
        for valor in ["zairux", "ZAIRUX"]:
            with self.subTest(valor=valor):
                r = self._consultar(valor)
                self.assertEqual(r.data, {"disponible": False, "motivo": "en_uso"})

    def test_subdominio_reservado(self):
        r = self._consultar("admin")
        self.assertEqual(r.data, {"disponible": False, "motivo": "reservado"})

    def test_subdominio_con_formato_invalido(self):
        for malo in ["ab", "-zairux", "zairux-", "zai rux", "zairux!", "a" * 31, ""]:
            with self.subTest(subdominio=malo):
                r = self._consultar(malo)
                self.assertEqual(r.data, {"disponible": False, "motivo": "formato"})

    def test_sin_parametro(self):
        r = self.client.get(DISPONIBLE)
        self.assertEqual(r.data["motivo"], "formato")

    def test_sin_sesion_da_401(self):
        r = APIClient().get(DISPONIBLE, {"subdominio": "zairux"})
        self.assertEqual(r.status_code, 401)


class CrearNegocioTests(OnboardingBase):
    def test_crea_la_tienda_y_empieza_la_prueba(self):
        r = self._crear()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["subdominio"], "zairux")
        self.assertEqual(r.data["estado_cuenta"], "borrador")
        self.assertEqual(r.data["estado_suscripcion"], "prueba")
        self.assertEqual(r.data["dias_prueba"], 20)

        negocio = Negocio.objects.get(pk=r.data["id"])
        dias = (negocio.fecha_vencimiento_prueba - timezone.now()) / timedelta(days=1)
        self.assertAlmostEqual(dias, 20, delta=0.01)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.negocio, negocio)

    def test_el_subdominio_se_guarda_en_minusculas(self):
        r = self._crear(subdominio="Zairux")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["subdominio"], "zairux")

    def test_el_whatsapp_se_normaliza(self):
        r = self._crear(whatsapp="+54 9 11 1234-5678")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Negocio.objects.get(pk=r.data["id"]).whatsapp, "+5491112345678")

    def test_whatsapp_invalido(self):
        for malo in ["1112345678", "+12", "abc", "+54911123456789012"]:
            with self.subTest(whatsapp=malo):
                r = self._crear(whatsapp=malo)
                self.assertEqual(r.status_code, 400)
                self.assertIn("whatsapp", r.data["error"]["details"])

    def test_rubro_invalido(self):
        r = self._crear(rubro="inventado")
        self.assertEqual(r.status_code, 400)
        self.assertIn("rubro", r.data["error"]["details"])

    def test_subdominio_ocupado(self):
        Negocio.objects.create(nombre="Otra", subdominio="zairux")
        r = self._crear()
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "subdominio_no_disponible")
        self.assertIn("subdominio", r.data["error"]["details"])
        self.usuario.refresh_from_db()
        self.assertIsNone(self.usuario.negocio)

    def test_subdominio_reservado_o_invalido(self):
        for malo in ["admin", "ab", "con espacio"]:
            with self.subTest(subdominio=malo):
                r = self._crear(subdominio=malo)
                self.assertEqual(r.status_code, 400)
                self.assertEqual(r.data["error"]["code"], "subdominio_no_disponible")

    def test_no_se_puede_crear_una_segunda_tienda(self):
        self.assertEqual(self._crear().status_code, 201)
        r = self._crear(subdominio="otra-tienda")
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.data["error"]["code"], "negocio_ya_existe")
        self.assertEqual(Negocio.objects.count(), 1)

    def test_dos_duenos_no_pueden_tener_el_mismo_subdominio(self):
        self.assertEqual(self._crear().status_code, 201)
        otro = Usuario.objects.create_user("juan@email.com", CLAVE)
        cliente = APIClient()
        cliente.force_authenticate(user=otro)
        r = cliente.post(NEGOCIO, datos_negocio(nombre="Otra Zairux"), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "subdominio_no_disponible")

    def test_faltan_datos(self):
        r = self.client.post(NEGOCIO, {}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "validation_error")

    def test_sin_sesion_da_401(self):
        r = APIClient().post(NEGOCIO, datos_negocio(), format="json")
        self.assertEqual(r.status_code, 401)

    def test_el_superadmin_no_puede_crear_tiendas(self):
        root = Usuario.objects.create_superuser("root@email.com", CLAVE)
        cliente = APIClient()
        cliente.force_authenticate(user=root)
        r = cliente.post(NEGOCIO, datos_negocio(), format="json")
        self.assertEqual(r.status_code, 403)


class EstadoOnboardingTests(OnboardingBase):
    def test_antes_de_crear_la_tienda(self):
        r = self.client.get(ESTADO)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.data["pasos"]["cuenta"])
        self.assertFalse(r.data["pasos"]["negocio"])
        self.assertFalse(r.data["puede_publicar"])

    def test_despues_de_crear_la_tienda(self):
        self._crear()
        r = self.client.get(ESTADO)
        self.assertTrue(r.data["pasos"]["negocio"])
        self.assertFalse(r.data["pasos"]["email_verificado"])
        self.assertFalse(r.data["puede_publicar"])

    def test_el_estado_refleja_el_email_verificado(self):
        self.usuario.email_verificado = True
        self.usuario.save()
        r = self.client.get(ESTADO)
        self.assertTrue(r.data["pasos"]["email_verificado"])

    def test_no_se_ve_la_tienda_de_otro_dueno(self):
        Negocio.objects.create(nombre="Ajena", subdominio="ajena")
        r = self.client.get(ESTADO)
        self.assertFalse(r.data["pasos"]["negocio"])

    def test_sin_sesion_da_401(self):
        self.assertEqual(APIClient().get(ESTADO).status_code, 401)
