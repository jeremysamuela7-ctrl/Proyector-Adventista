"""Una tarea local por archivo, independiente del reproductor de la congregación."""
from PySide6.QtCore import QObject, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QImage, QImageReader, QPainter, QPixmap
from PySide6.QtMultimedia import QAudioDecoder, QAudioFormat, QMediaPlayer, QVideoSink

TAM = QSize(480, 270)


def onda(picos):
    if not picos:
        return QImage()
    imagen = QImage(480, 240, QImage.Format_RGB32)
    imagen.fill(QColor("#080e18"))
    with QPainter(imagen) as pincel:
        pincel.setPen(QColor("#56ddbc"))
        for x in range(480):
            inicio = x * len(picos) // 480
            fin = max(inicio + 1, (x + 1) * len(picos) // 480)
            alto = max(1, round(112 * max(picos[inicio:fin])))
            pincel.drawLine(x, 120 - alto, x, 120 + alto)
    return imagen


class Miniatura(QObject):
    lista = Signal(QPixmap)

    def __init__(self, padre):
        super().__init__(padre)
        self.motor = None
        self.fin = False
        self.reserva = QImage()
        self.picos = []
        self.duracion = 0
        self.limite = QTimer(self, singleShot=True, interval=15000)
        self.limite.timeout.connect(self.fallo)

    def iniciar(self, ruta, clase):
        self.limite.start()
        if clase == "Imagen":
            lector = QImageReader(ruta)
            lector.setAutoTransform(True)
            if lector.size().isValid():
                lector.setScaledSize(lector.size().scaled(TAM, Qt.KeepAspectRatio))
            self.completar(lector.read())
        elif clase == "Video":
            self.motor = QMediaPlayer(self)
            self.sink = QVideoSink(self)
            self.sink.videoFrameChanged.connect(self.cuadro, Qt.QueuedConnection)
            self.motor.errorOccurred.connect(self.fallo)
            self.motor.mediaStatusChanged.connect(self.estado)
            self.motor.setVideoSink(self.sink)
            # Sin QAudioOutput para que la preparación sea silenciosa.
            self.motor.setSource(QUrl.fromLocalFile(ruta))
            self.motor.play()
        else:
            self.motor = QAudioDecoder(self)
            self.motor.bufferReady.connect(self.audio)
            self.motor.finished.connect(self.final_audio)
            self.motor.error.connect(self.fallo)
            self.motor.setSource(QUrl.fromLocalFile(ruta))
            self.motor.start()

    def estado(self, estado):
        if estado in (QMediaPlayer.InvalidMedia, QMediaPlayer.EndOfMedia):
            self.completar(self.reserva)

    def cuadro(self, frame):
        if not self.fin and frame.isValid():
            imagen = frame.toImage()
            if not imagen.isNull():
                # Evitar portadas negras al comienzo de un fundido.
                if 0 <= frame.startTime() < 700_000:
                    muestra = imagen.scaled(12, 8)
                    if all(muestra.pixelColor(x, y).value() < 18
                           for x in range(12) for y in range(8)):
                        if self.reserva.isNull():
                            self.reserva = imagen
                        return
                self.completar(imagen)

    def audio(self):
        if self.fin:
            return
        bloque = self.motor.read()
        if not bloque.isValid():
            return
        formato = bloque.format()
        tipos = {QAudioFormat.Int16: ("h", 32768, 0), QAudioFormat.Int32: ("i", 2147483648, 0),
                 QAudioFormat.Float: ("f", 1, 0), QAudioFormat.UInt8: ("B", 128, 128)}
        if formato.sampleFormat() not in tipos:
            self.fallo()
            return
        tipo, escala, centro = tipos[formato.sampleFormat()]
        datos = bloque.constData().cast("B").cast(tipo)
        if datos:
            pico = max(abs(max(datos) - centro), abs(min(datos) - centro)) / escala
            self.picos.append(min(1.0, pico))
        self.duracion += bloque.duration()
        if self.duracion >= 30_000_000:
            self.final_audio()

    def final_audio(self):
        if not self.fin:
            self.completar(onda(self.picos))

    def fallo(self, *_):
        self.completar(QImage())

    def completar(self, imagen):
        if self.fin:
            return
        self.fin = True
        self.limite.stop()
        self.resultado = imagen.scaled(TAM, Qt.KeepAspectRatio, Qt.SmoothTransformation) if not imagen.isNull() else imagen
        # No detener un decodificador desde su propia señal de Qt.
        QTimer.singleShot(0, self, self.entregar)

    def entregar(self):
        if self.parent().tarea is self:
            self.cancelar()
            self.lista.emit(QPixmap.fromImage(self.resultado))

    def cancelar(self):
        self.fin = True
        self.limite.stop()
        if self.motor is not None:
            self.motor.stop()
        self.deleteLater()
