from interfaz.actividades import Envio
from interfaz.recuperacion import Recuperacion
from interfaz.transporte import Transporte
from interfaz.espacio import Espacio, divisor
from interfaz.captura import ControlCaptura
from interfaz.planificador import Planificador
from dataclasses import asdict
from core import estilos
from core.estilos import Estilo, ROL
from interfaz.diseno import Diseno
from interfaz.multimedia import Vista
from PySide6.QtWidgets import QVBoxLayout, QHBoxLayout
from interfaz.control_medios import ControlMultimedia
from interfaz.seguimiento import Seguimiento
from interfaz.himnario import Himnario
from interfaz.lecturas import Lecturas
from PySide6.QtWidgets import QStackedWidget, QComboBox
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QApplication, QWidget, QGridLayout, QLabel,
                               QListWidget, QPlainTextEdit, QPushButton)
from core.sesion import Sesion
from interfaz.salida import Salida, componer
from interfaz.pantallas import Pantallas
from core import programa
from PySide6.QtGui import QShortcut, QImageReader, QPixmap
from PySide6.QtWidgets import QFileDialog
from PySide6.QtWidgets import QSizePolicy


class Consola(ControlCaptura, Planificador, ControlMultimedia, QWidget):
    def __init__(self, ruta=None):
        super().__init__()
        self.setWindowTitle("Proyector Adventista Beta")
        self.resize(1120, 650)
        self.setStyleSheet("""
            QWidget {background:#101828;color:#edf4ff;font:15px 'Segoe UI'}
            QLineEdit,QComboBox {background:#1e2c44;padding:8px;border-radius:6px}
            QPushButton,QPlainTextEdit,QListWidget,#monitor {
                background:#1e2c44;border-radius:10px;padding:7px}
            QPushButton:hover {background:#345072}
            QPushButton:checked,#enviar {background:#12685e}
            QPushButton#enviar:disabled {background:#29364a;color:#a5b3c4}
            QListWidget::item {padding:6px}
            QListWidget::item:selected {background:#345072}
            QSplitter::handle {background:#263b54;border-radius:4px}
            QSplitter::handle:hover {background:#48c8b2}
            QPushButton#modulo {border-radius:5px;border-bottom:3px solid transparent}
            QPushButton#modulo:checked {background:#164c50;border-bottom:3px solid #68e7cc;font-weight:bold}
            #titulo {font:600 24px 'Segoe UI'}
            #monitor {font:600 21px 'Segoe UI';background:black}
        """)
        self.origen_publicado = None
        self.negro_manual = False
        self.sesion = Sesion()
        self.salida = Salida()
        self.refresco_monitor = QTimer(self, singleShot=True, interval=65)
        self.refresco_monitor.timeout.connect(self.miniatura)
        self.clave_monitor = None
        self.pantallas = Pantallas(self, self.salida)
        self.ruta = ruta
        self.estilo_vivo = Estilo()
        self.ruta_estilos = ruta.with_name("estilos.json") if ruta else None
        try:
            self.estilos = estilos.cargar(self.ruta_estilos)
        except (ValueError,OSError):
            self.estilos = {}
            self.ruta_estilos = None
        self.fondo = None
        self.en_espera = False
        self.timer = QTimer(self, singleShot=True, interval=400)
        self.timer.timeout.connect(self.persistir)
        grid = QGridLayout(self)
        grid.setContentsMargins(12, 10, 12, 10)
        self.divisiones = {}
        grid.setSpacing(6)
        titulo = QLabel("Proyector Adventista")
        titulo.setObjectName("titulo")
        self.boton = abrir = QPushButton("Abrir salida")
        abrir.clicked.connect(self.abrir)
        self.estado = QLabel()
        self.modo = QComboBox(self)
        self.modo.hide()
        self.modo.addItems(["Programa", "Biblia", "Himnario", "Multimedia", "Captura"])
        self.encabezado = QLabel("VISTA PREVIA  /  Editar texto")
        cabecera = QHBoxLayout()
        self.encabezado.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        cabecera.addWidget(self.encabezado,1)
        self.diseno = QPushButton("Diseño…")
        self.diseno.setStyleSheet("padding:7px 12px;background:#235767")
        self.diseno.clicked.connect(self.editar_diseno)
        cabecera.addWidget(self.diseno)
        self.estado.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        self.congelar_btn = QPushButton("Congelar · F9")
        self.congelar_btn.setCheckable(True)
        self.congelar_btn.setStyleSheet("QPushButton {padding:7px 10px} QPushButton:checked {background:#925200}")
        self.lista = QListWidget()
        self.lista.addItems(["Bienvenida", "Oración", "Lectura", "Despedida"])
        self.textos = ["¡Feliz sábado!\nBienvenidos", "Oremos juntos",
                       "Lectura bíblica", "Que Dios les bendiga"]
        self.aviso = QLabel("Comprueba el destino antes de proyectar.  ·  F7 espera  ·  F8 negro")
        self.archivo = QLabel()
        if ruta is not None and ruta.exists():
            try:
                filas = programa.cargar(ruta)
                self.lista.clear()
                self.textos=[]
                for fila in filas:
                    self.anadir_fila(fila)
            except (OSError, ValueError):
                self.ruta = None
                self.archivo.setText("No se pudo leer el programa. Guardado desactivado para proteger el archivo.")
        self.editor = QPlainTextEdit()
        self.monitor = QLabel()
        self.monitor.setObjectName("monitor")
        self.monitor.setTextFormat(Qt.PlainText)
        self.monitor.setAlignment(Qt.AlignCenter)
        self.monitor.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.biblia = Lecturas(ruta)
        self.lateral = QStackedWidget()
        self.lateral.addWidget(self.lista)
        self.lateral.addWidget(self.biblia)
        self.previa = QStackedWidget()
        self.lienzos = []
        self.panel_texto(self.editor)
        self.lectura = QPlainTextEdit(readOnly=True)
        self.panel_texto(self.lectura)
        self.biblia.cambio.connect(self.lectura.setPlainText)
        self.biblia.avanzar.connect(self.avanzar_biblia)
        self.modo.setItemText(1,"Biblia · "+self.biblia.version)
        self.biblia.ver(self.biblia.lista.currentRow())
        for tecla,delta in [("PgDown",1),("PgUp",-1)]:
            atajo=QShortcut(tecla,self,lambda d=delta:self.avanzar_biblia(d))
            atajo.setEnabled(False)
            self.modo.currentIndexChanged.connect(lambda i,a=atajo:a.setEnabled(i==1))
        self.himnos = Himnario(ruta)
        self.letra = QPlainTextEdit(readOnly=True)
        self.lateral.addWidget(self.himnos)
        self.letra.hide()
        self.lienzos.append(Vista())
        self.seguimiento = Seguimiento(self)
        self.previa.addWidget(self.seguimiento)
        self.himnos.cambio.connect(self.letra.setPlainText)
        self.himnos.ver(self.himnos.combo.currentIndex())
        self.modo.currentIndexChanged.connect(self.cambiar)
        self.iniciar_medios(ruta)
        self.recuperacion = Recuperacion(self)
        self.transporte = Transporte(self)
        self.audio_actual = self.transporte.nombre
        self.pausa = self.transporte.pausa
        self.fin_audio = self.transporte.fin
        self.himnos.sonido.connect(self.audio_himno)
        archivos = self.iniciar_plan()
        self.iniciar_captura()
        self.editor.textChanged.connect(self.guardar)
        for control in (self.editor,self.letra,self.lectura):
            control.textChanged.connect(self.refrescar_diseno)
        self.nuevo = nuevo = QPushButton("+ Añadir texto")
        nuevo.clicked.connect(self.agregar)
        self.enviar_btn = enviar = QPushButton("Proyectar  →")
        enviar.setObjectName("enviar")
        enviar.clicked.connect(self.enviar)
        self.negro = QPushButton("Pantalla negra")
        self.negro.setCheckable(True)
        self.negro.clicked.connect(self.ocultar)
        self.iniciar_agregar()
        self.biblia.cambio.connect(self.estado_biblia)
        self.lista.setCurrentRow(0)
        if self.ruta:
            self.estado_plan()
        if not self.textos:
            self.seleccionar_fila(-1)
        elegir = QPushButton("Elegir imagen de espera…")
        elegir.clicked.connect(self.elegir_imagen)
        self.nombre = QLabel("Sin imagen de espera")
        self.nombre.setTextFormat(Qt.PlainText)
        self.nombre.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.espera = QPushButton("Imagen de espera  ·  F7")
        self.espera.clicked.connect(self.mostrar_espera)
        if ruta is not None:
            self.preferencia = ruta.with_name("espera.txt")
            try:
                self.cargar_imagen(self.preferencia.read_text(encoding="utf8"))
            except FileNotFoundError:
                pass
            except (OSError, ValueError):
                self.nombre.setText("Vuelve a elegir imagen")
        self.espacio = Espacio(self, ruta, grid, titulo, cabecera, elegir, archivos)
        self.salida.cerrada.connect(self.cerrada)
        self.pantallas.perdida.connect(self.perdida)
        for tecla, accion in [("Ctrl+Return", self.enviar), ("F8", self.negro.click), ("F7", self.espera.click)]:
            atajo = QShortcut(tecla, self)
            atajo.setContext(Qt.ApplicationShortcut)
            atajo.activated.connect(accion)
        QShortcut("Ctrl+H", self, lambda: self.modo.setCurrentIndex(2))
        QShortcut("F6", self, self.detener_todo)
        QShortcut("Ctrl+B", self, self.buscar_biblia)
        for tecla, delta in [("Alt+Right", 1), ("Alt+Left", -1)]:
            QShortcut(tecla, self, lambda d=delta: self.navegar(d))
        self.actualizar()

    def panel_texto(self,control):
        panel = QWidget()
        caja = QVBoxLayout(panel)
        caja.setContentsMargins(0,0,0,0)
        vista = Vista()
        self.lienzos.append(vista)
        vista.setMinimumHeight(90)
        control.setMinimumHeight(65)
        barra = divisor(Qt.Vertical, vista, control)
        self.divisiones["editor" if control is self.editor else "lectura"] = barra
        caja.addWidget(barra, 1)
        if control is not self.editor:
            caja.addWidget(self.biblia.controles)
        self.previa.addWidget(panel)

    def texto_previo(self):
        return (self.editor,self.lectura,self.letra)[self.modo_previo()].toPlainText().strip()

    def estilo_previo(self):
        modo = self.modo_previo()
        if modo == 0:
            item = self.lista.currentItem()
            return (item.data(ROL) if item else None) or Estilo()
        if modo == 2:
            return self.estilos.get(str(self.himnos.numero),self.estilos.get("himnos",Estilo()))
        return self.estilos.get("biblia",Estilo())

    def refrescar_diseno(self):
        modo = self.modo_previo()
        visible = modo < 3 and not self.seleccionado() and (modo!=0 or bool(self.textos))
        self.diseno.setVisible(visible)
        if not visible:
            return
        self.diseno.setEnabled(modo!=2 or bool(self.himnos.bloques))
        texto = self.texto_previo()
        pix = componer(texto,self.estilo_previo())
        self.lienzos[modo].mostrar(pix if pix is not None else QPixmap(),"Divide el texto para proyectar")

    def editar_diseno(self):
        modo = self.modo_previo()
        if modo == 0:
            destinos = [("Este texto del programa","texto")]
        elif modo == 1:
            destinos = [("Todas las lecturas bíblicas","biblia")]
        else:
            destinos = [(f"Himno {self.himnos.numero:03}",str(self.himnos.numero)),
                        ("Todo el himnario","himnos")]
        dlg = Diseno(self,self.texto_previo(),self.estilo_previo(),destinos)
        aceptado = dlg.exec()
        clave = dlg.destino.currentData()
        nuevo = dlg.estilo
        dlg.deleteLater()
        if not aceptado:
            return
        if clave == "texto":
            self.lista.currentItem().setData(ROL,nuevo)
            self.persistir()
        else:
            if clave == "himnos":
                self.estilos = {k:v for k,v in self.estilos.items() if not k.isdecimal()}
            self.estilos[clave] = nuevo
            try:
                if self.ruta_estilos:
                    programa.guardar(self.ruta_estilos,{k:asdict(v) for k,v in self.estilos.items()})
                elif self.ruta:
                    raise OSError()
            except OSError:
                self.archivo.setText("No se pudo guardar el diseño. Disponible solo durante esta sesión.")
        self.refrescar_diseno()
        if self.seguimiento.activo:
            self.aviso.setText("Diseño guardado. La sincronización actual conserva el diseño anterior.")
        else:
            self.aviso.setText("Diseño preparado. Proyecta para mostrarlo en la salida.")

    def audio_himno(self,titulo,activo):
        if self.recurso:
            if not titulo:
                return
            self.reproductor.stop()
        self.mostrar_audio(titulo,activo)

    def mostrar_audio(self, titulo, activo):
        self.transporte.mostrar(titulo, activo)

    def origen_actual(self):
        if self.modo_previo() == 2:
            actividad = self.lista.currentItem() if self.modo.currentIndex() == 0 else None
            return ("himno", actividad, self.himnos.numero, tuple(self.himnos.bloques))
        if self.modo.currentIndex() == 1 and self.biblia.actual:
            return ("biblia", tuple(v[0] for v in self.biblia.actual))
        return None

    def en_directo(self):
        return (self.salida.isVisible() and not self.pantallas.bloqueada
                and not self.en_espera and not self.sesion.negro and self.congelada is None
                and self.origen_publicado is not None
                and self.origen_publicado == self.origen_actual()
                and self.sesion.publicado == self.texto_previo())

    def estado_biblia(self, *_):
        if self.modo.currentIndex() == 1:
            self.biblia.indicar(self.en_directo())
            self.enviar_btn.setEnabled(bool(self.lectura.toPlainText()))
            self.nuevo.setEnabled(bool(self.biblia.actual))

    def avanzar_biblia(self,delta):
        directo = self.modo.currentIndex() == 1 and self.en_directo()
        if self.biblia.paso(delta) and directo:
            self.enviar()

    def navegar(self, delta):
        if self.modo.currentIndex() == 1:
            self.biblia.paso(delta)
        elif self.modo_previo() == 2:
            self.himnos.paso(delta)

    def buscar_biblia(self):
        self.modo.setCurrentIndex(1)
        self.biblia.consulta.setFocus()
        self.biblia.consulta.selectAll()

    def cambiar(self, i):
        self.enviar_btn.setEnabled(True)
        self.nuevo.setEnabled(True)
        self.aviso.setText(["Selecciona una actividad para prepararla.", "",
                            "Alt + flechas prepara. Av Pág avanza si coincide con el directo.",
                            "Elige un archivo o importa una carpeta.", ""][i])
        self.volver_programa=False
        self.actividades.sustituir = None
        self.menu_culto.setVisible(i==0)
        self.agregar_menu.setVisible(i==0)
        self.nuevo.setVisible(i!=0)
        self.lateral.setCurrentIndex(i)
        self.previa.setCurrentIndex(i)
        self.fila_orden.setVisible(i==0)
        if i==4:
            self.diseno.hide()
            self.encabezado.setText("VISTA PREVIA  /  Ventana")
            self.nuevo.setText("Actualizar ventanas")
            self.enviar_btn.setText("Proyectar ventana  →")
            self.captura.refrescar()
            self.aviso.setText(self.ayuda_congelar())
            return
        self.nuevo.setText("+ Agregar al programa" if i!=0 else "+ Añadir texto")
        self.enviar_btn.setText("Proyectar  →")
        self.encabezado.setText("VISTA PREVIA  /  " + ["Editar texto", "Biblia", "Himnario","Multimedia"][i])
        if i==0:
            self.seleccionar_fila(self.lista.currentRow())
        else:
            self.preparar_medio()
            self.refrescar_diseno()
        if i == 1:
            self.estado_biblia()
            self.aviso.setText("Ctrl+Enter proyecta · Av/Re Pág avanza · Alt + flechas solo prepara")
            self.biblia.consulta.setFocus()
            self.biblia.consulta.selectAll()
        elif i == 2:
            self.himnos.buscar.setFocus()
            self.himnos.buscar.selectAll()

    def elegir_imagen(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Imagen de espera", "", "Imágenes (*.jpg *.jpeg *.png *.bmp)")
        if ruta and self.cargar_imagen(ruta) and self.ruta is not None:
            try:
                self.preferencia.parent.mkdir(parents=True, exist_ok=True)
                self.preferencia.write_text(ruta, encoding="utf8")
            except OSError:
                self.aviso.setText("Imagen disponible solo para esta sesión.")

    def cargar_imagen(self, ruta):
        lector = QImageReader(str(ruta))
        lector.setAutoTransform(True)
        imagen = lector.read()
        if imagen.isNull():
            self.aviso.setText("No se pudo leer la imagen. Elige otro archivo.")
            return False
        self.fondo = QPixmap.fromImage(imagen).scaled(1920, 1080, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.nombre.setText(self.nombre.fontMetrics().elidedText(lector.fileName().split("/")[-1], Qt.ElideMiddle, 260))
        self.espera.setEnabled(not self.pantallas.bloqueada)
        return True

    def protegido(self):
        if self.negro_manual:
            self.aviso.setText("Pantalla negra protegida. Pulsa F8 para restaurar antes de proyectar.")
        return self.negro_manual

    def mostrar_espera(self):
        if self.protegido():
            return
        if self.fondo is None or self.pantallas.bloqueada:
            return
        if not self.salida.isVisible():
            self.abrir()
        if self.salida.isVisible():
            self.seguimiento.cancelar()
            self.parar_video()
            self.actividades.actual = Envio(None, "Imagen de espera", "", None)
            self.imagen_activa = self.fondo
            self.en_espera = True
            self.sesion.negro = False
            self.actualizar()

    def persistir(self):
        self.actividades.actualizar()
        self.timer.stop()
        self.cambios=True
        if self.ruta is None:
            return
        try:
            programa.guardar(self.ruta,self.filas())
            self.estado_plan()
        except OSError:
            self.archivo.setText("Error al guardar. Revisa el espacio y los permisos.")

    def guardar(self):
        i=self.lista.currentRow()
        if i>=0 and not self.actividad() and not self.orden_actual():
            self.textos[i] = self.editor.toPlainText()
            self.lista.viewport().update()
            self.cambios=True
            self.timer.start()

    def agregar(self):
        if self.modo.currentIndex()==4:
            self.captura.refrescar()
            return
        if self.modo.currentIndex()!=0:
            self.incorporar()
            return
        self.modo.setCurrentIndex(0)
        self.textos.append("")
        self.cambios=True
        self.timer.start()
        self.lista.addItem(f"Texto {len(self.textos)}")
        self.lista.setCurrentRow(len(self.textos)-1)
        self.editor.setFocus()
        self.aviso.setText("Escribe el texto en la vista previa. Usa Editar para cambiar el nombre.")

    def cerrada(self):
        self.negro_manual = False
        self.origen_publicado = None
        self.congelada=None
        self.registrar_atajo(False)
        self.parar_video()
        self.seguimiento.cancelar()
        self.sesion.negro = True
        self.actualizar(abierta=False)
        self.aviso.setText("Salida cerrada. Se conserva el último texto.")

    def perdida(self):
        self.cerrada()
        self.aviso.setText("Pantalla desconectada. Selecciona el destino y pulsa Abrir salida.")

    def abrir(self):
        if self.salida.isVisible():
            self.salida.close()
            return
        if self.pantallas.abrir():
            self.recuperacion.descartar()
            self.registrar_atajo(True)
            self.actualizar()
            self.aviso.setText("Ctrl + Enter para proyectar   ·   F8 para negro o restaurar")
        else:
            self.aviso.setText("Selecciona una salida antes de abrir.")

    def enviar(self):
        if self.protegido():
            return
        if QApplication.activeModalWidget() is not None:
            return
        if self.modo.currentIndex()==4:
            self.captura.proyectar()
            return
        if self.modo.currentIndex()==3 or self.seleccionado():
            self.lanzar(self.seleccionado())
            return
        texto = self.texto_previo()
        estilo = self.estilo_previo()
        if not texto and self.modo_previo() == 2:
            self.aviso.setText("Añade la letra del himno antes de proyectar.")
            return
        if not texto or componer(texto,estilo) is None:
            self.aviso.setText("Divide el texto en varias entradas." if texto else "Escribe un texto para proyectar.")
            return
        if self.pantallas.bloqueada:
            self.perdida()
            return
        if not self.salida.isVisible():
            self.abrir()
        if self.salida.isVisible():
            self.parar_video()
            self.en_espera = False
            self.seguimiento.cancelar()
            self.estilo_vivo = estilo
            self.origen_publicado = self.origen_actual()
            nombre = (f"Himno {self.himnos.numero:03}" if self.modo_previo() == 2
                      else texto.splitlines()[0])
            self.actividades.actual = self.actividades.origen(nombre)
            self.sesion.proyectar(texto)
            self.seguimiento.publicado = ((self.himnos.numero, self.himnos.combo.currentIndex())
                                          if self.modo_previo() == 2 else None)
            if self.modo.currentIndex() == 1 and self.biblia.actual:
                self.biblia.marcar(1)
            self.actualizar()
            self.aviso.setText("Ctrl + Enter para proyectar   ·   F8 para negro o restaurar")

    def ocultar(self, activo):
        self.negro_manual = activo
        self.sesion.negro = activo
        self.actualizar()

    def solicitar_miniatura(self):
        # Agrupa solo el monitor local. Siempre lee el último cuadro al vencer.
        if not self.refresco_monitor.isActive():
            self.refresco_monitor.start()

    def miniatura(self):
        self.refresco_monitor.stop()
        clave = (self.salida.imagen.cacheKey(), self.monitor.size())
        if clave != self.clave_monitor and not self.monitor.size().isEmpty():
            self.clave_monitor = clave
            self.monitor.setPixmap(self.salida.imagen.scaled(
                self.monitor.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self.solicitar_miniatura()

    def actualizar(self, abierta=None):
        if abierta is None:
            abierta = self.salida.isVisible()
        self.boton.setText("Cerrar salida" if abierta else "Abrir salida")
        self.negro.setChecked(self.sesion.negro)
        self.espera.setEnabled(self.fondo is not None and not self.pantallas.bloqueada)
        self.negro.setEnabled(abierta and (self.en_espera or bool(self.sesion.publicado)))
        self.negro.setText("Restaurar · F8" if self.sesion.negro else "Pantalla negra · F8")
        modo = "ENSAYO" if self.pantallas.destino is None else "EN DIRECTO"
        contenido = "Negro" if self.sesion.negro else ((self.visual or "Espera") if self.en_espera else "Texto")
        self.estado.setText(f"{modo}  /  {contenido}" if abierta else "SALIDA CERRADA")
        fija = self.congelada is not None
        self.congelar_btn.setEnabled(abierta and not self.sesion.negro)
        self.congelar_btn.setChecked(fija)
        self.congelar_btn.setText("Reanudar · F9" if fija else "Congelar · F9")
        self.congelar_btn.setToolTip(self.ayuda_congelar())
        if fija and not self.sesion.negro:
            self.estado.setText("CONGELADA")
            self.salida.mostrar_imagen(self.congelada)
        elif self.en_espera and not self.sesion.negro:
            self.salida.mostrar_imagen(self.imagen_activa)
        else:
            self.salida.presentar(self.sesion.visible, Estilo() if self.sesion.negro else self.estilo_vivo)
        self.miniatura()
        self.actividades.actualizar()
        self.estado_biblia()
        self.captura.indicar()

    def closeEvent(self, evento):
        if self.espacio.timer.isActive():
            self.espacio.guardar()
        self.registrar_atajo(False)
        self.captura.detener()
        self.biblioteca.cerrar()
        self.detener_todo()
        self.persistir()
        self.salida.close()
        super().closeEvent(evento)


def configurar_icono(app):
    from pathlib import Path
    from PySide6.QtGui import QIcon

    app.setWindowIcon(QIcon(str(Path(__file__).resolve().parent / "recursos" / "proyector.ico")))


def main():
    import sys
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("ProyectorAdventista.Beta")
    app = QApplication([])
    app.setApplicationName("ProyectorAdventistaBeta")
    configurar_icono(app)
    consola = Consola(programa.ruta_local())
    consola.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())


