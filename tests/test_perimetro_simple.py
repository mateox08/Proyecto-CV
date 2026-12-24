"""Pruebas de perimetro_simple.py, el programa que se explica en la sustentación."""

import runpy
import unittest
from unittest import mock

from perimetro_viviani import suma_de_riemann
from tests import RAIZ
from viviani import calculo


def ejecutar(*respuestas):
    """Ejecuta el programa como si el usuario escribiera esas respuestas."""
    with (
        mock.patch("builtins.input", side_effect=respuestas),
        mock.patch("builtins.print") as imprimir,
    ):
        runpy.run_path(str(RAIZ / "perimetro_simple.py"), run_name="__main__")
    return imprimir.call_args.args


class PruebasPerimetroSimple(unittest.TestCase):
    def test_coincide_con_el_nucleo(self):
        for radio, n in (("5", "20"), ("7.5", "1"), ("1", "4"), ("12", "1000")):
            with self.subTest(radio=radio, n=n):
                _, perimetro, unidad = ejecutar(radio, n)
                esperado = suma_de_riemann(float(radio), int(n))
                self.assertAlmostEqual(perimetro, esperado, delta=1e-6)
                self.assertEqual(unidad, "cm")

    def test_datos_no_positivos(self):
        for radio, n in (("0", "10"), ("-3", "10"), ("5", "0"), ("5", "-1")):
            with self.subTest(radio=radio, n=n):
                self.assertIn("mayores que cero", ejecutar(radio, n)[0])

    def test_datos_que_no_son_numeros(self):
        for radio, n in (("abc", "10"), ("7,5", "10"), ("", "10"), ("5", "2.5")):
            with self.subTest(radio=radio, n=n):
                self.assertIn("R debe ser un número", ejecutar(radio, n)[0])

    def test_la_aplicacion_lo_usa_hasta_n_1000(self):
        original = calculo.perimetro_simple.calcular_perimetro
        for n, veces in ((1, 1), (20, 1), (1000, 1), (1001, 0)):
            with (
                self.subTest(n=n),
                mock.patch.object(
                    calculo.perimetro_simple, "calcular_perimetro", side_effect=original
                ) as simple,
            ):
                calculo.calcular(5.0, n)
                self.assertEqual(simple.call_count, veces)

    def test_no_hay_salto_al_cambiar_de_metodo(self):
        # La misma suma con los dos métodos, para los n que usan el sencillo
        for n in (1, 7, 121, 1000):
            with self.subTest(n=n):
                sencillo = calculo.calcular(7.5, n).perimetro
                with mock.patch.object(calculo, "MAX_N_SIMPLE", 0):
                    rapido = calculo.calcular(7.5, n).perimetro
                self.assertLess(abs(sencillo - rapido) / rapido, 1e-12)


if __name__ == "__main__":
    unittest.main()
