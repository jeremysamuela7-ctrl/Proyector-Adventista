from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy
from pathlib import Path
from PySide6.QtCore import Qt, QSize, QUrl, QTimer
from PySide6.QtGui import QIcon, QShortcut, QPixmap
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput, QVideoSink
from interfaz.multimedia import Biblioteca,Vista,imagen,tipo
from interfaz.actividades import Envio


class ControlMultimedia:
    def iniciar_medios(self,ruta):
        self.biblioteca = Biblioteca(ruta)
        self.lateral.addWidget(self.biblioteca)
        self.vista = Vista()
        self.panel_medio = QWidget()
        caja = QVBoxLayout(self.panel_medio)
        caja.setContentsMargins(0,0,0,0)
        caja.addWidget(self.vista, 1)
        self.detalle_medio = QLabel()
        self.detalle_medio.setTextFormat(Qt.PlainText)
        self.detalle_medio.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.detalle_medio.setStyleSheet("color:#b5d7ff")
        caja.addWidget(self.detalle_medio)
        self.previa.addWidget(self.panel_medio)
        self.lista.setIconSize(QSize(60,36))
        self.lista.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.lista.setTextElideMode(Qt.ElideMiddle)
        self.biblioteca.aviso.connect(self.aviso.setText)
        self.biblioteca.cambio.connect(self.preparar_medio)
        self.biblioteca.miniatura.connect(self.icono)
        self.lista.currentRowChanged.connect(self.seleccionar_fila)
        for i in range(self.lista.count()):
            self.biblioteca.encolar(self.lista.item(i).data(Qt.UserRole))
        self.reproductor = QMediaPlayer(self)
        self.altavoz = QAudioOutput(self)
        self.reproductor.setAudioOutput(self.altavoz)
        self.video = QVideoSink(self)
        self.reproductor.setVideoSink(self.video)
        self.ultimo_uhd = None
        self.pulso_uhd = QTimer(self, singleShot=True, interval=1)
        self.pulso_uhd.timeout.connect(self.entregar_uhd)
        self.video.videoFrameChanged.connect(self.recibir_video)
        self.reproductor.playbackStateChanged.connect(self.estado_medio)
        self.reproductor.errorOccurred.connect(self.error_medio)
        self.reproductor.mediaStatusChanged.connect(self.estado_carga)
        self.visual = ""
        self.recurso = ""
        QShortcut("Ctrl+M",self,lambda:self.modo.setCurrentIndex(3))

    def seleccionar_fila(self,i):
        self.editor.blockSignals(True)
        self.editor.setPlainText(self.textos[i] if i>=0 else "")
        self.editor.setEnabled(i>=0)
        self.editor.setPlaceholderText("Añade un texto o elige un recurso desde Biblia, Himnario o Multimedia.")
        self.editor.blockSignals(False)
        self.preparar_actividad()
        self.actividades.actualizar()

    def orden_actual(self):
        item=self.lista.currentItem()
        return item.data(Qt.UserRole) if item else None

    def seleccionado(self):
        if self.modo.currentIndex()==3:
            return self.biblioteca.actual()
        if self.modo.currentIndex()==0:
            return self.orden_actual()
        return None

    def preparar_medio(self):
        modo=self.modo.currentIndex()
        if modo not in (0,3):
            return
        r=self.seleccionado()
        if modo==0 and self.actividad().get("tipo")=="himno":
            return
        if not r and modo==0:
            self.previa.setCurrentIndex(0)
            self.encabezado.setText("VISTA PREVIA  /  Editar texto")
            self.enviar_btn.setText("Proyectar  →")
            return
        self.previa.setCurrentWidget(self.panel_medio)
        disponible = bool(r and Path(r).is_file())
        if modo == 3:
            self.enviar_btn.setEnabled(disponible)
            self.nuevo.setEnabled(disponible)
        detalle = {"Audio":"Audio · Solo sonido", "Video":"Video · Miniatura",
                   "Imagen":"Imagen · Vista previa"}.get(tipo(r), "") if r else ""
        if r and disponible:
            detalle += "   /   " + Path(r).parent.name
        self.detalle_medio.setText(detalle if disponible else "")
        self.detalle_medio.setToolTip(r or "")
        self.enviar_btn.setText("Reproducir" if r and tipo(r) in ("Video","Audio") else "Proyectar  →")
        nombre="Preparado · " + Path(r).name if r else "Multimedia"
        self.encabezado.setText(self.encabezado.fontMetrics().elidedText(nombre,Qt.ElideMiddle,310))
        self.encabezado.setToolTip(r or "")
        if not r:
            mensaje = ("Sin coincidencias. Pulsa Limpiar." if self.biblioteca.rutas
                       else "Agrega archivos o una carpeta\npara preparar tu primer contenido.")
            self.vista.mostrar(QPixmap(), mensaje)
        elif not disponible:
            self.vista.mostrar(QPixmap(),"Archivo no disponible.\nComprueba su ubicación.")
        elif tipo(r)=="Imagen":
            self.vista.mostrar(imagen(r),"No se pudo abrir la imagen")
        else:
            self.vista.mostrar(self.biblioteca.cache.get(r,QPixmap()),"Sin miniatura")

    def icono(self,r,pix):
        for i in range(self.lista.count()):
            item=self.lista.item(i)
            if item.data(Qt.UserRole)==r:
                item.setIcon(QIcon(pix))
        if r==self.seleccionado() and tipo(r)!="Imagen":
            self.vista.mostrar(pix)

    def incluir(self):
        r=self.biblioteca.actual()
        if not r or not Path(r).is_file():
            self.aviso.setText("Selecciona un archivo disponible.")
            return
        self.anadir_fila([f"{tipo(r)} · {Path(r).stem}","",r])
        self.actividades.colocar(1)

    def ordenar(self,delta):
        i=self.lista.currentRow()
        j=i+delta
        if i<0 or not 0<=j<len(self.textos):
            return
        self.lista.blockSignals(True)
        item=self.lista.takeItem(i)
        texto=self.textos.pop(i)
        if delta:
            self.lista.insertItem(j,item)
            self.textos.insert(j,texto)
        j=min(j,len(self.textos)-1)
        self.lista.setCurrentRow(j)
        self.lista.blockSignals(False)
        self.seleccionar_fila(j)
        self.persistir()

    def lanzar(self,r):
        if not r or not Path(r).is_file():
            self.aviso.setText("Archivo no disponible. Revisa su ubicación.")
            return
        clase=tipo(r)
        if clase=="Imagen":
            pix=imagen(r)
            if pix.isNull():
                self.aviso.setText("No se pudo leer la imagen.")
                return
        if clase!="Audio":
            if self.pantallas.bloqueada:
                self.perdida()
                return
            if not self.salida.isVisible():
                self.abrir()
            if not self.salida.isVisible():
                return
            self.seguimiento.cancelar()
        if clase=="Imagen":
            self.parar_video()
            self.actividades.actual = self.actividades.origen(Path(r).name)
            self.presentar_visual(pix,"Imagen")
        else:
            self.himnos.detener()
            self.reproductor.stop()
            self.recuperacion.descartar()
            self.origen_video = self.actividades.origen(Path(r).name)
            self.recurso=r
            self.reproductor.setSource(QUrl.fromLocalFile(r))
            self.reproductor.play()
        self.aviso.setText("Puedes preparar el siguiente elemento sin cambiar la salida.")

    def presentar_visual(self,pix,nombre):
        if nombre == "Ventana":
            self.actividades.actual = Envio(None, self.captura.nombre or "Ventana compartida", "", None)
        if nombre!="Ventana" and self.captura.publicada:
            self.captura.detener()
        self.en_espera=True
        self.visual=nombre
        self.imagen_activa=pix
        self.sesion.negro = self.negro_manual
        self.actualizar()

    def recibir_video(self, frame):
        if not frame.isValid() or not self.recurso or tipo(self.recurso) != "Video":
            return
        # Si la conversión de un cuadro UHD tarda más que su intervalo, conservar
        # solo el más reciente. El primer cuadro y los formatos HD son inmediatos.
        if frame.width() * frame.height() > 1920 * 1080 and self.visual == "Video":
            self.ultimo_uhd = frame
            if not self.pulso_uhd.isActive():
                self.pulso_uhd.start()
            return
        self.descartar_uhd()
        self.cuadro(frame)

    def descartar_uhd(self):
        self.pulso_uhd.stop()
        self.ultimo_uhd = None

    def entregar_uhd(self):
        frame = self.ultimo_uhd
        self.descartar_uhd()
        if frame is not None:
            self.cuadro(frame)

    def cuadro(self,frame):
        if not self.salida.isVisible() or self.pantallas.bloqueada:
            return
        if not frame.isValid() or not self.recurso or tipo(self.recurso)!="Video":
            return
        pix=QPixmap.fromImage(frame.toImage())
        if pix.isNull():
            return
        if self.visual!="Video":
            self.actividades.actual = self.origen_video
            self.presentar_visual(pix,"Video")
        else:
            self.imagen_activa=pix
            if not self.sesion.negro and self.congelada is None:
                self.salida.mostrar_imagen(pix)
                self.solicitar_miniatura()

    def estado_medio(self,estado):
        if estado==QMediaPlayer.StoppedState:
            if self.reproductor.mediaStatus() == QMediaPlayer.EndOfMedia:
                self.entregar_uhd()
            else:
                self.descartar_uhd()
            self.recurso=""
            if self.visual=="Video":
                self.visual="Fotograma"
                self.actualizar()
            self.mostrar_audio("",False)
        elif self.recurso:
            self.mostrar_audio(Path(self.recurso).name,estado==QMediaPlayer.PlayingState)

    def estado_carga(self,estado):
        if estado==QMediaPlayer.EndOfMedia:
            self.aviso.setText("Reproducción terminada. Elige el siguiente elemento.")

    def error_medio(self,*_):
        self.reproductor.stop()
        self.recurso=""
        self.aviso.setText("No se pudo reproducir el archivo. Comprueba el formato.")

    def parar_video(self):
        if self.captura.publicada:
            self.captura.detener()
        if self.recurso and tipo(self.recurso)=="Video":
            self.reproductor.stop()
        self.visual=""

    def detener_todo(self):
        self.recuperacion.descartar()
        self.seguimiento.cancelar()
        self.himnos.detener()
        self.reproductor.stop()

    def alternar_audio(self):
        if not self.recurso:
            self.himnos.alternar()
        elif self.reproductor.isPlaying():
            self.reproductor.pause()
        else:
            self.reproductor.play()

