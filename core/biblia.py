import re
import sqlite3
import unicodedata
from pathlib import Path
from core.programa import directorio_beta
from contextlib import closing

LIBROS = """Génesis|Éxodo|Levítico|Números|Deuteronomio|Josué|Jueces|Rut|1 Samuel|2 Samuel|1 Reyes|2 Reyes|1 Crónicas|2 Crónicas|Esdras|Nehemías|Ester|Job|Salmos|Proverbios|Eclesiastés|Cantares|Isaías|Jeremías|Lamentaciones|Ezequiel|Daniel|Oseas|Joel|Amós|Abdías|Jonás|Miqueas|Nahúm|Habacuc|Sofonías|Hageo|Zacarías|Malaquías|Mateo|Marcos|Lucas|Juan|Hechos|Romanos|1 Corintios|2 Corintios|Gálatas|Efesios|Filipenses|Colosenses|1 Tesalonicenses|2 Tesalonicenses|1 Timoteo|2 Timoteo|Tito|Filemón|Hebreos|Santiago|1 Pedro|2 Pedro|1 Juan|2 Juan|3 Juan|Judas|Apocalipsis""".split("|")
ABREV = """gn ex lv nm dt jos jue rt 1s 2s 1r 2r 1cr 2cr esd neh est job sal pr ec cnt is jer lm ez dn os jl am abd jon mi nah hab sof hag zac mal mt mr lc jn hch ro 1co 2co ga ef fil col 1ts 2ts 1ti 2ti tit flm heb stg 1p 2p 1jn 2jn 3jn jud ap""".split()
CODIGOS = "GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SOL ISA JER LAM EZE DAN HOS JOE AMO OBA JON MIC NAH HAB ZEP HAG ZEC MAL MAT MAR LUK JOH ACT ROM 1CO 2CO GAL EPH PHI COL 1TH 2TH 1TI 2TI TIT PHM HEB JAM 1PE 2PE 1JO 2JO 3JO JUD REV".split()


def clave(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isalnum())


ALIAS = {clave(n): i for i, nombres in enumerate(zip(LIBROS, ABREV, strict=True)) for n in nombres}
ALIAS.update(salmo=18, gen=0, mc=40, luc=41, mat=39, rom=44, apo=65)


def crear_esquema(db):
    db.executescript("""
        CREATE TABLE versos(id INTEGER PRIMARY KEY, libro INT, cap INT, v INT, texto TEXT, UNIQUE(libro,cap,v));
        CREATE VIRTUAL TABLE frases USING fts5(texto, content='versos', content_rowid='id', tokenize='unicode61 remove_diacritics 2');
        """)


def importar(archivo, destino, *, permitir_vacios=False):
    with closing(sqlite3.connect(destino)) as db, db:
        crear_esquema(db)
        anterior = (-1,0,0)
        for linea in archivo.read_text(encoding="utf-8-sig").splitlines():
            if not linea.strip():
                continue
            campos = linea.split(None, 2)
            if permitir_vacios and len(campos)==2:
                campos.append("")
            codigo, cita, texto = campos
            c, v = map(int, cita.split(":"))
            actual = (CODIGOS.index(codigo), c, v)
            if actual <= anterior or min(c,v)<1 or (not permitir_vacios and not texto.strip()):
                raise ValueError("Versículo fuera de orden o vacío")
            anterior = actual
            db.execute("INSERT INTO versos VALUES(NULL,?,?,?,?)", (CODIGOS.index(codigo), c, v, texto))
        db.execute("INSERT INTO frases(frases) VALUES('rebuild')")
        db.execute("INSERT INTO frases(frases) VALUES('integrity-check')")
        if db.execute("SELECT count(*) FROM versos").fetchone()[0]!=31104 or db.execute(
                "SELECT count(*) FROM (SELECT DISTINCT libro,cap FROM versos)").fetchone()[0]!=1189:
            raise ValueError("Se requiere la edición completa de 66 libros")
        if db.execute("SELECT count(DISTINCT libro) FROM versos").fetchone()[0]!=66:
            raise ValueError("Faltan libros")


def demostracion():
    """Referencias de ejemplo con textos propios de prueba, únicamente en memoria."""
    db = sqlite3.connect(":memory:")
    crear_esquema(db)
    for libro in range(len(LIBROS)):
        capitulos = {1: 1}
        if LIBROS[libro] == "Juan":
            capitulos = dict.fromkeys(range(1, 22), 1)
            capitulos[3] = 36
        elif LIBROS[libro] == "Salmos":
            capitulos[119] = 176
        for cap, cantidad in capitulos.items():
            db.executemany("INSERT INTO versos VALUES(NULL,?,?,?,?)", (
                (libro, cap, v, f"Texto de demostración · Prueba de lectura {v}")
                for v in range(1, cantidad+1)))
    db.execute("INSERT INTO frases(frases) VALUES('rebuild')")
    db.commit()
    db.execute("PRAGMA query_only=ON")
    return db


def abrir_local(ruta):
    db = sqlite3.connect(ruta.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        if db.execute("PRAGMA quick_check(1)").fetchone() != ("ok",):
            raise ValueError("Base dañada")
        if [c[1] for c in db.execute("PRAGMA table_info(versos)")] != ["id","libro","cap","v","texto"]:
            raise ValueError("Esquema de lectura incompatible")
        db.execute("SELECT rowid FROM frases WHERE frases MATCH 'prueba' LIMIT 1").fetchone()
        anterior = (-1, 0, 0)
        libros = set()
        for orden, fila in enumerate(db.execute("SELECT * FROM versos ORDER BY id"), 1):
            identificador, libro, cap, v, texto = fila
            if (identificador != orden or not all(type(n) is int for n in (libro, cap, v))
                    or not 0 <= libro < len(LIBROS) or min(cap, v) < 1
                    or (libro,cap,v) <= anterior or not isinstance(texto, str)):
                raise ValueError("Fila de lectura incompatible")
            libros.add(libro)
            anterior = (libro,cap,v)
        if len(libros) != len(LIBROS) or not db.execute(
                "SELECT 1 FROM versos WHERE libro=? AND cap=3 AND v=16",
                (LIBROS.index("Juan"),)).fetchone():
            raise ValueError("Faltan libros o la lectura de la plantilla")
        return db
    except Exception:
        db.close()
        raise


class Biblia:
    def __init__(self, ruta=None):
        ruta = Path(ruta) if ruta else directorio_beta() / "biblia.sqlite"
        self.version = "DEMO"
        self.aviso = "Textos de demostración. Solo para ensayos."
        try:
            if ruta.exists():
                self.db = abrir_local(ruta)
                self.version = "LOCAL"
                self.aviso = "Edición aportada por el usuario."
                if self.db.execute("SELECT 1 FROM sqlite_schema WHERE type='table' AND name='fuente'").fetchone():
                    try:
                        fila = self.db.execute("SELECT aviso FROM fuente LIMIT 1").fetchone()
                        if fila and isinstance(fila[0], str) and fila[0].strip():
                            self.aviso = fila[0]
                    except sqlite3.Error:
                        pass
                return
        except (OSError, ValueError, sqlite3.Error):
            self.aviso = "Base local dañada o incompatible. Se usan textos de demostración."
        self.db = demostracion()

    def buscar(self, consulta):
        q = consulta.strip()[:150]
        q = re.sub(r"(?<=\d)\s*,\s*(?=\d)",":",q)
        q = re.sub(r"(?<=\d)\s+(?:al|a)\s+(?=\d)","-",q,flags=re.I)
        m = re.fullmatch(r"([123]?\s*[^\d:]+?)\s*(\d{1,3})(?:\s*:\s*(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?)?", q)
        if m:
            nombre, cap, ini, fin = m.groups()
            libro = ALIAS.get(clave(nombre))
            if libro is None:
                return []
            a, b = int(ini or 1), int(fin or ini or 999)
            filas = self.db.execute("SELECT * FROM versos WHERE libro=? AND cap=? AND v BETWEEN ? AND ? ORDER BY v",
                                    (libro, int(cap), a, b)).fetchall()
            if ini and len(filas) != b-a+1:
                return []
            return filas
        if clave(q) in ALIAS and ":" not in q:
            return self.buscar(q + " 1")
        if not q or ":" in q:
            return []
        frase = '"' + q.replace('"', '""') + '"'
        return self.db.execute("SELECT * FROM versos WHERE id IN (SELECT rowid FROM frases WHERE frases MATCH ? ORDER BY rowid LIMIT 201) ORDER BY id", (frase,)).fetchall()

    def capitulos(self, libro):
        return [r[0] for r in self.db.execute(
            "SELECT DISTINCT cap FROM versos WHERE libro=? ORDER BY cap",(libro,))]

    def por_id(self, i):
        return self.db.execute("SELECT * FROM versos WHERE id=?", (i,)).fetchone()


def cita(filas):
    _, libro, c, v, _ = filas[0]
    fin = f"-{filas[-1][3]}" if len(filas) > 1 else ""
    return f"{LIBROS[libro]} {c}:{v}{fin}"


def diapositiva(filas,version="LOCAL"):
    cuerpo = "\n".join(f"{v}. {t}" if len(filas)>1 else t for _, _, _, v, t in filas)
    return f"{cita(filas)}  ·  {version}\n\n{cuerpo}"


