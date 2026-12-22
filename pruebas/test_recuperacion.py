from unittest.mock import Mock
import pytest
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QPushButton
from PySide6.QtMultimedia import QMediaPlayer
from app import Consola


@pytest.fixture
def sesion(tmp_path, monkeypatch):
    c = Consola(tmp_path / "programa.json")
    c.show()
    ruta = tmp_path / "ensayo.mp4"
    ruta.touch()
    r = Mock()
    r.source.return_value = QUrl.fromLocalFile(str(ruta))
    r.position.return_value = 3778123
    r.playbackState.return_value = QMediaPlayer.PausedState
    r.isSeekable.return_value = True
    with monkeypatch.context() as m:
        m.setattr(c, "reproductor", r)
        c.recurso = str(ruta)
        c.origen_video = object()
        c.pantallas.destino = object()
        c.salida.show()
        c.pantallas.desconectar()
        assert c.recuperacion.pendiente.tiempo == "01:02:58"
        assert not c.salida.isVisible()
        assert r.stop.called
        destino = object()
        c.pantallas.selector.addItem("TV", destino)
        def abrir():
            c.pantallas.destino = destino
            c.pantallas.bloqueada = False
            c.recuperacion.descartar()
            c.salida.show()
        m.setattr(c, "abrir", abrir)
        c.recuperacion.ofrecer()
        yield c, r, ruta
    c.close()


def boton(c, texto):
    return next(b for b in c.recuperacion.dialogo.findChildren(QPushButton)
                if b.text().startswith(texto))


@pytest.mark.parametrize("accion,ms", [("Continuar", 3778123), ("Reproducir", 0)])
def test_elegir(sesion, accion, ms):
    c, r, _ = sesion
    r.play.assert_not_called()
    boton(c, accion).click()
    r.setPosition.assert_called_once_with(ms)
    r.play.assert_called_once()
    assert c.salida.isVisible() and c.recuperacion.pendiente is None


def test_cancelar(sesion):
    c, r, _ = sesion
    boton(c, "Cancelar").click()
    assert not c.salida.isVisible() and c.recuperacion.pendiente is None
    r.play.assert_not_called()


def test_archivo_ausente(sesion):
    c, r, ruta = sesion
    ruta.unlink()
    boton(c, "Continuar").click()
    assert not c.salida.isVisible()
    r.play.assert_not_called()


def test_cambio_destino(sesion):
    c, r, _ = sesion
    c.pantallas.refrescar()
    assert c.recuperacion.dialogo is None and c.recuperacion.pendiente
    assert not c.salida.isVisible()
    r.play.assert_not_called()
