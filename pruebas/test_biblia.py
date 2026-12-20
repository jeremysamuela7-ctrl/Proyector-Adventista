from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from app import Consola
from core.biblia import Biblia, LIBROS, cita


def test_indice():
    b = Biblia()
    assert b.version == "DEMO"
    assert b.db.execute("select count(distinct libro) from versos").fetchone() == (66,)
    assert b.db.execute("pragma integrity_check").fetchone()[0] == "ok"
    for libro in LIBROS:
        assert cita(b.buscar(libro+" 1:1")) == libro+" 1:1"
    assert len(b.buscar("Salmo 119")) == 176
    assert b.buscar("Jn 3:16") == b.buscar("Juan 3:16")
    assert b.buscar("Salmo 119:16")[0] in b.buscar("texto de demostracion")
    assert not b.buscar("Juan 3:36-40")
    assert b.buscar("genesis 1:1") == b.buscar("Gn 1:1")
    assert not b.buscar("Juan 3:99")


def test_lectura(aplicacion, tmp_path):
    ruta = tmp_path/"programa.json"
    c = Consola(ruta)
    c.show()
    c.enviar()
    anterior = c.salida.text()
    c.activateWindow()
    aplicacion.processEvents()
    QTest.keyClick(c, Qt.Key_B, Qt.ControlModifier)
    b = c.biblia
    b.consulta.setText("Jn 3:16-18")
    QTest.keyClick(b.consulta, Qt.Key_Return)
    assert "Juan 3:16" in c.lectura.toPlainText()
    assert c.salida.text() == anterior
    b.favorito()
    QTest.keyClick(b.consulta, Qt.Key_Return, Qt.ControlModifier)
    assert "Juan 3:16" in c.salida.text()
    QTest.keyClick(b.consulta, Qt.Key_Right, Qt.AltModifier)
    assert "Juan 3:17" in c.lectura.toPlainText()
    assert "Juan 3:16" in c.salida.text()
    c.modo.setCurrentIndex(0)
    assert c.editor.toPlainText() == anterior
    c.close()
    d = Consola(ruta)
    assert d.biblia.marcas == [["Juan 3:16"], ["Juan 3:16"]]
    d.close()


def test_pasos_en_vivo(aplicacion,tmp_path):
    c=Consola(tmp_path/"programa.json")
    c.show()
    c.enviar()
    c.activateWindow()
    aplicacion.processEvents()
    c.modo.setCurrentIndex(1)
    b=c.biblia
    b.consulta.setText("Juan 3, 16 al 20")
    b.iniciar()
    assert len(b.grupos)==5 and b.actual[0][3]==16
    assert b.testamento.currentIndex()==1 and b.libro.currentText()=="Juan"
    c.enviar()
    for n in range(17,21):
        QTest.keyClick(b.consulta,Qt.Key_PageDown)
        assert c.salida.text().startswith(f"Juan 3:{n}  ·")
        assert b.verso.currentData()==n
    b.avanzar.emit(1)
    assert c.salida.text().startswith("Juan 3:20  ·")
    b.avanzar.emit(-1)
    assert c.salida.text().startswith("Juan 3:19  ·")
    c.agregar()
    assert [f[0] for f in c.filas()[-5:]]==[f"Juan 3:{n}" for n in range(16,21)]
    c.negro.click()
    b.avanzar.emit(1)
    assert c.salida.text()==""
    c.negro.click()
    assert c.salida.text().startswith("Juan 3:19  ·")
    c.close()


def test_libros(aplicacion,tmp_path):
    c=Consola(tmp_path/"programa.json")
    c.modo.setCurrentIndex(1)
    b=c.biblia
    assert b.libro.count()==39
    b.testamento.setCurrentIndex(1)
    assert b.libro.count()==27
    b.libro.setCurrentText("Juan")
    assert b.cap.count()==21
    b.cap.setCurrentIndex(2)
    assert b.verso.count()==36
    b.verso.setCurrentIndex(15)
    assert cita(b.actual)=="Juan 3:16"
    b.verso.setCurrentIndex(35)
    b.paso(1)
    assert cita(b.actual)=="Juan 4:1"
    assert not c.salida.isVisible()
    c.close()


def test_edicion_demo(aplicacion,tmp_path):
    c=Consola(tmp_path/"programa.json")
    b=c.biblia
    assert b.version=="DEMO" and "DEMO" in c.modo.itemText(1)
    assert len(b.motor.buscar("Juan 3:16")) == 1
    assert b.motor.db.execute("select count(*) from versos where trim(texto)=''").fetchone()==(0,)
    assert b.motor.db.execute("PRAGMA query_only").fetchone() == (1,)
    c.modo.setCurrentIndex(1)
    b.consulta.setText("Juan 3:16 al 20")
    b.iniciar()
    c.enviar()
    assert c.salida.text().startswith("Juan 3:16  ·  DEMO")
    b.avanzar.emit(1)
    assert c.salida.text().startswith("Juan 3:17  ·  DEMO")
    c.agregar()
    assert all(f[2]["version"]=="DEMO" for f in c.filas()[-5:])
    c.close()
