from pathlib import Path
from PySide6.QtCore import Qt, QStandardPaths
from PySide6.QtGui import QFont, QColor, QIcon
from PySide6.QtWidgets import (QDialog, QLabel, QFontComboBox, QSpinBox, QSlider,
    QPushButton, QComboBox, QFileDialog, QColorDialog, QGridLayout, QHBoxLayout,
    QCheckBox, QSizePolicy)
from core.estilos import Estilo
from interfaz.multimedia import Vista, tipo
from interfaz.salida import componer, fondo


class Diseno(QDialog):
    def __init__(self, consola, texto, estilo, destino):
        super().__init__(consola)
        self.setWindowTitle("Diseño de proyección")
        self.resize(900,500)
        self.texto = texto or "Vista previa"
        self.personalizados = sum(k.isdecimal() for k in consola.estilos)
        self.setStyleSheet("""
            QDialog {background:#101828;}
            QSpinBox,QFontComboBox {background:#1e2c44;padding:7px;border-radius:6px}
            QPushButton {padding:9px}
            #aplicar {background:#12685e;font-weight:600}
            #aplicar:disabled {background:#354055;color:#93a0b0}
        """)
        g=QGridLayout(self)
        g.setContentsMargins(20,20,20,20)
        g.setSpacing(10)
        g.setColumnStretch(0,1)
        self.vista=Vista()
        self.vista.setMinimumSize(380,215)
        g.addWidget(QLabel("VISTA PREVIA   /   16:9"),0,0)
        g.addWidget(self.vista,1,0,8,1)
        self.destino=QComboBox()
        for nombre,clave in destino:
            self.destino.addItem(nombre,clave)
        g.addWidget(self.destino,0,1,1,2)
        self.fuente=QFontComboBox()
        self.fuente.setMinimumWidth(190)
        self.fuente.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Fixed)
        g.addWidget(QLabel("Tipografía"),1,1,1,2)
        g.addWidget(self.fuente,2,1,1,2)
        self.tam=QSpinBox()
        self.tam.setRange(24,240)
        self.tam.setSuffix(" px")
        self.tam.setToolTip("Tamaño máximo sobre el lienzo de 1920 × 1080")
        self.negrita=QCheckBox("Negrita")
        g.addWidget(self.tam,3,1)
        g.addWidget(self.negrita,3,2)
        self.tono=QPushButton()
        self.tono.clicked.connect(self.elegir_color)
        g.addWidget(self.tono,4,1,1,2)
        g.addWidget(QLabel("Imagen de fondo"),5,1,1,2)
        self.fondos=QComboBox()
        self.fondos.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.fondos.addItem("Sin imagen · negro","")
        biblioteca=consola.biblioteca
        for r in biblioteca.rutas:
            if tipo(r)=="Imagen":
                self.fondos.addItem(QIcon(biblioteca.cache[r]) if r in biblioteca.cache else QIcon(),Path(r).name,r)
        g.addWidget(self.fondos,6,1,1,2)
        archivo=QPushButton("Elegir archivo…")
        archivo.clicked.connect(self.elegir_archivo)
        g.addWidget(archivo,7,1)
        quitar=QPushButton("Sin fondo")
        quitar.clicked.connect(lambda:self.fondos.setCurrentIndex(0))
        g.addWidget(quitar,7,2)
        self.oscuro=QSlider(Qt.Horizontal)
        self.oscuro.setRange(0,100)
        self.porcentaje=QLabel()
        g.addWidget(self.porcentaje,8,1)
        g.addWidget(self.oscuro,8,2)
        self.aviso=QLabel()
        self.aviso.setWordWrap(True)
        g.addWidget(self.aviso,9,0,1,3)
        fila=QHBoxLayout()
        g.addLayout(fila,10,0,1,3)
        reiniciar=QPushButton("Restablecer")
        reiniciar.clicked.connect(lambda:self.cargar(Estilo()))
        fila.addWidget(reiniciar)
        fila.addStretch()
        cancelar=QPushButton("Cancelar")
        cancelar.clicked.connect(self.reject)
        fila.addWidget(cancelar)
        self.aplicar=QPushButton("Aplicar a vista previa")
        self.aplicar.setObjectName("aplicar")
        self.aplicar.clicked.connect(self.accept)
        fila.addWidget(self.aplicar)
        self.destino.currentIndexChanged.connect(self.actualizar)
        self.cargar(estilo)
        for senal in (self.fuente.currentFontChanged,self.tam.valueChanged,
                      self.negrita.toggled,self.fondos.currentIndexChanged,self.oscuro.valueChanged):
            senal.connect(self.actualizar)

    def cargar(self,e):
        self.color=e.color
        self.fuente.setCurrentFont(QFont(e.fuente))
        self.tam.setValue(e.tam)
        self.negrita.setChecked(e.negrita)
        self.oscuro.setValue(e.sombra)
        self.usar(e.fondo)
        self.actualizar()

    def usar(self,r):
        if self.fondos.findData(r)<0:
            self.fondos.addItem(Path(r).name,r)
        self.fondos.setCurrentIndex(self.fondos.findData(r))

    def elegir_archivo(self):
        ruta,_=QFileDialog.getOpenFileName(self,"Fondo de la diapositiva",
            QStandardPaths.writableLocation(QStandardPaths.PicturesLocation),
            "Imágenes (*.jpg *.jpeg *.png *.bmp *.webp)")
        if ruta:
            fondo.cache_clear()
            componer.cache_clear()
            self.usar(ruta)
            self.actualizar()

    def elegir_color(self):
        c=QColorDialog.getColor(QColor(self.color),self,"Color de letra")
        if c.isValid():
            self.color=c.name()
            self.actualizar()

    def actualizar(self,*_):
        contraste="#101828" if QColor(self.color).lightness()>140 else "#ffffff"
        self.tono.setText("Color de letra  ·  "+self.color.upper())
        self.tono.setStyleSheet(f"background:{self.color};color:{contraste};border:1px solid #8591a6")
        r=self.fondos.currentData() or ""
        self.porcentaje.setText(f"Oscurecer {self.oscuro.value()} %")
        self.oscuro.setEnabled(bool(r))
        self.estilo=Estilo(self.fuente.currentFont().family(),self.tam.value(),self.color,
                           r,self.oscuro.value(),self.negrita.isChecked())
        pix=componer(self.texto,self.estilo)
        error=""
        if r and fondo(r).isNull():
            error="Fondo no disponible. Elige otra imagen."
        elif pix is None:
            error="El texto no cabe. Divide la entrada antes de proyectar."
        elif (not r or self.oscuro.value()==100) and QColor(self.color).lightness()<12:
            error="La letra no se distingue sobre negro. Elige otro color."
        self.aplicar.setEnabled(not error)
        nota = "El tamaño se reduce si hace falta. La imagen se recorta al centro sin estirarse."
        if self.destino.currentData()=="himnos" and self.personalizados:
            nota = f"Se reemplazarán los diseños individuales de {self.personalizados} himnos."
        self.aviso.setText(error or nota)
        if pix is None:
            self.vista.clear()
        else:
            self.vista.mostrar(pix)
