import struct
import wave
from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtTest import QTest
from app import Consola


def video_ensayo(ruta):
    """AVI MJPEG sintético de cinco segundos sin herramientas externas."""
    def bloque(tag, datos):
        return tag + struct.pack("<I", len(datos)) + datos + bytes(len(datos) % 2)

    foto = QPixmap(320, 180)
    foto.fill(Qt.blue)
    salida = QBuffer()
    salida.open(QIODevice.WriteOnly)
    assert foto.save(salida, "JPEG")
    jpg = bytes(salida.data())
    frame = bloque(b"00dc", jpg)
    avih = struct.pack("<14I", 83333, len(frame)*12, 0, 16, 60, 0, 1, len(frame), 320, 180, 0, 0, 0, 0)
    strh = struct.pack("<4s4sIHH8I4h", b"vids", b"MJPG", 0, 0, 0, 0, 1, 12, 0, 60, len(frame), 0xffffffff, 0, 0, 0, 320, 180)
    strf = struct.pack("<IiiHH4s5I", 40, 320, 180, 1, 24, b"MJPG", 320*180*3, 0, 0, 0, 0)
    stream = bloque(b"LIST", b"strl"+bloque(b"strh", strh)+bloque(b"strf", strf))
    header = bloque(b"LIST", b"hdrl"+bloque(b"avih", avih)+stream)
    indice = b"".join(struct.pack("<4sIII", b"00dc", 16, 4+i*len(frame), len(jpg)) for i in range(60))
    ruta.write_bytes(bloque(b"RIFF", b"AVI "+header+bloque(b"LIST", b"movi"+frame*60)+bloque(b"idx1", indice)))


def esperar(condicion):
    for _ in range(100):
        if condicion():
            return
        QTest.qWait(50)
    assert condicion()


def test_biblioteca(aplicacion,tmp_path):
    ruta=tmp_path/"programa.json"
    foto=tmp_path/"Día.png"
    pista=tmp_path/"Silencio.wav"
    video=tmp_path/"Especial.avi"
    pix=QPixmap(120,240)
    pix.fill(Qt.green)
    assert pix.save(str(foto))
    with wave.open(str(pista),"wb") as wav:
        wav.setparams((1,2,8000,0,"NONE",""))
        wav.writeframes(bytes(80000))
    video_ensayo(video)
    c=Consola(ruta)
    c.show()
    c.enviar()
    anterior=c.salida.text()
    c.modo.setCurrentIndex(3)
    b=c.biblioteca
    b.agregar([foto,video,pista,foto])
    esperar(lambda:len(b.cache)==3)
    assert b.lista.count()==3 and c.salida.text()==anterior
    for i in range(3):
        b.lista.setCurrentRow(i)
        c.nuevo.click()
    assert c.lista.count()==7 and c.salida.text()==anterior
    b.buscar.setText("DÍA")
    assert b.lista.count()==1
    c.modo.setCurrentIndex(0)
    c.ordenar(-1)
    assert c.seleccionado()==str(pista)
    c.close()
    d=Consola(ruta)
    d.show()
    assert d.biblioteca.lista.count()==3
    esperar(lambda:len(d.biblioteca.cache)==3)
    assert len(list((tmp_path/"miniaturas").glob("*.png")))==3
    d.biblioteca.quitar()
    assert foto.exists() and d.biblioteca.lista.count()==2 and d.lista.count()==7
    d.lista.setCurrentRow(4)
    d.enviar()
    assert d.salida.imagen.width()*2==d.salida.imagen.height()
    d.lista.setCurrentRow(5)
    d.enviar()
    esperar(lambda:d.reproductor.position()>0)
    assert d.visual=="Imagen"
    d.lista.setCurrentRow(6)
    d.enviar()
    esperar(lambda:d.visual=="Video")
    d.pausa.click()
    assert not d.reproductor.isPlaying()
    d.negro.click()
    assert d.sesion.negro
    d.negro.click()
    d.lista.setCurrentRow(0)
    d.enviar()
    assert d.salida.text()==anterior and not d.recurso
    d.lista.setCurrentRow(4)
    foto.unlink()
    d.enviar()
    assert d.salida.text()==anterior
    d.ordenar(0)
    assert d.lista.count()==6
    d.close()


def test_vistas_y_filtros(aplicacion,tmp_path):
    ruta = tmp_path/"programa.json"
    c = Consola(ruta)
    c.resize(1280,720)
    c.show()
    c.enviar()
    imagen = c.salida.imagen.toImage()
    c.modo.setCurrentIndex(3)
    b = c.biblioteca
    assert not c.nuevo.isEnabled()
    pix = QPixmap(240,135)
    pix.fill(Qt.red)
    archivos = [tmp_path/(nombre+".png") for nombre in ("Inicio","Oración","Cierre")]
    for archivo in archivos:
        assert pix.save(str(archivo))
    b.agregar(archivos)
    b.lista.setCurrentRow(1)
    b.vistas.button(1).click()
    QTest.qWait(120)
    assert b.actual() == str(archivos[1])
    assert b.lista.visualItemRect(b.lista.item(1)).left() > 0
    b.buscar.setText("oracion")
    assert b.lista.count() == 1 and b.actual() == str(archivos[1])
    b.filtro.setCurrentText("Video")
    assert b.lista.count() == 0 and not c.enviar_btn.isEnabled()
    b.reiniciar.click()
    assert b.lista.count() == 3 and c.nuevo.isEnabled()
    assert c.salida.imagen.toImage() == imagen
    c.close()
    d = Consola(ruta)
    assert d.biblioteca.vistas.checkedId() == 1
    d.espacio.elegir("B", "Abajo")
    assert d.biblioteca.vistas.checkedId() == 0
    d.close()


def test_archivo_ausente(aplicacion,tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.modo.setCurrentIndex(3)
    c.biblioteca.rutas = [str(tmp_path/"ausente.png")]
    c.biblioteca.filtrar()
    assert not c.enviar_btn.isEnabled() and not c.nuevo.isEnabled()
    assert "no disponible" in c.vista.text()
    c.modo.setCurrentIndex(0)
    assert c.enviar_btn.isEnabled()
    c.close()
