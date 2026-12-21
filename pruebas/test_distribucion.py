"""Regresiones de los recursos de la distribución Windows."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
from zipfile import ZipFile

import pytest

RAIZ = Path(__file__).resolve().parents[1]
AVISOS = ("LICENSES/ffmpeg-9.0.2.tar.xz-LICENSE.md",
          "LICENSES/zlib-1.3.1.tar.gz-LICENSE", "LICENSES/Qt-atribuciones")


@pytest.mark.parametrize("nombre", AVISOS)
def test_avisos_obligatorios(nombre, tmp_path):
    from interfaz.licencias import TEXTOS
    assert nombre in TEXTOS.values()
    assert (RAIZ / nombre).stat().st_size > 500
    # El compilador debe identificar la ausencia antes de crear el destino.
    script = tmp_path / "scripts/windows/compilar.py"
    script.parent.mkdir(parents=True)
    shutil.copyfile(RAIZ / "scripts/windows/compilar.py", script)
    for carpeta in ("docs", "LICENSES", "scripts/windows", "recursos"):
        shutil.copytree(RAIZ / carpeta, tmp_path / carpeta, dirs_exist_ok=True)
    for archivo in ("LICENSE", "README.md", "README.en.md", "ROADMAP.md", "CHANGELOG.md",
                    "CONTRIBUTING.md", "SECURITY.md", "requirements.txt", "pyproject.toml", "uv.lock"):
        shutil.copyfile(RAIZ / archivo, tmp_path / archivo)
    (tmp_path / nombre).unlink()
    destino = tmp_path / "dist"
    r = subprocess.run([sys.executable, str(script), str(destino)], capture_output=True,
                       timeout=30, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert r.returncode and nombre in r.stderr.decode().replace(chr(92), "/")
    assert not destino.exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Compilador de Windows")
def test_distribucion_windows(tmp_path):
    destino = tmp_path / "dist"
    subprocess.run([sys.executable, str(RAIZ / "scripts/windows/compilar.py"), str(destino)],
                   check=True, timeout=120)
    for archivo in ("Proyector-Adventista-Portable-x64.zip", "Proyector-Adventista-0.16.0b3-fuentes.zip"):
        with ZipFile(destino / archivo) as z:
            for ruta in (*AVISOS, "docs/manual/Manual-Proyector-Adventista-R3.pdf",
                         "docs/manual/README.md", "docs/manual/Culto-de-ensayo.culto"):
                assert z.read(ruta) == (RAIZ / ruta).read_bytes()
            if "fuentes" in archivo:
                for ruta in ("README.md", "docs/DATOS.md", "docs/screenshots/portada.png"):
                    assert z.read(ruta) == (RAIZ / ruta).read_bytes()


def test_icono_windows(aplicacion):
    from app import configurar_icono
    from PySide6.QtWidgets import QWidget
    anterior = aplicacion.windowIcon()
    try:
        configurar_icono(aplicacion)
        ventana = QWidget()
        icono = ventana.windowIcon()
        assert {16, 32, 48, 256} <= {s.width() for s in icono.availableSizes()}
        assert not icono.pixmap(32, 32).isNull()
    finally:
        aplicacion.setWindowIcon(anterior)
