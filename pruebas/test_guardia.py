from types import SimpleNamespace
from PySide6.QtCore import Qt
from app import Consola
from interfaz import guardia


def test_ensayo_recupera_ventana_normal(aplicacion, tmp_path):
    c = Consola(tmp_path / "programa.json")
    c.show()
    p = c.pantallas
    p.selector.setCurrentIndex(0)
    flags = Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
    c.salida.setWindowFlags(c.salida.windowFlags() | flags)
    assert p.abrir()
    assert not c.salida.windowFlags() & flags
    assert not c.salida.isFullScreen() and not p.guardia.isActive()
    c.salida.close()
    c.close()


def test_orden_solo_si_barra_superpuesta(monkeypatch):
    acciones = []
    def clase(h, texto, n):
        texto.value = clases[h]
        return len(texto.value)
    api = SimpleNamespace(GetWindow=lambda hwnd, modo: {1: 2, 2: 3}.get(hwnd),
                          GetWindowRect=lambda *_: True, IsWindowVisible=lambda _: True,
                          GetClassNameW=clase, IntersectRect=lambda *_: False,
                          SetWindowPos=lambda *args: acciones.append(args))
    monkeypatch.setattr(guardia, "_api", lambda: api)
    clases = {2: "OtraVentana", 3: "Shell_SecondaryTrayWnd"}
    guardia.cubrir_barra(1)
    assert not acciones
    api.IntersectRect = lambda *_: True
    guardia.cubrir_barra(1)
    assert acciones == [(1, -1, 0, 0, 0, 0, 0x13)]
    clases[3] = "OtraVentana"
    guardia.cubrir_barra(1)
    assert len(acciones) == 1
