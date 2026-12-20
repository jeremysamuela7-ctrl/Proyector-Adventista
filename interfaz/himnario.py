from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from interfaz.seguimiento import cargar, secuencia
import sqlite3
from core.lotes import carpeta, letras_db, preparar
from PySide6.QtWidgets import QMenu
from pathlib import Path
from PySide6.QtCore import Signal, Qt, QUrl
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QListWidget,
    QPushButton, QComboBox, QDialog, QPlainTextEdit, QFileDialog, QLabel, QMessageBox)
from core.himnos import Catalogo, TITULOS, partes


def boton(fila, texto, accion):
    b = QPushButton(texto)
    b.clicked.connect(accion)
    fila.addWidget(b)
    return b


class Himnario(QWidget):
    posicion = Signal(int)
    cambio = Signal(str)
    sonido = Signal(str, bool)

    def __init__(self, ruta):
        super().__init__()
        self.tiempos = cargar(ruta)
        self.marcas = []
        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.reiniciando = False
        self.player.positionChanged.connect(self.actualizar_posicion)
        self.player.errorOccurred.connect(lambda *_: self.info.setText("No se pudo reproducir la pista"))
        self.player.playbackStateChanged.connect(self.estado)
        self.sonando = None
        self.numero = None
        self.bloques = []
        try:
            self.catalogo = Catalogo(ruta)
            self.error = False
        except (ValueError, OSError):
            self.catalogo = Catalogo(None)
            self.error = True
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        self.buscar = QLineEdit(placeholderText="Número, título o letra")
        self.buscar.setMaxLength(100)
        self.buscar.setClearButtonEnabled(True)
        layout.addWidget(self.buscar)
        self.lista = QListWidget()
        self.lista.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.lista.setTextElideMode(Qt.ElideRight)
        layout.addWidget(self.lista)
        self.info = QLabel()
        self.info.setWordWrap(True)
        layout.addWidget(self.info)
        archivos = QHBoxLayout()
        self.editar_btn = boton(archivos, "Letra y pista…", self.editar)
        importar = QPushButton("Importar")
        archivos.addWidget(importar)
        menu = QMenu(importar)
        menu.addAction("Letras · himnario.db…", lambda: self.importar(True))
        menu.addAction("Carpeta de pistas o letras…", lambda: self.importar(False))
        importar.setMenu(menu)
        importar.setEnabled(not self.error)
        self.fila_partes = fila = QHBoxLayout()
        self.combo = QComboBox()
        fila.addWidget(self.combo, 1)
        self.coro = boton(fila, "Coro", self.ir_coro)
        self.version = QComboBox()
        for nombre, campo in [("Instrumental", "audio"), ("Cantado", "cantado"), ("A capela", "acapella")]:
            self.version.addItem(nombre, campo)
        self.version.currentIndexChanged.connect(self.estado)
        audio = QHBoxLayout()
        layout.addLayout(audio)
        audio.addWidget(QLabel("Pista"))
        audio.addWidget(self.version, 1)
        self.play = QPushButton("Cambiar pista")
        self.play.clicked.connect(self.reproducir)
        self.play.hide()
        layout.addLayout(archivos)

        self.buscar.textChanged.connect(self.filtrar)
        self.lista.currentRowChanged.connect(self.elegir)
        self.combo.currentIndexChanged.connect(self.ver)
        self.filtrar()

    def filtrar(self):
        self.lista.clear()
        self.numeros = self.catalogo.buscar(self.buscar.text())
        for n in self.numeros:
            marca = "✓ " if self.catalogo.datos.get(n, {}).get("letra") else ""
            self.lista.addItem(f"{n:03}  {marca}{TITULOS[n]}")
            self.lista.item(self.lista.count()-1).setToolTip(TITULOS[n])
        if self.numeros:
            self.lista.setCurrentRow(0)
        else:
            self.elegir(-1)

    def elegir(self, i):
        self.numero = self.numeros[i] if i >= 0 else None
        datos = self.catalogo.datos.get(self.numero, {})
        self.bloques = partes(datos.get("letra", ""))
        self.marcas, self.bloques = secuencia(self.tiempos, self.numero, datos.get("letra",""), self.bloques)
        if self.bloques:
            portada = f"HIMNO {self.numero:03}\n\n{TITULOS[self.numero]}"
            self.bloques.insert(0, ("Introducción", portada))
        self.combo.clear()
        self.combo.addItems([nombre for nombre,_ in self.bloques])
        self.coro.setEnabled(self.combo.findText("Coro") >= 0)
        self.editar_btn.setEnabled(bool(self.numero) and not self.error)

        if self.error:
            self.info.setText("No se pudo leer himnos.json. Edición desactivada.")
        elif not self.numero:
            self.info.setText("Sin resultados")
        else:
            self.info.setText(f"Introducción · {len(self.bloques)-1} partes" if self.bloques else "Sin letra · añade un texto para proyectar")
        self.ver(self.combo.currentIndex())
        self.estado()

    def texto(self, i):
        return self.bloques[i][1] if 0 <= i < len(self.bloques) else ""

    def ver(self, i):
        self.cambio.emit(self.texto(i))

    def ir_coro(self):
        self.combo.setCurrentIndex(self.combo.findText("Coro"))

    def paso(self, delta):
        i = self.combo.currentIndex() + delta
        if 0 <= i < self.combo.count():
            self.combo.setCurrentIndex(i)

    def importar(self, base):
        if base:
            ruta, _ = QFileDialog.getOpenFileName(self, "Letras del Himnario Adventista 2009", "", "Himnario (*.db)")
        else:
            ruta = QFileDialog.getExistingDirectory(self, "Carpeta de instrumentales o letras numeradas")
        if not ruta:
            return
        try:
            origen = letras_db(Path(ruta)) if base else carpeta(Path(ruta))
            datos, cuenta, ambiguos = preparar(origen, self.catalogo.datos)
            resumen = (f"Letras nuevas: {cuenta['letra']}   ·   Pistas nuevas: {cuenta['audio']}\n"
                       "Se conservan las letras y pistas existentes.")
            if ambiguos:
                resumen += "\nDuplicados omitidos: " + ", ".join(map(str, ambiguos[:20]))
            if not sum(cuenta.values()):
                QMessageBox.information(self, "Sin cambios", resumen)
                return
            resumen += "\nLas pistas permanecen en su carpeta.\n¿Importar este material autorizado?"
            if QMessageBox.question(self, "Revisar lote", resumen,
                                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
                return
            actual = self.numero
            self.catalogo.guardar_lote(datos)
            self.filtrar()
            if actual in self.numeros:
                self.lista.setCurrentRow(self.numeros.index(actual))
            QMessageBox.information(self, "Importación terminada", resumen.split("¿")[0])
        except (OSError, ValueError, sqlite3.Error, AttributeError, TypeError):
            QMessageBox.warning(self, "No se importó el lote",
                                "Revisa el formato de la base, los permisos y la codificación UTF-8 de los TXT.")

    def editar(self):
        n = self.numero
        datos = self.catalogo.datos.get(n, {})
        dlg = QDialog(self)
        dlg.setWindowTitle(f"{n:03} · {TITULOS[n]}")
        dlg.resize(580, 480)
        layout = QVBoxLayout(dlg)
        layout.addWidget(QLabel("Separa las estrofas con una línea vacía. Escribe [Coro] sobre el estribillo."))
        texto = QPlainTextEdit()
        texto.setPlainText(datos.get("letra",""))
        layout.addWidget(texto)
        pista = QLineEdit(datos.get("audio",""))
        layout.addWidget(QLabel("Pista instrumental"))
        pista.setPlaceholderText("Pista opcional")
        layout.addWidget(pista)

        def cargar():
            archivo, _ = QFileDialog.getOpenFileName(dlg,"Letra","","Texto (*.txt)")
            if archivo:
                try:
                    texto.setPlainText(Path(archivo).read_text(encoding="utf-8-sig"))
                except (OSError, UnicodeError):
                    QMessageBox.warning(dlg,"Letra","Usa un archivo de texto UTF-8.")

        def audio():
            archivo, _ = QFileDialog.getOpenFileName(dlg,"Pista","","Audio (*.mp3 *.wav *.flac *.m4a)")
            if archivo:
                pista.setText(archivo)

        fila = QHBoxLayout()
        layout.addLayout(fila)
        boton(fila,"Importar TXT",cargar)
        boton(fila,"Elegir pista",audio)
        boton(fila,"Cancelar",dlg.reject)
        boton(fila,"Guardar",dlg.accept)
        if dlg.exec():
            try:
                self.catalogo.guardar(n, texto.toPlainText().strip(), pista.text().strip())
                self.buscar.setText(str(n))
                self.filtrar()
            except OSError:
                QMessageBox.warning(self,"Himnario","No se pudieron guardar los cambios.")

    def reproducir(self):
        ruta = self.ruta_pista()
        if not Path(ruta).is_file():
            self.info.setText("Pista no encontrada. Vuelve a elegirla.")
            return
        url = QUrl.fromLocalFile(ruta)
        if self.player.source() == url and self.sonando == self.numero:
            self.alternar()
            return
        self.detener()
        self.sonando = self.numero
        self.tipo_activo = self.version.currentText()
        self.player.setSource(url)
        self.player.play()

    def alternar(self):
        if self.player and self.sonando:
            if self.player.isPlaying():
                self.player.pause()
            else:
                self.player.play()

    def ruta_pista(self):
        return self.catalogo.datos.get(self.numero, {}).get(self.version.currentData(), "")

    def estado(self, *_):
        self.play.setEnabled(bool(self.ruta_pista()))
        activo = self.player and self.player.playbackState() != self.player.PlaybackState.StoppedState
        if activo:
            titulo = f"{self.sonando:03} · {self.tipo_activo} · {TITULOS[self.sonando]}"
            self.sonido.emit(titulo, self.player.isPlaying())
        else:
            self.sonido.emit("", False)

    def actualizar_posicion(self, ms):
        # stop() rebobina antes de notificar StoppedState.
        if not self.reiniciando:
            self.posicion.emit(ms)

    def detener(self):
        self.reiniciando = True
        try:
            self.player.stop()
        finally:
            self.reiniciando = False
