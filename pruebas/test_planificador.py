from PySide6.QtCore import Qt,QModelIndex
from PySide6.QtWidgets import QFileDialog,QInputDialog
from PySide6.QtGui import QPixmap
from app import Consola
from core import programa


def test_culto_mixto(aplicacion,tmp_path,monkeypatch):
    ruta=tmp_path/"programa.json"
    c=Consola(ruta)
    c.show()
    c.enviar()
    antes=c.salida.text()
    c.reemplazar([],None)
    c.agregar()
    c.editor.setPlainText("Bienvenidos")
    c.modo.setCurrentIndex(1)
    c.biblia.consulta.setText("Jn 3:16")
    c.biblia.iniciar()
    c.nuevo.click()
    c.modo.setCurrentIndex(2)
    h=c.himnos
    h.catalogo.guardar(1,"Primera\n\n[Coro]\nCoro de prueba","")
    h.buscar.setText("001")
    h.version.setCurrentIndex(1)
    c.nuevo.click()
    c.modo.setCurrentIndex(3)
    foto=tmp_path/"Evento.png"
    pix=QPixmap(60,60)
    pix.fill(Qt.red)
    assert pix.save(str(foto))
    c.biblioteca.agregar([foto])
    c.nuevo.click()
    c.modo.setCurrentIndex(0)
    assert c.lista.count()==4
    c.lista.setCurrentRow(2)
    assert c.modo_previo()==2 and h.version.currentData()=="cantado"
    c.ordenar(-1)
    assert c.lista.model().moveRow(QModelIndex(),3,QModelIndex(),0)
    assert c.textos[1]=="Bienvenidos" and c.filas()[2][2]["numero"]==1
    assert c.salida.text()==antes
    destino=tmp_path/"Cultos"/"Culto del sábado.culto"
    monkeypatch.setattr(QInputDialog,"getText",lambda *args,**kw:("Culto del sábado",True))
    assert c.guardar_como()
    assert programa.cargar(destino)==c.filas()
    c.nuevo_culto()
    assert not c.textos
    monkeypatch.setattr(QFileDialog,"getOpenFileName",lambda *args:(str(destino),""))
    c.abrir_culto()
    assert c.salida.text()==antes and c.seleccionado()==str(foto)
    c.lista.setCurrentRow(2)
    c.enviar()
    assert c.salida.text().startswith("HIMNO 001")
    c.seguimiento.manual(1)
    assert c.salida.text()=="Primera"
    c.lista.setCurrentRow(3)
    assert c.editor.isReadOnly()
    c.enviar()
    assert "Juan 3:16" in c.salida.text()
    c.duplicar()
    assert c.lista.count()==5
    c.close()
    d=Consola(ruta)
    assert d.filas()[-1]==d.filas()[-2]
    assert len(programa.cargar(destino))==4
    d.close()


def test_programa_invalido(aplicacion,tmp_path,monkeypatch):
    c=Consola(tmp_path/"programa.json")
    previo=c.filas()
    otro=tmp_path/"invalido.culto"
    otro.write_text('[["X","",{"tipo":"himno","numero":999}]]')
    monkeypatch.setattr(QFileDialog,"getOpenFileName",lambda *args:(str(otro),""))
    c.abrir_culto()
    assert c.filas()==previo
    c.close()


def test_plantilla_y_borrador(aplicacion,tmp_path):
    ruta=tmp_path/"programa.json"
    c=Consola(ruta)
    c.show()
    c.reemplazar([],None)
    c.plantilla()
    assert len(c.filas())==14
    c.lista.setCurrentRow(5)
    assert c.himnos.numero==31
    c.recorrer(1)
    assert c.editor.toPlainText()=="Oración pastoral"
    c.recorrer(1)
    assert c.himnos.numero==36
    assert not c.salida.isVisible()
    c.close()
    d=Consola(ruta)
    assert len(d.filas())==14
    d.close()


def test_agregar_desde_programa(aplicacion,tmp_path,monkeypatch):
    c=Consola(tmp_path/"programa.json")
    c.show()
    c.enviar()
    anterior=c.salida.text()
    menu=c.agregar_menu.menu()
    assert c.agregar_menu.isVisible()
    menu.actions()[0].trigger()
    c.himnos.catalogo.guardar(1,"Prueba","")
    c.himnos.buscar.setText("001")
    c.nuevo.click()
    assert c.modo.currentIndex()==0 and c.actividad()["numero"]==1
    menu.actions()[1].trigger()
    c.biblia.consulta.setText("Juan 3:16")
    c.biblia.iniciar()
    c.nuevo.click()
    assert c.actividad()["cita"]=="Juan 3:16"
    menu.actions()[2].trigger()
    ruta=tmp_path/"foto.png"
    pix=QPixmap(32,32)
    pix.fill(Qt.green)
    pix.save(str(ruta))
    c.biblioteca.agregar([ruta])
    c.nuevo.click()
    assert c.seleccionado()==str(ruta) and c.modo.currentIndex()==0
    assert c.salida.text()==anterior
    monkeypatch.setattr(QInputDialog,"getText",lambda *a,**kw:("Ensayo.culto",True))
    assert c.guardar_culto()
    assert (tmp_path/"Cultos"/"Ensayo.culto").is_file()
    c.close()
