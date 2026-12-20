"""Vista ampliada del operador. La fuente y la salida mantienen su ciclo normal."""
from PySide6.QtCore import Qt, Signal, QRect
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QVBoxLayout, QLabel,
                               QPushButton, QSizePolicy)
from interfaz.multimedia import Vista
from interfaz import ventanas


class ImagenInteractiva(Vista):
    solicitar_ventana = Signal()

    def mouseReleaseEvent(self, evento):
        pix = self.pixmap()
        if evento.button() == Qt.LeftButton and pix and not pix.isNull():
            imagen = QRect()
            imagen.setSize(pix.deviceIndependentSize().toSize())
            imagen.moveCenter(self.contentsRect().center())
            if imagen.contains(evento.position().toPoint()):
                evento.accept()
                self.solicitar_ventana.emit()
                return
        super().mouseReleaseEvent(evento)


class VistaAmpliada(QDialog):
    def __init__(self, captura):
        super().__init__(captura.c, Qt.Dialog | Qt.FramelessWindowHint)
        self.cap = captura
        self.setWindowTitle("Proyector Adventista · Captura ampliada")
        self.setWindowModality(Qt.WindowModal)
        caja = QVBoxLayout(self)
        fila = QHBoxLayout()
        caja.addLayout(fila)
        self.titulo = QLabel()
        self.titulo.setTextFormat(Qt.PlainText)
        self.titulo.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        fila.addWidget(self.titulo, 1)
        self.usar = QPushButton("Usar aplicación")
        self.usar.clicked.connect(self.activar)
        fila.addWidget(self.usar)
        self.fijar = QPushButton()
        self.fijar.clicked.connect(captura.c.congelar)
        fila.addWidget(self.fijar)
        self.salir = QPushButton("Salir de vista ampliada · Esc")
        self.salir.clicked.connect(self.reject)
        fila.addWidget(self.salir)
        for boton in (self.usar, self.fijar, self.salir):
            boton.setAutoDefault(False)
        self.vista = ImagenInteractiva()
        self.vista.solicitar_ventana.connect(self.usar.click)
        self.vista.setToolTip("Clic para pasar a la aplicación original. El primer clic solo cambia de ventana.")
        caja.addWidget(self.vista, 1)
        self.aviso = QLabel()
        self.aviso.setWordWrap(True)
        caja.addWidget(self.aviso)

    def abrir(self):
        if self.cap.ultimo is None:
            return
        self.winId()
        self.setScreen(self.cap.c.screen())
        self.setGeometry(self.cap.c.screen().availableGeometry())
        self.vista.mostrar(self.cap.ultimo)
        self.actualizar()
        self.showFullScreen()
        self.activateWindow()
        self.salir.setFocus()

    def actualizar(self):
        cap = self.cap
        c = cap.c
        self.titulo.setText("Vista ampliada · " + cap.nombre)
        fija = c.congelada is not None
        self.fijar.setEnabled(c.salida.isVisible() and not c.sesion.negro)
        self.fijar.setText("Reanudar salida" if fija else "Congelar salida")
        self.usar.setEnabled(cap.origen is not None and not cap.obsoleto)
        self.vista.setCursor(Qt.PointingHandCursor if self.usar.isEnabled() else Qt.ArrowCursor)
        if cap.obsoleto:
            mensaje = "Sin cuadros recientes. Comprueba la aplicación antes de reanudar."
        elif c.sesion.negro and c.salida.isVisible():
            mensaje = "Pantalla negra. Sal de la vista ampliada para restaurar la salida."
        elif fija:
            mensaje = "Salida congelada. Salir con Esc mantiene la imagen fija."
        elif cap.publicada:
            mensaje = "En directo. Haz clic en la imagen para congelar la salida y usar la aplicación."
        else:
            mensaje = "Vista privada. Haz clic en la imagen para usar la aplicación."
        self.aviso.setText(mensaje + "   •   Alt+Tab vuelve desde la otra aplicación.")

    def activar(self):
        cap = self.cap
        origen = cap.origen
        if not origen or not origen.vigente():
            cap.fallo()
            return
        c = cap.c
        if cap.publicada and c.congelada is None and not c.sesion.negro:
            c.congelar()
            if c.congelada is None:
                return
        if not ventanas.activar_en_operador(origen, int(c.winId())):
            self.aviso.setText("No se pudo activar aquí. Comprueba que la ventana esté en la pantalla de la computadora.")

    def done(self, resultado):
        super().done(resultado)
        self.vista.clear()
        self.vista.original = QPixmap()
        if self.cap.ultimo is not None:
            self.cap.vista.mostrar(self.cap.ultimo)
