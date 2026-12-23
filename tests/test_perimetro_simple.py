"""Pruebas de perimetro_simple.py, el programa que se explica en la sustentación."""

import runpy
import unittest
from unittest import mock

from tests import RAIZ
from viviani.calculo import calcular


def ejecutar(*respuestas):
    """Ejecuta el programa como si el usuario escribiera esas respuestas."""
    with (
        mock.patch("builtins.input", side_effect=respuestas),
        mock.patch("builtins.print") as imprimir,
    ):
        runpy.run_path(str(RAIZ / "perimetro_simple.py"))
    return imprimir.call_args.args


class PruebasPerimetroSimple(unittest.TestCase):
    def test_coincide_con_la_aplicacion(self):
        for radio, n in (("5", "20"), ("7.5", "1"), ("1", "4"), ("12", "1000")):
            with self.subTest(radio=radio, n=n):
                _, perimetro, unidad = ejecutar(radio, n)
                esperado = calcular(float(radio), int(n)).perimetro
                self.assertAlmostEqual(perimetro, esperado, delta=1e-6)
                self.assertEqual(unidad, "cm")

    def test_datos_no_positivos(self):
        for radio, n in (("0", "10"), ("-3", "10"), ("5", "0"), ("5", "-1")):
            with self.subTest(radio=radio, n=n):
                self.assertIn("mayores que cero", ejecutar(radio, n)[0])


if __name__ == "__main__":
    unittest.main()
