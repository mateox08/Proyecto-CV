import { useEffect, useRef } from "react";
import { DOS_PI, curva, enHueco } from "./matematica.js";
import { PALETA as col, rgb } from "./paleta.js";
import { FRAGMENTOS, VERTICES } from "./sombreador.js";

const ELEVACION = 0.36;
const MUESTRAS = 480;
const PUNTOS = Array.from({ length: MUESTRAS + 1 }, (_, i) => curva((i / MUESTRAS) * DOS_PI));

function prepararGL(lienzo) {
  const gl = lienzo.getContext("webgl", { premultipliedAlpha: true, alpha: true });
  if (!gl) return null;
  const prog = gl.createProgram();
  for (const [tipo, texto] of [[gl.VERTEX_SHADER, VERTICES], [gl.FRAGMENT_SHADER, FRAGMENTOS]]) {
    const s = gl.createShader(tipo);
    gl.shaderSource(s, texto);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(s));
    gl.attachShader(prog, s);
  }
  gl.linkProgram(prog);
  gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const a = gl.getAttribLocation(prog, "a");
  gl.enableVertexAttribArray(a);
  gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
  const u = Object.fromEntries(["centro", "escala", "M", "luz", "claro", "oscuro", "sombraColor", "fuerza"].map((k) => [k, gl.getUniformLocation(prog, k)]));
  return { gl, u };
}

/** Esfera, hilo sobre la esfera y tramo de hilo que cae hasta la regla. */
export function Escena({ progreso, punta, resultado, activa, quieto }) {
  const caja = useRef(null), yeso = useRef(null), hilo = useRef(null);
  const datos = useRef({});
  datos.current = { resultado, activa };
  const camara = useRef({ giro: 0, arrastre: null });

  useEffect(() => {
    const listo = prepararGL(yeso.current);
    const ctx = hilo.current.getContext("2d");
    let cuadro, reloj = 0, antes = performance.now();

    const dibujar = (ahora) => {
      cuadro = requestAnimationFrame(dibujar);
      const cam = camara.current;
      if (!cam.arrastre && !quieto) reloj += Math.min(ahora - antes, 50) / 1000;
      antes = ahora;
      const az = -0.62 + 0.3 * Math.sin(reloj * 0.28) + cam.giro;
      const ce = Math.cos(ELEVACION), se = Math.sin(ELEVACION), ca = Math.cos(az), sa = Math.sin(az);
      const der = [-sa, ca, 0], arr = [-se * ca, -se * sa, ce], fre = [ce * ca, ce * sa, se];

      const r = caja.current.getBoundingClientRect(), dpr = Math.min(devicePixelRatio, 2);
      const radio = Math.min(r.width * 0.36, r.height * 0.43);
      const cx = r.width * 0.5, cy = r.height * 0.47;

      if (listo) {
        const { gl, u } = listo, W = Math.round(r.width * dpr), H = Math.round(r.height * dpr);
        if (yeso.current.width !== W || yeso.current.height !== H) Object.assign(yeso.current, { width: W, height: H });
        gl.viewport(0, 0, W, H);
        gl.uniform2f(u.centro, cx * dpr, H - cy * dpr);
        gl.uniform1f(u.escala, radio * dpr);
        gl.uniformMatrix3fv(u.M, false, [...der, ...arr, ...fre]);
        const al = az + 0.5, el = 1.0; // la luz viene de arriba y de un lado
        gl.uniform3f(u.luz, Math.cos(el) * Math.cos(al), Math.cos(el) * Math.sin(al), Math.sin(el));
        gl.uniform3fv(u.claro, rgb(col.claro));
        gl.uniform3fv(u.oscuro, rgb(col.oscuro));
        gl.uniform3fv(u.sombraColor, rgb(col.sombra));
        gl.uniform1f(u.fuerza, col.fuerza);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
      }

      // El lienzo del hilo cubre toda la ventana para poder llegar a la regla.
      const VW = innerWidth, VH = innerHeight;
      if (hilo.current.width !== Math.round(VW * dpr) || hilo.current.height !== Math.round(VH * dpr))
        Object.assign(hilo.current, { width: Math.round(VW * dpr), height: Math.round(VH * dpr) });
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, VW, VH);
      const X0 = r.left + cx, Y0 = r.top + cy;
      const ver = ([x, y, z]) => {
        const zc = x * fre[0] + y * fre[1] + z * fre[2];
        return {
          x: X0 + radio * (x * der[0] + y * der[1]),
          y: Y0 - radio * (x * arr[0] + y * arr[1] + z * arr[2]),
          // Detrás solo se ve si el rayo entra por la ventana
          frente: zc > -0.02, visible: zc > -0.02 || enHueco(x - 2 * zc * fre[0], y - 2 * zc * fre[1]),
        };
      };
      const pts = PUNTOS.map(ver), p = progreso.get(), desde = Math.round(p * MUESTRAS);
      const trazo = (i0, i1, frente, color, ancho) => {
        ctx.beginPath();
        let abajo = false;
        for (let i = i0; i <= i1; i++) {
          const q = pts[i];
          if (!q.visible || q.frente !== frente) { abajo = false; continue; }
          abajo ? ctx.lineTo(q.x, q.y) : ctx.moveTo(q.x, q.y);
          abajo = true;
        }
        ctx.strokeStyle = color; ctx.lineWidth = ancho; ctx.lineCap = ctx.lineJoin = "round";
        ctx.stroke();
      };
      trazo(0, desde, true, col.hilo + "73", 1.4); // huella del hilo ya desenrollado
      trazo(desde, MUESTRAS, false, col.hiloAtras, 2.4);
      trazo(desde, MUESTRAS, true, col.hilo, 4.6);

      const { resultado: res, activa: k } = datos.current;
      if (res) {
        if (res.barras.length <= 60) {
          for (const b of res.barras) { // nudos entre trozos
            if (b.t0 < p * DOS_PI) continue;
            const q = ver(curva(b.t0));
            if (!q.visible) continue;
            ctx.beginPath(); ctx.arc(q.x, q.y, q.frente ? 3.6 : 2.4, 0, DOS_PI);
            ctx.fillStyle = col.claro; ctx.fill();
            ctx.lineWidth = 1.8; ctx.strokeStyle = q.frente ? col.hilo : col.hiloAtras; ctx.stroke();
          }
        }
        if (k != null && res.barras[k]) { // trozo señalado con el mouse
          const { t0, t1 } = res.barras[k];
          const i0 = Math.floor((t0 / DOS_PI) * MUESTRAS), i1 = Math.ceil((t1 / DOS_PI) * MUESTRAS);
          trazo(i0, i1, false, col.tinta, 4); trazo(i0, i1, true, col.tinta, 7);
        }
      }
      if (p > 0.001 && p < 0.999 && punta.current) { // hilo en el aire
        const q = ver(curva(p * DOS_PI)), f = punta.current;
        ctx.beginPath(); ctx.moveTo(q.x, q.y);
        ctx.bezierCurveTo(q.x, q.y + (f.y - q.y) * 0.55, f.x + (q.x - f.x) * 0.25, f.y, f.x, f.y);
        ctx.strokeStyle = col.hilo; ctx.lineWidth = 3; ctx.stroke();
      }
    };
    cuadro = requestAnimationFrame(dibujar);
    return () => cancelAnimationFrame(cuadro);
  }, [progreso, punta, quieto]);

  return (
    <div
      ref={caja}
      className="escena"
      onPointerDown={(e) => {
        e.currentTarget.setPointerCapture(e.pointerId);
        camara.current.arrastre = { x: e.clientX, giro: camara.current.giro };
      }}
      onPointerMove={(e) => {
        const a = camara.current.arrastre;
        if (a) camara.current.giro = a.giro - (e.clientX - a.x) * 0.008;
      }}
      onPointerUp={() => (camara.current.arrastre = null)}
      onPointerCancel={() => (camara.current.arrastre = null)}
    >
      <canvas ref={yeso} className="yeso" role="img"
        aria-label="Esfera hueca con la ventana de Viviani y el hilo rojo que recorre su borde" />
      <canvas ref={hilo} className="hilo" aria-hidden="true" />
    </div>
  );
}
