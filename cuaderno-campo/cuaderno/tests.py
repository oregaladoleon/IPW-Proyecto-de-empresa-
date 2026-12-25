from django.test import SimpleTestCase
from django.urls import reverse

from . import datos

PRIVADAS = ["panel", "tratamientos", "nuevo", "fincas", "productos", "informes", "csv", "ayuda"]


class NavegacionTests(SimpleTestCase):
    def entrar(self, perfil="agricultor"):
        self.client.post(reverse("cuaderno:acceso"), {"perfil": perfil})

    def test_paginas_publicas(self):
        for nombre in ["inicio", "planes", "equipo", "acceso"]:
            self.assertEqual(self.client.get(reverse(f"cuaderno:{nombre}")).status_code, 200, nombre)

    def test_cuaderno_exige_perfil(self):
        for nombre in PRIVADAS:
            self.assertRedirects(self.client.get(reverse(f"cuaderno:{nombre}")),
                                 reverse("cuaderno:acceso"))

    def test_paginas_del_cuaderno(self):
        self.entrar()
        for nombre in PRIVADAS:
            self.assertEqual(self.client.get(reverse(f"cuaderno:{nombre}")).status_code, 200, nombre)
        for tratamiento in datos.tratamientos({}, 1):
            for nombre in ["tratamiento", "editar"]:
                url = reverse(f"cuaderno:{nombre}", args=[tratamiento.id])
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_no_se_ven_registros_de_otra_explotacion(self):
        self.entrar()
        self.assertEqual(self.client.get(reverse("cuaderno:tratamiento", args=[10])).status_code, 404)
        self.assertRedirects(self.client.get(reverse("cuaderno:explotaciones")),
                             reverse("cuaderno:panel"))

    def test_tecnico_cambia_de_explotacion(self):
        self.entrar("tecnico")
        self.assertContains(self.client.get(reverse("cuaderno:explotaciones")), "Bodega La Quinta")
        self.client.post(reverse("cuaderno:explotaciones"), {"explotacion": "2"})
        self.assertContains(self.client.get(reverse("cuaderno:panel")), "Bodega La Quinta")
        self.assertContains(self.client.get(reverse("cuaderno:csv") + "?todas=1"), "Plataneras de la Costa")


class FormularioTests(SimpleTestCase):
    def setUp(self):
        self.client.post(reverse("cuaderno:acceso"), {"perfil": "agricultor"})
        self.valido = {
            "fecha": datos.hoy().isoformat(), "parcela": "5", "superficie": "0.35",
            "plaga": "Pulgón", "producto": "5", "dosis": "2", "aplicador": "Carmen",
            "ropo": "DEMO-1", "equipo": "Mochila manual"}

    def enviar(self, **cambios):
        return self.client.post(reverse("cuaderno:nuevo"), {**self.valido, **cambios})

    def test_guarda_y_aparece_en_la_lista(self):
        respuesta = self.client.post(reverse("cuaderno:nuevo"), self.valido, follow=True)
        self.assertContains(respuesta, "Tratamiento guardado.")
        self.assertContains(self.client.get(reverse("cuaderno:tratamientos")), "Pulgón")

    def test_avisa_de_errores(self):
        self.assertContains(self.enviar(dosis="9"), "La dosis máxima de Neem Alisio es 3,00 l/ha.")
        self.assertContains(self.enviar(producto="1"), "no está autorizado en papa")
        self.assertContains(self.enviar(superficie="2"), "La parcela mide 0,35 ha.")
        self.assertContains(self.enviar(fecha="2999-01-01"), "posterior a hoy")

    def test_completar_un_registro(self):
        url = reverse("cuaderno:editar", args=[4])
        datos_4 = {**self.valido, "parcela": "2", "superficie": "0.45", "producto": "4", "dosis": "9"}
        self.assertContains(self.client.post(url, datos_4, follow=True), "Cambios guardados.")
        self.assertNotContains(self.client.get(reverse("cuaderno:panel")), "Completar el tratamiento")
        self.client.post(reverse("cuaderno:restablecer"))
        self.assertContains(self.client.get(reverse("cuaderno:panel")), "Completar el tratamiento")
