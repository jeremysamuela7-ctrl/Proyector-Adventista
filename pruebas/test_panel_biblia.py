from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from app import Consola
from core import programa
from core.biblia import cita


def test_hasta_y_alcance(aplicacion, tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.modo.setCurrentIndex(1)
    b = c.biblia
    b.testamento.setCurrentIndex(1)
    b.libro.setCurrentText("Juan")
    b.cap.setCurrentIndex(b.cap.findData(3))
    b.verso.setCurrentIndex(b.verso.findData(16))
    b.hasta.setCurrentIndex(b.hasta.findData(20))
    assert cita(b.rango) == "Juan 3:16-20"
    assert b.alcance.isVisible() and not b.anterior.isEnabled()
    b.siguiente.click()
    assert not c.salida.isVisible() and cita(b.actual) == "Juan 3:17"
    b.alcance.setCurrentIndex(1)
    c.nuevo.click()
    assert c.lista.count() == 5 and c.filas()[-1][0] == "Juan 3:17"
    b.alcance.setCurrentIndex(0)
    c.nuevo.click()
    destino = tmp_path/"sabado.culto"
    assert c.guardar_en(destino)
    assert [f[0] for f in programa.cargar(destino)[-5:]] == [f"Juan 3:{v}" for v in range(16,21)]
    b.hasta.setCurrentIndex(0)
    assert not b.rango and not b.alcance.isVisible() and cita(b.actual) == "Juan 3:17"
    c.close()


def test_avance_y_busqueda(aplicacion, tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.modo.setCurrentIndex(1)
    b = c.biblia
    b.consulta.setText("Jn 3:16–20")
    b.iniciar()
    c.enviar_btn.click()
    assert "en directo" in b.estado.text()
    b.siguiente.click()
    assert c.salida.text().startswith("Juan 3:17")
    c.congelar()
    b.siguiente.click()
    assert "privado" in b.estado.text() and cita(b.actual) == "Juan 3:18"
    c.congelar()
    assert c.salida.text().startswith("Juan 3:17")
    b.estrella.click()
    b.vista.setCurrentIndex(1)
    assert cita(b.actual) == "Juan 3:18" and not b.rango
    b.vista.setCurrentIndex(2)
    assert cita(b.actual) == "Juan 3:17"
    b.consulta.setText("texto de demostracion")
    b.iniciar()
    assert b.grupos and not b.alcance.isVisible()
    b.consulta.selectAll()
    QTest.keyClicks(b.consulta, "Jn 3:99")
    QTest.keyClick(b.consulta, Qt.Key_Return)
    assert not b.actual and not c.enviar_btn.isEnabled() and not c.nuevo.isEnabled()
    assert c.salida.text().startswith("Juan 3:17")
    c.modo.setCurrentIndex(0)
    assert c.enviar_btn.isEnabled()
    c.close()
