"""Preparación de lotes. Nunca ejecuta SQL procedente del archivo importado."""
from collections import defaultdict
import re
import sqlite3
from core.himnos import TITULOS, normalizar


def letras_db(ruta):
    grupos = defaultdict(dict)
    with sqlite3.connect(ruta.resolve().as_uri()+"?mode=ro&immutable=1", uri=True) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        for numero, parte, linea in db.execute("""
            SELECT h.number,v.number,c.content FROM hymn h
            JOIN verse v ON h.id=v.hymnId JOIN verseContent c ON c.verseId=v.id
            WHERE h.versionId=1 ORDER BY h.number,v.number,c.ordering"""):
            if numero in TITULOS and linea.strip():
                grupos[numero].setdefault(parte, []).append(" ".join(linea.split()))
    db.close()
    for n, secciones in grupos.items():
        bloques = []
        for parte in sorted(secciones, key=lambda x: (x==0, x)):
            etiqueta = "[Coro]" if parte == 0 and len(secciones)>1 else f"[Estrofa {parte or 1}]"
            bloques.append(etiqueta+"\n"+"\n".join(secciones[parte]))
        yield n, "letra", "\n\n".join(bloques)


def carpeta(ruta):
    for f in ruta.rglob("*"):
        if not f.is_file() or f.is_symlink():
            continue
        ext = f.suffix.lower()
        if ext not in (".txt", ".mp3", ".wav", ".flac", ".m4a"):
            continue
        m = re.match(r"^(?:himno[ _-]*)?(\d{1,3})(?=$|[ ._–-])", f.stem, re.I)
        if not m or int(m[1]) not in TITULOS or not f.stat().st_size:
            continue
        n = int(m[1])
        if ext == ".txt":
            if f.stat().st_size <= 100000:
                letra = f.read_text(encoding="utf-8-sig").strip()
                if letra:
                    yield n, "letra", letra
        else:
            nombre = normalizar(str(f.relative_to(ruta)))
            if not re.search(r"cantad[oa]|a[ _-]*cap+el+a|con voz|vocal", nombre):
                yield n, "audio", str(f.resolve())


def preparar(origen, actuales):
    candidatos = defaultdict(set)
    for n,campo,valor in origen:
        if not actuales.get(n, {}).get(campo):
            candidatos[n,campo].add(valor)
    salida = {n:dict(d) for n,d in actuales.items()}
    conteo = {"letra":0, "audio":0}
    repetidos = []
    for (n,campo), valores in candidatos.items():
        if len(valores) != 1:
            repetidos.append(n)
            continue
        salida.setdefault(n, {"letra":"", "audio":""})[campo] = valores.pop()
        conteo[campo] += 1
    return salida, conteo, sorted(set(repetidos))
