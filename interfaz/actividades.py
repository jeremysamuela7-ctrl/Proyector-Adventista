"""Presentación del orden de culto y de la copia enviada a la salida."""
from dataclasses import dataclass
from PySide6.QtCore import Qt, QSize, QRect
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QStyledItemDelegate, QLabel, QPushButton, QDialog,
    QLineEdit, QPlainTextEdit, QVBoxLayout, QHBoxLayout, QComboBox, QSizePolicy,
    QMessageBox, QWidget)
from interfaz.multimedia import tipo
from core.estilos import ROL

ACTIVIDAD = Qt.UserRole + 2


def clase(item):
    ruta = item.data(Qt.UserRole)
    if ruta:
        return tipo(ruta) or "Archivo"
    dato = item.data(ACTIVIDAD) or {}
    return {"himno": "Himno", "lectura": "Lectura"}.get(dato.get("tipo"), "Texto")


@dataclass(frozen=True)
class Envio:
    item: object
    nombre: str
    texto: str
    estilo: object
    recurso: object = None


class Filas(QStyledItemDelegate):
    def __init__(self, panel):
        super().__init__(panel.c.lista)
        self.panel = panel

    def sizeHint(self, opcion, indice):
        return QSize(200, 58)

    def paint(self, pintor, opcion, indice):
        c = self.panel.c
        item = c.lista.item(indice.row())
        if item is None:
            return
        elegida = item is c.lista.currentItem()
        viva = self.panel.visible().item is item
        pintor.save()
        r = opcion.rect.adjusted(2, 2, -2, -2)
        pintor.setClipRect(r)
        pintor.setPen(Qt.NoPen)
        pintor.setBrush(QColor("#254669" if elegida else "#15253c"))
        pintor.drawRoundedRect(r, 6, 6)
        if viva or elegida:
            pintor.fillRect(r.left(), r.top()+4, 4, r.height()-8,
                            QColor("#61e5be" if viva else "#80baff"))
        fuente = opcion.font
        fuente.setPixelSize(14)
        pintor.setFont(fuente)
        pintor.setPen(QColor("#adc5da"))
        pintor.drawText(r.adjusted(11,0,0,0), Qt.AlignVCenter, f"{indice.row()+1:02}")
        x = r.left()+43
        if not item.icon().isNull() and r.width() > 325:
            item.icon().paint(pintor, QRect(x,r.top()+10,48,34))
            x += 56
        ancho = max(1, r.right()-x-8)
        fuente.setBold(True)
        pintor.setFont(fuente)
        pintor.setPen(QColor("#f2f7ff"))
        titulo = pintor.fontMetrics().elidedText(item.text(), Qt.ElideRight, ancho)
        pintor.drawText(x, r.top()+21, titulo)
        fuente.setBold(False)
        fuente.setPixelSize(13)
        pintor.setFont(fuente)
        pintor.setPen(QColor("#78efd1" if viva else "#bddaff"))
        detalle = self.panel.detalle(item)
        pintor.drawText(x, r.top()+42, pintor.fontMetrics().elidedText(detalle, Qt.ElideRight, ancho))
        pintor.restore()


class Actividades:
    def __init__(self, c):
        self.c = c
        self.sustituir = None
        self.actual = self.fija = Envio(None, "", "", None)
        self.rotulo = QLabel()
        self.rotulo.setTextFormat(Qt.PlainText)
        self.rotulo.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.rotulo.setStyleSheet("color:#79e6cb;font-weight:600")
        c.lista.setItemDelegate(Filas(self))
        c.lista.setSpacing(0)
        self.orden = QWidget()
        fila = QHBoxLayout(self.orden)
        fila.setContentsMargins(0,0,0,0)
        fila.setSpacing(4)
        self.botones = []
        for texto, ayuda, accion in [
            ("↑", "Subir actividad", lambda: c.ordenar(-1)),
            ("↓", "Bajar actividad", lambda: c.ordenar(1)),
            ("Editar", "Editar actividad", self.editar),
            ("Duplicar", "Duplicar · Ctrl+D", c.duplicar),
            ("Quitar", "Quitar del culto", self.quitar)]:
            b = QPushButton(texto)
            b.setAccessibleName(ayuda)
            b.setToolTip(ayuda)
            b.clicked.connect(accion)
            fila.addWidget(b)
            self.botones.append(b)
        self.orden.setStyleSheet("QPushButton {padding:7px 5px} QPushButton:disabled {color:#8294ad}")
        c.lista.currentRowChanged.connect(self.actualizar)
        self.actualizar()

    def origen(self, nombre):
        c = self.c
        if c.modo.currentIndex() == 0 and c.lista.currentItem() is not None:
            item = c.lista.currentItem()
            return Envio(item, item.text(), c.textos[c.lista.currentRow()], item.data(ROL),
                         item.data(ACTIVIDAD))
        return Envio(None, nombre, "", None)

    def visible(self):
        c = self.c
        if not c.salida.isVisible():
            return Envio(None, "Salida cerrada", "", None)
        if c.sesion.negro:
            return Envio(None, "Pantalla negra", "", None)
        return self.fija if c.congelada is not None else self.actual

    def detalle(self, item):
        vivo = self.visible()
        campos = [clase(item)]
        if vivo.item is item:
            campos.append("En pantalla")
            i = self.c.lista.row(item)
            if (vivo.texto != self.c.textos[i] or vivo.nombre != item.text()
                    or vivo.estilo != item.data(ROL) or vivo.recurso != item.data(ACTIVIDAD)):
                campos.append("Editada")
        if self.c.lista.currentItem() is item:
            campos.append("Preparada")
        return "  ·  ".join(campos)

    def actualizar(self, *_):
        c = self.c
        i = c.lista.currentRow()
        for b in self.botones:
            b.setEnabled(i >= 0)
        self.botones[0].setEnabled(i > 0)
        self.botones[1].setEnabled(0 <= i < c.lista.count()-1)
        c.lista.viewport().update()
        nombre = self.visible().nombre
        if c.salida.isVisible() and not c.sesion.negro:
            nombre = "En pantalla · " + nombre
            if c.congelada is not None and self.actual is not self.fija:
                c.congelar_btn.setToolTip("Al reanudar se verá " + self.actual.nombre)
        self.rotulo.setToolTip(nombre)
        self.rotulo.setText(self.rotulo.fontMetrics().elidedText(
            nombre, Qt.ElideRight, max(120, c.monitor.width()-6)))
        if c.modo.currentIndex() == 0:
            item = c.lista.currentItem()
            texto = "Preparada · " + item.text() if item else "Agrega una actividad"
            if item and clase(item) == "Himno":
                texto += " · " + c.himnos.version.currentText()
            c.encabezado.setToolTip(texto)
            c.encabezado.setText(c.encabezado.fontMetrics().elidedText(
                texto, Qt.ElideRight, max(140, c.encabezado.width())))

    def quitar(self):
        c = self.c
        item = c.lista.currentItem()
        if item and QMessageBox.question(c, "Quitar actividad",
                f"¿Quitar «{item.text()}» del programa? La salida seguirá igual.",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) == QMessageBox.Yes:
            c.ordenar(0)

    def editar(self, *_):
        c = self.c
        item = c.lista.currentItem()
        if not item or c.modo.currentIndex() != 0:
            return
        dialogo = QDialog(c)
        dialogo.setWindowTitle("Editar actividad")
        dialogo.setMinimumWidth(410)
        caja = QVBoxLayout(dialogo)
        caja.addWidget(QLabel("Nombre en el programa"))
        nombre = QLineEdit(item.text())
        caja.addWidget(nombre)
        dato = c.actividad()
        if clase(item) == "Texto":
            caja.addWidget(QLabel("Texto para proyectar"))
            texto = QPlainTextEdit()
            texto.setPlainText(c.editor.toPlainText())
            caja.addWidget(texto)
        elif dato.get("tipo") == "himno":
            caja.addWidget(QLabel(f"Pista del himno {dato['numero']:03}"))
            pista = QComboBox()
            for i in range(c.himnos.version.count()):
                pista.addItem(c.himnos.version.itemText(i), c.himnos.version.itemData(i))
            pista.setCurrentIndex(pista.findData(dato["pista"]))
            caja.addWidget(pista)
        else:
            origen = QLabel()
            origen.setTextFormat(Qt.PlainText)
            origen.setWordWrap(True)
            origen.setText(item.toolTip())
            caja.addWidget(origen)
        if clase(item) != "Texto":
            cambiar = QPushButton("Elegir otro contenido…")
            cambiar.clicked.connect(lambda: dialogo.done(2))
            caja.addWidget(cambiar)
        caja.addWidget(QLabel("Los cambios quedan en preparación hasta que pulses Proyectar."))
        fila = QHBoxLayout()
        caja.addLayout(fila)
        cancelar = QPushButton("Cancelar")
        aplicar = QPushButton("Aplicar")
        aplicar.setObjectName("enviar")
        fila.addWidget(cancelar)
        fila.addWidget(aplicar)
        cancelar.clicked.connect(dialogo.reject)
        aplicar.clicked.connect(dialogo.accept)
        aplicar.setDefault(True)
        nombre.textChanged.connect(lambda t: aplicar.setEnabled(bool(t.strip())))
        nombre.selectAll()
        respuesta = dialogo.exec()
        if respuesta == 2:
            self.cambiar_recurso()
        elif respuesta == QDialog.Accepted:
            item.setText(nombre.text().strip())
            if clase(item) == "Texto":
                c.editor.setPlainText(texto.toPlainText())
            elif dato.get("tipo") == "himno":
                item.setData(ACTIVIDAD, dict(dato, pista=pista.currentData()))
                c.preparar_actividad()
            c.persistir()
        dialogo.deleteLater()

    def cambiar_recurso(self):
        c = self.c
        item = c.lista.currentItem()
        if item is None or clase(item) == "Texto":
            return
        modo = {"Himno": 2, "Lectura": 1}.get(clase(item), 3)
        c.seleccionar_recurso(modo)
        self.sustituir = item
        c.nuevo.setText("Reemplazar actividad")
        c.aviso.setText("Reemplazar «" + item.text() + "». Vuelve a Programa para cancelar.")

    def colocar(self, cantidad):
        """Sustituye una fila por la selección validada sin publicar ni guardar pasos intermedios."""
        c = self.c
        inicio = c.lista.count() - cantidad
        if self.sustituir is not None:
            destino = c.lista.row(self.sustituir)
            if 0 <= destino < inicio:
                c.lista.blockSignals(True)
                try:
                    nuevas = [(c.lista.takeItem(inicio), c.textos.pop(inicio))
                              for _ in range(cantidad)]
                    c.lista.takeItem(destino)
                    c.textos.pop(destino)
                    for n, (item, texto) in enumerate(nuevas, destino):
                        c.textos.insert(n, texto)
                        c.lista.insertItem(n, item)
                    inicio = destino
                finally:
                    c.lista.blockSignals(False)
        c.lista.setCurrentRow(inicio)
        c.persistir()
        c.aviso.setText(f"Agregado al programa · {c.lista.count()} actividades · Ctrl+P para volver")
        if c.volver_programa:
            cambio = self.sustituir is not None
            c.modo.setCurrentIndex(0)
            c.lista.scrollToItem(c.lista.currentItem())
            c.aviso.setText("Actividad reemplazada. La salida sigue igual." if cambio else
                            "Actividad agregada. Arrástrala para cambiar el orden.")
