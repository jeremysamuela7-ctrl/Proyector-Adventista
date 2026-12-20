from app import Consola
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QComboBox, QCheckBox, QPushButton
from PySide6.QtTest import QTest


def test_avance_privado(aplicacion, tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.modo.setCurrentIndex(2)
    h = c.himnos
    h.catalogo.guardar(1, "Primera\n\nSegunda", "")
    h.buscar.setText("001")
    c.seguimiento.manual(1)
    assert not c.salida.isVisible() and h.combo.currentIndex() == 1
    c.seguimiento.iniciar()
    assert not c.salida.isVisible() and not c.seguimiento.activo
    c.modo.setCurrentIndex(0)
    c.enviar()
    anterior = c.salida.text()
    c.modo.setCurrentIndex(2)
    c.seguimiento.manual(1)
    assert c.salida.text() == anterior
    h.combo.setCurrentIndex(0)
    c.enviar()
    c.negro.click()
    c.seguimiento.manual(1)
    c.enviar()
    c.mostrar_espera()
    assert c.sesion.negro and not c.salida.text()
    c.negro.click()
    assert c.salida.text().startswith("HIMNO")
    c.seguimiento.manual(1)
    assert c.salida.text().startswith("HIMNO")
    c.close()


def test_texto_igual_no_autoriza(aplicacion, tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.biblia.consulta.setText("Juan 3:16-18")
    c.biblia.iniciar()
    c.editor.setPlainText(c.lectura.toPlainText())
    c.enviar()
    anterior = c.salida.text()
    c.modo.setCurrentIndex(1)
    c.avanzar_biblia(1)
    assert "3:17" in c.lectura.toPlainText() and c.salida.text() == anterior
    c.close()


def test_perfiles_y_salida(aplicacion, tmp_path):
    ruta = tmp_path/"programa.json"
    c = Consola(ruta)
    c.resize(1280, 720)
    c.show()
    c.enviar()
    imagen = c.salida.imagen.toImage()
    e = c.espacio
    for perfil in "ABC":
        e.elegir(perfil, perfil == "B")
        e.grupo.button(2).click()
        c.mostrar_audio("Prueba", True)
        QTest.qWait(70)
        assert c.height() == 720
        assert c.monitor.geometry().bottom() < c.enviar_btn.geometry().top()
        assert (e.barra.y() > e.paneles.y()) == (perfil == "B")
        assert c.salida.imagen.toImage() == imagen
    e.paneles.moveSplitter(490, 1)
    c.divisiones["partes"].moveSplitter(140, 1)
    medidas = e.paneles.sizes()
    assert c.salida.imagen.toImage() == imagen
    c.close()
    d = Consola(ruta)
    d.resize(1280, 720)
    d.show()
    QTest.qWait(60)
    assert d.espacio.perfil == "C"
    assert "partes" in d.espacio.datos["C"]
    assert abs(d.espacio.paneles.sizes()[0] - medidas[0]) < 4
    d.espacio.elegir("C", False, True)
    assert "partes" not in d.espacio.datos["C"]
    d.close()

def test_ajustes_desde_consola(aplicacion, tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.enviar()
    antes = c.salida.imagen.toImage()

    def seleccionar():
        dialogo = QApplication.activeModalWidget()
        dialogo.findChild(QComboBox).setCurrentIndex(2)
        dialogo.findChild(QCheckBox).setChecked(True)
        next(b for b in dialogo.findChildren(QPushButton) if b.text()=="Guardar").click()

    QTimer.singleShot(20, seleccionar)
    next(b for b in c.findChildren(QPushButton) if b.text()=="Ajustes").click()
    assert c.espacio.perfil == "C" and c.espacio.inferior("C")
    assert c.salida.imagen.toImage() == antes
    c.close()
