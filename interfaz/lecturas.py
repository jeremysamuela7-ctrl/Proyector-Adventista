import re
from PySide6.QtCore import QSignalBlocker
from PySide6.QtWidgets import QTabBar
from PySide6.QtWidgets import QSizePolicy
from core.biblia import LIBROS
import json
from PySide6.QtCore import Signal, Qt, QSaveFile, QIODevice
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
                               QListWidget, QLabel, QPushButton, QComboBox)
from core.biblia import Biblia, cita, diapositiva


class Lecturas(QWidget):
    cambio = Signal(str)
    avanzar = Signal(int)

    def __init__(self, ruta):
        super().__init__()
        self.motor = Biblia()
        self.version = self.motor.version
        self.rango = []
        self.navegando = False
        self.ruta = ruta.with_name("lecturas.json") if ruta else None
        self.marcas = [[], []]
        if self.ruta and self.ruta.exists():
            try:
                datos = json.loads(self.ruta.read_text(encoding="utf8"))
                if not (isinstance(datos, list) and len(datos) == 2 and all(
                        isinstance(grupo, list) and all(isinstance(s, str) for s in grupo)
                        for grupo in datos)):
                    raise ValueError()
                self.marcas = datos
            except (ValueError, OSError, RecursionError):
                self.ruta = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        self.setStyleSheet("""
            QPushButton {padding:7px}
            QComboBox {padding:6px}
            QListWidget::item {padding:7px 4px}
            QLabel {color:#bad1ed}
            QTabBar::tab {background:#1e2c44;padding:6px 3px;border-bottom:2px solid transparent}
            QTabBar::tab:selected {background:#164c50;border-bottom:2px solid #68e7cc}
        """)
        self.consulta = QLineEdit(placeholderText="Jn 3:16-20 o una frase")
        self.consulta.setClearButtonEnabled(True)
        self.consulta.setAccessibleName("Buscar cita o frase")
        self.consulta.setMaxLength(150)
        self.consulta.returnPressed.connect(self.iniciar)
        fila = QHBoxLayout()
        fila.addWidget(self.consulta, 1)
        ir = QPushButton("Buscar")
        ir.setStyleSheet("background:#235767")
        ir.clicked.connect(self.iniciar)
        fila.addWidget(ir)
        layout.addLayout(fila)
        self.edicion = QLabel(self.version)
        self.edicion.setToolTip(self.motor.aviso)
        if self.version == "DEMO":
            self.edicion.setText("DEMO · Ensayo")
            self.edicion.setStyleSheet("color:#ffcf82;font-weight:600")
        self.testamento = QComboBox()
        self.testamento.addItems(["Antiguo", "Nuevo"])
        self.libro = QComboBox()
        self.cap = QComboBox()
        self.verso = QComboBox()
        self.hasta = QComboBox()
        self.hasta.setToolTip("Último versículo del pasaje · opcional")
        for campos in (((self.testamento, "Testamento"), (self.libro, "Libro")),
                       ((self.cap, "Capítulo"), (self.verso, "Versículo"), (self.hasta, "Hasta"))):
            fila = QHBoxLayout()
            for control, nombre in campos:
                control.setAccessibleName(nombre)
                control.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
                control.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
                columna = QVBoxLayout()
                columna.setSpacing(2)
                etiqueta = QLabel(nombre)
                etiqueta.setBuddy(control)
                columna.addWidget(etiqueta)
                columna.addWidget(control)
                fila.addLayout(columna, 1)
            layout.addLayout(fila)
        self.vista = QTabBar()
        self.vista.setDrawBase(False)
        self.vista.setElideMode(Qt.ElideRight)
        for titulo in ("Resultados", "Favoritos", "Historial"):
            self.vista.addTab(titulo)
        layout.addWidget(self.vista)
        self.vista.currentChanged.connect(self.buscar)
        self.lista = QListWidget()
        self.lista.setAccessibleName("Versículos")
        self.lista.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.lista.setTextElideMode(Qt.ElideRight)
        self.lista.currentRowChanged.connect(self.ver)
        layout.addWidget(self.lista, 1)
        self.info = QLabel()
        self.info.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        fila = QHBoxLayout()
        fila.addWidget(self.info, 1)
        fila.addWidget(self.edicion)
        layout.addLayout(fila)
        self.alcance = QComboBox()
        self.alcance.setAccessibleName("Versículos para el programa")
        self.alcance.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.alcance.hide()
        layout.addWidget(self.alcance)

        self.controles = QWidget()
        caja = QVBoxLayout(self.controles)
        caja.setContentsMargins(0,0,0,0)
        self.estado = QLabel()
        self.estado.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        caja.addWidget(self.estado)
        botones = QHBoxLayout()
        self.anterior = QPushButton("Anterior")
        self.siguiente = QPushButton("Siguiente")
        self.estrella = QPushButton("☆")
        self.estrella.setAccessibleName("Favorito")
        self.estrella.setToolTip("Añadir o quitar favorito")
        self.estrella.setFixedWidth(45)
        self.anterior.clicked.connect(lambda: self.avanzar.emit(-1))
        self.siguiente.clicked.connect(lambda: self.avanzar.emit(1))
        self.estrella.clicked.connect(self.favorito)
        botones.addWidget(self.anterior, 1)
        botones.addWidget(self.siguiente, 1)
        botones.addWidget(self.estrella)
        caja.addLayout(botones)
        self.grupos = []
        self.actual = []
        self.consulta.textEdited.connect(self.invalidar)
        self.testamento.currentIndexChanged.connect(self.cambiar_testamento)
        self.libro.currentIndexChanged.connect(self.cambiar_libro)
        self.cap.currentIndexChanged.connect(self.cambiar_cap)
        self.verso.currentIndexChanged.connect(self.cambiar_verso)
        self.hasta.currentIndexChanged.connect(self.cambiar_hasta)
        self.cambiar_testamento()

    def sincronizar(self, libro, cap, v):
        self.navegando = True
        try:
            if self.testamento.currentIndex() != int(libro >= 39):
                self.testamento.setCurrentIndex(int(libro >= 39))
            if self.libro.currentData() != libro:
                self.libro.setCurrentIndex(self.libro.findData(libro))
            self.cap.setCurrentIndex(self.cap.findData(cap))
            clave = (libro, cap)
            if getattr(self, "capitulo_cargado", None) != clave:
                self.capitulo_cargado = clave
                self.cargar_versos()
            self.verso.setCurrentIndex(self.verso.findData(v))
            with QSignalBlocker(self.hasta):
                self.hasta.clear()
                self.hasta.addItem("—", None)
                inicio = self.rango[0][3] if self.rango else v
                for i in range(self.verso.findData(inicio)+1, self.verso.count()):
                    n = self.verso.itemData(i)
                    self.hasta.addItem(str(n), n)
                if self.rango:
                    self.hasta.setCurrentIndex(self.hasta.findData(self.rango[-1][3]))
        finally:
            self.navegando = False

    def cambiar_testamento(self,*_):
        with QSignalBlocker(self.libro):
            self.libro.clear()
            for i in (range(39) if self.testamento.currentIndex()==0 else range(39,66)):
                self.libro.addItem(LIBROS[i],i)
        self.cambiar_libro()

    def cambiar_libro(self,*_):
        with QSignalBlocker(self.cap):
            self.cap.clear()
            for n in self.motor.capitulos(self.libro.currentData()):
                self.cap.addItem(str(n),n)
        if not self.navegando:
            self.cambiar_cap()

    def cargar_versos(self):
        with QSignalBlocker(self.verso):
            self.verso.clear()
            for f in self.motor.buscar(f"{self.libro.currentText()} {self.cap.currentData()}"):
                self.verso.addItem(str(f[3]),f[3])

    def cambiar_cap(self,*_):
        if not self.navegando:
            self.consulta.setText(f"{self.libro.currentText()} {self.cap.currentData()}")
            self.iniciar()

    def cambiar_verso(self,*_):
        if not self.navegando:
            v = self.verso.currentData()
            self.cambiar_cap()
            self.lista.setCurrentRow(self.verso.findData(v))
            if self.actual:
                self.consulta.setText(cita(self.actual))

    def cambiar_hasta(self,*_):
        if self.navegando or not self.verso.currentData():
            return
        fin = self.hasta.currentData()
        inicio = self.rango[0][3] if self.rango and fin else self.verso.currentData()
        ref = f"{self.libro.currentText()} {self.cap.currentData()}:{inicio}"
        self.consulta.setText(f"{ref}-{fin}" if fin else ref)
        self.iniciar()

    def invalidar(self):
        self.llenar([])
        self.info.setText("Pulsa Enter para buscar")

    def iniciar(self):
        if self.vista.currentIndex():
            self.vista.setCurrentIndex(0)
        else:
            self.buscar()

    def buscar(self):
        modo = self.vista.currentIndex()
        if modo:
            filas = [f for ref in self.marcas[modo-1] for f in self.motor.buscar(ref)]
        else:
            filas = self.motor.buscar(self.consulta.text())
        pasaje = not modo and len(filas)>1 and re.search(r"\d\s*[:,]\s*\d", self.consulta.text())
        self.llenar([[f] for f in filas[:200]], filas if pasaje else [])
        if len(filas)>200:
            self.info.setText("Primeros 200 · afina la frase")
        elif not filas:
            self.info.setText(("Sin resultados · revisa la cita", "Sin favoritos", "Sin lecturas proyectadas")[modo])

    def llenar(self, grupos, rango=None):
        self.rango = rango or []
        self.grupos = grupos
        with QSignalBlocker(self.lista):
            self.lista.clear()
            for g in grupos:
                self.lista.addItem(cita(g)+"  ·  "+g[0][-1][:80])
                self.lista.item(self.lista.count()-1).setToolTip(diapositiva(g,self.version))
            self.lista.setCurrentRow(0 if grupos else -1)
        if not grupos:
            with QSignalBlocker(self.hasta):
                self.hasta.clear()
                self.hasta.addItem("—", None)
            with QSignalBlocker(self.verso):
                self.verso.setCurrentIndex(-1)
        self.alcance.clear()
        if self.rango:
            self.alcance.addItem(f"Pasaje completo · {len(self.rango)} versículos")
            self.alcance.addItem("Solo el versículo seleccionado")
        self.alcance.setVisible(bool(self.rango))
        self.info.setText("1 versículo" if len(grupos)==1 else f"{len(grupos)} versículos")
        self.ver(self.lista.currentRow())

    def para_programa(self):
        return self.rango if self.rango and self.alcance.currentIndex()==0 else self.actual

    def ver(self,i):
        self.actual=self.grupos[i] if i>=0 else []
        if self.actual:
            _,libro,cap,v,_=self.actual[0]
            self.sincronizar(libro,cap,v)
            self.libro.setToolTip(self.libro.currentText())
            if self.rango:
                self.info.setText(f"{cita(self.rango)} · {i+1} de {len(self.rango)}")
                self.alcance.setItemText(1, "Solo " + cita(self.actual))
        self.estrella.setEnabled(bool(self.actual))
        self.estrella.setText("★" if self.actual and cita(self.actual) in self.marcas[0] else "☆")
        self.anterior.setEnabled(bool(self.actual) and (not self.rango or i>0))
        self.siguiente.setEnabled(bool(self.actual) and (not self.rango or i<len(self.rango)-1))
        if self.actual and not self.actual[0][-1].strip():
            self.info.setText("Sin texto en esta edición")
            self.cambio.emit("")
        else:
            self.cambio.emit(diapositiva(self.actual,self.version) if self.actual else "")

    def indicar(self, directo):
        if not self.actual:
            self.estado.setText("Elige un versículo para preparar")
            return
        estado = "En pantalla · avance en directo" if directo else "Preparado · avance privado"
        self.estado.setStyleSheet("color:#78efd1" if directo else "color:#b5d7ff")
        self.estado.setText(f"{estado}  ·  {cita(self.actual)}")
        self.estado.setToolTip(self.estado.text())


    def paso(self,delta):
        if not self.actual:
            return False
        objetivo=self.actual[0][0]+delta
        i=self.lista.currentRow()+delta
        if 0<=i<len(self.grupos) and self.grupos[i][0][0]==objetivo:
            self.lista.setCurrentRow(i)
            return True
        if self.rango:
            self.info.setText(("Fin del pasaje" if delta>0 else "Inicio del pasaje") + " · " + cita(self.rango))
            return False
        f=self.motor.por_id(objetivo)
        if f:
            self.consulta.setText(cita([f]))
            self.iniciar()
            return True
        return False

    def favorito(self):
        if self.actual:
            self.marcar(0)
            if self.vista.currentIndex() == 1:
                self.buscar()
            else:
                self.ver(self.lista.currentRow())

    def marcar(self, modo):
        ref = cita(self.actual)
        grupo = self.marcas[modo]
        if ref in grupo:
            grupo.remove(ref)
            if modo:
                grupo.insert(0, ref)
        else:
            grupo.insert(0, ref)
        del self.marcas[1][100:]
        if self.ruta:
            try:
                self.ruta.parent.mkdir(exist_ok=True, parents=True)
                salida = QSaveFile(str(self.ruta))
                datos = json.dumps(self.marcas).encode()
                if not salida.open(QIODevice.WriteOnly) or salida.write(datos) != len(datos) or not salida.commit():
                    raise OSError()
            except OSError:
                self.info.setText("No se guardaron las marcas")

