import subprocess
import wave
from imageio_ffmpeg import get_ffmpeg_exe
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtTest import QTest
from app import Consola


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
    video=tmp_path/"Especial.mp4"
    pix=QPixmap(120,240)
    pix.fill(Qt.green)
    assert pix.save(str(foto))
    with wave.open(str(pista),"wb") as wav:
        wav.setparams((1,2,8000,0,"NONE",""))
        wav.writeframes(bytes(80000))
    subprocess.run([get_ffmpeg_exe(),"-loglevel","error","-f","lavfi","-i",
                    "color=blue:s=320x180:r=12:d=5","-c:v","mpeg4",str(video)],
                   check=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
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
    d.espacio.elegir("B",True)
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
