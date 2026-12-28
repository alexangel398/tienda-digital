from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase, override_settings
from django.test.utils import isolate_apps

from .middleware import extraer_subdominio
from .models import ModeloDeTienda, Negocio


class ExtraerSubdominioTests(SimpleTestCase):
    def test_subdominio_valido(self):
        self.assertEqual(extraer_subdominio("zairux.localhost:8000", "localhost"), "zairux")

    def test_dominio_base_sin_subdominio(self):
        self.assertIsNone(extraer_subdominio("localhost", "localhost"))

    def test_host_ajeno(self):
        self.assertIsNone(extraer_subdominio("tienda.onrender.com", "localhost"))

    def test_subdominio_anidado_no_vale(self):
        self.assertIsNone(extraer_subdominio("a.b.localhost", "localhost"))


class NegocioModeloTests(TestCase):
    def test_subdominio_se_guarda_en_minusculas(self):
        n = Negocio.objects.create(nombre="Zairux", subdominio="Zairux")
        self.assertEqual(n.subdominio, "zairux")

    def test_subdominio_reservado_es_invalido(self):
        n = Negocio(nombre="X", subdominio="admin")
        with self.assertRaises(ValidationError):
            n.full_clean()

    def test_subdominio_con_formato_invalido(self):
        for malo in ["ab", "-zairux", "zairux-", "zai rux", "zairux!"]:
            with self.subTest(subdominio=malo):
                n = Negocio(nombre="X", subdominio=malo)
                with self.assertRaises(ValidationError):
                    n.full_clean()


@override_settings(ALLOWED_HOSTS=["*"], BASE_DOMAIN="localhost")
class TenantMiddlewareTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.negocio = Negocio.objects.create(nombre="Zairux", subdominio="zairux")

    def test_resuelve_la_tienda_por_subdominio(self):
        r = self.client.get("/health/", HTTP_HOST="zairux.localhost")
        self.assertEqual(r.wsgi_request.negocio, self.negocio)

    def test_subdominio_inexistente_deja_negocio_en_none(self):
        r = self.client.get("/health/", HTTP_HOST="fantasma.localhost")
        self.assertIsNone(r.wsgi_request.negocio)

    def test_health_funciona_con_host_ajeno(self):
        r = self.client.get("/health/", HTTP_HOST="tienda.onrender.com")
        self.assertEqual(r.status_code, 200)
        self.assertIsNone(r.wsgi_request.negocio)


class ModeloDeTiendaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.tienda_a = Negocio.objects.create(nombre="A", subdominio="tienda-a")
        cls.tienda_b = Negocio.objects.create(nombre="B", subdominio="tienda-b")

    @isolate_apps("nucleo")
    def test_de_tienda_filtra_solo_por_esa_tienda(self):
        class Item(ModeloDeTienda):
            class Meta:
                app_label = "nucleo"

        sql = str(Item.objects.de_tienda(self.tienda_a).query)
        self.assertIn(f'"negocio_id" = {self.tienda_a.pk}', sql)
        self.assertNotIn(f'"negocio_id" = {self.tienda_b.pk}', sql)

    @isolate_apps("nucleo")
    def test_de_tienda_sin_negocio_falla(self):
        class Item(ModeloDeTienda):
            class Meta:
                app_label = "nucleo"

        with self.assertRaises(ValueError):
            Item.objects.de_tienda(None)
