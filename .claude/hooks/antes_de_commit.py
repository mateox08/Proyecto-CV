"""Hook de Claude Code: revisa el proyecto antes de cada `git commit`.

Claude Code lo ejecuta antes de cada comando y le pasa los datos en JSON por la
entrada estándar. Si el comando no es un commit, no hace nada. Si lo es, lo
bloquea (código de salida 2) cuando la rama es `main` o cuando fallan las
pruebas o ruff. Claude lee el motivo y puede corregirlo.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
# "git commit", también con opciones en medio: "git -C carpeta commit"
COMMIT = re.compile(r"\bgit(?:\.exe)?(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+commit(?![\w-])")
REVISIONES = {
    "las pruebas": ["-m", "unittest"],
    "ruff check": ["-m", "ruff", "check", "."],
    "ruff format": ["-m", "ruff", "format", "--check", "."],
}


def ejecutar(orden):
    return subprocess.run(
        orden,
        cwd=RAIZ,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def bloquear(motivo):
    print(motivo, file=sys.stderr)
    sys.exit(2)


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    datos = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    if not COMMIT.search(datos.get("tool_input", {}).get("command", "")):
        return

    rama = ejecutar(["git", "branch", "--show-current"]).stdout.strip()
    if rama == "main":
        bloquear("No se hacen commits en main: crea antes una rama, en otro comando.")

    for nombre, argumentos in REVISIONES.items():
        resultado = ejecutar([sys.executable, *argumentos])
        if resultado.returncode != 0:
            salida = (resultado.stdout + resultado.stderr)[-4000:]
            bloquear(f"Commit bloqueado: falla {nombre}.\n{salida}")


if __name__ == "__main__":
    main()
