"""Ventana de la versión 5: muestra la interfaz web dentro de una ventana normal.

pywebview abre una ventana de Windows con WebView2 (el motor de Edge, que ya
viene con Windows 11), carga recursos/interfaz.html y conecta los métodos de
Puente con JavaScript. No usa internet.
"""

from pathlib import Path

import webview

from viviani import NOMBRE_APP
from viviani.puente import Puente

RECURSOS = Path(__file__).resolve().parent / "recursos"


def main():
    webview.create_window(
        NOMBRE_APP,
        url=(RECURSOS / "interfaz.html").as_uri(),
        js_api=Puente(),
        width=1440,
        height=900,
        min_size=(1100, 720),
        background_color="#F3F5F9",
        maximized=True,
    )
    webview.start(icon=str(RECURSOS / "icono.ico"))


if __name__ == "__main__":
    main()
