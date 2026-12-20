import os
from datetime import date
from dataclasses import asdict
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QShortcut
from PySide6.QtWidgets import (QFileDialog, QInputDialog, QListWidgetItem, QMenu,
                               QPushButton, QAbstractItemView, QMessageBox, QHBoxLayout, QSizePolicy)
from core import programa
from core.estilos import Estilo, ROL
from core.biblia import cita, diapositiva
from core.himnos import TITULOS

from interfaz.actividades import ACTIVIDAD, Actividades


class Planificador:
    def iniciar_agregar(self):
        self.volver_programa=False
        self.agregar_menu=QPushButton("+ Agregar actividad")
        self.agregar_menu.setStyleSheet("background:#235767")
        menu=QMenu(self.agregar_menu)
        menu.addAction("Canto del himnario",lambda:self.seleccionar_recurso(2))
        menu.addAction("Lectura bíblica",lambda:self.seleccionar_recurso(1))
        menu.addAction("Video, imagen o audio",lambda:self.seleccionar_recurso(3))
        menu.addAction("Texto",self.agregar)
        self.agregar_menu.setMenu(menu)
        self.cabecera_plan = QHBoxLayout()
        self.cabecera_plan.addWidget(self.agregar_menu, 1)
        self.cabecera_plan.addWidget(self.menu_culto)
        self.nuevo.hide()

    def seleccionar_recurso(self,modo):
        self.modo.setCurrentIndex(modo)
        self.volver_programa=True
        self.aviso.setText("Elige el contenido y pulsa + Agregar al programa para volver al culto.")

    def iniciar_plan(self):
        self.actividades = Actividades(self)
        self.fila_orden = self.actividades.orden
        self.documento = None
        barra=QHBoxLayout()
        self.archivo.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        barra.addWidget(self.archivo,1)
        for titulo,accion in [("Abrir…",self.abrir_culto),("Guardar",self.guardar_culto)]:
            boton=QPushButton(titulo)
            boton.clicked.connect(accion)
            barra.addWidget(boton)
        for tecla,delta in [("Ctrl+Up",-1),("Ctrl+Down",1)]:
            QShortcut(tecla,self,lambda d=delta:self.recorrer(d))
        self.cambios = False
        self.lista.setDragDropMode(QAbstractItemView.InternalMove)
        self.lista.setDefaultDropAction(Qt.MoveAction)
        self.lista.model().rowsMoved.connect(self.movido)
        self.lista.itemDoubleClicked.connect(self.actividades.editar)
        self.lista.setContextMenuPolicy(Qt.CustomContextMenu)
        self.lista.customContextMenuRequested.connect(self.menu_fila)
        self.menu_culto = QPushButton("Culto")
        menu = QMenu(self.menu_culto)
        for nombre, tecla, accion in [
            ("Nuevo programa","Ctrl+N",self.nuevo_culto),
            ("Abrir programa…","Ctrl+O",self.abrir_culto),
            ("Guardar","Ctrl+S",self.guardar_culto),
            ("Guardar como…","Ctrl+Shift+S",self.guardar_como),
            ("Cambiar nombre de actividad","F2",self.renombrar),
            ("Duplicar actividad","Ctrl+D",self.duplicar)]:
            menu.addAction(nombre+"\t"+tecla,accion)
            QShortcut(tecla,self,accion)
        menu.addSeparator()
        menu.addAction("Plantilla · Culto divino",self.plantilla)
        self.menu_culto.setMenu(menu)
        self.menu_culto.setToolTip("Nuevo, abrir, guardar o usar una plantilla")
        QShortcut("Ctrl+P",self,lambda:self.modo.setCurrentIndex(0))
        self.archivo.setToolTip("El borrador local se guarda automáticamente. Ctrl+S guarda el culto con nombre.")
        return barra

    def recorrer(self,delta):
        if self.modo.currentIndex()==0:
            i=self.lista.currentRow()+delta
            if 0<=i<self.lista.count():
                self.lista.setCurrentRow(i)

    def menu_fila(self,pos):
        item=self.lista.itemAt(pos)
        if not item:
            return
        self.lista.setCurrentItem(item)
        menu=QMenu(self)
        menu.addAction("Editar actividad",self.actividades.editar)
        menu.addAction("Cambiar nombre",self.renombrar)
        menu.addAction("Duplicar",self.duplicar)
        menu.addAction("Quitar del programa",self.actividades.quitar)
        menu.exec(self.lista.mapToGlobal(pos))

    def renombrar(self,*_):
        item=self.lista.currentItem()
        if item and self.modo.currentIndex()==0:
            nombre,ok=QInputDialog.getText(self,"Actividad","Nombre en el programa",text=item.text())
            if ok and nombre.strip():
                item.setText(nombre.strip())
                self.persistir()

    def duplicar(self):
        i=self.lista.currentRow()
        if i<0 or self.modo.currentIndex()!=0:
            return
        copia=self.lista.item(i).clone()
        self.textos.insert(i+1,self.textos[i])
        self.lista.insertItem(i+1,copia)
        self.lista.setCurrentItem(copia)
        self.persistir()

    def movido(self,origen,ini,fin,padre,destino):
        bloque=self.textos[ini:fin+1]
        del self.textos[ini:fin+1]
        if destino>ini:
            destino-=len(bloque)
        self.textos[destino:destino]=bloque
        self.seleccionar_fila(self.lista.currentRow())
        self.persistir()

    def actividad(self):
        item=self.lista.currentItem()
        return (item.data(ACTIVIDAD) or {}) if item and self.modo.currentIndex()==0 else {}

    def modo_previo(self):
        return 2 if self.actividad().get("tipo")=="himno" else self.modo.currentIndex()

    def preparar_actividad(self):
        if self.modo.currentIndex()!=0:
            return
        dato=self.actividad()
        himno=dato.get("tipo")=="himno"
        self.encabezado.setToolTip("")
        self.editor.setReadOnly(dato.get("tipo")=="lectura")
        if himno:
            h=self.himnos
            h.buscar.setText(str(dato["numero"]))
            h.version.setCurrentIndex(h.version.findData(dato["pista"]))
            indice = 0
            if self.seguimiento.activo and self.seguimiento.numero==h.numero:
                indice=max(0,self.seguimiento.indice)
            h.combo.setCurrentIndex(indice)
            self.previa.setCurrentIndex(2)
            self.encabezado.setText(f"Himno {dato['numero']:03} · {h.version.currentText()}")
            self.enviar_btn.setText("Proyectar  →")
            if not h.bloques:
                self.aviso.setText("Este himno no tiene letra disponible en el equipo.")
        else:
            self.preparar_medio()
            if dato.get("tipo")=="lectura":
                self.encabezado.setText(dato["cita"]+" · "+dato.get("version","Versión anterior"))
        self.refrescar_diseno()

    def incorporar(self):
        modo=self.modo.currentIndex()
        if modo==3:
            self.incluir()
            return
        if modo==2:
            h=self.himnos
            if not h.numero or not h.bloques:
                self.aviso.setText("Elige un himno con letra.")
                return
            meta={"tipo":"himno","numero":h.numero,"pista":h.version.currentData()}
            self.anadir_fila([f"Himno {h.numero:03} · {TITULOS[h.numero]}","",meta])
        elif modo==1:
            grupo=self.biblia.actual
            if not grupo:
                self.aviso.setText("Selecciona una lectura bíblica.")
                return
            estilo=self.estilo_previo()
            version=self.biblia.version
            paginas=[[v] for v in self.biblia.para_programa()]
            if any(not pagina[0][-1].strip() for pagina in paginas):
                self.aviso.setText("La edición no contiene el texto de toda la selección.")
                return
            for pagina in paginas:
                ref=cita(pagina)
                self.anadir_fila([ref,diapositiva(pagina,version),
                    {"tipo":"lectura","cita":ref,"version":version,"estilo":asdict(estilo)}])
        self.actividades.colocar(len(paginas) if modo==1 else 1)

    def anadir_fila(self,fila):
        nombre,texto,*extra=fila
        item=QListWidgetItem(nombre)
        if extra:
            dato=extra[0]
            if isinstance(dato,str):
                item.setData(Qt.UserRole,dato)
                item.setToolTip(dato)
                if hasattr(self,"biblioteca"):
                    if dato in self.biblioteca.cache:
                        item.setIcon(QIcon(self.biblioteca.cache[dato]))
                    else:
                        self.biblioteca.encolar(dato)
            elif dato.get("tipo")=="himno":
                item.setData(ACTIVIDAD,dato)
                item.setToolTip(f"Himno {dato['numero']:03} · {TITULOS[dato['numero']]}")
            elif dato.get("tipo")=="lectura":
                item.setData(ACTIVIDAD,dato)
                item.setData(ROL,Estilo.leer(dato.get("estilo")))
                item.setToolTip(dato["cita"]+" · "+dato.get("version","Versión anterior"))
            else:
                item.setData(ROL,Estilo.leer(dato))
        self.textos.append(texto)
        self.lista.addItem(item)

    def filas(self):
        filas=[]
        for i,t in enumerate(self.textos):
            item=self.lista.item(i)
            dato=item.data(ACTIVIDAD) or item.data(Qt.UserRole)
            if item.data(ROL):
                e=asdict(item.data(ROL))
                dato=dict(dato,estilo=e) if isinstance(dato,dict) else e
            filas.append([item.text(),t,dato] if dato else [item.text(),t])
        return filas

    def estado_plan(self):
        nombre=self.documento.stem if self.documento else "Programa"
        marca=" *" if self.cambios else ""
        self.setWindowTitle(f"Proyector Adventista Beta · {nombre}{marca}")
        estado = "Borrador" if self.cambios or not self.documento else "Guardado"
        self.archivo.setText(f"{nombre[:22]} · {len(self.textos)} actividades · {estado}")

    def guardar_en(self,ruta):
        if self.timer.isActive():
            self.persistir()
        try:
            programa.guardar(ruta,self.filas())
        except OSError:
            self.aviso.setText("No se pudo guardar el programa. Revisa la carpeta.")
            return False
        self.documento=ruta
        self.cambios=False
        self.estado_plan()
        self.aviso.setText("Programa guardado. Ctrl+O para abrir otro culto.")
        return True

    def carpeta_cultos(self):
        base=self.ruta.parent if self.ruta else programa.ruta_local().parent
        carpeta=base/"Cultos"
        carpeta.mkdir(parents=True,exist_ok=True)
        return str(carpeta)

    def guardar_como(self):
        nombre=f"Culto {date.today():%Y-%m-%d}"
        try:
            carpeta=Path(self.carpeta_cultos())
        except OSError:
            self.aviso.setText("No se pudo crear la carpeta de cultos.")
            return False
        while True:
            nombre,ok=QInputDialog.getText(self,"Guardar programa","Nombre del culto",text=nombre)
            if not ok:
                return False
            nombre=nombre.strip()
            if nombre.lower().endswith(".culto"):
                nombre=nombre[:-6].strip()
            if (not nombre or len(nombre)>110 or nombre.endswith(".") or
                    any(c in nombre for c in '<>:"/\\|?*') or os.path.isreserved(nombre)):
                QMessageBox.warning(self,"Nombre no válido","Escribe un nombre de archivo sencillo, sin rutas.")
                continue
            ruta=carpeta/(nombre+".culto")
            if ruta.exists() and QMessageBox.question(self,"Nombre en uso",
                    f"¿Reemplazar el programa {nombre}?",QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:
                continue
            return self.guardar_en(ruta)

    def guardar_culto(self):
        return self.guardar_en(self.documento) if self.documento else self.guardar_como()

    def confirmar_cambio(self):
        if not self.cambios and self.documento:
            return True
        if not self.textos:
            return True
        respuesta=QMessageBox.question(self,"Cambiar programa",
            "Se reemplazará el borrador actual. ¿Guardar el culto antes de continuar?",
            QMessageBox.Save|QMessageBox.Discard|QMessageBox.Cancel,QMessageBox.Save)
        return respuesta==QMessageBox.Discard or (respuesta==QMessageBox.Save and self.guardar_culto())

    def reemplazar(self,filas,ruta):
        self.timer.stop()
        self.lista.blockSignals(True)
        self.lista.clear()
        self.textos=[]
        for fila in filas:
            self.anadir_fila(fila)
        self.lista.setCurrentRow(0)
        self.lista.blockSignals(False)
        self.documento=ruta
        self.modo.setCurrentIndex(0)
        self.seleccionar_fila(self.lista.currentRow())
        self.persistir()
        self.cambios=False
        if self.ruta:
            self.estado_plan()
        self.aviso.setText("Programa listo. Selecciona una actividad para prepararla.")

    def abrir_culto(self):
        try:
            ruta,_ = QFileDialog.getOpenFileName(self, "Abrir culto", self.carpeta_cultos(),
                                                 "Programa de culto (*.culto)")
            if not ruta:
                return
            filas = programa.cargar(Path(ruta))
            if not self.confirmar_cambio():
                return
            if self.documento == Path(ruta):
                filas = programa.cargar(Path(ruta))
        except (ValueError, OSError, RecursionError):
            self.aviso.setText("No se pudo leer el programa. Se conserva el actual.")
            return
        self.reemplazar(filas, Path(ruta))

    def plantilla(self):
        if not self.confirmar_cambio():
            return
        def canto(nombre,n):
            return [f"{nombre} · {n:03}","",{"tipo":"himno","numero":n,"pista":"audio"}]

        lectura=self.biblia.motor.buscar("Juan 3:16")
        filas=[
            ["Bienvenida","¡Feliz sábado!\nBienvenidos"],
            canto("Introito musical",1),
            ["Llamado a la oración","Llamado a la oración"],
            ["Meditación y alabanza","Meditación y alabanza"],
            ["Momento infantil","Momento infantil"],
            canto("Canto de oración",31),
            ["Oración pastoral","Oración pastoral"],
            canto("Responso",36),
            ["Diezmos y ofrendas","Diezmos y ofrendas"],
            ["Lectura · Juan 3:16",diapositiva(lectura,self.biblia.version),{"tipo":"lectura","cita":cita(lectura),"version":self.biblia.version}],
            ["Doxología","Doxología"],
            ["Sermón","Sermón"],
            canto("Himno final",44),
            ["Bendición","Que Dios les bendiga"]
        ]
        self.reemplazar(filas,None)
        self.aviso.setText("Plantilla de ejemplo · Ajusta los cantos y la lectura antes de guardar.")

    def nuevo_culto(self):
        if self.confirmar_cambio():
            self.reemplazar([],None)

