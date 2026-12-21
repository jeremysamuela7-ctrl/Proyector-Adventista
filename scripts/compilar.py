"""Compilación local para revisión. No publica artefactos."""
import hashlib
from pathlib import Path
import platform
import subprocess
import sys
import zipfile

base = Path(__file__).resolve().parents[1]
destino = Path(sys.argv[1] if len(sys.argv)>1 else "dist").resolve()
nombre = "ProyectorAdventistaBeta"
if sys.platform != "win32" or platform.machine().lower() not in ("amd64", "x86_64"):
    raise SystemExit("Se necesita Windows x64")
destino.mkdir(parents=True, exist_ok=False)
tmp = destino / "build"
subprocess.run([sys.executable, "-m", "PyInstaller", "--windowed", "--onedir",
                "--icon", str(base / "recursos/proyector.ico"),
                "--add-data", str(base / "recursos/proyector.ico") + ";recursos",
                "--add-data", str(base / "docs/manual") + ";docs/manual", "--noupx", "--name", nombre,
                "--distpath", destino, "--specpath", tmp, "--workpath", tmp,
                base / "app.py"], cwd=base, check=True)
carpeta = destino / nombre
if not any(carpeta.rglob("ffmpegmediaplugin.dll")):
    raise SystemExit("Falta FFmpeg")
zip_ruta = destino / (nombre + "-win64.zip")
with zipfile.ZipFile(zip_ruta, "x", zipfile.ZIP_DEFLATED, compresslevel=4) as z:
    for archivo in sorted(carpeta.rglob("*")):
        if archivo.is_file():
            z.write(archivo, archivo.relative_to(carpeta))
with zip_ruta.open("rb") as f:
    digest = hashlib.file_digest(f, "sha256").hexdigest()
print(digest, zip_ruta.name)
(destino / "SHA256SUMS.txt").write_text(digest + "  " + zip_ruta.name + "\n", encoding="ascii")
