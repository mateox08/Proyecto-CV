// Paleta "Plano": papel blanco azulado, tinta azul marino e hilo azul cobalto.
export const PALETA = {
  pared: "#F3F5F9", tinta: "#0D1A4A", gris: "#4C5781", hilo: "#1D43F5", hiloAtras: "#142C9E",
  papel: "#FFFFFF", claro: "#FFFFFF", oscuro: "#8792B8", sombra: "#0D1A4A", fuerza: 0.24,
};
/** "#RRGGBB" → [r, g, b] de 0 a 1, como lo pide WebGL. */
export const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
