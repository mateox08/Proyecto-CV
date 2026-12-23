// Acceso a los métodos de Python. pywebview los publica en window.pywebview.api
// un instante después de abrir la página y avisa con el evento "pywebviewready".
const listo = new Promise((resolver) => {
  if (window.pywebview?.api) resolver(window.pywebview.api);
  else window.addEventListener("pywebviewready", () => resolver(window.pywebview.api), { once: true });
});
export const validar = async (R, n) => (await listo).validar(R, n);
export const calcular = async (R, n) => (await listo).calcular(R, n);
