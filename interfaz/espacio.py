"""Distribución de la consola. No modifica la ventana de salida."""
import json
from PySide6.QtCore import Qt, QEvent, QObject, QTimer, QSaveFile, QIODevice
from PySide6.QtWidgets import (QWidget, QSplitter, QHBoxLayout, QVBoxLayout,
    QPushButton, QButtonGroup, QDialog, QComboBox, QLabel, QBoxLayout, QSizePolicy)

POSICIONES = ("Arriba", "Abajo", "Izquierda")
PERFILES = {
    "A": ("Superior", "Arriba", [37, 41, 22]),
    "B": ("Inferior", "Abajo", [37, 41, 22]),
    "C": ("Biblioteca amplia", "Arriba", [43, 35, 22]),
}


def divisor(orientacion, *paneles):
    barra = QSplitter(orientacion)
    barra.setChildrenCollapsible(False)
    barra.setHandleWidth(9)
    for panel in paneles:
        barra.addWidget(panel)
    return barra


def columna(*elementos):
    panel = QWidget()
    caja = QVBoxLayout(panel)
    caja.setContentsMargins(0, 0, 0, 0)
    for elemento in elementos:
        if isinstance(elemento, QHBoxLayout):
            caja.addLayout(elemento)
        else:
            caja.addWidget(elemento)
    return panel


class Espacio(QObject):
    def __init__(self, c, ruta, grid, titulo, cabecera, elegir, archivos):
        super().__init__(c)
        self.c = c
        self.grid = grid
        self.ruta = ruta.with_name("apariencia.json") if ruta else None
        self.datos = {}
        self.perfil = "A"
        if self.ruta:
            try:
                datos = json.loads(self.ruta.read_text(encoding="utf8"))
                if (isinstance(datos, dict) and datos.get("version") == 1
                        and datos.get("perfil") in tuple(PERFILES)):
                    self.perfil = datos["perfil"]
                    self.datos = {k: v for k, v in datos.items()
                                  if k in PERFILES and isinstance(v, dict)}
            except (OSError, ValueError, RecursionError):
                pass
        self.timer = QTimer(self, singleShot=True, interval=300)
        self.timer.timeout.connect(self.guardar)
        superior = QHBoxLayout()
        superior.addWidget(titulo)
        superior.addWidget(c.pantallas.selector, 1)
        superior.addWidget(c.boton)
        ajustes = QPushButton("Ajustes")
        ajustes.clicked.connect(self.ajustes)
        superior.addWidget(ajustes)
        from PySide6.QtGui import QShortcut
        ayuda = QPushButton("Ayuda")
        ayuda.setToolTip("Manual de usuario (F1)")
        ayuda.clicked.connect(self.abrir_manual)
        superior.addWidget(ayuda)
        QShortcut("F1", c, self.abrir_manual)
        self.manual = None
        grid.addLayout(superior, 0, 0)
        self.barra = QWidget()
        fila = QHBoxLayout(self.barra)
        fila.setContentsMargins(0, 0, 0, 0)
        self.grupo = QButtonGroup(self)
        for i, nombre in enumerate(("Programa", "Biblia", "Himnario", "Multimedia", "Captura")):
            boton = QPushButton(nombre)
            boton.setObjectName("modulo")
            boton.setCheckable(True)
            self.grupo.addButton(boton, i)
            fila.addWidget(boton, 1)
        self.grupo.idClicked.connect(c.modo.setCurrentIndex)
        c.modo.currentIndexChanged.connect(lambda i: self.grupo.button(i).setChecked(True))
        self.grupo.button(c.modo.currentIndex()).setChecked(True)
        izquierda = columna(c.cabecera_plan, c.lateral, c.fila_orden, c.nuevo)
        izquierda.layout().setStretch(1, 1)
        centro = columna(cabecera, c.previa)
        centro.layout().setStretch(1, 1)
        derecha = columna(c.estado, c.monitor, c.actividades.rotulo, c.enviar_btn, c.negro, c.congelar_btn,
                           c.espera, elegir, c.nombre)
        c.estado.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        c.nombre.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        derecha.layout().setStretch(1, 1)
        derecha.layout().setAlignment(Qt.AlignTop)
        self.redimension = QTimer(self, singleShot=True, interval=0)
        self.redimension.timeout.connect(self.ajustar_monitor)
        c.monitor.installEventFilter(self)
        c.monitor.setMinimumHeight(80)
        c.monitor.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Expanding)
        c.monitor.setStyleSheet("padding:0;background:black")
        self.paneles = divisor(Qt.Horizontal, izquierda, centro, derecha)
        for panel, minimo in zip((izquierda, centro, derecha), (245, 310, 225)):
            panel.setMinimumWidth(minimo)
        self.cuerpo = QHBoxLayout()
        self.cuerpo.addWidget(self.paneles, 1)
        grid.addLayout(self.cuerpo, 2, 0)
        grid.setRowStretch(2, 1)
        pie = QHBoxLayout()
        c.aviso.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        pie.addWidget(c.aviso, 2)
        pie.addLayout(archivos, 1)
        grid.addLayout(pie, 3, 0)
        grid.addWidget(c.transporte, 4, 0)
        self.divisiones = {"columnas": self.paneles, **c.divisiones}
        for clave, barra in self.divisiones.items():
            barra.splitterMoved.connect(lambda pos, i, k=clave: self.registrar(k))
        c.biblioteca.vistas.idClicked.connect(self.guardar_vista)
        self.aplicar()
        c.installEventFilter(self)

    def eventFilter(self, obj, evento):
        if evento.type() == QEvent.Resize:
            if obj is self.c.monitor:
                self.c.solicitar_miniatura()
            if obj is self.c or obj is self.c.monitor:
                self.redimension.start()
        return False

    def ajustar_monitor(self):
        monitor = self.c.monitor
        alto = min(monitor.width() * 9 // 16, self.c.height() // 3)
        monitor.setMaximumHeight(max(80, alto))
        self.c.solicitar_miniatura()
        self.c.actividades.actualizar()

    def posicion(self, perfil):
        datos = self.datos.get(perfil, {})
        if datos.get("posicion") in POSICIONES:
            return datos["posicion"]
        abajo = datos.get("abajo")
        if isinstance(abajo, bool):
            return "Abajo" if abajo else "Arriba"
        return PERFILES[perfil][1]

    def guardar_vista(self, indice):
        self.datos.setdefault(self.perfil, {})["cuadricula"] = bool(indice)
        self.timer.start()

    def aplicar(self):
        mosaico = self.datos.get(self.perfil, {}).get("cuadricula") is True
        self.c.biblioteca.vistas.button(int(mosaico)).setChecked(True)
        self.c.biblioteca.lista.cambiar(mosaico)
        self.grid.removeWidget(self.barra)
        self.cuerpo.removeWidget(self.barra)
        posicion = self.posicion(self.perfil)
        lateral = posicion == "Izquierda"
        fila = self.barra.layout()
        fila.setDirection(QBoxLayout.TopToBottom if lateral else QBoxLayout.LeftToRight)
        if lateral:
            self.cuerpo.insertWidget(0, self.barra, 0, Qt.AlignTop)
        else:
            self.grid.addWidget(self.barra, 5 if posicion == "Abajo" else 1, 0)
        for clave, barra in self.divisiones.items():
            base = PERFILES[self.perfil][2] if clave == "columnas" else [62, 38]
            pesos = self.datos.get(self.perfil, {}).get(clave)
            if not (isinstance(pesos, list) and len(pesos) == len(base)
                    and all(type(v) is int and 0 < v <= 100000 for v in pesos)):
                pesos = base
            # Qt aplica los mínimos antes de distribuir el espacio.
            barra.setSizes([int(100000 * v / sum(pesos)) for v in pesos])

    def registrar(self, clave):
        medidas = self.divisiones[clave].sizes()
        if min(medidas) > 0:
            self.datos.setdefault(self.perfil, {})[clave] = medidas
            self.timer.start()

    def guardar(self):
        self.timer.stop()
        if not self.ruta:
            return
        archivo = QSaveFile(str(self.ruta))
        datos = json.dumps(dict(self.datos, version=1, perfil=self.perfil)).encode()
        if (not archivo.open(QIODevice.WriteOnly) or archivo.write(datos) != len(datos)
                or not archivo.commit()):
            self.c.aviso.setText("No se pudieron guardar los ajustes de apariencia.")

    def elegir(self, perfil, posicion, reiniciar=False):
        self.perfil = perfil
        if reiniciar:
            self.datos.pop(perfil, None)
        datos = self.datos.setdefault(perfil, {})
        datos.pop("abajo", None)
        datos["posicion"] = posicion
        self.aplicar()
        self.guardar()

    def abrir_manual(self):
        if self.manual is None:
            from interfaz.manual import Manual
            self.manual = Manual(self.c)
        self.manual.showNormal()
        self.manual.raise_()
        self.manual.activateWindow()

    def ajustes(self):
        ventana = QDialog(self.c)
        ventana.setWindowTitle("Ajustes · Apariencia")
        caja = QVBoxLayout(ventana)
        caja.addWidget(QLabel("Distribución del espacio de trabajo"))
        selector = QComboBox()
        for clave, (nombre, _, pesos) in PERFILES.items():
            selector.addItem(f"{clave}   ·   {nombre}     {' / '.join(map(str, pesos))} %", clave)
        selector.setCurrentIndex(selector.findData(self.perfil))
        caja.addWidget(selector)
        etiqueta = QLabel("Posición de la barra de navegación")
        posicion = QComboBox()
        posicion.setAccessibleName(etiqueta.text())
        posicion.addItems(POSICIONES)
        etiqueta.setBuddy(posicion)
        caja.addWidget(etiqueta)
        caja.addWidget(posicion)
        caja.addWidget(QLabel("Arrastra los divisores en la consola. Cada opción\nrecuerda sus propios tamaños y la posición de la barra."))
        restaurar = QPushButton("Restablecer esta distribución")
        caja.addWidget(restaurar)
        from interfaz.licencias import mostrar_licencias
        creditos = QPushButton("Licencias y créditos")
        creditos.clicked.connect(lambda: mostrar_licencias(ventana))
        caja.addWidget(creditos)
        fila = QHBoxLayout()
        caja.addLayout(fila)
        cancelar = QPushButton("Cancelar")
        guardar = QPushButton("Guardar")
        guardar.setObjectName("enviar")
        fila.addWidget(cancelar)
        fila.addWidget(guardar)
        def mostrar():
            posicion.setCurrentText(self.posicion(selector.currentData()))
            restaurar.setChecked(False)
        def reset():
            posicion.setCurrentText(PERFILES[selector.currentData()][1])
            restaurar.setChecked(True)
        restaurar.setCheckable(True)
        restaurar.clicked.connect(reset)
        selector.currentIndexChanged.connect(mostrar)
        cancelar.clicked.connect(ventana.reject)
        guardar.clicked.connect(ventana.accept)
        guardar.setDefault(True)
        mostrar()
        if ventana.exec():
            self.elegir(selector.currentData(), posicion.currentText(), restaurar.isChecked())
        ventana.deleteLater()
