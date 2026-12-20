import json
import re
import unicodedata

from core.programa import directorio_beta


def cargar_titulos(ruta):
    """Posiciones del catálogo. El usuario puede proporcionar títulos propios."""
    titulos = {n: f"Canto {n:03}" for n in range(1, 615)}
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError, RecursionError):
        return titulos
    if isinstance(datos, dict):
        for k, nombre in datos.items():
            if (k.isdecimal() and len(k) <= 3 and int(k) in titulos
                    and isinstance(nombre, str) and nombre.strip()):
                titulos[int(k)] = nombre.strip()
    return titulos


TITULOS = cargar_titulos(directorio_beta() / "titulos.json")


def normalizar(texto):
    return " ".join("".join(c for c in unicodedata.normalize("NFD", texto.casefold())
                            if not unicodedata.combining(c)).split())


def partes(letra):
    resultado = []
    estrofa = 0
    for bloque in re.split(r"\n[ \t]*\n+", letra.strip().replace("\r", "")):
        lineas = bloque.strip().splitlines()
        if not lineas:
            continue
        etiqueta = lineas[0].strip().strip("[]: ").lower()
        if etiqueta in ("coro", "estribillo"):
            nombre = "Coro"
            lineas.pop(0)
        else:
            estrofa += 1
            nombre = f"Estrofa {estrofa}"
            if re.fullmatch(r"(estrofa|verso)\s*\d*", etiqueta):
                lineas.pop(0)
        if lineas:
            resultado.append((nombre, "\n".join(lineas)))
    return resultado


class Catalogo:
    def __init__(self, ruta):
        self.ruta = ruta.with_name("himnos.json") if ruta else None
        self.datos = {}
        if self.ruta and self.ruta.exists():
            try:
                datos = json.loads(self.ruta.read_text(encoding="utf8"))
            except RecursionError as exc:
                raise ValueError("Catálogo demasiado anidado") from exc
            if not isinstance(datos, dict):
                raise ValueError()
            for k, v in datos.items():
                if int(k) not in TITULOS or not isinstance(v, dict) or not all(
                        isinstance(v.get(c), str) for c in ("letra", "audio")) or not all(isinstance(v.get(c, ""), str) for c in ("cantado", "acapella")):
                    raise ValueError()
                self.datos[int(k)] = v
        self.indice = {n:normalizar(t) for n,t in TITULOS.items()}

    def buscar(self, q):
        q = normalizar(q)
        if q.isdecimal():
            return [int(q)] if int(q) in TITULOS else []
        return [n for n,t in self.indice.items()
                if q in t or (n in self.datos and q in normalizar(self.datos[n]["letra"]))]

    def guardar(self, n, letra, audio):
        datos = dict(self.datos)
        datos[n] = dict(datos.get(n, {}), letra=letra, audio=audio)
        self.guardar_lote(datos)

    def guardar_lote(self, datos):
        if self.ruta:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.ruta.with_suffix(".tmp")
            tmp.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf8")
            tmp.replace(self.ruta)
        self.datos = datos

