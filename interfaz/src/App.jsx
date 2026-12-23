import { BorderBeam } from "border-beam";
import katex from "katex";
import { animate, useMotionValue, useReducedMotion } from "motion/react";
import { useCallback, useEffect, useRef, useState } from "react";
import { ThinkingOrb } from "thinking-orbs";
import { Banda } from "./Banda.jsx";
import { Escena } from "./Escena.jsx";
import { RulerSlider } from "./beui/range-slider-ruler.tsx";
import { SplitFlap } from "./beui/split-flap.tsx";
import logo from "./logo.svg";
import { calcular, validar } from "./puente.js";

/** Hueco de la frase donde se escribe un dato. Ante un error se sacude (transitions.dev). */
function Dato({ valor, cambiar, error, etiqueta, sacudida, alPulsar }) {
  return (
    <span key={error ? sacudida : "bien"} className={`dato ${error ? "is-error is-shaking" : ""}`}>
      <input aria-label={etiqueta} aria-invalid={!!error} value={valor} spellCheck={false}
        style={{ width: `${Math.max(1, Math.min(valor.length, 9)) + 0.4}ch` }}
        onKeyDown={alPulsar} onFocus={(e) => e.target.select()} onChange={(e) => cambiar(e.target.value)} />
    </span>
  );
}

async function copiar(texto) {
  try {
    await navigator.clipboard.writeText(texto);
  } catch { // si la ventana no da permiso, se copia desde un campo temporal
    const campo = document.body.appendChild(document.createElement("textarea"));
    campo.value = texto; campo.select();
    document.execCommand("copy");
    campo.remove();
  }
}

const Tex = ({ children }) => (
  <div className="tex" dangerouslySetInnerHTML={{ __html: katex.renderToString(children, { displayMode: true }) }} />
);

export function App() {
  const quieto = useReducedMotion() ?? false;
  const [textoR, setTextoR] = useState("5"), [textoN, setTextoN] = useState("20");
  const [res, setRes] = useState(null), [ocupado, setOcupado] = useState(false);
  const [desenrollando, setDesenrollando] = useState(false), [sacudida, setSacudida] = useState(0);
  const [activa, setActiva] = useState(null), [copiado, setCopiado] = useState(false);
  const progreso = useMotionValue(0), punta = useRef(null), turno = useRef(0);
  const dialogoFormula = useRef(null), dialogoCreditos = useRef(null);
  // Lo que Python dijo de los textos actuales
  const [revision, setRevision] = useState({ R: 5, n: 20, errorR: "", errorN: "" });
  const { R, n, errorR, errorN } = revision, error = errorR || errorN;
  const hayResultado = res !== null;

  /** Manda los textos a Python. Devuelve la respuesta, o null si ya hay otra más nueva. */
  const pedir = useCallback(async (funcion) => {
    const mio = ++turno.current;
    const aviso = setTimeout(() => setOcupado(true), 300); // solo si tarda
    const r = await funcion(textoR, textoN);
    clearTimeout(aviso);
    if (mio !== turno.current || r.cancelado) return null;
    setOcupado(false); setRevision(r);
    if (r.resultado) { setActiva(null); setRes(r.resultado); }
    return r;
  }, [textoR, textoN]);

  const desenrollar = async () => {
    const r = await pedir(calcular);
    if (!r) return;
    if (!r.resultado) return setSacudida((s) => s + 1);
    progreso.set(0); setDesenrollando(true);
    animate(progreso, 1, { duration: quieto ? 0 : 3.2, ease: [0.45, 0, 0.2, 1] }).then(() => setDesenrollando(false));
  };

  // Antes del primer cálculo solo se revisan los datos; después, cambiar R o n
  // actualiza todo al instante.
  useEffect(() => { pedir(hayResultado ? calcular : validar); }, [pedir]); // eslint-disable-line

  // ↑ multiplica n por 10 y ↓ lo divide, sin salir del rango permitido
  const pasoDeN = (e) => {
    if (!n || (e.key !== "ArrowUp" && e.key !== "ArrowDown")) return;
    e.preventDefault();
    setTextoN(String(e.key === "ArrowUp" ? Math.min(n * 10, 10_000_000) : Math.max(1, Math.floor(n / 10))));
  };
  useEffect(() => { // Esc salta la animación del hilo
    const saltar = (e) => {
      if (e.key !== "Escape" || !progreso.isAnimating()) return;
      progreso.stop(); progreso.set(1); setDesenrollando(false);
    };
    window.addEventListener("keydown", saltar);
    return () => window.removeEventListener("keydown", saltar);
  }, [progreso]);

  const alArrastrar = (p) => { progreso.stop(); setDesenrollando(false); progreso.set(p); };
  const texto = res?.texto ?? "0.000000", iguales = res?.iguales ?? 0;
  const barra = res && activa != null ? res.barras[activa] : null;

  return (
    <main>
      <header>
        <h1><img src={logo} alt="" />Ventana de Viviani</h1>
        <nav>
          <button onClick={() => dialogoFormula.current.showModal()}>Fórmula</button>
          <button onClick={() => dialogoCreditos.current.showModal()}>Créditos</button>
        </nav>
      </header>

      <Escena progreso={progreso} punta={punta} resultado={res} activa={activa} quieto={quieto} />

      <form className="frase" onSubmit={(e) => { e.preventDefault(); desenrollar(); }}>
        <p>
          En una esfera de <Dato valor={textoR} cambiar={setTextoR} error={errorR} sacudida={sacudida} etiqueta="Radio R en centímetros" /> cm de radio,
          el borde de la ventana, medido en <Dato valor={textoN} cambiar={setTextoN} error={errorN} sacudida={sacudida} alPulsar={pasoDeN} etiqueta="Número de subintervalos n" /> trozos, mide
        </p>
        <div className="medida">
          <div className={`tablero ${res ? "" : "vacio"}`}>
            <SplitFlap value={texto} length={Math.max(texto.length, 9)} align="right" characters=" 0123456789.E-"
              className="fichas" tileClassName="ficha" />
            <span className="subraya" style={{
              left: `${(Math.max(texto.length, 9) - texto.length) / Math.max(texto.length, 9) * 100}%`,
              width: `${(iguales / Math.max(texto.length, 9)) * 100}%` }} />
          </div>
          <span className="unidad">cm</span>
        </div>
        <p className="lectura" role="status">
          {ocupado ? <><ThinkingOrb state="solving" size={20} theme="light" /> Sumando {textoN} trozos</>
            : error ? <strong>{error}</strong>
            : barra ? <>{res.agrupado ? "Grupo" : "Trozo"} {activa + 1}: {barra.textoProducto} = <b>{barra.textoTrozo} cm</b></>
            : res ? <><b>{res.cifras} de 16</b> cifras correctas. Error: {res.error} cm ({res.errorRelativo} %)</>
            : "Presione Enter para desenrollar el hilo sobre la regla."}
        </p>
        <div className="acciones">
          <BorderBeam size="sm" theme="dark" colorVariant="ocean" active={desenrollando || ocupado}>
            <button type="submit" className="calcular">Calcular</button>
          </BorderBeam>
          <button type="button" className="copiar" disabled={!res} onClick={async () => {
            await copiar(res.textoCopiar);
            setCopiado(true); setTimeout(() => setCopiado(false), 1400);
          }}>{copiado ? "Copiado" : "Copiar resultado"}</button>
        </div>
        <p className="etiqueta-n">Arrastre para cambiar el número de trozos</p>
        <RulerSlider min={0} max={120} step={1} gap={11} majorEvery={10} value={Math.min(n ?? 1, 120)}
          onValueChange={(v) => setTextoN(String(Math.max(1, v)))} aria-label="Número de trozos, de 1 a 120" className="regla-n" />
      </form>

      <Banda resultado={res} R={R ?? res?.R ?? 1} progreso={progreso} punta={punta} activa={activa} setActiva={setActiva} alArrastrar={alArrastrar} />

      <dialog ref={dialogoFormula} onClick={(e) => e.target === e.currentTarget && e.target.close()}>
        <div>
          <h2>De la curva a la suma</h2>
          <Tex>{String.raw`\mathbf r(t)=\left(R\cos^2 t,\;R\,\mathrm{sen}\,t\cos t,\;R\,\mathrm{sen}\,t\right)`}</Tex>
          <Tex>{String.raw`L=\int_0^{2\pi}\lVert\mathbf r'(t)\rVert\,dt=\int_0^{2\pi}R\sqrt{1+\cos^2 t}\;dt`}</Tex>
          <Tex>{String.raw`L\approx\sum_{i=1}^{n}f(t_i)\,\Delta t,\qquad t_i=\left(i-\tfrac12\right)\Delta t`}</Tex>
          <Tex>{String.raw`\Delta t=\frac{2\pi}{${n ?? "n"}}${n ? `=${(2 * Math.PI / n).toPrecision(6)}` : ""},\qquad R=${R ?? "R"}\ \text{cm}`}</Tex>
          <form method="dialog"><button className="copiar">Cerrar</button></form>
        </div>
      </dialog>
      <dialog ref={dialogoCreditos} onClick={(e) => e.target === e.currentTarget && e.target.close()}>
        <div>
          <h2>Créditos</h2>
          <p>Darlyn Acosta<br />Juan Carrasco<br />Juan Espinoza<br />Mateo Saltos</p>
          <p>Profesora: Dra. Soveny Solís</p>
          <p>Versión 5.2</p>
          <form method="dialog"><button className="copiar">Cerrar</button></form>
        </div>
      </dialog>
    </main>
  );
}
