"""Pruebas del formato de números."""

import unittest

from viviani import formato


class PruebasFormato(unittest.TestCase):
    def test_punto_decimal(self):
        self.assertEqual(formato.formatear_decimal(38.2016729), "38.201673")

    def test_cientifico(self):
        self.assertEqual(formato.formatear_cientifico(3.049e-4), "3.049 × 10⁻⁴")
        self.assertEqual(formato.formatear_cientifico(0), "0")
        self.assertEqual(formato.formatear_cientifico(0.05), "0.05000")
        # 9.9996e-5 redondea a 1.000e-4 (no debe salir '10.000 × 10⁻⁵')
        self.assertEqual(formato.formatear_cientifico(9.9996e-5), "1.000 × 10⁻⁴")

    def test_cifras_correctas(self):
        self.assertEqual(formato.cifras_correctas(0.0), 16)
        self.assertEqual(formato.cifras_correctas(1e-3), 5)  # 0.001 % = 10⁻⁵
        self.assertEqual(formato.cifras_correctas(17.8), 0)
        self.assertEqual(formato.cifras_correctas(1e-30), 16)

    def test_prefijo_comun(self):
        self.assertEqual(formato.prefijo_comun("38.201673", "38.201978"), 6)
        self.assertEqual(formato.prefijo_comun("38.2", "38.2"), 4)


if __name__ == "__main__":
    unittest.main()
