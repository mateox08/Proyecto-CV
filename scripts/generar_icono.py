"""Genera el logo de la versión 5: la esfera con su ventana, desenrollándose.

Uso (desde la raíz del repositorio):

    .venv\\Scripts\\python.exe scripts\\generar_icono.py

El disco es la esfera, el hueco blanco es la Ventana de Viviani (la curva real,
proyectada) y la cinta recta de abajo es el perímetro puesto sobre la regla.

Crea tres archivos:
    src/viviani/recursos/icono.png   512 x 512
    src/viviani/recursos/icono.ico   varios tamaños (16 a 256), para el .exe
    interfaz/src/logo.svg            para el encabezado de la aplicación

Después hay que reconstruir la interfaz: npm --prefix interfaz run construir
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
RECURSOS = RAIZ / "src" / "viviani" / "recursos"
TAMANOS_ICO = [16, 24, 32, 48, 64, 128, 256]

AZUL = "#1D43F5"  # el hilo de la paleta "Plano"
BLANCO = "#FFFFFF"

# Medidas del dibujo, en un cuadro de 100 x 100
LADO = 100
CENTRO = (45, 50)
RADIO = 43
GROSOR_CINTA = 11
GIRO, ELEVACION = -0.45, 0.36  # desde dónde se mira la esfera (radianes)
ESCALA_VENTANA = 0.9  # deja un borde azul alrededor del hueco


def lobulo(desde, hasta, pasos=60):
    """Puntos de r(t) = (cos²t, sen t cos t, sen t) vistos desde la cámara."""
    puntos = []
    for i in range(pasos + 1):
        t = desde + (hasta - desde) * i / pasos
        x, y, z = math.cos(t) ** 2, math.sin(t) * math.cos(t), math.sin(t)
        derecha = -x * math.sin(GIRO) + y * math.cos(GIRO)
        hacia_mi = x * math.cos(GIRO) + y * math.sin(GIRO)
        arriba = z * math.cos(ELEVACION) - hacia_mi * math.sin(ELEVACION)
        escala = RADIO * ESCALA_VENTANA
        puntos.append((CENTRO[0] + derecha * escala, CENTRO[1] - arriba * escala))
    return puntos


# La curva pasa dos veces por el punto doble: cada vuelta cierra un lóbulo.
VENTANA = [lobulo(0, math.pi), lobulo(math.pi, 2 * math.pi)]
SUELO = CENTRO[1] + RADIO
CINTA = (CENTRO[0], SUELO - GROSOR_CINTA, LADO - 1, SUELO)


def imagen(lado):
    """El logo en un cuadro de `lado` píxeles (se dibuja 8 veces más grande)."""
    k = lado * 8 / LADO
    lienzo = Image.new("RGBA", (lado * 8, lado * 8), (0, 0, 0, 0))
    pincel = ImageDraw.Draw(lienzo)
    (x, y), r = CENTRO, RADIO
    pincel.ellipse([v * k for v in (x - r, y - r, x + r, y + r)], fill=AZUL)
    pincel.rectangle([v * k for v in CINTA], fill=AZUL)
    for puntos in VENTANA:
        pincel.polygon([(px * k, py * k) for px, py in puntos], fill=BLANCO)
    return lienzo.resize((lado, lado), Image.Resampling.LANCZOS)


def svg():
    """El mismo dibujo como SVG, nítido en cualquier tamaño."""
    x0, y0, x1, y1 = CINTA
    trazos = "".join(
        "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in puntos) + "Z"
        for puntos in VENTANA
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LADO} {LADO}">'
        f'<circle cx="{CENTRO[0]}" cy="{CENTRO[1]}" r="{RADIO}" fill="{AZUL}"/>'
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{AZUL}"/>'
        f'<path d="{trazos}" fill="{BLANCO}"/></svg>\n'
    )


def main():
    imagen(512).save(RECURSOS / "icono.png")
    # Cada tamaño se dibuja por separado (más nítido que achicar uno grande)
    capas = [imagen(lado) for lado in TAMANOS_ICO]
    capas[-1].save(
        RECURSOS / "icono.ico",
        sizes=[(lado, lado) for lado in TAMANOS_ICO],
        append_images=capas[:-1],
    )
    (RAIZ / "interfaz" / "src" / "logo.svg").write_text(svg(), encoding="utf-8")
    print("Listo: icono.png, icono.ico y logo.svg")


if __name__ == "__main__":
    main()
