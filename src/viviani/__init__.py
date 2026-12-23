"""Aplicación de escritorio: Perímetro de la Ventana de Viviani.

Organización del paquete (ver docs/EXPLICACION.md):

    calculo.py      Usa perimetro_simple.py; con n grande, numpy por bloques.
    validacion.py   Revisión de los textos que escribe el usuario, sin interfaz.
    formato.py      Números con punto decimal, notación científica y cifras.
    puente.py       Lo que la interfaz web puede pedirle a Python.
    escritorio.py   Punto de entrada: abre la ventana (pywebview).
    recursos/       interfaz.html (se construye desde interfaz/) e iconos.

El núcleo matemático original está en perimetro_viviani.py (raíz del
repositorio) y no depende de nada de este paquete.
"""

NOMBRE_APP = "Perímetro de la Ventana de Viviani"
__version__ = "5.2.0"
