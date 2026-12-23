# -*- mode: python ; coding: utf-8 -*-
"""Receta de PyInstaller para "Perímetro de la Ventana de Viviani".

Sirve para los dos modos; se elige con la variable de entorno VIVIANI_MODO:

    onedir   (por defecto)  carpeta dist\\PerimetroViviani\\ con el .exe y sus
                            librerías al lado. Abre más rápido.
    onefile                 un único dist\\PerimetroViviani.exe que se descomprime
                            en una carpeta temporal en cada arranque (más lento).

Uso directo (lo normal es scripts\\construir.ps1, que además prueba antes):

    $env:VIVIANI_MODO = "onedir"
    .venv\\Scripts\\python.exe -m PyInstaller viviani.spec --noconfirm --clean ^
        --distpath dist --workpath build\\onedir

Si algún día el .exe falla al abrir con "No module named ...", quite esa
exclusión de la lista EXCLUIR.
"""

import os
from pathlib import Path

# SPECPATH la define PyInstaller: es la carpeta donde está este archivo.
RAIZ = Path(SPECPATH).resolve()  # noqa: F821

MODO = os.environ.get("VIVIANI_MODO", "onedir").strip().lower()
if MODO not in ("onedir", "onefile"):
    raise SystemExit(f"VIVIANI_MODO debe ser 'onedir' o 'onefile', no '{MODO}'.")

NOMBRE = "PerimetroViviani"
# Icono del .exe (se genera con scripts/generar_icono.py)
ICONO = str(RAIZ / "src" / "viviani" / "recursos" / "icono.ico")

# --- Qué NO se incluye -----------------------------------------------------
EXCLUIR = [
    # Bibliotecas que la aplicación no usa pero pueden estar instaladas en .venv
    # (PySide6 era de la versión 4; scipy, Pillow y matplotlib son de desarrollo).
    "PySide6", "shiboken6", "PyQt5", "PyQt6", "PySide2",
    "tkinter", "_tkinter", "scipy", "PIL", "matplotlib",
    "pydoc", "test",
    "pkg_resources", "IPython", "pytest",
    # Pruebas internas de numpy.
    "numpy.testing", "numpy.tests",
    # Ojo: ssl, distutils y setuptools NO se pueden excluir. pywebview importa
    # ssl siempre, y cffi menciona los otros dos: excluirlos detiene PyInstaller.
]

# Trozos de archivos de datos/binarios que se descartan después del análisis.
# Se comparan con la ruta de destino dentro del paquete (en minúsculas).
DESCARTAR = [
    "numpy/tests", "numpy/_core/tests",
    "webview/lib/pywebview-android.jar",  # solo sirve en Android
    # (las carpetas webview/lib/runtimes se conservan: pywebview las busca todas)
]


def _se_descarta(destino):
    ruta = str(destino).replace("\\", "/").lower()
    return any(d in ruta for d in DESCARTAR)


a = Analysis(  # noqa: F821
    [str(RAIZ / "viviani_app.py")],
    pathex=[str(RAIZ), str(RAIZ / "src")],
    binaries=[],
    # (origen, destino dentro del paquete). escritorio.py busca la interfaz con
    # una ruta relativa a su propio __file__: .../viviani/recursos/interfaz.html
    datas=[(str(RAIZ / "src" / "viviani" / "recursos"), "viviani/recursos")],
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=EXCLUIR,
    noarchive=False,
)

a.binaries = [b for b in a.binaries if not _se_descarta(b[0])]
a.datas = [d for d in a.datas if not _se_descarta(d[0])]

pyz = PYZ(a.pure)  # noqa: F821

if MODO == "onefile":
    exe = EXE(  # noqa: F821
        pyz, a.scripts, a.binaries, a.datas, [],
        name=NOMBRE,
        icon=ICONO,
        console=False,       # ventana normal, sin consola negra
        upx=False,           # sin UPX (más rápido y menos falsos positivos)
        debug=False,
        strip=False,
    )
else:
    exe = EXE(  # noqa: F821
        pyz, a.scripts, [],
        exclude_binaries=True,
        name=NOMBRE,
        icon=ICONO,
        console=False,
        upx=False,
        debug=False,
        strip=False,
    )
    coll = COLLECT(  # noqa: F821
        exe, a.binaries, a.datas,
        name=NOMBRE,
        upx=False,
        strip=False,
    )

# --- Permiso para las DLL de un zip descargado ------------------------------
# Windows marca como "de internet" lo que se extrae de un zip descargado, y .NET
# no carga esas DLL: la aplicación fallaba con "Failed to resolve
# Python.Runtime.Loader.Initialize". Este archivo, junto al .exe, lo permite.
# En modo onefile no hace falta: el .exe extrae sus archivos sin esa marca.
if MODO == "onedir":
    (Path(DISTPATH) / "PerimetroViviani" / "PerimetroViviani.exe.config").write_text(  # noqa: F821
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<configuration>\n"
        '  <runtime><loadFromRemoteSources enabled="true"/></runtime>\n'
        "</configuration>\n",
        encoding="utf-8",
    )
