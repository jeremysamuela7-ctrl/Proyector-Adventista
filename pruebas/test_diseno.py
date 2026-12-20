from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication
from app import Consola
from core.estilos import Estilo
from interfaz.diseno import Diseno


def aplicar(c,ruta,global_=False):
    def editar():
        d=QApplication.activeModalWidget()
        assert isinstance(d,Diseno)
        d.usar(str(ruta))
        d.color="#ffee33"
        d.tam.setValue(94)
        d.oscuro.setValue(0)
        d.negrita.setChecked(False)
        if global_:
            d.destino.setCurrentIndex(1)
        d.aplicar.click()
    QTimer.singleShot(0,editar)
    c.diseno.click()


def foto(tmp_path):
    ruta=tmp_path/"vertical.png"
    pix=QPixmap(360,640)
    pix.fill(Qt.blue)
    assert pix.save(str(ruta))
    return ruta


def test_estilo_texto(aplicacion,tmp_path):
    ruta=tmp_path/"programa.json"
    c=Consola(ruta)
    c.show()
    c.enviar()
    anterior=c.salida.imagen.cacheKey()
    aplicar(c,foto(tmp_path))
    assert c.salida.imagen.cacheKey()==anterior
    assert c.estilo_previo().tam==94
    assert c.estilo_previo().color=="#ffee33"
    assert c.lienzos[0].original.toImage().pixelColor(0,0)==Qt.blue
    c.enviar()
    assert c.salida.imagen.toImage()==c.lienzos[0].original.toImage()
    c.negro.click()
    assert c.salida.imagen.toImage().pixelColor(0,0)==Qt.black
    c.negro.click()
    assert c.salida.imagen.toImage().pixelColor(0,0)==Qt.blue
    c.ordenar(1)
    c.close()
    d=Consola(ruta)
    assert d.estilo_previo()==Estilo()
    d.lista.setCurrentRow(1)
    assert d.estilo_previo().tam==94 and not d.estilo_previo().negrita
    d.close()


def test_estilo_himnos(aplicacion,tmp_path):
    ruta=tmp_path/"programa.json"
    c=Consola(ruta)
    c.show()
    c.modo.setCurrentIndex(2)
    h=c.himnos
    h.catalogo.guardar(1,"Prueba\n\n[Coro]\nRespuesta","")
    h.catalogo.guardar(2,"Prueba dos","")
    h.buscar.setText("001")
    aplicar(c,foto(tmp_path),True)
    c.enviar()
    estilo=c.estilo_vivo
    assert estilo.color=="#ffee33"
    s=c.seguimiento
    s.estilo=estilo
    s.activo=True
    s.numero=1
    s.marcas=h.marcas=[2000,4000]
    s.textos=[h.texto(i) for i in range(3)]
    c.estilos["1"]=Estilo()
    s.tick(4000)
    assert c.salida.text()=="Respuesta"
    assert c.estilo_vivo==estilo and c.estilo_previo()!=estilo
    assert c.salida.imagen.toImage().pixelColor(0,0)==Qt.blue
    c.close()
    d=Consola(ruta)
    d.modo.setCurrentIndex(2)
    d.himnos.buscar.setText("002")
    assert d.estilo_previo()==estilo
    d.close()
