# Perímetro de la Ventana de Viviani

Aplicación de escritorio para Windows (ESPOL, Cálculo Vectorial). Cuatro
estudiantes deben poder explicar el código en la sustentación: prefiere lo
simple y comentado.

- Interfaz, identificadores, comentarios, commits y documentos van en español.
- `perimetro_viviani.py` es la referencia matemática. `src/viviani/calculo.py`
  hace la misma suma y debe coincidir con ella (error relativo
  menor que 1e-12).
- `perimetro_simple.py` es el programa que se explica en la sustentación: no
  depende de los demás archivos y debe seguir siendo corto y para principiantes.
  La aplicación lo usa hasta n = 1000; con n mayor, `calculo.py` usa numpy.
- La aplicación muestra punto decimal; la versión de consola, coma.
- Si cambia el comportamiento, actualiza `docs/EXPLICACION.md`, porque con ese
  documento se estudia la sustentación.
- La interfaz se edita en `interfaz/` (React). `src/viviani/recursos/interfaz.html`
  es generado: no lo edites a mano, reconstrúyelo.
- `docs/decisiones.md` explica por qué se hizo cada cosa. `docs/DISENO.md` es
  el primer diseño y solo tiene valor histórico.

## Comandos

Desde la raíz del repositorio:

```powershell
.\scripts\ejecutar.ps1                  # crea .venv la primera vez y abre la aplicación
.venv\Scripts\python -m unittest        # todas las pruebas
.venv\Scripts\python -m unittest tests.test_calculo   # un solo archivo
.venv\Scripts\ruff check .              # estilo y errores comunes
.venv\Scripts\ruff format .             # formato
npm --prefix interfaz install           # una vez, solo para modificar la interfaz
npm --prefix interfaz run construir     # genera recursos\interfaz.html
.\scripts\construir.ps1 -Modo onedir    # .exe en dist\ (onedir, onefile o ambos)
```

Instala paquetes solo con `.venv\Scripts\python -m pip`, para no alterar el
Python del sistema.

## Forma de trabajo

- Prueba una vez lo que cambiaste y ejecuta todas las pruebas una vez al final.
  Revisa más a fondo solo los cambios en el cálculo y los errores difíciles de
  reproducir.
- Haz lo que se pidió. Si ves otra mejora, anótala al final sin aplicarla.
- No uses subagentes salvo que de verdad hagan falta.
- Trabaja en una rama, no en `main`. Pregunta antes de hacer push, tocar `main`,
  reescribir el historial, borrar archivos o descargar algo grande.
- Si un permiso o un hook bloquea un comando, explica qué hacía falta en vez de
  buscar otra forma de ejecutarlo.
