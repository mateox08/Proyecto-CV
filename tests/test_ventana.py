"""Prueba de humo de la ventana completa (sin abrirla en pantalla)."""

import unittest

from PySide6.QtCore import QEvent, QEventLoop, QPoint, QRect, QTimer
from PySide6.QtWidgets import QApplication

from viviani.calculo import calcular
from viviani.graficas import GraficaCurva3D, GraficaRiemann
from viviani.tema import paleta
from viviani.ui.ventana import VentanaPrincipal, paso_de_n

APP = QApplication.instance() or QApplication([])


class PruebasVentana(unittest.TestCase):
    def setUp(self):
        self.ventana = VentanaPrincipal(
            GraficaCurva3D(paleta(), reducir_movimiento=True),
            GraficaRiemann(paleta()),
            calcular,
        )
        self.addCleanup(self.cerrar_ventana)

    def cerrar_ventana(self):
        # Se destruye de verdad: si la ventana sigue viva cuando Python
        # termina, Qt puede fallar al cerrar el proceso (ver app.main).
        self.ventana.close()
        self.ventana.deleteLater()
        QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def esperar_resultado(self):
        bucle = QEventLoop()
        self.ventana._calculo.terminado.connect(bucle.quit)
        QTimer.singleShot(5000, bucle.quit)  # por si algo falla, no se cuelga
        bucle.exec()

    def test_calcula_y_muestra_el_resultado(self):
        self.ventana.bloque_n.escribir("10")
        self.ventana.calcular_ahora()
        self.esperar_resultado()
        self.ventana.panel_resultado.saltar_animacion()
        texto = self.ventana.panel_resultado.etiqueta_perimetro.text()
        self.assertIn("38.201", texto)
        self.assertEqual(round(self.ventana.panel_resultado.medidor.cifras), 5)
        self.assertIn("0.628319", self.ventana.formula.accessibleName())

    def test_dato_invalido_muestra_el_mensaje(self):
        self.ventana.bloque_r.escribir("-3")
        self.ventana.calcular_ahora()
        self.assertEqual(
            self.ventana.bloque_r.mensaje.text(), "R debe ser mayor que cero."
        )

    def test_flechas_multiplican_n(self):
        self.assertEqual(paso_de_n(100, 1), "1000")
        self.assertEqual(paso_de_n(5, -1), "1")

    def test_copiar_resultado_y_exponentes_html(self):
        self.assertFalse(self.ventana.boton_copiar.isVisible())
        self.ventana.bloque_r.escribir("0.0001")
        self.ventana.bloque_n.escribir("4")
        self.ventana.calcular_ahora()
        self.esperar_resultado()
        self.ventana.panel_resultado.saltar_animacion()
        self.assertFalse(self.ventana.boton_copiar.isHidden())
        control = self.ventana.panel_resultado.etiqueta_control.text()
        perimetro = self.ventana.panel_resultado.etiqueta_perimetro.text()
        self.assertIn("<sup>−4</sup>", control)
        self.assertIn("<sup>−4</sup>", perimetro)
        # El exponente que coincide con el valor de control no debe pintarse en aviso
        self.assertIn(
            f'<span style="color:{self.ventana.colores["texto"]}"> × 10<sup>−4</sup>',
            perimetro,
        )
        self.ventana.boton_copiar.click()
        portapapeles = QApplication.clipboard().text()
        self.assertIn("Radio R: 1.000 × 10⁻⁴ cm", portapapeles)
        self.assertIn("Perímetro aproximado:", portapapeles)

    def test_formula_dt_pequeno_en_notacion_cientifica(self):
        self.ventana.bloque_n.escribir("10000000")
        self.assertIn("6.283 × 10^−7", self.ventana.formula.accessibleName())

    def test_las_tarjetas_no_se_enciman(self):
        # 1536x793: pantalla 1080p al 125 %; 1100x720: tamaño mínimo
        self.ventana.show()
        for ancho, alto in ((1536, 793), (1100, 720)):
            with self.subTest(ancho=ancho, alto=alto):
                self.ventana.resize(ancho, alto)
                APP.processEvents()
                cajas = [
                    QRect(t.mapTo(self.ventana, QPoint(0, 0)), t.size())
                    for t in self.ventana._tarjetas()
                ]
                for i, caja in enumerate(cajas):
                    self.assertTrue(self.ventana.rect().contains(caja))
                    for otra in cajas[i + 1 :]:
                        self.assertFalse(caja.intersects(otra))

    def test_creditos_acompanan_el_redimensionado(self):
        self.ventana.resize(1200, 800)
        APP.processEvents()
        self.ventana.creditos.abrir()
        self.ventana.resize(1300, 850)
        APP.processEvents()
        self.assertEqual(
            self.ventana.creditos.geometry(), self.ventana.centralWidget().rect()
        )


if __name__ == "__main__":
    unittest.main()
