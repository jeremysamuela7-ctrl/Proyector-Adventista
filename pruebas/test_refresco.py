from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtMultimedia import QVideoFrame
from PySide6.QtTest import QTest
from app import Consola
from interfaz.salida import Salida
from interfaz.multimedia import Vista


def test_destino_uhd(aplicacion):
    class TV(Salida):
        def devicePixelRatioF(self):
            return 3.0

    s = TV()
    s.resize(1280, 720)
    assert s.presentar("Bienvenida")
    assert s.imagen.size() == QSize(3840, 2160)
    s.resize(640, 360)
    assert s.presentar("Bienvenida")
    assert s.imagen.size() == QSize(1920, 1080)
    s.close()


def test_negro_durante_carga(aplicacion, tmp_path):
    c = Consola(tmp_path / "ensayo.json")
    try:
        c.enviar()
        c.ocultar(True)
        negro = c.salida.imagen.toImage()
        c.recurso = "ensayo.mp4"
        c.origen_video = c.actividades.actual
        imagen = QImage(160, 90, QImage.Format_RGB32)
        imagen.fill(Qt.green)
        frame = QVideoFrame(imagen)
        c.cuadro(frame)
        assert c.visual == "Video"
        assert c.sesion.negro and c.salida.imagen.toImage() == negro
        c.ocultar(False)
        assert c.salida.imagen.toImage().pixelColor(1, 1) == Qt.green
        c.cuadro(frame)
        assert c.refresco_monitor.isActive()
        c.ocultar(True)
        QTest.qWait(120)
        assert c.monitor.pixmap().toImage().pixelColor(1, 1) == Qt.black
    finally:
        c.close()


def test_previa_oculta(aplicacion):
    v = Vista()
    pix = QPixmap(640, 360)
    pix.fill(Qt.red)
    v.mostrar(pix)
    assert v.pixmap().isNull()
    v.show()
    assert v.pixmap().toImage().pixelColor(1, 1) == Qt.red
    v.mostrar(QPixmap(), "Sin imagen")
    assert v.pixmap().isNull()
    v.close()


def test_perdida_destino(aplicacion, tmp_path):
    c = Consola(tmp_path / "ensayo.json")
    try:
        c.enviar()
        assert c.salida.isVisible()
        destino = object()
        c.pantallas.destino = destino
        c.pantallas.retirar(destino)
        aplicacion.processEvents()
        assert c.pantallas.bloqueada and c.sesion.negro
        assert c.pantallas.selector.currentIndex() == -1
        c.enviar()
        assert not c.salida.isVisible()
        c.pantallas.selector.setCurrentIndex(0)
        c.abrir()
        assert c.salida.isVisible() and c.sesion.negro
    finally:
        c.close()


def test_uhd_descarta_atrasados_y_respeta_negro(aplicacion, tmp_path):
    c = Consola(tmp_path / "uhd.json")
    try:
        c.enviar()
        c.recurso = "prueba.mp4"
        c.origen_video = c.actividades.actual
        for color in (Qt.red, Qt.blue, Qt.green):
            imagen = QImage(2048, 1080, QImage.Format_RGB32)
            imagen.fill(color)
            c.recibir_video(QVideoFrame(imagen))
        assert c.pulso_uhd.isActive()
        c.ocultar(True)
        c.entregar_uhd()
        assert c.salida.imagen.toImage().pixelColor(1, 1) == Qt.black
        c.ocultar(False)
        assert c.salida.imagen.toImage().pixelColor(1, 1) == Qt.green
        c.recibir_video(QVideoFrame(imagen))
        c.estado_medio(c.reproductor.PlaybackState.StoppedState)
        assert c.ultimo_uhd is None and not c.pulso_uhd.isActive()
    finally:
        c.close()
