# Cómo está organizado el código

Guía para que cualquier integrante pueda explicar el programa en la
sustentación. No hace falta saber React para seguirla.

## 1. La idea en una frase

El programa calcula la longitud de la Ventana de Viviani sumando áreas de
rectángulos (suma de Riemann) y la compara con un valor de control conocido.

    r(t) = (R cos²t, R sen t cos t, R sen t),   t ∈ [0, 2π]
    f(t) = ‖r′(t)‖ = R·√(1 + cos²t)
    L ≈ Σ f(tᵢ)·Δt,   con Δt = 2π / n  y  tᵢ = (i − ½)·Δt
    Valor de control: L = 7.640395578·R

## 2. Tres programas, un mismo cálculo

| Programa | Cómo se ejecuta | Para qué sirve |
|---|---|---|
| Sencillo | `python perimetro_simple.py` | Solo lo esencial: pide R y n y hace la suma. Es el que **se explica**. No depende de los demás archivos. |
| Consola | `python perimetro_viviani.py` | Versión con validación y errores, sin librerías externas. Es el **núcleo matemático**. |
| Ventana | `python viviani_app.py` (o el `.exe`) | Lo mismo, con el hilo, la regla y las gráficas. |

La versión de ventana **no vuelve a inventar la matemática**: toma de
`perimetro_viviani.py` las constantes (el intervalo, el máximo de n y el valor
de control). Las pruebas automáticas exigen que los tres den el mismo resultado.

## 3. Mapa de archivos

```
perimetro_simple.py         El programa corto que se explica
perimetro_viviani.py        Núcleo: funcion_subintegral() y suma_de_riemann()
test_perimetro_viviani.py   Pruebas del núcleo
viviani_app.py              Lanzador de la ventana

src/viviani/
  calculo.py       La misma suma, por bloques y con numpy (rápida y cancelable)
  validacion.py    Revisa lo que el usuario escribe en R y n
  formato.py       Escribe los números (punto decimal, 10⁻⁴, cifras correctas)
  puente.py        Lo que la interfaz puede pedirle a Python
  escritorio.py    Abre la ventana
  recursos/        interfaz.html (generado) e iconos

interfaz/src/      La interfaz: lo que se ve y se toca
  App.jsx          La frase, el resultado y los botones
  Escena.jsx       La esfera y el hilo
  sombreador.js    Luz y sombra de la esfera (corre en la tarjeta gráfica)
  Banda.jsx        Los rectángulos de Riemann y la regla
  puente.js        Llama a puente.py
  beui/            Componentes de la librería beUI (no los escribimos nosotros)

tests/             Pruebas automáticas de cada pieza
docs/              Este documento, el diseño y las decisiones
scripts/           Atajos para ejecutar y para construir el .exe
```

`tema.py`, `animacion.py`, `graficas/`, `ui/` y `app.py` son de la versión 4 y ya no
se usan al abrir la aplicación.

Regla que se cumple en todo el proyecto: **las piezas de arriba no conocen a
las de abajo**. `calculo.py`, `validacion.py` y `formato.py` no
saben que existe una ventana; por eso se pueden probar solas y explicar por
separado.

## 4. Qué pasa cuando se presiona Enter

1. **`App.jsx`** toma el texto de los dos campos y se lo manda a Python, tal como
   está escrito: `calcular("5", "20")`.
2. **`puente.py`** recibe los textos y los pasa a **`validacion.py`**.
   `validar_radio("7.5")` devuelve `(7.5, "")`; `validar_radio("abc")` devuelve
   `(None, "Escriba un número, por ejemplo 5 o 7.5.")`. Si hay un mensaje, vuelve a
   la interfaz, el campo se sacude y no se calcula.
3. **`calculo.py`** hace la suma. Cada petición corre en su propio **hilo de
   ejecución**, así la ventana no se congela ni con n = 10 000 000.
4. **`puente.py`** arma un diccionario con los números para dibujar y los textos
   ya escritos por **`formato.py`**.
5. **`App.jsx`** muestra el perímetro en el tablero de fichas y anima un solo
   número, el **progreso** `p`, de 0 a 1.
6. **`Escena.jsx`** y **`Banda.jsx`** miran ese mismo `p`: una quita de la esfera el
   hilo hasta t = 2π·p y la otra pone ese mismo hilo sobre la regla. Por eso van
   siempre sincronizadas.

JavaScript **no calcula el perímetro**: solo dibuja lo que Python le entrega.

## 5. Las piezas, una por una

### 5.1 `perimetro_viviani.py` (núcleo)

`suma_de_riemann(radio, n, metodo)` es un `for` que recorre los n
subintervalos, calcula el punto de muestra `t_i` y acumula `f(t_i)`. Al final
multiplica por `delta_t`. El `metodo` decide dónde cae `t_i` dentro de cada
subintervalo: 0 (izquierda), 0.5 (punto medio) o 1 (derecha). La ventana usa
siempre el punto medio.

### 5.2 `calculo.py` (la misma suma, más rápida)

Un `for` de Python con diez millones de vueltas tarda varios segundos. Aquí
se usa **numpy**, que hace la misma operación sobre un millón de valores de
una sola vez:

```python
i = np.arange(inicio, fin)  # 0, 1, 2, ... (un bloque)
rapidez = np.sqrt(1 + np.cos(T_INICIAL + (i + 0.5) * delta_t) ** 2)
suma_unit += float(np.sum(rapidez))
```

Se acumula primero con `R = 1` y se multiplica por `R` al final: así no hay
desbordamientos intermedios ni advertencias con radios enormes. Se avanza
**por bloques de 1 000 000** por dos razones: no llenar la memoria
y poder, entre un bloque y otro, avisar el progreso y preguntar si el usuario
canceló (con Esc).

Cuando n es mayor que 120 no tiene sentido dibujar n rectángulos (no se
verían). Se dibujan 120 barras; cada una agrupa varios subintervalos y su
altura es el **promedio** de f en el grupo, de modo que el área total dibujada
es exactamente la suma calculada. La ventana lo avisa con un texto.

### 5.3 `validacion.py`

Dos funciones, `validar_radio` y `validar_subintervalos`. Devuelven siempre
una pareja `(valor, mensaje)`. Casos que cubren: campo vacío, letras, `nan`,
`inf`, cero, negativos, decimales en n (`10.5`), miles con punto (`1.000`),
n mayor que 10 000 000. En R se acepta punto o coma al escribir; los
resultados se muestran siempre con punto decimal.

### 5.4 `formato.py`

- `formatear_decimal(38.2016729)` → `38.201673`.
- `formatear_cientifico(0.0003049)` → `3.049 × 10⁻⁴`, y `partes_exponente` /
  `con_exponente` permiten dibujar exponentes reales (`<sup>` en HTML o a mano
  en `QPainter`, porque la fuente de Windows no tiene el signo menos en
  superíndice).
- `formatear_entero(10000000)` → `10 000 000`.
- `cifras_correctas(error_relativo)`: si el error relativo es 10⁻⁵, son 5
  cifras correctas. Con error 0 son 16, todo lo que cabe en un `float`.
- `prefijo_comun("38.201673", "38.201978")` → 6: cuántos caracteres coinciden
  al inicio. Con eso se pinta distinta la parte correcta del perímetro.

### 5.5 `puente.py` y `escritorio.py`

`escritorio.py` abre una ventana normal de Windows que por dentro muestra una
página (`interfaz.html`) con WebView2, el motor de Edge. No usa internet.

La clase `Puente` tiene dos métodos que la página puede llamar: `validar` y
`calcular`. Cada petición recibe un número. Si llega otra más nueva, la anterior ve
que su número ya no es el último y se cancela: por eso se puede arrastrar la regla
de n sin que se acumulen cálculos.

### 5.6 La interfaz

- **El logo.** El disco es la esfera, el hueco es la Ventana de Viviani (la curva
  real, proyectada) y la cinta recta es el perímetro sobre la regla. Lo dibuja
  `scripts/generar_icono.py`.
- **La frase.** Los datos se escriben dentro de una oración, no en un formulario.
- **El tablero de fichas.** La línea azul de abajo marca las cifras que coinciden
  con el valor de control.
- **La banda.** Arriba los rectángulos, abajo la regla. Un rectángulo tiene base Δt
  y altura f(tᵢ); su área f(tᵢ)·Δt es una longitud en centímetros, y es justo lo
  que mide su trozo de hilo. Las líneas curvas unen cada rectángulo con su trozo.
- **La marca "largo real"** está en 7.640395578·R. Lo que le falta o le sobra al
  hilo para llegar a ella es el error. Con n = 2 se ve a simple vista.

## 6. Cosas que conviene saber explicar

**¿Por qué el error baja tan rápido?** Porque f es una función suave y
periódica, y en ese caso la suma de Riemann con puntos equiespaciados converge
muchísimo más rápido de lo normal: con n = 4 hay 2 cifras correctas, con
n = 10 hay 5, con n = 20 hay 9 y con n ≈ 40 el error ya es del tamaño del
redondeo del computador (unas 16 cifras). A partir de ahí aumentar n no
mejora nada: por eso el error llega a mostrarse como 0 o como números del
orden de 10⁻¹⁵. Con ↑ en el campo n (multiplica n por 10) se ve en vivo.

**¿Qué tiene que ver el cilindro?** La Ventana de Viviani es la
intersección de la esfera x² + y² + z² = R² con el cilindro
(x − R/2)² + y² = (R/2)². En la interfaz el cilindro no se dibuja, pero es el que
abre el hueco: se quita todo punto de la esfera que esté dentro de él.

**¿Por qué el área de un rectángulo es un largo de hilo?** Porque f(t) = ‖r′(t)‖
es la rapidez con que se recorre la curva. Rapidez por tiempo da distancia: en un
intervalo pequeño Δt se avanza aproximadamente f(tᵢ)·Δt. Al sumar todos los trozos
se obtiene el perímetro. Donde la curva se recorre más rápido, el rectángulo es más
alto y su trozo de hilo es más largo.

**¿Cómo se dibuja la esfera?** `sombreador.js` es un programa corto que corre en la
tarjeta gráfica, una vez por cada píxel. Lanza un rayo desde el ojo y pregunta:

1. ¿Dónde toca la esfera? Se despeja z de x² + y² + z² = 1 (se usa R = 1).
2. ¿Ese punto está dentro del cilindro? Si no, se pinta la cara de afuera, más clara
   cuanto más de frente le da la luz (producto punto entre la normal y la luz).
3. Si está dentro, hay hueco: el rayo sigue y toca el borde cortado, la pared
   interior o sale por la otra ventana.

La sombra usa la misma idea al revés: desde un punto del piso se mira hacia la luz.
Si la esfera la tapa, hay sombra, salvo que el rayo pase por las dos ventanas.

**¿Cómo se dibuja el hilo en 3D?** En `Escena.jsx` cada punto (x, y, z) se proyecta
con tres productos punto: con la dirección "derecha" da la x de la pantalla, con
"arriba" da la y, y con la dirección hacia el ojo da la profundidad. Un punto de
atrás solo se dibuja si se ve a través de la ventana.

**¿Por qué solo punto medio?** El núcleo acepta izquierda, derecha y punto
medio, pero la ventana usa siempre punto medio: en esta curva los tres dan
prácticamente lo mismo (izquierda y derecha, exactamente lo mismo, porque
f(0) = f(2π)).

## 7. Cómo se comprueba que funciona

```
python -m unittest -v
```

Las pruebas revisan, entre otras cosas: que L/R sea 7.640395578; que
`calculo.py` y `suma_de_riemann` coincidan; cada mensaje de validación; el
formato de los números y las cifras correctas; que el hilo sobre la regla mida el
perímetro calculado; que una petición nueva cancele a la anterior;
y las piezas de la versión 4, que siguen en el repositorio.

## 8. Teclado

| Tecla | Acción |
|---|---|
| Enter | Calcular |
| ↑ / ↓ en el campo n | Multiplicar o dividir n entre 10 |
| Esc | Cerrar una ventana emergente o saltar la animación |
| ← / → sobre la punta del hilo | Enrollar o desenrollar |
