from dataclasses import dataclass
import json
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

ROL = Qt.UserRole + 1


@dataclass(frozen=True)
class Estilo:
    fuente: str = "Segoe UI"
    tam: int = 142
    color: str = "#ffffff"
    fondo: str = ""
    sombra: int = 45
    negrita: bool = True

    @classmethod
    def leer(cls, datos):
        if not isinstance(datos, dict):
            return cls()
        try:
            e = cls(**datos)
            if (all(isinstance(v,str) for v in (e.fuente,e.color,e.fondo))
                    and QColor(e.color).isValid() and 24 <= e.tam <= 240
                    and 0 <= e.sombra <= 100 and type(e.tam) is int
                    and type(e.sombra) is int and isinstance(e.negrita,bool)):
                return e
        except TypeError:
            pass
        return cls()


def cargar(ruta):
    if ruta and ruta.exists():
        datos = json.loads(ruta.read_text(encoding="utf8"))
        if not isinstance(datos,dict):
            raise ValueError()
        return {k:Estilo.leer(v) for k,v in datos.items()}
    return {}
