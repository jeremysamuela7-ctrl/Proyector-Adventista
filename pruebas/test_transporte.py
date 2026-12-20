import wave
import pytest
from PySide6.QtTest import QTest
from app import Consola


@pytest.fixture
def consola(aplicacion, tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.modo.setCurrentIndex(2)
    h = c.himnos
    for n in (1, 2):
        ruta = tmp_path/f"{n}.wav"
        with wave.open(str(ruta), "wb") as wav:
            wav.setparams((1, 2, 16000, 0, "NONE", ""))
            wav.writeframes(bytes(16000 * 2 * 12))
        h.catalogo.guardar(n, "Inicio\n\nFinal", str(ruta))
    h.buscar.setText("001")
    yield c
    c.close()


def esperar(t):
    for _ in range(80):
        QTest.qWait(25)
        if t.progreso.isEnabled() and t.fuente.position() > 0:
            return
    pytest.fail("No comenzó la pista")


def test_control_de_pista(consola):
    c = consola
    t = c.transporte
    h = c.himnos
    assert t.isVisible() and not t.progreso.isEnabled()
    t.volumen.setValue(37)
    assert h.audio.volume() == pytest.approx(.37)
    t.pausa.click()
    esperar(t)
    assert t.duracion.text() == "00:12"
    t.pausa.click()
    h.buscar.setText("002")
    assert "001" in t.nombre.text() and h.play.isVisible()
    c.modo.setCurrentIndex(1)
    t.progreso.setValue(6000)
    assert h.player.position() == 6000 and not h.player.isPlaying()
    assert t.tiempo.text() == "00:06"
    assert not c.salida.isVisible()
    t.pausa.click()
    assert h.player.isPlaying() and h.sonando == 1
    t.fin.click()
    assert not t.isVisible() and not t.progreso.isEnabled()
    assert t.tiempo.text() == "00:00" and t.duracion.text() == "--:--"


def test_arrastre_y_letra(consola):
    c = consola
    t = c.transporte
    h = c.himnos
    h.marcas = [3000, 7000]
    c.seguimiento.indicar()
    c.enviar()
    c.seguimiento.auto.click()
    esperar(t)
    t.pausa.click()
    antes = h.player.position()
    t.progreso.setSliderDown(True)
    t.progreso.setSliderPosition(8500)
    assert t.tiempo.text() == "00:08"
    assert h.player.position() == antes and c.salida.text().startswith("HIMNO")
    t.progreso.setSliderDown(False)
    assert c.salida.text() == "Final"
    t.progreso.setValue(4000)
    assert c.salida.text() == "Inicio"
    c.negro.click()
    t.progreso.setValue(8500)
    assert not c.salida.text()
    c.negro.click()
    assert c.salida.text() == "Final"
    t.fin.click()
    assert not c.seguimiento.activo
    assert c.salida.text() == "Final"

def test_cambio_y_otra_fuente(consola):
    c = consola
    t = c.transporte
    h = c.himnos
    t.pausa.click()
    esperar(t)
    h.buscar.setText("002")
    assert h.play.text() == "Cambiar a 002"
    h.play.click()
    esperar(t)
    assert h.sonando == 2 and not h.play.isVisible()
    c.lanzar(h.ruta_pista())
    esperar(t)
    assert t.fuente is c.reproductor and not h.player.isPlaying()
    t.pausa.click()
    t.volumen.setValue(0)
    assert c.altavoz.volume() == 0
    t.progreso.setValue(5000)
    assert c.reproductor.position() == 5000
    assert not c.salida.isVisible()
