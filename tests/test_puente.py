"""Pruebas del puente entre la interfaz web y el cálculo."""

import json
import unittest
from unittest import mock

from perimetro_viviani import RAZON_REFERENCIA
from viviani import puente
from viviani.calculo import calcular


class PruebasPuente(unittest.TestCase):
    def setUp(self):
        self.puente = puente.Puente()

    def test_entrega_el_mismo_resultado_que_calculo(self):
        r = self.puente.calcular("5", "20")["resultado"]
        self.assertEqual(r["texto"], "38.201978")
        self.assertEqual(r["iguales"], len("38.201978"))
        self.assertEqual(r["cifras"], 9)
        self.assertEqual(len(r["barras"]), 20)

    def test_el_hilo_sobre_la_regla_mide_el_perimetro(self):
        for n in ("1", "2", "7", "120", "1000"):
            with self.subTest(n=n):
                r = self.puente.calcular("7,5", n)["resultado"]
                esperado = calcular(7.5, int(n)).perimetro
                self.assertAlmostEqual(r["largo"] * 7.5, esperado, places=9)

    def test_cada_trozo_empieza_donde_termina_el_anterior(self):
        barras = self.puente.calcular("5", "50")["resultado"]["barras"]
        for a, b in zip(barras, barras[1:], strict=False):
            self.assertAlmostEqual(a["l0"] + a["trozo"], b["l0"])
            self.assertAlmostEqual(a["t1"], b["t0"])

    def test_se_puede_mandar_a_javascript(self):
        for radio in ("5", "1e300", "1e-300"):
            with self.subTest(radio=radio):
                texto = json.dumps(self.puente.calcular(radio, "20"), allow_nan=False)
                self.assertIn('"resultado": {', texto)

    def test_las_fichas_usan_notacion_corta_si_el_numero_es_enorme(self):
        self.assertEqual(
            puente.texto_de_fichas(RAZON_REFERENCIA * 1e300), "7.640396E300"
        )
        self.assertEqual(puente.texto_de_fichas(RAZON_REFERENCIA * 1e-9), "7.640396E-9")

    def test_datos_invalidos(self):
        respuesta = self.puente.calcular("-3", "2.5")
        self.assertIsNone(respuesta["resultado"])
        self.assertEqual(respuesta["errorR"], "R debe ser mayor que cero.")
        self.assertIn("entero", respuesta["errorN"])

    def test_resultado_demasiado_grande(self):
        respuesta = self.puente.calcular("1e308", "20")
        self.assertIsNone(respuesta["resultado"])
        self.assertIn("demasiado grande", respuesta["errorR"])

    def test_una_peticion_nueva_cancela_la_anterior(self):
        def calcular_lento(_radio, _n, cancelado):
            self.assertFalse(cancelado())
            self.puente._nueva_peticion()  # el usuario cambió un dato
            self.assertTrue(cancelado())
            raise puente.CalculoCancelado

        with mock.patch.object(puente, "calcular", calcular_lento):
            respuesta = self.puente.calcular("5", "10000000")
        self.assertTrue(respuesta["cancelado"])


if __name__ == "__main__":
    unittest.main()
