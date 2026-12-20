from collections import OrderedDict
import unicodedata
from PySide6.QtWidgets import QListView, QButtonGroup
from PySide6.QtCore import QSignalBlocker
from hashlib import sha256
from pathlib import Path
import json
from imageio_ffmpeg import get_ffmpeg_exe
from PySide6.QtCore import QProcess, QTimer, QSize, Qt, Signal
from PySide6.QtGui import QIcon, QPixmap, QImageReader
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QLineEdit,QPushButton,
    QListWidget,QListWidgetItem,QComboBox,QLabel,QFileDialog,QSizePolicy,QStyle)
from core.programa import guardar

TIPOS = {"Imagen": "jpg jpeg png bmp webp", "Video": "mp4 mov mkv webm avi m4v",
         "Audio": "mp3 wav flac m4a ogg aac"}
EXT = {"."+e:k for k,v in TIPOS.items() for e in v.split()}


def tipo(ruta):
    return EXT.get(Path(ruta).suffix.lower(), "")


def imagen(ruta):
    lector = QImageReader(ruta)
    lector.setAutoTransform(True)
    tam = lector.size()
    if tam.isValid() and max(tam.width(),tam.height()) > 1920:
        lector.setScaledSize(tam.scaled(1920,1920,Qt.KeepAspectRatio))
    return QPixmap.fromImage(lector.read())


class Vista(QLabel):
    def __init__(self):
        super().__init__()
        self.setAlignment(Qt.AlignCenter)
        self.setWordWrap(True)
        self.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Ignored)
        self.setStyleSheet("background:#080e18;border-radius:10px")
        self.original = QPixmap()
        self._clave = None

    def mostrar(self, pix, mensaje=""):
        self.original = pix
        if pix.isNull():
            self._clave = None
            self.clear()
            self.setText(mensaje)
        else:
            self.ajustar()

    def showEvent(self, e):
        super().showEvent(e)
        self.ajustar()

    def ajustar(self):
        if not self.isVisible() or self.original.isNull() or self.size().isEmpty():
            return
        clave = (self.original.cacheKey(), self.size())
        if self._clave != clave:
            self._clave = clave
            self.setPixmap(self.original.scaled(self.size(),Qt.KeepAspectRatio,Qt.SmoothTransformation))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.ajustar()


def normalizar(nombre):
    return "".join(letra for letra in unicodedata.normalize("NFD", nombre.casefold())
                   if not unicodedata.combining(letra))


class Archivos(QListWidget):
    def __init__(self):
        super().__init__()
        self.setAccessibleName("Archivos multimedia")
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setTextElideMode(Qt.ElideMiddle)
        self.setResizeMode(QListView.Adjust)
        self.setVerticalScrollMode(QListView.ScrollPerPixel)
        self.setStyleSheet("QListWidget::item {padding:4px;border-radius:5px}")
        self.reajuste = QTimer(self, singleShot=True, interval=32)
        self.reajuste.timeout.connect(self.ajustar)
        self.cambiar(False)

    def cambiar(self, mosaico):
        self.setViewMode(QListView.IconMode if mosaico else QListView.ListMode)
        self.setMovement(QListView.Static)
        self.setFlow(QListView.LeftToRight if mosaico else QListView.TopToBottom)
        self.setWrapping(mosaico)
        self.setDragEnabled(False)
        self.setSpacing(0)
        self.ajustar()
        if self.currentItem():
            self.scrollToItem(self.currentItem())

    def ajustar(self):
        if self.viewMode() == QListView.IconMode:
            # Reservar la barra evita alternar entre dos y tres columnas al aparecer.
            ancho = max(120, self.maximumViewportSize().width()
                        - self.verticalScrollBar().sizeHint().width() - 4)
            celda = ancho // max(1, ancho // 138)
            self.setGridSize(QSize(celda, 146))
            self.setIconSize(QSize(celda-16, min(88, (celda-16)*9//16)))
        else:
            self.setGridSize(QSize())
            self.setIconSize(QSize(88, 54))

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        if self.viewMode() == QListView.IconMode:
            self.reajuste.start()


class Biblioteca(QWidget):
    cambio = Signal()
    miniatura = Signal(str,QPixmap)
    aviso = Signal(str)

    def __init__(self, ruta):
        super().__init__()
        self.ruta = ruta.with_name("multimedia.json") if ruta else None
        self.catalogo_invalido = False
        self.rutas = []
        self.cache = {}
        self.cola = OrderedDict()
        self.visibles = {}
        self.activo = None
        self.ff = QProcess(self)
        self.ff.finished.connect(self.terminado)
        self.ff.errorOccurred.connect(self.error)
        self.limite = QTimer(self,singleShot=True,interval=15000)
        self.limite.timeout.connect(self.ff.kill)
        caja = QVBoxLayout(self)
        caja.setContentsMargins(0,0,0,0)
        fila = QHBoxLayout()
        caja.addLayout(fila)
        for nombre,accion in [("+ Archivos", self.archivos),("+ Carpeta",self.carpeta)]:
            b = QPushButton(nombre)
            b.clicked.connect(accion)
            fila.addWidget(b)
        self.buscar = QLineEdit(placeholderText="Buscar por nombre")
        self.buscar.setClearButtonEnabled(True)
        self.buscar.setAccessibleName("Buscar archivos")
        caja.addWidget(self.buscar)
        controles = QHBoxLayout()
        caja.addLayout(controles)
        self.filtro = QComboBox()
        self.filtro.setAccessibleName("Tipo de archivo")
        self.filtro.addItems(["Todos", *TIPOS])
        self.filtro.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        controles.addWidget(self.filtro, 1)
        self.vistas = QButtonGroup(self)
        for i, nombre in enumerate(("Lista", "Cuadrícula")):
            boton = QPushButton(nombre)
            boton.setCheckable(True)
            self.vistas.addButton(boton, i)
            controles.addWidget(boton)
        self.vistas.button(0).setChecked(True)
        self.lista = Archivos()
        self.vistas.idClicked.connect(lambda i: self.lista.cambiar(bool(i)))
        caja.addWidget(self.lista, 1)
        pie = QHBoxLayout()
        self.info = QLabel()
        self.info.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        pie.addWidget(self.info, 1)
        self.reiniciar = QPushButton("Limpiar")
        self.reiniciar.setToolTip("Borrar búsqueda y mostrar todos los tipos")
        self.reiniciar.clicked.connect(self.limpiar)
        pie.addWidget(self.reiniciar)
        self.retirar = QPushButton("Quitar")
        self.retirar.setToolTip("Quitar de la biblioteca. El archivo y el programa se conservan.")
        self.retirar.clicked.connect(self.quitar)
        pie.addWidget(self.retirar)
        caja.addLayout(pie)
        self.lista.currentRowChanged.connect(lambda *_: self.cambio.emit())
        self.buscar.textChanged.connect(self.filtrar)
        self.filtro.currentIndexChanged.connect(self.filtrar)
        if self.ruta and self.ruta.exists():
            try:
                rutas = json.loads(self.ruta.read_text(encoding="utf8"))
                if not isinstance(rutas,list) or not all(isinstance(r,str) for r in rutas):
                    raise ValueError()
                self.rutas = rutas
            except (OSError, ValueError, RecursionError):
                self.catalogo_invalido = True
                self.ruta = None
                self.info.setText("Catálogo ilegible")
        self.filtrar()
        for r in self.rutas:
            self.encolar(r)

    def limpiar(self):
        with QSignalBlocker(self.buscar), QSignalBlocker(self.filtro):
            self.buscar.clear()
            self.filtro.setCurrentIndex(0)
        self.filtrar()

    def quitar(self):
        r = self.actual()
        if not r:
            return
        nuevas = [v for v in self.rutas if v!=r]
        if self.ruta:
            try:
                guardar(self.ruta,nuevas)
            except OSError:
                self.aviso.emit("No se pudo actualizar la biblioteca.")
                return
        self.rutas = nuevas
        self.filtrar()
        self.aviso.emit("Se quitó de la biblioteca. Se conservan el archivo y el programa.")

    def archivos(self):
        filtro = "Multimedia ("+" ".join("*"+e for e in EXT)+")"
        rutas,_ = QFileDialog.getOpenFileNames(self,"Añadir archivos","",filtro)
        if rutas:
            self.agregar(rutas)

    def carpeta(self):
        ruta = QFileDialog.getExistingDirectory(self,"Importar una carpeta y sus subcarpetas")
        if ruta:
            self.agregar(Path(ruta).rglob("*"))

    def agregar(self, rutas):
        nuevos = list(dict.fromkeys(str(Path(r).absolute()) for r in rutas if tipo(r) and Path(r).is_file()))
        if not nuevos:
            self.aviso.emit("No se encontraron archivos multimedia compatibles.")
            return
        self.rutas = list(dict.fromkeys(self.rutas+nuevos))
        for r in nuevos:
            self.cache.pop(r,None)
        if self.ruta:
            try:
                guardar(self.ruta,self.rutas)
            except OSError:
                self.aviso.emit("No se pudo guardar la biblioteca.")
        else:
            self.aviso.emit("Biblioteca disponible solo durante esta sesión.")
        self.limpiar()
        self.lista.setCurrentRow(self.rutas.index(nuevos[0]))
        for r in nuevos:
            self.encolar(r)

    def actual(self):
        item = self.lista.currentItem()
        return item.data(Qt.UserRole) if item else ""

    def filtrar(self):
        previo = self.actual()
        self.lista.blockSignals(True)
        self.visibles.clear()
        self.lista.clear()
        seleccion = 0
        consulta = normalizar(self.buscar.text().strip())
        for r in self.rutas:
            p = Path(r)
            if self.filtro.currentIndex() and tipo(r)!=self.filtro.currentText():
                continue
            if consulta not in normalizar(p.name):
                continue
            if r==previo:
                seleccion=self.lista.count()
            icono = QIcon(self.cache[r]) if r in self.cache else self.style().standardIcon(QStyle.SP_FileIcon)
            item = QListWidgetItem(icono,p.name+"\n"+tipo(r))
            item.setData(Qt.UserRole,r)
            item.setToolTip(r)
            self.lista.addItem(item)
            self.visibles[r] = item
        self.lista.setCurrentRow(seleccion)
        self.lista.blockSignals(False)
        cantidad = self.lista.count()
        self.info.setText(f"{cantidad} de {len(self.rutas)}" if self.rutas else "Biblioteca vacía")
        if self.catalogo_invalido:
            self.info.setText("Catálogo dañado · sesión temporal")
        self.retirar.setEnabled(cantidad > 0)
        self.reiniciar.setVisible(bool(self.buscar.text() or self.filtro.currentIndex()))
        self.cambio.emit()

    def encolar(self,r):
        if r and r not in self.cache and r not in self.cola and r!=self.activo and Path(r).is_file():
            self.cola[r] = None
            if not self.activo and len(self.cola) == 1:
                QTimer.singleShot(0,self.siguiente)

    def siguiente(self):
        if self.activo or not self.cola:
            return
        r = self.activo = self.cola.popitem(last=False)[0]
        self.archivo_cache = None
        if self.ruta:
            try:
                stat = Path(r).stat()
                clave = sha256(f"{r}|{stat.st_size}|{stat.st_mtime_ns}".encode()).hexdigest()
                self.archivo_cache = self.ruta.parent/"miniaturas"/(clave+".png")
                if self.archivo_cache.exists():
                    pix = QPixmap(str(self.archivo_cache))
                    if not pix.isNull():
                        self.activo = None
                        self.publicar(r,pix)
                        QTimer.singleShot(0,self.siguiente)
                        return
            except OSError:
                pass
        args = ["-nostdin","-loglevel","error","-protocol_whitelist","file,pipe","-i",r]
        if tipo(r)=="Audio":
            args += ["-filter_complex","atrim=duration=30,showwavespic=s=480x240:colors=0x56ddbc"]
        else:
            vf = "thumbnail=24," if tipo(r)=="Video" else ""
            args += ["-vf", "scale=480:270:force_original_aspect_ratio=decrease,"+vf+"setsar=1"]
        args += ["-frames:v","1","-f","image2pipe","-vcodec","png","pipe:1"]
        self.limite.start()
        self.ff.start(get_ffmpeg_exe(),args)

    def error(self, codigo):
        if codigo==QProcess.FailedToStart:
            self.terminado()

    def terminado(self,*_):
        self.limite.stop()
        r,self.activo = self.activo,None
        pix = QPixmap()
        self.ff.readAllStandardError()
        if r and pix.loadFromData(self.ff.readAllStandardOutput()):
            if self.archivo_cache:
                try:
                    self.archivo_cache.parent.mkdir(parents=True,exist_ok=True)
                    pix.save(str(self.archivo_cache))
                except OSError:
                    pass
            self.publicar(r,pix)
        elif r and self.actual()==r:
            self.aviso.emit("No se pudo generar la miniatura. Revisa el archivo.")
        QTimer.singleShot(0,self.siguiente)

    def publicar(self,r,pix):
        self.cache[r]=pix
        item = self.visibles.get(r)
        if item is not None:
            item.setIcon(QIcon(pix))
        self.miniatura.emit(r,pix)

    def cerrar(self):
        self.cola.clear()
        if self.ff.state()!=QProcess.NotRunning:
            self.ff.kill()
            self.ff.waitForFinished(1500)
