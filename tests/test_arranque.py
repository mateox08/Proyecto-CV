"""Prueba del arranque: la pantalla de carga no debe esperar a numpy."""

import os
import subprocess
import sys
import unittest

from tests import RAIZ


class PruebasArranque(unittest.TestCase):
    def test_la_pantalla_de_carga_no_importa_numpy(self):
        # En un proceso aparte, porque las demás pruebas ya importaron numpy
        codigo = "import sys, viviani.app; sys.exit('numpy' in sys.modules)"
        rutas = os.pathsep.join([str(RAIZ), str(RAIZ / "src")])
        proceso = subprocess.run(
            [sys.executable, "-c", codigo],
            env={**os.environ, "PYTHONPATH": rutas},
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            proceso.returncode,
            0,
            "viviani.app importa numpy al cargarse: ese import va dentro de "
            f"crear_ventana().\n{proceso.stderr}",
        )


if __name__ == "__main__":
    unittest.main()
