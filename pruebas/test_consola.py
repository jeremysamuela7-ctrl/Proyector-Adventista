import os
os.environ["QT_QPA_PLATFORM"] = "offscreen"
from app import QApplication, Consola


def test_culto():
    app = QApplication.instance() or QApplication([])
    c = Consola()
    c.show()
    c.enviar()
    app.processEvents()
    texto = c.salida.text()
    assert "sábado" in texto and c.salida.isVisible()
    c.agregar()
    c.enviar()
    assert c.salida.text() == texto
    c.editor.setPlainText("Anuncio")
    assert c.salida.text() == texto
    c.negro.click()
    assert c.salida.text() == ""
    c.negro.click()
    assert c.salida.text() == texto
    c.enviar()
    assert c.salida.text() == "Anuncio"
    c.close()
    assert not c.salida.isVisible()

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
import pytest


@pytest.mark.parametrize("ancho,alto", [(1280, 720), (1920, 1080)])
def test_cambios(ancho, alto):
    app = QApplication.instance() or QApplication([])
    c = Consola()
    c.show()
    c.abrir()
    c.salida.resize(ancho, alto)
    cuadros = set()
    for i in range(50):
        texto = f"Mensaje {i} · ¡Feliz sábado!"
        c.editor.setPlainText(texto)
        c.enviar()
        app.processEvents()
        imagen = c.salida.grab().toImage()
        assert imagen.width() == ancho and imagen.height() == alto
        assert imagen.pixelColor(0, 0).value() == 0
        gris = imagen.convertToFormat(imagen.Format.Format_Grayscale8)
        datos = gris.constBits().tobytes()
        cuadros.add(hash(datos))
        assert datos.translate(bytes(int(n > 225) for n in range(256))).count(b"\x01") > 100
        assert c.salida.text() == texto
    assert len(cuadros) == 50
    c.close()


def test_desconexion():
    c = Consola()
    c.show()
    c.enviar()
    original = c.salida.text()
    externo = object()
    c.pantallas.destino = externo
    c.pantallas.retirar(externo)
    assert not c.salida.isVisible() and c.pantallas.selector.currentIndex() == -1
    c.editor.setPlainText("Nuevo")
    c.pantallas.selector.setCurrentIndex(0)
    c.enviar()
    assert not c.salida.isVisible()
    c.abrir()
    assert c.salida.text() == ""
    c.negro.click()
    assert c.salida.text() == original
    QTest.keyClick(c.salida, Qt.Key_Escape)
    assert not c.salida.isVisible() and c.pantallas.selector.isEnabled()
    c.close()


def test_desborde():
    c = Consola()
    c.show()
    c.enviar()
    anterior = c.salida.text()
    c.editor.setPlainText("línea\n" * 100)
    c.enviar()
    assert c.salida.text() == anterior and "Divide" in c.aviso.text()
    c.close()


def test_archivo(tmp_path):
    ruta = tmp_path / "programa.json"
    c = Consola(ruta)
    c.show()
    c.agregar()
    c.editor.setPlainText("Oración especial")
    c.close()
    d = Consola(ruta)
    assert d.textos[-1] == "Oración especial" and not d.salida.isVisible()
    d.close()
    ruta.write_text("roto")
    e = Consola(ruta)
    e.close()
    assert ruta.read_text() == "roto"


def test_atajos_y_negro(aplicacion):
    c = Consola()
    c.show()
    c.activateWindow()
    aplicacion.processEvents()
    QTest.keyClick(c.editor, Qt.Key_Return, Qt.ControlModifier)
    aplicacion.processEvents()
    assert c.salida.text() == c.textos[0]
    QTest.keyClick(c.salida, Qt.Key_F8)
    assert not c.salida.text()
    gris = c.salida.grab().toImage().convertToFormat(c.salida.imagen.toImage().Format.Format_Grayscale8)
    assert not any(gris.constBits().tobytes())
    QTest.keyClick(c.salida, Qt.Key_F8)
    assert c.salida.text() == c.textos[0]
    c.close()


def test_seleccion_automatica():
    from interfaz.pantallas import seleccion
    tv, otra = object(), object()
    assert seleccion([], None, False, False) == 0
    assert seleccion([tv], None, False, False) == 1
    assert seleccion([tv], None, False, True) == 0
    assert seleccion([tv], None, True, False) == -1
    assert seleccion([tv, otra], None, False, False) == -1
    assert seleccion([tv, otra], otra, False, False) == 2


def test_espera(aplicacion, tmp_path, monkeypatch):
    from PySide6.QtGui import QPixmap
    from PySide6.QtWidgets import QFileDialog
    ruta = tmp_path / "programa.json"
    c = Consola(ruta)
    c.show()
    c.enviar()
    antes = c.salida.text()
    foto = QPixmap(160, 90)
    foto.fill(Qt.red)
    archivo = str(tmp_path / "espera.png")
    assert foto.save(archivo)
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: (archivo, ""))
    c.elegir_imagen()
    assert c.salida.text() == antes
    aplicacion.processEvents()
    QTest.keyClick(c.salida, Qt.Key_F7)
    assert c.en_espera
    c.lista.setCurrentRow(1)
    c.editor.setPlainText("Oración de inicio")
    foto.fill(Qt.blue)
    otro = str(tmp_path / "otro.png")
    assert foto.save(otro)
    assert c.cargar_imagen(otro)
    c.negro.click()
    c.negro.click()
    assert c.salida.grab().toImage().pixelColor(400, 225) == Qt.red
    c.enviar()
    assert c.salida.text() == "Oración de inicio" and not c.en_espera
    c.close()
    d = Consola(ruta)
    assert d.fondo.toImage().pixelColor(100, 100) == Qt.red
    assert not d.salida.isVisible()
    d.close()
