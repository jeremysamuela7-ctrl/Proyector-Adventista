from interfaz.espacio import divisor
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QListView
import hashlib
import json
from bisect import bisect_right
from pathlib import Path
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QSpinBox
from PySide6.QtGui import QShortcut
from interfaz.salida import componer


def cargar(ruta):
    if ruta:
        try:
            return json.loads(ruta.with_name("tiempos.json").read_text(encoding="utf8"))
        except (OSError, ValueError, RecursionError):
            pass
    return {}


def secuencia(tiempos, numero, letra, bloques):
    registro = tiempos.get(str(numero)) if isinstance(tiempos, dict) else None
    if not isinstance(registro, dict) or registro.get("letra") != hashlib.sha256(letra.encode()).hexdigest():
        return [], bloques
    eventos = registro.get("eventos")
    if not isinstance(eventos, list) or not eventos:
        return [], bloques
    orden = []
    anterior = -1
    for evento in eventos:
        if not isinstance(evento, list) or len(evento) != 2:
            return [], bloques
        ms, indice = evento
        if (type(ms) is not int or not anterior < ms <= 2147483647
                or type(indice) is not int or not 0 <= indice < len(bloques)):
            return [], bloques
        anterior = ms
        orden.append(bloques[indice])
    return ([] if numero == 439 else [ms for ms,_ in eventos]), orden


class Seguimiento(QWidget):
    def __init__(self, consola):
        super().__init__()
        self.c = consola
        self.estilo = consola.estilo_vivo
        self.h = consola.himnos
        self.activo = False
        self.pendiente = None
        self.indice = -1
        self.publicado = None
        caja = QVBoxLayout(self)
        caja.setContentsMargins(0,0,0,0)
        partes = QListView()
        partes.setModel(self.h.combo.model())
        partes.setMinimumHeight(68)
        partes.setStyleSheet("QListView{background:#1e2c44;border:0} QListView::item{padding:6px} QListView::item:selected{background:#235767}")
        partes.selectionModel().currentChanged.connect(
            lambda indice, anterior: self.h.combo.setCurrentIndex(indice.row()) if indice.isValid() else None)
        self.h.combo.currentIndexChanged.connect(
            lambda i: partes.setCurrentIndex(partes.model().index(i, 0)))
        partes.setCurrentIndex(partes.model().index(self.h.combo.currentIndex(), 0))
        consola.lienzos[2].setMinimumHeight(90)
        barra = divisor(Qt.Vertical, consola.lienzos[2], partes)
        consola.divisiones["partes"] = barra
        caja.addWidget(barra, 1)
        self.h.combo.hide()
        self.info = QLabel()
        self.h.fila_partes.insertWidget(0, self.info, 1)
        caja.addLayout(self.h.fila_partes)
        fila = QHBoxLayout()
        caja.addLayout(fila)
        for nombre, delta in [("Anterior",-1), ("Siguiente",1)]:
            b = QPushButton(nombre)
            b.clicked.connect(lambda _,d=delta:self.manual(d))
            fila.addWidget(b)
        self.auto = QPushButton("Sincronizar")
        self.auto.clicked.connect(self.alternar)
        fila.addWidget(self.auto)
        self.ajuste = QSpinBox()
        self.ajuste.setRange(-15,15)
        self.ajuste.setPrefix("Adelanto de letra: ")
        self.ajuste.setSuffix(" s")
        self.ajuste.setValue(0)
        caja.addWidget(self.ajuste)
        self.h.posicion.connect(self.tick)
        self.h.sonido.connect(self.estado_audio)
        for tecla,delta in [("PgDown",1),("PgUp",-1)]:
            atajo = QShortcut(tecla, consola, lambda d=delta:self.manual(d))
            atajo.setEnabled(False)
            consola.previa.currentChanged.connect(lambda i,a=atajo:a.setEnabled(i==2))
        self.h.combo.currentIndexChanged.connect(self.indicar)
        self.h.version.currentIndexChanged.connect(self.indicar)
        self.indicar()

    def indicar(self,*_):
        disponible = bool(self.h.marcas and self.h.ruta_pista())
        self.auto.setEnabled(self.activo or disponible)
        self.ajuste.setVisible(self.activo or disponible)
        if self.activo:
            self.auto.setText("Pasar a manual")
        if not self.activo:
            self.info.setText("Manual · Re Pág / Av Pág" if disponible else
                              ("Manual · Sin pista" if not self.h.ruta_pista() else "Manual · Sin tiempos fiables"))

    def estado_audio(self,titulo,activo):
        if not titulo and self.activo:
            self.cancelar()
        elif activo and self.pendiente:
            n = self.pendiente
            self.pendiente = None
            if n == self.h.numero == self.h.sonando and self.c.modo_previo()==2:
                self.iniciar()

    def cancelar(self):
        self.pendiente = None
        self.activo = False
        self.auto.setText("Sincronizar")
        self.indicar()

    def manual(self, delta):
        h = self.h
        if self.c.modo_previo()!=2 or not h.bloques:
            return
        if not self.en_directo():
            h.paso(delta)
            self.c.aviso.setText("Solo vista previa. Pulsa Proyectar para enviar esta parte.")
            return
        i = h.combo.currentIndex() + delta
        if 0 <= i < len(h.bloques):
            self.cancelar()
            h.combo.setCurrentIndex(i)
            self.c.enviar()

    def en_directo(self):
        return (self.c.modo_previo() == 2 and self.c.en_directo()
                and self.publicado == (self.h.numero, self.h.combo.currentIndex()))

    def alternar(self):
        if self.activo:
            self.cancelar()
            return
        h = self.h
        if not h.marcas or not h.numero:
            self.indicar()
            return
        if not self.en_directo():
            self.c.aviso.setText("Proyecta primero el himno y comprueba que esté en directo.")
            return
        if not Path(h.ruta_pista()).is_file():
            self.info.setText("Selecciona una pista disponible")
            return
        if (not h.player or h.sonando != h.numero
                or h.player.source() != QUrl.fromLocalFile(h.ruta_pista())
                or h.player.playbackState()==h.player.PlaybackState.StoppedState):
            self.pendiente = h.numero
            h.reproducir()
            return
        self.iniciar()

    def iniciar(self):
        if not self.en_directo():
            self.cancelar()
            return
        h = self.h
        self.estilo = self.c.estilo_previo()
        self.numero = h.numero
        self.marcas = h.marcas
        self.textos = [h.texto(i) for i in range(len(h.bloques))]
        self.indice = -1
        self.activo = True
        self.auto.setText("Pasar a manual")
        self.tick(h.player.position())

    def tick(self, ms):
        if not self.activo:
            return
        # El índice 0 es la portada. Cada marca inicia una parte cantada.
        i = bisect_right(self.marcas, ms + self.ajuste.value()*1000)
        parte = "Introducción" if i == 0 else f"Parte {i}/{len(self.marcas)}"
        self.info.setText(f"Auto · {self.numero:03} · {ms//60000}:{ms//1000%60:02} · {parte}")
        if i == self.indice:
            return
        texto = self.textos[i]
        if componer(texto,self.estilo) is None:
            self.cancelar()
            self.c.aviso.setText("Parte demasiado larga. Continúa manualmente.")
            return
        seguir = (self.c.origen_publicado == self.c.origen_actual()
                  and self.publicado == (self.h.numero, self.h.combo.currentIndex()))
        self.indice = i
        self.publicado = (self.numero, i)
        if seguir and self.h.numero == self.numero and self.h.marcas == self.marcas:
            self.h.combo.setCurrentIndex(i)
        self.c.estilo_vivo = self.estilo
        self.c.sesion.publicado = texto
        self.c.actualizar()



