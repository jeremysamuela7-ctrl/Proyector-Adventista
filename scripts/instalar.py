"""Instalador local por usuario. Requiere el ZIP contiguo de la misma compilación."""
import ctypes
import hashlib
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, BadZipFile


def instalar(zip_path, destino, esperado):
    if destino.exists():
        raise FileExistsError("Ya existe la carpeta de esta versión. Se conserva intacta.")
    with zip_path.open("rb") as archivo:
        if hashlib.file_digest(archivo, "sha256").hexdigest() != esperado:
            raise ValueError("El ZIP no coincide con esta compilación.")
        archivo.seek(0)
        destino.parent.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=destino.parent) as tmp, ZipFile(archivo) as z:
            raiz = Path(tmp) / "app"
            for nombre in z.namelist():
                if not (raiz / nombre).resolve().is_relative_to(raiz.resolve()):
                    raise ValueError("Ruta de archivo no válida.")
            z.extractall(raiz)
            if not (raiz / "ProyectorAdventistaBeta.exe").is_file():
                raise ValueError("Distribución incompleta.")
            raiz.rename(destino)


def main():
    mensaje = ctypes.windll.user32.MessageBoxW
    titulo = "Proyector Adventista · Beta 2"
    destino = Path(os.environ["LOCALAPPDATA"]) / "Programs" / "ProyectorAdventistaBeta" / "0.16.0b2"
    if mensaje(None, f"¿Instalar para este usuario en {destino}?", titulo, 0x124) != 6:
        return
    try:
        suma = Path(__file__).with_name("SHA256SUMS.txt").read_text(encoding="ascii")
        digest, nombre = suma.split()
        instalar(Path(sys.executable).with_name(nombre), destino, digest)
    except (OSError, ValueError, BadZipFile) as exc:
        mensaje(None, str(exc), titulo, 16)
        return
    mensaje(None, "Instalación terminada. Abre ProyectorAdventistaBeta.exe en la carpeta siguiente.", titulo, 64)
    os.startfile(destino)


if __name__ == "__main__":
    main()
