"""Compilar después de compilar.py, usando la misma carpeta de destino."""
import sys
import subprocess
from pathlib import Path

destino = Path(sys.argv[1] if len(sys.argv) > 1 else "dist").resolve()
if not (destino / "SHA256SUMS.txt").is_file():
    raise SystemExit("Ejecuta primero scripts/compilar.py")
if (destino / "InstalarBeta.exe").exists():
    raise SystemExit("Ya existe el instalador")
tmp = destino / "build"
subprocess.run([sys.executable, "-m", "PyInstaller", "--windowed", "--onefile",
                "--noupx", "--name", "InstalarBeta", "--distpath", destino,
                "--workpath", tmp, "--specpath", tmp, "--add-data",
                str(destino / "SHA256SUMS.txt") + ";.",
                Path(__file__).with_name("instalar.py").resolve()], check=True)
