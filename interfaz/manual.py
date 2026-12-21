"""Ayuda local del operador, independiente de la salida pública."""
from pathlib import Path

from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QDesktopServices, QImage, QTextDocument
from PySide6.QtWidgets import (QComboBox, QDialog, QFileDialog, QHBoxLayout,
                               QMessageBox, QPushButton, QTextBrowser, QVBoxLayout)

BASE = Path(__file__).resolve().parents[1] / "docs" / "manual"
PDF = BASE / "Manual-Proyector-Adventista-R3.pdf"


class Lector(QTextBrowser):
    def loadResource(self, tipo, url):
        if tipo == QTextDocument.ImageResource and url.isLocalFile():
            ruta = Path(url.toLocalFile()).resolve()
            if ruta.parent == BASE / "img" and ruta.suffix == ".png":
                return QImage(str(ruta)).scaledToWidth(
                    max(200, self.viewport().width() - 32), Qt.SmoothTransformation)
        return None


class Manual(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Manual de usuario · Proyector Adventista")
        self.resize(min(900, parent.width()), min(650, parent.height()))
        layout = QVBoxLayout(self)
        barra = QHBoxLayout()
        layout.addLayout(barra)
        self.indice = QComboBox()
        self.indice.setAccessibleName("Capítulo")
        barra.addWidget(self.indice, 1)
        for nombre, accion in (("Guardar ejemplo", self.guardar), ("Abrir PDF", self.pdf),
                               ("Cerrar · Esc", self.close)):
            boton = QPushButton(nombre)
            boton.setAutoDefault(False)
            boton.clicked.connect(accion)
            barra.addWidget(boton)
        self.lector = Lector()
        self.lector.setOpenLinks(False)
        self.lector.document().setBaseUrl(QUrl.fromLocalFile(str(BASE) + "/"))
        layout.addWidget(self.lector)
        self.capitulos = []
        try:
            texto = (BASE / "README.md").read_text(encoding="utf-8")
            for parte in texto.split("\n## ")[1:]:
                titulo, _, cuerpo = parte.partition("\n")
                if titulo in ("Índice", "Archivos de apoyo"):
                    continue
                cuerpo = cuerpo.split('<a id=')[0].split('[Volver al índice]')[0]
                self.indice.addItem(titulo)
                self.capitulos.append("## " + titulo + "\n" + cuerpo)
        except (OSError, UnicodeError):
            pass
        if not self.capitulos:
            self.lector.setPlainText("No se pudo leer el manual. Prueba Abrir PDF.")
        self.indice.currentIndexChanged.connect(self.mostrar)
        self.mostrar()

    def mostrar(self):
        if self.capitulos:
            self.lector.setMarkdown(self.capitulos[self.indice.currentIndex()])
            self.lector.verticalScrollBar().setValue(0)

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        barra = self.lector.verticalScrollBar()
        pos = barra.value()
        self.mostrar()
        barra.setValue(pos)

    def pdf(self):
        if not PDF.is_file() or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(PDF))):
            QMessageBox.warning(self, "Manual", "Comprueba el archivo PDF y el lector de Windows.")

    def guardar(self):
        archivo = BASE / "Culto-de-ensayo.culto"
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar una copia", archivo.name, "Culto (*.culto)")
        if ruta:
            try:
                destino = Path(ruta)
                if destino.resolve() == archivo.resolve():
                    return
                destino.write_bytes(archivo.read_bytes())
            except OSError:
                QMessageBox.warning(self, "Manual", "No se pudo guardar el ejemplo.")
