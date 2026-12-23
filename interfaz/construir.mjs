// Uso: npm install (la primera vez) y después: npm run construir
// Construye la interfaz en UN solo archivo HTML (sin internet ni servidor).
import { execSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { build } from "esbuild";

mkdirSync("dist", { recursive: true });
execSync("npx tailwindcss -i src/estilos.css -o dist/tailwind.css --minify", { stdio: "pipe" });
const js = await build({
  entryPoints: ["src/principal.jsx"], bundle: true, minify: true, write: false,
  logLevel: "error", format: "iife", jsx: "automatic", loader: { ".svg": "dataurl" }, define: { "process.env.NODE_ENV": '"production"' },
});
const css = await build({
  stdin: { resolveDir: process.cwd(), loader: "css", contents: '@import "./dist/tailwind.css"; @import "katex/dist/katex.min.css";' },
  bundle: true, minify: true, write: false,
  loader: { ".woff2": "dataurl", ".woff": "empty", ".ttf": "empty" },
});
const seguro = js.outputFiles[0].text.replaceAll("</script", "<\\/script");
const SALIDA = "../src/viviani/recursos/interfaz.html"; // la que abre la aplicación
writeFileSync(SALIDA, `<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Ventana de Viviani 5.2</title>
<style>${css.outputFiles[0].text}</style></head><body><div id="raiz"></div><script>${seguro}</script></body></html>`);
console.log(SALIDA, Math.round(readFileSync(SALIDA).length / 1024), "KB");
