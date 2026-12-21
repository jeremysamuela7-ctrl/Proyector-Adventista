from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QTextDocument
from PySide6.QtTest import QTest
from app import Consola
from interfaz.manual import BASE, PDF


def test_manual(aplicacion, tmp_path, monkeypatch):
    c = Consola(tmp_path / "programa.json")
    c.show()
    c.enviar()
    c.activateWindow()
    aplicacion.processEvents()
    texto = c.salida.text()
    QTest.keyClick(c, Qt.Key_F1)
    aplicacion.processEvents()
    m = c.espacio.manual
    assert m.isVisible() and m.indice.count() == 16
    m.indice.setCurrentIndex(1)
    aplicacion.processEvents()
    doc = m.lector.document()
    assert "salida.png" in doc.toHtml()
    imagen = doc.resource(QTextDocument.ImageResource, QUrl("img/salida.png"))
    assert imagen and 0 < imagen.width() <= m.lector.width()
    m.indice.setCurrentText("Atajos de teclado")
    assert "F1" in m.lector.toPlainText()
    assert PDF.read_bytes().startswith(b"%PDF")
    copia = tmp_path / "copia.culto"
    monkeypatch.setattr("interfaz.manual.QFileDialog.getSaveFileName", lambda *a: (str(copia), ""))
    m.guardar()
    assert copia.read_bytes() == (BASE / "Culto-de-ensayo.culto").read_bytes()
    QTest.keyClick(m, Qt.Key_Escape)
    assert not m.isVisible() and c.salida.text() == texto and texto
    c.close()
