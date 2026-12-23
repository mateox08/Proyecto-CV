# Perímetro de la Ventana de Viviani

Proyecto de Cálculo Vectorial (ESPOL, PAO II 2026-2027). El programa aproxima el
perímetro de la Ventana de Viviani generada por una esfera de radio R (en cm),
mediante una suma de Riemann de la función subintegral de la longitud de arco.

Hay tres programas que hacen el mismo cálculo:

- **Programa sencillo** (`perimetro_simple.py`): pide R y n y muestra el perímetro
  aproximado, nada más. Es el que se explica en la sustentación, y la aplicación
  lo usa para calcular el perímetro hasta n = 1000.
- **Aplicación de escritorio** (`viviani_app.py` o el `.exe`), versión 5.2: mide
  el perímetro con un hilo. El hilo recorre el borde de la ventana abierta en una
  esfera hueca y, al calcular, se desenrolla sobre una regla en centímetros. El
  área de cada rectángulo de Riemann es el largo de su trozo de hilo, y la
  distancia hasta la marca "largo real" es el error.
- **Versión de consola** (`perimetro_viviani.py`): el núcleo matemático, sin
  librerías externas.

![Interfaz de la aplicación](docs/capturas/interfaz-v5.png)

## Fundamento matemático

Parametrización de la curva (t ∈ [0, 2π]):

    r(t) = (R cos²t, R sen t cos t, R sen t)

Longitud de arco:

    L = ∫₀^{2π} ‖r′(t)‖ dt = ∫₀^{2π} R √(1 + cos²t) dt

La integral no tiene antiderivada elemental, por lo que se aproxima con

    L ≈ Σ f(tᵢ) Δt,    Δt = 2π / n,    f(t) = R √(1 + cos²t)

tomando tᵢ en el punto medio de cada subintervalo.

Valor de control: L = 4√2 · R · E(1/2) ≈ 7.640395578 · R, donde E es la
integral elíptica completa de segunda especie (verificado con scipy).

## Usar el ejecutable

No necesita Python, pero sí WebView2, que ya viene con Windows 11. Descomprima `PerimetroViviani-onedir.zip` y abra
`PerimetroViviani\PerimetroViviani.exe` (o use el archivo único
`PerimetroViviani.exe`).

1. Escriba el radio R (cm) y el número de subintervalos n.
2. Presione **Enter** o **Calcular**.
3. Después del primer cálculo, cambiar R o n actualiza todo al instante. También
   puede arrastrar la regla pequeña para cambiar n.
4. Pase el mouse sobre un rectángulo para ver su trozo de hilo en la regla y en la
   esfera. Arrastre la punta del hilo para enrollarlo, o la esfera para girarla.

| Tecla | Acción |
|---|---|
| Enter | Calcular |
| ↑ / ↓ en el campo n | Multiplicar o dividir n entre 10 |
| Esc | Cerrar una ventana emergente o saltar la animación |
| ← / → sobre la punta del hilo | Enrollar o desenrollar |

Windows SmartScreen o el antivirus pueden avisar al abrir un `.exe` que no está
firmado (es un falso positivo frecuente con PyInstaller). Si ocurre, elija
"Más información → Ejecutar de todas formas".

## Instalar para desarrollo

Requiere Windows y Python de 64 bits. Se desarrolló y probó solo con Python 3.15.

```powershell
.\scripts\ejecutar.ps1
```

La primera vez crea el entorno virtual `.venv` e instala las dependencias de
`requirements-dev.txt` (versiones fijadas; la lista completa congelada está en
`requirements-lock.txt`). Después abre la aplicación.

Equivalente a mano:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe viviani_app.py
```

Programa sencillo y versión de consola (no necesitan nada instalado):

```powershell
python perimetro_simple.py
python perimetro_viviani.py
```

## Modificar la interfaz

Solo para esto hace falta Node. El código está en `interfaz/` y se construye en un
único archivo, `src/viviani/recursos/interfaz.html`:

```powershell
npm --prefix interfaz install
npm --prefix interfaz run construir
```

## Probar

```powershell
.venv\Scripts\python.exe -m unittest -v
.venv\Scripts\ruff.exe check .
```

Las pruebas comprueban, entre otras cosas, que L/R = 7.640395578, que la versión
rápida (numpy) coincide con la de consola y todos los mensajes de validación.

## Construir el ejecutable

```powershell
.\scripts\construir.ps1              # los dos modos
.\scripts\construir.ps1 -Modo onedir
.\scripts\construir.ps1 -Modo onefile
```

Primero ejecuta las pruebas; si pasan, construye con PyInstaller según
`viviani.spec` y deja el resultado en `dist\` (que no se sube a git).

Medido en un portátil con Windows 11 (2026-12-22, versión 5):

| Modo | Resultado | Tamaño |
|---|---|---|
| Carpeta (`onedir`) | `dist\PerimetroViviani\` | 56 MB |
| Archivo único (`onefile`) | `dist\PerimetroViviani.exe` | 24 MB |

El archivo único tarda más en mostrar algo porque primero se descomprime en
una carpeta temporal (eso ocurre antes de que el programa pueda dibujar).

El icono del `.exe` sale de `src/viviani/recursos/icono.ico`; si se cambia el
logo (`scripts/generar_icono.py`), se regenera con
`.venv\Scripts\python.exe scripts\generar_icono.py` y después se reconstruye la
interfaz.

Cada versión se publica en GitHub Releases con el `.exe` y el zip del modo
carpeta adjuntos.

Para grabar el video conviene el modo carpeta (abre más rápido). Para entregar
o enviar, el archivo único es más cómodo; el zip del modo carpeta suele dar
menos avisos del antivirus, porque el archivo único se descomprime en una
carpeta temporal cada vez que se abre.

## Versiones

| Versión | Dónde está | Aspecto |
|---|---|---|
| 1.0 | etiqueta `v1.0` (rama `feature/interfaz-grafica`) | Tema claro con tarjetas |
| 2.0 | etiquetas `v2.0` y `v2.1` | Tema oscuro grafito; la curva 3D ocupa el centro, resultados y Riemann juntos a la derecha, créditos con efecto vidrio, pantalla de carga e icono |
| 3.0 | etiqueta `v3.0` | Distribución orbital con tarjetas de vidrio; tema plateado; sin matplotlib (todo con QPainter); cilindro, cometa y puntos de muestra en 3D enlazados con Riemann; fórmulas bien dibujadas; cifras correctas; pulsos de luz; sonidos de marimba |
| 4.0 | etiqueta `v4.0` | Estabilidad numérica con radios extremos (sin desbordes intermedios); exponentes reales `<sup>` y con `QPainter` en resultados, fórmula y gráficas; botón **Copiar**; ajuste automático del tamaño del perímetro; nitidez HiDPI del fondo y la escena 3D; marcas simbólicas (`−R`, `R/2`, `R`) en radios científicos; orden de profundidad de los puntos de muestra; correcciones en créditos, pausa/reanudación de la órbita y validación |
| 4.1 | etiqueta `v4.1` | Sonidos sin latencia (`SND_FILENAME \| SND_ASYNC` con WAV temporales, ~0.2 ms frente a ~1.2 s con `SND_MEMORY`) y rediseño orbital de la pantalla de créditos (astrolabio estático, fichas 2×2 con monograma y ficha destacada de cátedra) |
| 4.2 | etiqueta `v4.2` | Se eliminan todos los sonidos; pantalla de créditos más compacta: sin logo, título, encabezados de sección ni pista de teclado, solo la versión, los integrantes y la profesora, con monogramas centrados |
| 5.0 | etiqueta `v5.0` | Interfaz nueva hecha con React dentro de una ventana de pywebview: el hilo que se desenrolla sobre la regla, esfera hueca con sombras y paleta "Plano" (azul sobre blanco). El cálculo sigue en Python |
| 5.1 | etiqueta `v5.1` | Mismo aspecto que la 5.0. Se agrega `perimetro_simple.py`, el programa corto que se explica en la sustentación |
| 5.2 | etiqueta `v5.2` | Mismo aspecto. La aplicación calcula el perímetro con `perimetro_simple.py` hasta n = 1000 (con n mayor usa numpy) y se borra el código de la versión 4 |

Para ver una versión anterior: `git checkout v1.0` o `git checkout v2.0`
(y `git checkout main` para regresar).

## Estructura

| Ruta | Contenido |
|---|---|
| `perimetro_simple.py` | Programa corto para explicar: solo pide R y n y hace la suma |
| `perimetro_viviani.py` | Núcleo matemático y versión de consola |
| `test_perimetro_viviani.py` | Pruebas del núcleo |
| `viviani_app.py` | Lanzador de la aplicación de escritorio |
| `src/viviani/` | Código de la aplicación en Python (cálculo, validación, ventana) |
| `interfaz/` | Código de la interfaz (React) |
| `tests/` | Pruebas de la aplicación |
| `scripts/` | `ejecutar.ps1`, `construir.ps1` y `generar_icono.py` |
| `docs/EXPLICACION.md` | Cómo está organizado el código, en lenguaje sencillo |
| `docs/decisiones.md` | Por qué se eligió PySide6 (ADR-001) y por qué la versión 5 usa React y pywebview (ADR-005) |
| `docs/DISENO.md` | Primer diseño de la interfaz (histórico) |
| `AGENTS.md`, `CLAUDE.md`, `.claude/` | Instrucciones, permisos y hook para trabajar con asistentes de IA |
| `viviani.spec` | Receta de PyInstaller |

## Integrantes

- Darlyn Acosta
- Juan Carrasco
- Juan Espinoza
- Mateo Saltos

Profesora: Dra. Soveny Solís
