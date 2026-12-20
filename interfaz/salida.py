from functools import lru_cache
from core.estilos import Estilo
from PySide6.QtGui import QColor, QImageReader

from PySide6.QtCore import QRect, Qt, Signal
from PySide6.QtGui import QFont, QPainter, QPixmap
from PySide6.QtWidgets import QWidget

# Un único lienzo 16:9 mantiene los mismos saltos de línea en ambos monitores.
LIENZO = QRect(0, 0, 1920, 1080)
AREA = LIENZO.adjusted(96, 54, -96, -54)
FLAGS = Qt.AlignCenter | Qt.TextWordWrap


@lru_cache(maxsize=3)
def fondo(ruta):
    lector = QImageReader(ruta)
    lector.setAutoTransform(True)
    tam = lector.size()
    if tam.isValid() and max(tam.width(),tam.height()) > 3840:
        lector.setScaledSize(tam.scaled(3840,3840,Qt.KeepAspectRatio))
    pix = QPixmap.fromImage(lector.read())
    if pix.isNull():
        return pix
    # Recorta al centro antes de escalar para evitar deformar la imagen.
    corte = LIENZO.size().scaled(pix.size(), Qt.KeepAspectRatio)
    rect = QRect()
    rect.setSize(corte)
    rect.moveCenter(pix.rect().center())
    return pix.copy(rect).scaled(LIENZO.size(),Qt.IgnoreAspectRatio,Qt.SmoothTransformation)


@lru_cache(maxsize=5)
def componer(texto, estilo=Estilo()):
    return _render(texto, estilo, 1)


@lru_cache(maxsize=1)
def componer_uhd(texto, estilo):
    return _render(texto, estilo, 2)


def _render(texto, estilo, escala):
    if len(texto) > 4000:
        return None
    imagen = QPixmap(LIENZO.size() * escala)
    imagen.fill(Qt.black)
    if not texto and not estilo.fondo:
        return imagen
    pintor = QPainter(imagen)
    try:
        pintor.scale(escala, escala)
        pintor.setRenderHint(QPainter.SmoothPixmapTransform, escala > 1)
        if estilo.fondo:
            pintor.drawPixmap(0,0,fondo(estilo.fondo))
            pintor.fillRect(LIENZO,QColor(0,0,0,round(estilo.sombra*2.55)))
        if not texto:
            return imagen
        pintor.setPen(QColor(estilo.color))
        fuente = QFont(estilo.fuente, weight=QFont.DemiBold if estilo.negrita else QFont.Normal)
        bajo, alto = min(44,estilo.tam), estilo.tam
        mejor = None
        while bajo <= alto:
            medio = (bajo + alto) // 2
            fuente.setPixelSize(medio)
            pintor.setFont(fuente)
            caja = pintor.boundingRect(AREA, FLAGS, texto)
            if AREA.contains(caja):
                mejor = medio
                bajo = medio + 1
            else:
                alto = medio - 1
        if mejor is None:
            return None
        fuente.setPixelSize(mejor)
        pintor.setFont(fuente)
        if estilo.fondo:
            pintor.setPen(QColor(0,0,0,190))
            pintor.drawText(AREA.translated(2,3),FLAGS,texto)
            pintor.setPen(QColor(estilo.color))
        pintor.drawText(AREA, FLAGS, texto)
        return imagen
    finally:
        pintor.end()


class Salida(QWidget):
    cerrada = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Congregación")
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.setMinimumSize(320, 180)
        self.resize(800, 450)
        self.presentar("")

    def presentar(self, texto, estilo=Estilo()):
        fisica = self.size() * self.devicePixelRatioF()
        uhd = texto and fisica.width() >= 3840 and fisica.height() >= 2160
        imagen = componer_uhd(texto, estilo) if uhd else componer(texto, estilo)
        if imagen is None:
            return False
        self.imagen = imagen
        self._texto = texto
        self.update()
        return True

    def mostrar_imagen(self, imagen):
        self.imagen = imagen
        self._texto = ""
        self.update()

    def text(self):
        return self._texto

    def paintEvent(self, evento):
        with QPainter(self) as pintor:
            pintor.fillRect(self.rect(), Qt.black)
            pintor.setRenderHint(QPainter.SmoothPixmapTransform)
            destino = QRect()
            destino.setSize(self.imagen.size().scaled(self.size(), Qt.KeepAspectRatio))
            destino.moveCenter(self.rect().center())
            pintor.drawPixmap(destino, self.imagen)

    def closeEvent(self, evento):
        self.cerrada.emit()
        super().closeEvent(evento)

    def keyPressEvent(self, evento):
        if evento.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(evento)

