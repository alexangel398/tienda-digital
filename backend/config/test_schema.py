from django.test import SimpleTestCase
from drf_spectacular.generators import SchemaGenerator
from drf_spectacular.validation import validate_schema

ENDPOINTS_AUTH = {
    "/api/v1/auth/registro/",
    "/api/v1/auth/login/",
    "/api/v1/auth/refresh/",
    "/api/v1/auth/logout/",
    "/api/v1/auth/yo/",
    "/api/v1/auth/verificar-email/",
    "/api/v1/auth/reenviar-verificacion/",
    "/api/v1/auth/recuperar-password/",
    "/api/v1/auth/restablecer-password/",
    "/api/v1/auth/cambiar-password/",
}


ENDPOINTS_ONBOARDING = {
    "/api/v1/onboarding/subdominio-disponible/",
    "/api/v1/onboarding/negocio/",
    "/api/v1/onboarding/estado/",
}


ENDPOINTS_NEGOCIO = {
    "/api/v1/negocio/",
    "/api/v1/negocio/publicar/",
    "/api/v1/negocio/pasar-a-borrador/",
    "/api/v1/negocio/dar-de-baja/",
}


class EsquemaOpenApiTests(SimpleTestCase):
    """Si alguien rompe la documentación de la API, este test avisa."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.esquema = SchemaGenerator().get_schema(request=None, public=True)

    def test_el_esquema_es_valido(self):
        validate_schema(self.esquema)

    def test_documenta_todos_los_endpoints_de_auth(self):
        faltan = ENDPOINTS_AUTH - set(self.esquema["paths"])
        self.assertEqual(faltan, set())

    def test_documenta_todos_los_endpoints_de_onboarding(self):
        faltan = ENDPOINTS_ONBOARDING - set(self.esquema["paths"])
        self.assertEqual(faltan, set())

    def test_documenta_todos_los_endpoints_de_negocio(self):
        faltan = ENDPOINTS_NEGOCIO - set(self.esquema["paths"])
        self.assertEqual(faltan, set())

    def test_el_login_documenta_sus_errores(self):
        respuestas = self.esquema["paths"]["/api/v1/auth/login/"]["post"]["responses"]
        self.assertTrue({"200", "401", "429"} <= set(respuestas))
