"""Recuperación de un vídeo local tras perder la pantalla externa."""
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QTimer, QUrl
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtWidgets import QDialog, QComboBox, QLabel, QPushButton, QVBoxLayout

from interfaz.multimedia import tipo


@dataclass(frozen=True)
class Interrupcion:
    ruta: str
    posicion: int
    origen: object

    @property
    def tiempo(self):
        minutos, segundos = divmod(self.posicion // 1000, 60)
        horas, minutos = divmod(minutos, 60)
        return f"{horas:02}:{minutos:02}:{segundos:02}"


class Recuperacion(QObject):
    def __init__(self, consola):
        super().__init__(consola)
        self.c = consola
        self.pendiente = None
        self.dialogo = None
        self.espera = QTimer(self, singleShot=True, interval=650)
        self.espera.timeout.connect(self.ofrecer)
        consola.pantallas.antes_de_perder.connect(self.guardar)
        consola.pantallas.actualizadas.connect(self.cambio)

    def guardar(self):
        c = self.c
        r = c.reproductor
        if (c.salida.isVisible() and c.pantallas.destino is not None
                and c.recurso and tipo(c.recurso) == "Video"
                and r.playbackState() != QMediaPlayer.StoppedState):
            self.pendiente = Interrupcion(c.recurso, max(0, r.position()), c.origen_video)

    def descartar(self):
        self.pendiente = None
        self.espera.stop()
        if self.dialogo:
            self.dialogo.reject()

    def cambio(self):
        if not self.pendiente:
            return
        # Windows puede anunciar el monitor antes de estabilizar resolución y escala.
        if self.dialogo:
            self.dialogo.done(2)  # Cambio de pantallas, conservar el punto.
        self.espera.start()

    def ofrecer(self):
        c = self.c
        datos = self.pendiente
        p = c.pantallas
        if not datos or self.dialogo or not p.bloqueada or p.selector.count() < 2:
            return
        ventana = self.dialogo = QDialog(c)
        ventana.setWindowTitle("Video interrumpido · Pantalla reconectada")
        ventana.setAttribute(Qt.WA_DeleteOnClose)
        caja = QVBoxLayout(ventana)
        titulo = QLabel()
        titulo.setTextFormat(Qt.PlainText)
        titulo.setWordWrap(True)
        titulo.setText(f"{Path(datos.ruta).name}\nSe interrumpió en {datos.tiempo}. Elige dónde proyectar.")
        caja.addWidget(titulo)
        destinos = QComboBox()
        destinos.setAccessibleName("Pantalla de destino")
        for i in range(1, p.selector.count()):
            destinos.addItem(p.selector.itemText(i), p.selector.itemData(i))
        if destinos.count() > 1:
            destinos.setPlaceholderText("Selecciona una pantalla")
            destinos.setCurrentIndex(-1)
        caja.addWidget(destinos)
        continuar = QPushButton(f"Continuar desde {datos.tiempo}")
        inicio = QPushButton("Reproducir desde el inicio")
        cancelar = QPushButton("Cancelar y mantener la salida cerrada")
        for boton in (continuar, inicio, cancelar):
            boton.setAutoDefault(False)
            caja.addWidget(boton)
        def habilitar():
            elegido = destinos.currentIndex() >= 0
            inicio.setEnabled(elegido)
            continuar.setEnabled(elegido and c.reproductor.isSeekable())
        destinos.currentIndexChanged.connect(habilitar)
        habilitar()
        if not c.reproductor.isSeekable():
            caja.addWidget(QLabel("Este archivo no permite avanzar a otra posición."))
        def elegir(posicion):
            destino = destinos.currentData()
            ventana.accept()
            self.recuperar(destino, posicion)
        continuar.clicked.connect(lambda: elegir(datos.posicion))
        inicio.clicked.connect(lambda: elegir(0))
        cancelar.clicked.connect(ventana.reject)
        cancelar.setFocus()
        def cerrar(resultado):
            self.dialogo = None
            if resultado == QDialog.Rejected:
                self.pendiente = None
                c.aviso.setText("Recuperación cancelada. La salida sigue cerrada.")
        ventana.finished.connect(cerrar)
        ventana.open()

    def recuperar(self, destino, posicion):
        c = self.c
        p = c.pantallas
        datos = self.pendiente
        if not datos or not p.bloqueada or c.salida.isVisible():
            return
        indice = next((i for i in range(1, p.selector.count())
                       if p.selector.itemData(i) == destino), -1)
        if indice < 1 or destino is None or destino == c.screen():
            c.aviso.setText("La pantalla ya no está disponible.")
            return
        if not Path(datos.ruta).is_file():
            self.descartar()
            c.aviso.setText("No se encontró el video interrumpido. La salida sigue cerrada.")
            return
        r = c.reproductor
        if r.source() != QUrl.fromLocalFile(datos.ruta) or (posicion and not r.isSeekable()):
            c.aviso.setText("El video ya no está disponible para continuar. Selecciónalo de nuevo.")
            return
        p.selector.setCurrentIndex(indice)
        c.abrir()
        if not c.salida.isVisible() or p.destino != destino:
            return
        c.seguimiento.cancelar()
        c.himnos.detener()
        c.origen_video = datos.origen
        c.recurso = datos.ruta
        r.setPosition(posicion)
        r.play()
