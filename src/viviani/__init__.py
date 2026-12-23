"""Aplicación de escritorio: Perímetro de la Ventana de Viviani.

Organización del paquete (ver docs/EXPLICACION.md):

    calculo.py      Cálculo numérico por bloques (numpy), sin interfaz.
    validacion.py   Revisión de los textos que escribe el usuario, sin interfaz.
    formato.py      Números con punto decimal, notación científica y cifras.
    puente.py       Lo que la interfaz web puede pedirle a Python.
    escritorio.py   Punto de entrada: abre la ventana (pywebview).
    recursos/       interfaz.html (se construye desde interfaz/) e iconos.

De la versión 4 (ya no se usa al abrir la aplicación):

    tema.py         Colores y fuentes del tema oscuro.
    animacion.py    Animaciones por tiempo real (solo Qt).
    graficas/       La curva 3D y la suma de Riemann (QPainter).
    ui/             Ventana, controles e hilo de cálculo (PySide6).
    app.py          Punto de entrada de la versión 4.

El núcleo matemático original está en perimetro_viviani.py (raíz del
repositorio) y no depende de nada de este paquete.
"""

NOMBRE_APP = "Perímetro de la Ventana de Viviani"
__version__ = "5.1.0"
