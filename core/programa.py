import json
import os
from pathlib import Path

from PySide6.QtCore import QIODevice, QSaveFile


def directorio_beta():
    """La beta no lee ni sobrescribe datos de otras instalaciones."""
    base = os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share"
    return Path(base) / "ProyectorAdventistaBeta"


def ruta_local():
    return directorio_beta() / "programa.json"


def validar_referencia(valor):
    """Los programas importados no pueden cargar rutas UNC ni URL externas."""
    if not isinstance(valor, str):
        raise ValueError("Ruta inválida")
    normal = valor.strip().replace(chr(92), "/")
    if normal.startswith("//") or "://" in normal or "\x00" in normal:
        raise ValueError("El programa solo admite archivos locales")


def cargar(ruta):
    try:
        filas = json.loads(ruta.read_text(encoding="utf-8"))
    except RecursionError as exc:
        raise ValueError("Programa demasiado anidado") from exc
    if not isinstance(filas, list) or not all(
        isinstance(f, list) and len(f) in (2,3) and all(isinstance(s, str) for s in f[:2])
        and (len(f)==2 or isinstance(f[2], (str,dict)))
        for f in filas
    ):
        raise ValueError("Programa dañado")
    for fila in filas:
        if len(fila) != 3:
            continue
        meta = fila[2]
        if isinstance(meta, str):
            validar_referencia(meta)
            continue
        validar_referencia(meta.get("fondo", ""))
        if isinstance(meta.get("estilo"), dict):
            validar_referencia(meta["estilo"].get("fondo", ""))
        tipo=meta.get("tipo")
        if tipo=="himno":
            if (type(meta.get("numero")) is not int or not 1<=meta["numero"]<=614
                    or meta.get("pista") not in ("audio","cantado","acapella")):
                raise ValueError("Himno inválido")
        elif tipo=="lectura":
            if (not isinstance(meta.get("cita"),str) or not fila[1].strip()
                    or not isinstance(meta.get("version",""), str)):
                raise ValueError("Lectura inválida")
        elif tipo is not None:
            raise ValueError("Actividad desconocida")
    return filas


def guardar(ruta, filas):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    archivo = QSaveFile(str(ruta))
    datos = json.dumps(filas, ensure_ascii=False).encode("utf-8")
    if not archivo.open(QIODevice.WriteOnly) or archivo.write(datos) != len(datos) or not archivo.commit():
        raise OSError(archivo.errorString())
