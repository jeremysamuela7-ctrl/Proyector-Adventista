"""Captura exclusivamente la ventana que el operador elige en Qt."""
import sys
import ctypes
from ctypes import wintypes

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap, QShortcut, QWindow
from PySide6.QtMultimedia import QCapturableWindow
from interfaz import ventanas
from interfaz.ampliada import VistaAmpliada
from PySide6.QtMultimedia import QMediaCaptureSession, QVideoSink, QWindowCapture
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QPushButton,
                               QLabel, QListWidget, QListWidgetItem, QLineEdit)
from interfaz.multimedia import Vista, normalizar
from PySide6.QtWidgets import QSizePolicy


class Captura(QWidget):
    def __init__(self, consola):
        super().__init__()
        self.c = consola
        self.vista = Vista()
        self.vista.setText("Elige una ventana para verla aquí")
        self.fuente = None
        self.externa = None
        self.origen = None
        self.intento = 0
        self.publicada = False
        self.ultimo = None
        self.sesion = QMediaCaptureSession(self)
        self.sink = None
        self.reloj = QTimer(self, interval=33)
        self.reloj.timeout.connect(self.leer)
        self.espera = QTimer(self, interval=6000, singleShot=True)
        self.espera.timeout.connect(self.sin_cuadros)
        self.nombre = ""
        self.inventario = None
        self.pendiente = False
        self.obsoleto = False
        self.escaneo = QTimer(self, interval=2200)
        self.escaneo.timeout.connect(self.explorar)
        self.panel = QWidget()
        centro = QVBoxLayout(self.panel)
        centro.setContentsMargins(0,0,0,0)
        centro.addWidget(self.vista, 1)
        self.privada = QLabel()
        self.privada.setTextFormat(Qt.PlainText)
        self.privada.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.privada.setStyleSheet("color:#b5d7ff;font-weight:600")
        centro.addWidget(self.privada)
        self.guia = QLabel()
        self.guia.setWordWrap(True)
        centro.addWidget(self.guia)
        self.ampliada = VistaAmpliada(self)
        self.ampliar = QPushButton("Ampliar vista previa")
        self.ampliar.setEnabled(False)
        self.ampliar.clicked.connect(self.ampliada.abrir)
        centro.addWidget(self.ampliar)
        caja = QVBoxLayout(self)
        caja.setContentsMargins(0,0,0,0)
        self.filtro = QLineEdit(placeholderText="Buscar aplicación o título")
        self.filtro.setClearButtonEnabled(True)
        self.filtro.textChanged.connect(self.filtrar)
        caja.addWidget(self.filtro)
        self.conteo = QLabel()
        self.conteo.setStyleSheet("color:#a9c9ec")
        caja.addWidget(self.conteo)
        self.lista = QListWidget()
        self.lista.setAccessibleName("Ventanas disponibles")
        self.lista.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.lista.setTextElideMode(Qt.ElideRight)
        self.lista.itemClicked.connect(self.elegir)
        self.lista.itemActivated.connect(self.elegir)
        caja.addWidget(self.lista, 1)
        self.info = QLabel()
        self.info.setWordWrap(True)
        caja.addWidget(self.info)
        self.fin = QPushButton("Detener captura")
        self.fin.clicked.connect(self.detener)
        self.fin.setEnabled(False)
        caja.addWidget(self.fin)

    def showEvent(self, evento):
        super().showEvent(evento)
        self.escaneo.start()
        self.indicar()

    def hideEvent(self, evento):
        if self.ampliada.isVisible():
            self.ampliada.reject()
        self.escaneo.stop()
        super().hideEvent(evento)

    def indicar(self):
        c = self.c
        if c.modo.currentIndex() != 4 or not hasattr(c, "enviar_btn"):
            return
        lista = self.ultimo is not None and self.fuente is not None and not self.obsoleto
        self.ampliar.setEnabled(lista)
        if self.ampliada.isVisible():
            self.ampliada.actualizar()
        c.enviar_btn.setEnabled(lista and not c.pantallas.bloqueada and not c.negro_manual)
        self.privada.setText("Vista previa · " + (self.nombre or "Sin ventana seleccionada"))
        self.privada.setToolTip(self.nombre)
        if c.negro_manual:
            self.guia.setText("Pantalla negra protegida. Pulsa F8 para restaurar.")
        elif c.congelada is not None:
            self.guia.setStyleSheet("color:#ffd38d")
            self.guia.setText("Imagen fija. Al reanudar se mostrará " +
                ("la ventana vinculada con sus cambios. " if self.publicada else
                 "el contenido anterior. ") + c.ayuda_congelar())
        elif self.publicada:
            self.guia.setStyleSheet("color:#78efd1")
            self.guia.setText("Ventana vinculada. Congela antes de cambiar de pestaña o editar. " + c.ayuda_congelar())
        else:
            self.guia.setStyleSheet("color:#b5d7ff")
            self.guia.setText("Solo se comparte la imagen de la ventana elegida. Revisa la vista previa antes de proyectar.")

    def refrescar(self):
        self.filtro.clear()
        self.explorar(True)
        if self.ultimo is not None:
            self.vista.mostrar(self.ultimo)
        self.indicar()

    def explorar(self, manual=False):
        if not manual and QApplication.mouseButtons() != Qt.NoButton:
            return
        try:
            if ventanas.disponible():
                fuentes = sorted(ventanas.listar(), key=lambda v: (v.aplicacion.casefold(), v.hwnd))
            else:
                propios = {w.windowTitle() for w in QApplication.topLevelWidgets()}
                fuentes = [v for v in QWindowCapture.capturableWindows()
                           if v.isValid() and v.description().strip() and v.description() not in propios
                           and not v.description().startswith("Proyector Adventista")]
        except (OSError, RuntimeError):
            self.conteo.setText("No se pudo consultar Windows")
            self.info.setText("Pulsa Actualizar ventanas para volver a intentarlo.")
            self.inventario = None
            self.lista.clear()
            return
        if not manual and self.inventario == fuentes:
            return
        self.inventario = fuentes
        actual = self.lista.currentItem()
        anterior = actual.data(Qt.UserRole) if actual else None
        scroll = self.lista.verticalScrollBar().value()
        self.lista.clear()
        for v in fuentes:
            if isinstance(v, ventanas.Ventana):
                app = v.aplicacion or "Aplicación"
                texto = app + (" · Minimizada" if v.minimizada else "") + "\n" + v.titulo
                misma = isinstance(anterior, ventanas.Ventana) and (v.hwnd,v.pid)==(anterior.hwnd,anterior.pid)
            else:
                texto = v.description()
                misma = v == anterior
            item = QListWidgetItem(texto)
            item.setData(Qt.UserRole, v)
            item.setToolTip(texto)
            self.lista.addItem(item)
            if misma:
                self.lista.setCurrentItem(item)
        self.filtrar()
        self.lista.verticalScrollBar().setValue(scroll)

    def filtrar(self,*_):
        q = normalizar(self.filtro.text().strip())
        cantidad = 0
        for i in range(self.lista.count()):
            item = self.lista.item(i)
            item.setHidden(q not in normalizar(item.text()))
            cantidad += int(not item.isHidden())
        self.conteo.setText(f"{cantidad} de {self.lista.count()} ventanas · Actualización automática")
        if not cantidad:
            self.info.setText("Sin coincidencias. Borra la búsqueda." if q else
                              "Sin ventanas compatibles. Abre otra aplicación en este escritorio de Windows.")
        elif not self.fuente:
            self.info.setText("Elige una ventana para prepararla. Las minimizadas se restauran.")
        elif not self.obsoleto:
            self.info.setText("Ventana vinculada." if self.publicada else "Vista previa privada.")


    def elegir(self,item):
        ventana = item.data(Qt.UserRole)
        if isinstance(ventana,ventanas.Ventana):
            if self.fuente and self.origen and self.origen.hwnd==ventana.hwnd and self.origen.pid==ventana.pid and ventana.vigente() and not self.obsoleto:
                ventana.restaurar()
                return
            self.detener()
            self.origen = ventana
            self.nombre = ventana.titulo
            self.indicar()
            ventana.restaurar()
            self.fin.setEnabled(True)
            self.info.setText("Preparando la ventana seleccionada…")
            self.preparar(self.intento,0)
            return
        if self.fuente and ventana == self.fuente.window():
            return
        self.detener()
        self.nombre = ventana.description()
        self.indicar()
        self.iniciar_fuente(ventana)

    def preparar(self, intento, veces):
        if intento!=self.intento:
            return
        v=self.origen
        if not v or not v.vigente() or veces>=25:
            self.fallo()
            return
        if v.minimizada_ahora():
            QTimer.singleShot(100,lambda:self.preparar(intento,veces+1))
            return
        self.externa=QWindow.fromWinId(v.hwnd)
        if self.externa is None:
            self.fallo()
            return
        self.iniciar_fuente(QCapturableWindow(self.externa))

    def iniciar_fuente(self,ventana):
        if not ventana.isValid():
            self.fallo()
            return
        self.vista.mostrar(QPixmap(),"Preparando vista previa…")
        self.fuente = QWindowCapture(self)
        self.sink = QVideoSink(self)
        self.sink.videoFrameChanged.connect(self.nuevo_cuadro, Qt.QueuedConnection)
        self.sesion.setWindowCapture(self.fuente)
        self.sesion.setVideoSink(self.sink)
        self.fuente.setWindow(ventana)
        self.fuente.errorOccurred.connect(self.error,Qt.QueuedConnection)
        self.fin.setEnabled(True)
        self.info.setText("Vista previa privada · comprueba el contenido antes de proyectar.")
        self.espera.start()
        self.reloj.start()
        self.fuente.start()

    def error(self,*_):
        if self.sender() == self.fuente:
            self.fallo()

    def fallo(self):
        self.detener()
        self.info.setText("Captura no disponible. Restaura la ventana y actualiza la lista.")
        self.c.aviso.setText("Se perdió la captura. La salida no cambiará a otra ventana.")

    def nuevo_cuadro(self, *_):
        if self.sender() == self.sink:
            self.pendiente = True

    def sin_cuadros(self):
        if self.ultimo is None:
            self.fallo()
            return
        self.obsoleto = True
        self.info.setText("Sin cuadros nuevos. Comprueba la ventana o vuelve a seleccionarla.")
        self.indicar()

    def leer(self):
        if not self.fuente:
            return
        if (self.origen and not self.origen.vigente()) or not self.fuente.window().isValid():
            self.fallo()
            return
        if self.origen and self.origen.minimizada_ahora():
            self.fallo()
            self.info.setText("Ventana minimizada. Selecciónala para restaurar y volver a preparar.")
            return
        if not self.pendiente:
            return
        self.pendiente = False
        frame = self.sink.videoFrame()
        if not frame.isValid():
            return
        imagen = frame.toImage()
        if imagen.isNull():
            return
        self.espera.start()
        self.recibir(QPixmap.fromImage(imagen))

    def recibir(self,pix):
        if pix.isNull():
            return
        inicio = self.ultimo is None or self.obsoleto
        self.ultimo = pix
        if inicio:
            self.obsoleto = False
            self.info.setText("Ventana vinculada." if self.publicada else "Lista para proyectar. Comprueba la imagen.")
            self.indicar()
        if self.ampliada.isVisible():
            self.ampliada.vista.mostrar(pix)
        elif self.c.modo.currentIndex()==4:
            self.vista.mostrar(pix)
        if self.publicada:
            self.c.imagen_activa = pix
            if not self.c.sesion.negro and self.c.congelada is None:
                self.c.salida.mostrar_imagen(pix)
                self.c.solicitar_miniatura()

    def proyectar(self):
        if self.c.negro_manual or self.obsoleto:
            self.c.aviso.setText("Comprueba la vista previa y la protección de pantalla negra.")
            return
        if self.origen and (not self.origen.vigente() or self.origen.minimizada_ahora()):
            self.fallo()
            return
        if self.ultimo is None or not self.fuente or not self.fuente.window().isValid():
            self.c.aviso.setText("Selecciona una ventana y espera a ver su contenido en la vista previa.")
            return
        if self.c.pantallas.bloqueada:
            self.c.perdida()
            return
        if not self.c.salida.isVisible():
            self.c.abrir()
        if not self.c.salida.isVisible():
            return
        self.c.seguimiento.cancelar()
        if not self.publicada:
            self.c.parar_video()
        self.publicada = True
        self.c.presentar_visual(self.ultimo,"Ventana")
        self.info.setText("Ventana vinculada. " + self.c.ayuda_congelar())
        self.c.aviso.setText("La captura incluye todo lo visible dentro de la ventana seleccionada.")

    def detener(self):
        if self.ampliada.isVisible():
            self.ampliada.reject()
        self.intento += 1
        self.origen = None
        self.nombre = ""
        self.obsoleto = self.pendiente = False
        self.reloj.stop()
        self.espera.stop()
        if self.publicada:
            self.publicada = False
            if self.c.congelada is not None:
                # Nunca revelar una edición privada tras cerrar o perder la fuente.
                self.c.imagen_activa = self.c.congelada
                self.c.actividades.actual = self.c.actividades.fija
            self.c.visual = "Fotograma"
            self.c.actualizar()
        if self.fuente:
            self.fuente.stop()
            self.sesion.setVideoSink(None)
            self.sesion.setWindowCapture(None)
            self.fuente.deleteLater()
            self.sink.deleteLater()
            self.fuente = self.sink = None
        if self.externa is not None:
            self.externa.deleteLater()
            self.externa = None
        self.ultimo = None
        self.indicar()
        self.fin.setEnabled(False)
        self.vista.mostrar(QPixmap(),"Selecciona una ventana")
        self.info.setText("Captura detenida. La salida conserva su último contenido.")


class ControlCaptura:
    def iniciar_captura(self):
        self.congelada = None
        self.atajo_global = False
        self.captura = Captura(self)
        self.lateral.addWidget(self.captura)
        self.previa.addWidget(self.captura.panel)
        self.congelar_btn.clicked.connect(self.congelar)
        self.congelar_btn.setEnabled(False)
        QShortcut("Ctrl+K",self,lambda:self.modo.setCurrentIndex(4))
        atajo=QShortcut("F9",self,self.congelar)
        atajo.setContext(Qt.ApplicationShortcut)

    def ayuda_congelar(self):
        if self.atajo_global:
            return f"F9 en la consola o {self.atajo_global} desde otra aplicación."
        if self.salida.isVisible():
            return "Atajo global no disponible. Usa F9 en la consola."
        return "F9 congela o reanuda cuando abras la salida."

    def registrar_atajo(self,abierta):
        if sys.platform!="win32" or QApplication.platformName()!="windows":
            return
        if abierta and not self.atajo_global:
            for tecla, codigo in (("F9", 0x78), ("F10", 0x79)):
                if ctypes.windll.user32.RegisterHotKey(
                        wintypes.HWND(int(self.winId())), 0x4A31, 0x4003, codigo):
                    self.atajo_global = "Ctrl+Alt+" + tecla
                    break
        elif not abierta and self.atajo_global:
            ctypes.windll.user32.UnregisterHotKey(wintypes.HWND(int(self.winId())),0x4A31)
            self.atajo_global=False

    def nativeEvent(self,tipo,mensaje):
        if sys.platform=="win32" and getattr(self,"atajo_global",False):
            msg=wintypes.MSG.from_address(int(mensaje))
            if msg.message==0x0312 and msg.wParam==0x4A31:
                self.congelar()
                return True,0
        return super().nativeEvent(tipo,mensaje)

    def congelar(self):
        if not self.salida.isVisible() or self.sesion.negro:
            return
        if self.congelada is not None:
            self.congelada=None
            self.aviso.setText("Salida reanudada.")
        elif not self.sesion.negro:
            self.actividades.fija = self.actividades.actual
            self.congelada=self.salida.imagen.copy()
            self.aviso.setText("Imagen fija. El audio continúa. Reanuda para mostrar los cambios.")
        self.actualizar()

