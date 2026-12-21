from interfaz.guardia import GuardiaSalida
from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtWidgets import QApplication, QComboBox


def descripcion(p):
    escala = p.devicePixelRatio()
    r = p.geometry()
    ancho, alto = round(r.width()*escala), round(r.height()*escala)
    formato = "4K UHD · " if (ancho, alto) == (3840, 2160) else ""
    return f"{p.name()} · {formato}{ancho} × {alto} · Escala {escala:.0%}"


def seleccion(externas, anterior, bloqueada, manual):
    if bloqueada:
        return -1
    if anterior in externas:
        return externas.index(anterior) + 1
    if manual or not externas:
        return 0
    return 1 if len(externas) == 1 else -1


class Pantallas(QObject):
    antes_de_perder = Signal()
    actualizadas = Signal()
    perdida = Signal()

    def __init__(self, operador, salida):
        super().__init__(operador)
        self.operador = operador
        self.salida = salida
        self.guardia = GuardiaSalida(salida)
        self.selector = QComboBox()
        self.selector.setPlaceholderText("Selecciona una salida")
        self.destino = None
        self.bloqueada = False
        self.manual = False
        self.selector.activated.connect(self.elegir)
        self.refrescar()
        app = QApplication.instance()
        for pantalla in app.screens():
            self.observar(pantalla)
        app.screenAdded.connect(self.observar)
        app.screenAdded.connect(self.refrescar)
        app.screenRemoved.connect(self.retirar)
        operador.winId()
        operador.windowHandle().screenChanged.connect(self.refrescar)
        salida.cerrada.connect(self.cerrar)

    def observar(self, pantalla):
        pantalla.geometryChanged.connect(self.refrescar)
        pantalla.logicalDotsPerInchChanged.connect(self.refrescar)

    def elegir(self, indice):
        self.manual = indice == 0

    def retirar(self, pantalla):
        if pantalla == self.destino or pantalla == self.selector.currentData():
            self.desconectar()
        self.refrescar()

    def desconectar(self):
        self.antes_de_perder.emit()
        self.bloqueada = True
        self.salida.close()
        self.selector.setCurrentIndex(-1)
        self.perdida.emit()

    def refrescar(self, *_):
        externas = [p for p in QApplication.screens() if p != self.operador.screen()]
        if self.destino is not None and self.destino not in externas:
            self.desconectar()
        anterior = self.selector.currentData()
        self.selector.clear()
        self.selector.addItem("Ensayo en ventana" if externas else
                              "Ensayo · Sin pantalla externa · Conecta HDMI y usa Extender", None)
        for p in externas:
            self.selector.addItem(descripcion(p), p)
        indice = seleccion(externas, anterior, self.bloqueada,
                           self.manual or self.salida.isVisible())
        self.selector.setCurrentIndex(indice)
        self.actualizadas.emit()
        self.selector.setToolTip("Selecciona el destino antes de abrir la salida." if externas else
                                 "Conecta la televisión y pulsa Windows + P → Extender.")

    def abrir(self):
        if self.selector.currentIndex() < 0:
            return False
        p = self.selector.currentData()
        if p is not None and (p not in QApplication.screens() or p == self.operador.screen()):
            self.desconectar()
            return False
        self.destino = p
        self.bloqueada = False
        self.selector.setEnabled(False)
        # Solo la salida externa debe quedar por encima de la barra de tareas.
        # Cambiar las banderas antes de elegir pantalla: Qt puede recrear la ventana.
        self.salida.setWindowFlag(Qt.WindowDoesNotAcceptFocus, p is not None)
        self.salida.setWindowFlag(Qt.FramelessWindowHint, p is not None)
        self.salida.setWindowFlag(Qt.WindowStaysOnTopHint, p is not None)
        self.salida.setAttribute(Qt.WA_ShowWithoutActivating, p is not None)
        if p is None:
            self.salida.setCursor(Qt.ArrowCursor)
            self.salida.setScreen(self.operador.screen())
            self.salida.resize(800, 450)
            self.salida.move(self.operador.screen().availableGeometry().topLeft())
            self.salida.showNormal()
        else:
            self.salida.setCursor(Qt.BlankCursor)
            self.salida.setScreen(p)
            self.salida.setGeometry(p.geometry())
            self.salida.showFullScreen()
            self.operador.activateWindow()
            self.operador.editor.setFocus()
            self.guardia.iniciar()
        return True

    def cerrar(self):
        self.guardia.stop()
        self.destino = None
        self.selector.setEnabled(True)
        if not self.bloqueada:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self.refrescar)

