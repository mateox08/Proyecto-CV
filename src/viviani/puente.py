"""Puente entre la interfaz web de la versión 5 y el cálculo en Python.

La interfaz (carpeta interfaz/, hecha con React) no calcula nada: manda los
textos que escribió el usuario y recibe un diccionario con todo listo para
mostrar. Este módulo no sabe de ventanas, por eso se puede probar solo.

    interfaz  --("5", "20")-->  Puente.calcular  --> validacion --> calculo
    interfaz  <--{perímetro, barras, textos}--  formato  <----------/
"""

import threading

from viviani import validacion
from viviani.calculo import CalculoCancelado, calcular
from viviani.formato import (
    cifras_correctas,
    formatear_cientifico,
    formatear_medida,
    prefijo_comun,
)


def texto_de_fichas(valor):
    """El perímetro para el tablero de fichas: solo dígitos, punto, E y signo.

    Las fichas no pueden mostrar '× 10³⁰⁰', así que se escribe '7.640396E300'.
    """
    if "×" not in formatear_medida(valor):
        return formatear_medida(valor)
    mantisa, exponente = f"{valor:.6e}".split("e")
    return f"{mantisa}E{int(exponente)}"


def describir(r):
    """Convierte un Resultado de calculo.py en datos que JavaScript entiende."""
    barras = []
    largo = 0.0  # hilo ya puesto en la regla, medido en radios (R = 1)
    for inicio, ancho, altura in zip(
        r.barras_inicio.tolist(),
        r.barras_ancho.tolist(),
        r.barras_altura.tolist(),
        strict=True,
    ):
        f = altura / r.radio
        barras.append(
            {
                "t0": inicio,
                "t1": inicio + ancho,
                "f": f,
                "l0": largo,
                "trozo": f * ancho,
                "textoProducto": f"{formatear_cientifico(altura, 5)} × "
                f"{formatear_cientifico(ancho, 4)}",
                "textoTrozo": formatear_cientifico(altura * ancho, 5),
            }
        )
        largo += f * ancho

    texto = texto_de_fichas(r.perimetro)
    return {
        "R": r.radio,
        "n": r.n,
        "barras": barras,
        "largo": largo,
        "agrupado": r.agrupado,
        "texto": texto,
        "textoCopiar": f"{formatear_medida(r.perimetro)} cm",
        "iguales": prefijo_comun(texto, texto_de_fichas(r.referencia)),
        "cifras": cifras_correctas(r.error_relativo),
        "error": formatear_cientifico(r.error_absoluto),
        "errorRelativo": formatear_cientifico(r.error_relativo),
    }


class Puente:
    """Los métodos públicos de esta clase son los que puede llamar la interfaz."""

    def __init__(self):
        # Cada petición atiende en su propio hilo. La más nueva cancela a las
        # anteriores: por eso se guarda el número de la última.
        self._candado = threading.Lock()
        self._ultima = 0

    def _nueva_peticion(self):
        with self._candado:
            self._ultima += 1
            return self._ultima

    def validar(self, texto_radio, texto_n):
        """Revisa los dos textos sin calcular. Los mensajes van vacíos si están bien."""
        radio, error_radio = validacion.validar_radio(texto_radio)
        n, error_n = validacion.validar_subintervalos(texto_n)
        return {
            "R": radio,
            "n": n,
            "errorR": error_radio,
            "errorN": error_n,
            "resultado": None,
        }

    def calcular(self, texto_radio, texto_n):
        """Valida y calcula. Con cancelado=True, llegó otra petición más nueva."""
        peticion = self._nueva_peticion()
        respuesta = self.validar(texto_radio, texto_n)
        if respuesta["errorR"] or respuesta["errorN"]:
            return respuesta
        try:
            resultado = calcular(
                respuesta["R"],
                respuesta["n"],
                cancelado=lambda: peticion != self._ultima,
            )
        except CalculoCancelado:
            return {**respuesta, "cancelado": True}
        except ValueError as fallo:  # por ejemplo, el resultado no cabe
            return {**respuesta, "errorR": str(fallo)}
        return {**respuesta, "resultado": describir(resultado)}
