// Geometría para DIBUJAR. El perímetro no se calcula aquí: lo hace Python
// (src/viviani/calculo.py) y llega por el puente (src/viviani/puente.py).
export const DOS_PI = 2 * Math.PI;
export const RAZON = 7.640395578055425; // L / R: dónde va la marca "largo real"

export const curva = (t) => {
  const c = Math.cos(t), s = Math.sin(t);
  return [c * c, s * c, s];
};
// ¿El punto está dentro del cilindro (x − 1/2)² + y² < 1/4?
export const enHueco = (x, y) => (x - 0.5) ** 2 + y * y < 0.25;

/** Largo de hilo (en radios) desenrollado cuando la curva va por t. */
export function largoHasta(barras, t) {
  let k = barras.findIndex((b) => t <= b.t1);
  if (k < 0) k = barras.length - 1;
  const b = barras[k];
  return b.l0 + b.trozo * Math.min(1, Math.max(0, (t - b.t0) / (b.t1 - b.t0)));
}
