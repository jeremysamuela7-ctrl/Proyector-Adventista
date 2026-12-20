"""Controles de la fuente audible, independientes de la selección privada."""
from PySide6.QtCore import Qt, QSignalBlocker, QUrl
from PySide6.QtWidgets import QWidget, QLabel, QPushButton, QSlider, QHBoxLayout, QSizePolicy


def reloj(ms):
    minutos, segundos = divmod(max(0, ms) // 1000, 60)
    return f"{minutos:02}:{segundos:02}"


class Transporte(QWidget):
    def __init__(self, consola):
        super().__init__(consola)
        self.c = consola
        self.h = consola.himnos
        self.fuente = None
        self.titulo = ""
        self.activo = False
        self.nombre = QLabel()
        self.nombre.setTextFormat(Qt.PlainText)
        self.nombre.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.pausa = QPushButton()
        self.pausa.clicked.connect(self.alternar)
        self.fin = QPushButton("Detener · F6")
        self.fin.clicked.connect(consola.detener_todo)
        self.tiempo = QLabel("00:00")
        self.duracion = QLabel("--:--")
        self.progreso = QSlider(Qt.Horizontal)
        self.progreso.setAccessibleName("Posición de reproducción")
        self.progreso.setToolTip("Arrastra y suelta para cambiar de posición")
        self.progreso.setMinimumWidth(90)
        self.progreso.setTracking(False)
        self.progreso.setSingleStep(1000)
        self.progreso.setPageStep(10000)
        self.progreso.sliderMoved.connect(lambda ms: self.tiempo.setText(reloj(ms)))
        self.progreso.valueChanged.connect(self.saltar)
        self.volumen = QSlider(Qt.Horizontal)
        self.volumen.setRange(0, 100)
        self.volumen.setAccessibleName("Volumen del proyector")
        self.volumen.setFixedWidth(100)
        self.nivel = QLabel()
        self.nivel.setMinimumWidth(49)
        self.volumen.valueChanged.connect(self.ajustar_volumen)
        self.volumen.setValue(round(consola.altavoz.volume()*100))
        self.ajustar_volumen(self.volumen.value())
        self.setStyleSheet("""
            QSlider::groove:horizontal {height:6px;background:#364966;border-radius:3px}
            QSlider::sub-page:horizontal {background:#52ceb9;border-radius:3px}
            QSlider::handle:horizontal {width:14px;margin:-4px 0;background:#edfffc;border-radius:7px}
            QSlider::handle:disabled {background:#60728c}
            QSlider:focus {border:1px solid #56decb}
        """)
        fila = QHBoxLayout(self)
        fila.setContentsMargins(0, 3, 0, 3)
        fila.setSpacing(9)
        fila.addWidget(self.nombre, 3)
        fila.addWidget(self.h.play)
        fila.addWidget(self.pausa)
        fila.addWidget(self.fin)
        fila.addWidget(self.tiempo)
        fila.addWidget(self.progreso, 4)
        fila.addWidget(self.duracion)
        fila.addWidget(QLabel("Volumen"))
        fila.addWidget(self.volumen)
        fila.addWidget(self.nivel)
        consola.previa.currentChanged.connect(self.refrescar)
        self.h.version.currentIndexChanged.connect(self.refrescar)
        self.h.lista.currentRowChanged.connect(self.refrescar)
        self.mostrar("", False)

    def ajustar_volumen(self, valor):
        self.nivel.setText(f"{valor} %")
        self.c.altavoz.setVolume(valor / 100)
        self.h.audio.setVolume(valor / 100)

    def alternar(self):
        if self.fuente is None:
            self.h.reproducir()
        else:
            self.c.alternar_audio()

    def mostrar(self, titulo, activo):
        fuente = (self.c.reproductor if self.c.recurso else self.h.player) if titulo else None
        if fuente is not self.fuente:
            if self.fuente is not None:
                self.fuente.positionChanged.disconnect(self.posicion)
                self.fuente.durationChanged.disconnect(self.actualizar_rango)
                self.fuente.seekableChanged.disconnect(self.actualizar_rango)
            with QSignalBlocker(self.progreso):
                self.progreso.setSliderDown(False)
            self.fuente = fuente
            if fuente is not None:
                fuente.positionChanged.connect(self.posicion)
                fuente.durationChanged.connect(self.actualizar_rango)
                fuente.seekableChanged.connect(self.actualizar_rango)
        self.titulo = titulo
        self.activo = activo
        self.actualizar_rango()
        self.refrescar()

    def refrescar(self, *_):
        en_himno = self.c.previa.currentIndex() == 2
        self.setVisible(bool(self.titulo) or en_himno)
        ruta = self.h.ruta_pista()
        misma = (self.fuente is self.h.player and self.h.sonando == self.h.numero
                 and self.h.player.source() == QUrl.fromLocalFile(ruta))
        self.h.play.setVisible(en_himno and bool(self.titulo) and not misma and bool(ruta))
        if ruta:
            self.h.play.setText(f"Cambiar a {self.h.numero:03}")
            self.h.play.setToolTip(f"Reemplazar la reproducción por {self.h.numero:03} · {self.h.version.currentText()}")
        self.fin.setEnabled(bool(self.titulo))
        self.pausa.setEnabled(bool(self.titulo or ruta))
        if self.titulo:
            texto = ("Suena · " if self.activo else "En pausa · ") + self.titulo
            self.pausa.setText("Pausar" if self.activo else "Reanudar")
        else:
            texto = f"Preparada · {self.h.numero:03} · {self.h.version.currentText()}" if ruta else "Sin pista disponible"
            self.pausa.setText("Reproducir")
        self.nombre.setToolTip(texto)
        self.nombre.setText(self.nombre.fontMetrics().elidedText(texto, Qt.ElideRight, max(120, self.nombre.width())))

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self.refrescar()

    def actualizar_rango(self, *_):
        ms = self.fuente.duration() if self.fuente else 0
        self.duracion.setText(reloj(ms) if ms > 0 else "--:--")
        with QSignalBlocker(self.progreso):
            self.progreso.setRange(0, max(1, ms))
            self.progreso.setEnabled(ms > 0 and self.fuente.isSeekable())
        self.posicion(self.fuente.position() if self.fuente else 0)

    def posicion(self, ms):
        if not self.progreso.isSliderDown():
            self.tiempo.setText(reloj(ms))
            with QSignalBlocker(self.progreso):
                self.progreso.setValue(ms)

    def saltar(self, ms):
        fuente = self.fuente
        if fuente and fuente.isSeekable():
            fuente.setPosition(ms)
            if fuente is self.fuente:
                self.posicion(fuente.position())
