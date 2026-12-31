from django.test import TestCase
from rest_framework.test import APIClient

from cuentas.models import Usuario
from nucleo.models import Negocio

CLAVE = "clave-segura-123"
NEGOCIO = "/api/v1/negocio/"
PUBLICAR = "/api/v1/negocio/publicar/"
BORRADOR = "/api/v1/negocio/pasar-a-borrador/"
BAJA = "/api/v1/negocio/dar-de-baja/"


def crear_dueno(email, subdominio, nombre="Zairux", verificado=True, **extra):
    negocio = Negocio.objects.create(
        nombre=nombre,
        subdominio=subdominio,
        rubro=extra.pop("rubro", "indumentaria_femenina"),
        whatsapp=extra.pop("whatsapp", "+5491112345678"),
        **extra,
    )
    usuario = Usuario.objects.create_user(email, CLAVE, nombre="Dueño", negocio=negocio)
    usuario.email_verificado = verificado
    usuario.save()
    cliente = APIClient()
    cliente.force_authenticate(user=usuario)
    return usuario, negocio, cliente


class NegocioBase(TestCase):
    def setUp(self):
        self.usuario, self.negocio, self.client = crear_dueno("ana@email.com", "zairux")


class VerNegocioTests(NegocioBase):
    def test_devuelve_los_datos_de_la_tienda(self):
        r = self.client.get(NEGOCIO)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["id"], self.negocio.id)
        self.assertEqual(r.data["subdominio"], "zairux")
        self.assertEqual(r.data["estado_cuenta"], "borrador")
        self.assertEqual(r.data["minimo_compra"], "0.00")

    def test_sin_sesion_da_401(self):
        self.assertEqual(APIClient().get(NEGOCIO).status_code, 401)

    def test_dueno_sin_tienda_da_403(self):
        sin_tienda = Usuario.objects.create_user("sin@email.com", CLAVE)
        cliente = APIClient()
        cliente.force_authenticate(user=sin_tienda)
        self.assertEqual(cliente.get(NEGOCIO).status_code, 403)

    def test_el_superadmin_no_accede(self):
        root = Usuario.objects.create_superuser("root@email.com", CLAVE)
        cliente = APIClient()
        cliente.force_authenticate(user=root)
        self.assertEqual(cliente.get(NEGOCIO).status_code, 403)


class AislamientoEntreTiendasTests(NegocioBase):
    """Un dueño solo ve y toca su propia tienda."""

    def setUp(self):
        super().setUp()
        self.otro_usuario, self.otro_negocio, self.otro_cliente = crear_dueno(
            "juan@email.com", "otra", nombre="Otra"
        )

    def test_cada_dueno_ve_su_tienda(self):
        self.assertEqual(self.client.get(NEGOCIO).data["subdominio"], "zairux")
        self.assertEqual(self.otro_cliente.get(NEGOCIO).data["subdominio"], "otra")

    def test_editar_no_afecta_a_la_otra_tienda(self):
        self.client.patch(NEGOCIO, {"nombre": "Nuevo nombre"}, format="json")
        self.otro_negocio.refresh_from_db()
        self.assertEqual(self.otro_negocio.nombre, "Otra")

    def test_publicar_no_afecta_a_la_otra_tienda(self):
        self.assertEqual(self.client.post(PUBLICAR).status_code, 200)
        self.otro_negocio.refresh_from_db()
        self.assertEqual(self.otro_negocio.estado_cuenta, "borrador")

    def test_dar_de_baja_no_afecta_a_la_otra_tienda(self):
        self.client.post(BAJA, {"confirmacion": "Zairux"}, format="json")
        self.otro_negocio.refresh_from_db()
        self.assertEqual(self.otro_negocio.estado_cuenta, "borrador")
        self.assertIsNone(self.otro_negocio.fecha_baja)

    def test_no_se_puede_dar_de_baja_con_el_nombre_de_la_otra_tienda(self):
        r = self.client.post(BAJA, {"confirmacion": "Otra"}, format="json")
        self.assertEqual(r.status_code, 400)


class EditarNegocioTests(NegocioBase):
    def _patch(self, **datos):
        return self.client.patch(NEGOCIO, datos, format="json")

    def test_edicion_parcial(self):
        r = self._patch(nombre="Zairux Mayorista", instagram="zairux.ok", minimo_compra="15000.50")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["nombre"], "Zairux Mayorista")
        self.assertEqual(r.data["minimo_compra"], "15000.50")
        self.assertIsNone(r.data["advertencia"])
        self.negocio.refresh_from_db()
        self.assertEqual(self.negocio.instagram, "zairux.ok")
        self.assertEqual(self.negocio.whatsapp, "+5491112345678")

    def test_cambiar_subdominio_avisa(self):
        r = self._patch(subdominio="Zairux-Nuevo")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["subdominio"], "zairux-nuevo")
        self.assertIn("enlace anterior", r.data["advertencia"])

    def test_enviar_el_mismo_subdominio_no_avisa(self):
        r = self._patch(subdominio="zairux")
        self.assertEqual(r.status_code, 200)
        self.assertIsNone(r.data["advertencia"])

    def test_subdominio_ocupado_por_otra_tienda(self):
        crear_dueno("juan@email.com", "otra", nombre="Otra")
        r = self._patch(subdominio="otra")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "subdominio_no_disponible")
        self.negocio.refresh_from_db()
        self.assertEqual(self.negocio.subdominio, "zairux")

    def test_subdominio_reservado_o_invalido(self):
        for malo in ["admin", "ab", "con espacio"]:
            with self.subTest(subdominio=malo):
                r = self._patch(subdominio=malo)
                self.assertEqual(r.status_code, 400)
                self.assertEqual(r.data["error"]["code"], "subdominio_no_disponible")

    def test_whatsapp_se_normaliza_y_se_valida(self):
        r = self._patch(whatsapp="+54 9 11 8765-4321")
        self.assertEqual(r.data["whatsapp"], "+5491187654321")
        self.assertEqual(self._patch(whatsapp="123").status_code, 400)

    def test_datos_invalidos(self):
        self.assertEqual(self._patch(rubro="inventado").status_code, 400)
        self.assertEqual(self._patch(minimo_compra="-1").status_code, 400)
        self.assertEqual(self._patch(nombre="").status_code, 400)

    def test_no_se_pueden_editar_campos_de_estado(self):
        self._patch(estado_cuenta="publicada", estado_suscripcion="activa", dias_prueba=999)
        self.negocio.refresh_from_db()
        self.assertEqual(self.negocio.estado_cuenta, "borrador")
        self.assertEqual(self.negocio.estado_suscripcion, "prueba")
        self.assertEqual(self.negocio.dias_prueba, 20)

    def test_tienda_dada_de_baja_no_se_edita(self):
        self.client.post(BAJA, {"confirmacion": "Zairux"}, format="json")
        r = self._patch(nombre="Otro")
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.data["error"]["code"], "negocio_dado_de_baja")

    def test_sin_sesion_da_401(self):
        self.assertEqual(APIClient().patch(NEGOCIO, {}, format="json").status_code, 401)


class PublicarTests(NegocioBase):
    def test_publica_la_tienda(self):
        r = self.client.post(PUBLICAR)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["estado_cuenta"], "publicada")
        self.negocio.refresh_from_db()
        self.assertEqual(self.negocio.estado_cuenta, "publicada")

    def test_exige_email_verificado(self):
        self.usuario.email_verificado = False
        self.usuario.save()
        r = self.client.post(PUBLICAR)
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.data["error"]["code"], "email_no_verificado")
        self.negocio.refresh_from_db()
        self.assertEqual(self.negocio.estado_cuenta, "borrador")

    def test_exige_datos_minimos(self):
        self.negocio.whatsapp = ""
        self.negocio.rubro = ""
        self.negocio.save()
        r = self.client.post(PUBLICAR)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["code"], "datos_incompletos")
        self.assertEqual(set(r.data["error"]["details"]), {"whatsapp", "rubro"})

    def test_no_se_publica_dos_veces(self):
        self.client.post(PUBLICAR)
        r = self.client.post(PUBLICAR)
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.data["error"]["code"], "estado_invalido")

    def test_una_tienda_dada_de_baja_no_se_publica(self):
        self.client.post(BAJA, {"confirmacion": "Zairux"}, format="json")
        self.assertEqual(self.client.post(PUBLICAR).status_code, 409)

    def test_sin_sesion_da_401(self):
        self.assertEqual(APIClient().post(PUBLICAR).status_code, 401)


class PasarABorradorTests(NegocioBase):
    def test_oculta_la_tienda_sin_borrar_datos(self):
        self.client.post(PUBLICAR)
        r = self.client.post(BORRADOR)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["estado_cuenta"], "borrador")
        self.assertEqual(r.data["nombre"], "Zairux")

    def test_solo_desde_publicada(self):
        r = self.client.post(BORRADOR)
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.data["error"]["code"], "estado_invalido")

    def test_sin_sesion_da_401(self):
        self.assertEqual(APIClient().post(BORRADOR).status_code, 401)


class DarDeBajaTests(NegocioBase):
    def test_da_de_baja_con_el_nombre_exacto(self):
        r = self.client.post(BAJA, {"confirmacion": "Zairux"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["estado_cuenta"], "dada_de_baja")
        self.assertIsNotNone(r.data["fecha_baja"])
        self.assertTrue(Negocio.objects.filter(pk=self.negocio.pk).exists())

    def test_confirmacion_incorrecta(self):
        for mala in ["zairux", "Otro", ""]:
            with self.subTest(confirmacion=mala):
                r = self.client.post(BAJA, {"confirmacion": mala}, format="json")
                self.assertEqual(r.status_code, 400)
        self.negocio.refresh_from_db()
        self.assertEqual(self.negocio.estado_cuenta, "borrador")

    def test_falta_la_confirmacion(self):
        self.assertEqual(self.client.post(BAJA, {}, format="json").status_code, 400)

    def test_no_se_da_de_baja_dos_veces(self):
        self.client.post(BAJA, {"confirmacion": "Zairux"}, format="json")
        r = self.client.post(BAJA, {"confirmacion": "Zairux"}, format="json")
        self.assertEqual(r.status_code, 409)

    def test_sin_sesion_da_401(self):
        self.assertEqual(APIClient().post(BAJA, {}, format="json").status_code, 401)
