from app import Consola
from core.himnos import Catalogo, TITULOS
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest


def test_catalogo(tmp_path):
    assert list(TITULOS) == list(range(1,615))
    c = Catalogo(tmp_path/"programa.json")
    assert c.buscar("001") == [1]
    assert 1 in c.buscar("canto 001")
    c.guardar(1, "Prueba de canción", "prueba.wav")
    assert Catalogo(tmp_path/"programa.json").buscar("prueba de cancion") == [1]


def test_himno(aplicacion, tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.enviar()
    antes = c.salida.text()
    c.activateWindow()
    aplicacion.processEvents()
    QTest.keyClick(c, Qt.Key_H, Qt.ControlModifier)
    h = c.himnos
    h.buscar.setText("001")
    c.enviar()
    assert c.salida.text() == antes
    h.catalogo.guardar(1, "Primera parte\n\n[Coro]\nRespuesta\n\nOtra parte", "ausente.wav")
    h.filtrar()
    assert c.letra.toPlainText().startswith("HIMNO 001")
    h.paso(1)
    assert c.letra.toPlainText() == "Primera parte"
    h.coro.click()
    assert c.salida.text() == antes
    c.enviar()
    assert c.salida.text() == "Respuesta"
    QTest.keyClick(h.buscar, Qt.Key_Right, Qt.AltModifier)
    assert "Otra parte" in c.letra.toPlainText()
    assert c.salida.text() == "Respuesta"
    h.play.click()
    assert "no encontrada" in h.info.text()
    assert not c.biblia.marcas[1]
    c.close()


def test_pista_silenciosa(aplicacion, tmp_path):
    import wave
    ruta = tmp_path/"silencio.wav"
    with wave.open(str(ruta),"wb") as wav:
        wav.setparams((1, 2, 44100, 0, "NONE", ""))
        wav.writeframes(bytes(44100*4))
    c = Consola(tmp_path/"programa.json")
    h = c.himnos
    h.catalogo.guardar(1, "Prueba", str(ruta))
    h.filtrar()
    h.play.click()
    for _ in range(50):
        QTest.qWait(40)
        if h.player.position() > 0:
            break
    assert h.player.position() > 0
    h.play.click()
    assert not h.player.isPlaying()
    h.detener()
    assert h.player.position() == 0
    c.close()


def test_cambio_sin_cerrar(aplicacion, tmp_path):
    import wave
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.enviar()
    anterior = c.salida.text()
    h = c.himnos
    c.modo.setCurrentIndex(2)
    for i in (1, 2):
        ruta = tmp_path/f"{i}.wav"
        with wave.open(str(ruta),"wb") as f:
            f.setparams((1,2,44100,0,"NONE",""))
            f.writeframes(bytes(44100*10))
        h.catalogo.guardar(i, f"Prueba {i}", str(ruta))
    h.buscar.setText("001")
    h.play.click()
    QTest.qWait(300)
    h.buscar.setText("002")
    assert h.player.isPlaying() and h.sonando == 1
    assert "001" in c.audio_actual.text()
    h.play.click()
    QTest.qWait(300)
    assert h.player.isPlaying() and h.sonando == 2
    assert h.player.source().toLocalFile().endswith("2.wav")
    assert c.salida.text() == anterior
    c.modo.setCurrentIndex(1)
    assert c.pausa.isVisible()
    c.pausa.click()
    assert not h.player.isPlaying()
    c.pausa.click()
    assert h.player.isPlaying()
    c.fin_audio.click()
    assert not c.pausa.isVisible()
    c.close()
