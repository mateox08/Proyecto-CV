import { useMotionValueEvent } from "motion/react";
import { useCallback, useLayoutEffect, useRef, useState } from "react";
import { DOS_PI, RAZON, largoHasta } from "./matematica.js";

const ALTO_BARRAS = 104, BASE = 118, REGLA = 172, TOPE_F = Math.SQRT2;
const MARGEN_REGLA = 8.89; // largo de regla con R = 1: cabe hasta n = 1

/** Paso "redondo" (1, 2 o 5 × 10ᵏ) para que la regla tenga unas 8 marcas. */
function pasoRedondo(total) {
  const bruto = total / 8, b = 10 ** Math.floor(Math.log10(bruto));
  return b * ([1, 2, 5, 10].find((m) => m * b >= bruto) ?? 10);
}
const numero = (x) => (x >= 1e5 || (x > 0 && x < 1e-2) ? x.toExponential(0) : String(Number(x.toPrecision(6))));

/** Barras de Riemann arriba, regla abajo: el área de cada barra es el largo de su trozo de hilo. */
export function Banda({ resultado, R, progreso, punta, activa, setActiva, alArrastrar }) {
  const svg = useRef(null), recorteT = useRef(null), recorteL = useRef(null), asa = useRef(null);
  const [ancho, setAncho] = useState(1200);
  useLayoutEffect(() => {
    const o = new ResizeObserver(([e]) => setAncho(e.contentRect.width));
    o.observe(svg.current);
    return () => o.disconnect();
  }, []);

  const px = ancho / MARGEN_REGLA; // píxeles por unidad de largo (R = 1)
  const xT = (t) => (t / DOS_PI) * RAZON * px;
  const barras = resultado?.barras;

  const colocar = useCallback((p) => {
    const l = barras ? largoHasta(barras, p * DOS_PI) * px : 0;
    recorteT.current?.setAttribute("width", Math.max(0, p * RAZON * px));
    recorteL.current?.setAttribute("width", Math.max(0, l));
    asa.current?.setAttribute("transform", `translate(${l} ${REGLA})`);
    const r = svg.current.getBoundingClientRect();
    punta.current = { x: r.left + l, y: r.top + REGLA };
  }, [barras, px, punta]);
  useLayoutEffect(() => colocar(progreso.get()));
  useMotionValueEvent(progreso, "change", colocar);

  const total = MARGEN_REGLA * R, paso = pasoRedondo(total), marcas = [];
  for (let i = 0; i * paso <= total; i++) marcas.push(i * paso);
  const curvaF = Array.from({ length: 121 }, (_, i) => {
    const t = (i / 120) * DOS_PI;
    return `${xT(t)},${BASE - (Math.sqrt(1 + Math.cos(t) ** 2) / TOPE_F) * ALTO_BARRAS}`;
  }).join(" ");
  const hueco = barras && barras.length <= 60 ? 1.5 : 0;
  const mover = (e) => {
    const r = svg.current.getBoundingClientRect();
    alArrastrar(Math.min(1, Math.max(0, (e.clientX - r.left) / (RAZON * px))));
  };
  const fin = barras ? resultado.largo * px : 0;

  return (
    <svg ref={svg} className="banda" height="222" aria-label="Suma de Riemann y regla en centímetros">
      <defs>
        {/* Trama tomada de la variante "hatched" de EvilCharts */}
        <pattern id="trama" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
          <rect width="5" height="5" fill="var(--hilo)" fillOpacity=".22" />
          <rect width="1.5" height="5" fill="var(--hilo)" />
        </pattern>
        <clipPath id="hastaT"><rect ref={recorteT} x="0" y="0" height="222" width="0" /></clipPath>
        <clipPath id="hastaL"><rect ref={recorteL} x="0" y="0" height="222" width="0" /></clipPath>
      </defs>

      {barras && [false, true].map((lleno) => (
        <g key={String(lleno)} clipPath={lleno ? "url(#hastaT)" : undefined}>
          {barras.map((b, k) => {
            const marcada = activa != null && (k === activa || k === activa + 1);
            const h = (b.f / TOPE_F) * ALTO_BARRAS, x = xT(b.t0);
            const x2 = xT(b.t1);
            return (
              <g key={k}>
                <rect x={x + hueco / 2} y={BASE - h} width={Math.max(0.5, x2 - x - hueco)} height={h}
                  fill={!lleno ? "var(--tinta)" : k === activa ? "var(--tinta)" : "url(#trama)"} fillOpacity={lleno ? 1 : 0.09} />
                {lleno && barras.length <= 60 && (
                  <path d={`M${x} ${BASE + 3} C${x} ${BASE + 26} ${b.l0 * px} ${REGLA - 30} ${b.l0 * px} ${REGLA - 7}`}
                    stroke={marcada ? "var(--tinta)" : "var(--hilo)"} strokeOpacity={marcada ? 1 : 0.4} fill="none" />
                )}
              </g>
            );
          })}
        </g>
      ))}
      <polyline points={curvaF} fill="none" stroke="var(--tinta)" strokeWidth="1.6" />

      {["0", "π/2", "π", "3π/2", "2π"].map((s, i) => (
        <text key={s} x={xT((i * Math.PI) / 2)} y={BASE + 17} className="marca-t" textAnchor={i === 0 ? "start" : "middle"}>{s}</text>
      ))}
      <text x={xT(DOS_PI) + 14} y={BASE - 78} className="nota">f(t) = R√(1 + cos²t)</text>

      {marcas.map((m, i) => (
        <g key={m}>
          <line x1={(m / R) * px} x2={(m / R) * px} y1={REGLA + 8} y2={REGLA + 20} stroke="var(--tinta)" />
          {[1, 2, 3, 4].map((j) => ((m + (j * paso) / 5) <= total ? (
            <line key={j} x1={((m + (j * paso) / 5) / R) * px} x2={((m + (j * paso) / 5) / R) * px}
              y1={REGLA + 8} y2={REGLA + 14} stroke="var(--tinta)" strokeOpacity=".5" />) : null))}
          <text x={(m / R) * px} y={REGLA + 37} className="marca" textAnchor={i === 0 ? "start" : "middle"}>{numero(m)}{i === 0 ? " cm" : ""}</text>
        </g>
      ))}
      <line x1="0" x2={ancho} y1={REGLA + 8} y2={REGLA + 8} stroke="var(--tinta)" />

      {/* Marca del valor de control: la distancia hasta ella ES el error */}
      <line x1={RAZON * px} x2={RAZON * px} y1={REGLA - 16} y2={REGLA + 20} stroke="var(--tinta)" strokeWidth="2" />
      <text x={RAZON * px + 8} y={REGLA - 8} className="nota">largo real</text>

      {barras && (
        <g clipPath="url(#hastaL)">
          <line x1="0" x2={fin} y1={REGLA} y2={REGLA} stroke="var(--hilo)" strokeWidth="5" />
          {activa != null && barras[activa] && (
            <line x1={barras[activa].l0 * px} x2={(barras[activa].l0 + barras[activa].trozo) * px}
              y1={REGLA} y2={REGLA} stroke="var(--tinta)" strokeWidth="7" />
          )}
          {barras.length <= 60 && barras.map((b, k) => (
            <circle key={k} cx={b.l0 * px} cy={REGLA} r="3.6" fill="var(--papel)" stroke="var(--hilo)" strokeWidth="1.8" />
          ))}
        </g>
      )}

      {barras?.map((b, k) => ( // zonas invisibles para el mouse
        <rect key={k} x={xT(b.t0)} width={xT(b.t1) - xT(b.t0)} y="8" height={BASE - 8} fill="transparent"
          onPointerEnter={() => setActiva(k)} onPointerLeave={() => setActiva(null)} />
      ))}
      {barras && (
        <g ref={asa} className="asa" tabIndex={0} role="slider" aria-label="Hilo desenrollado" aria-valuemin={0} aria-valuemax={100}
          aria-valuenow={Math.round(progreso.get() * 100)}
          onKeyDown={(e) => {
            const d = { ArrowRight: 0.02, ArrowLeft: -0.02 }[e.key];
            if (d) alArrastrar(Math.min(1, Math.max(0, progreso.get() + d)));
          }}
          onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); mover(e); }}
          onPointerMove={(e) => e.currentTarget.hasPointerCapture(e.pointerId) && mover(e)}>
          <circle r="20" fill="transparent" />
          <circle r="9" fill="var(--hilo)" stroke="var(--papel)" strokeWidth="2.5" />
        </g>
      )}
    </svg>
  );
}
