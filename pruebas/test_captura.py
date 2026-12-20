from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtTest import QTest
from app import Consola


def test_fija_y_negro(aplicacion):
    c=Consola()
    c.show()
    c.enviar()
    c.activateWindow()
    aplicacion.processEvents()
    imagen=c.salida.imagen.toImage()
    QTest.keyClick(c,Qt.Key_F9)
    assert c.congelada is not None
    c.lista.setCurrentRow(1)
    c.enviar()
    assert c.salida.imagen.toImage()==imagen
    c.negro.click()
    assert c.salida.imagen.toImage()!=imagen
    c.negro.click()
    assert c.salida.imagen.toImage()==imagen
    c.congelar_btn.click()
    assert c.salida.text()==c.textos[1]
    c.congelar()
    c.salida.close()
    assert c.congelada is None
    c.close()


def test_ventana_privada(aplicacion):
    c=Consola()
    c.show()
    c.enviar()
    previo=c.salida.text()
    c.modo.setCurrentIndex(4)
    cap=c.captura
    azul=QPixmap(640,360)
    azul.fill(Qt.blue)
    cap.recibir(azul)
    assert c.salida.text()==previo
    cap.publicada=True
    c.presentar_visual(azul,"Ventana")
    c.congelar()
    roja=QPixmap(640,360)
    roja.fill(Qt.red)
    cap.recibir(roja)
    assert c.salida.imagen.toImage()==azul.toImage()
    assert cap.vista.original.toImage()==roja.toImage()
    c.congelar()
    assert c.salida.imagen.toImage()==roja.toImage()
    cap.fallo()
    assert not cap.publicada and c.visual=="Fotograma"
    assert c.salida.imagen.toImage()==roja.toImage()
    c.modo.setCurrentIndex(0)
    c.enviar()
    assert c.salida.text()==previo
    c.close()


def test_actualizar_minimizadas(aplicacion,monkeypatch):
    from interfaz import ventanas
    reales=[ventanas.Ventana(17,101,"Ventana de prueba",True),
            ventanas.Ventana(18,102,"Otra aplicación",False)]
    monkeypatch.setattr(ventanas,"disponible",lambda:True)
    monkeypatch.setattr(ventanas,"listar",lambda:reales)
    c=Consola()
    c.modo.setCurrentIndex(4)
    cap=c.captura
    assert cap.lista.count()==2
    assert "Minimizada" in cap.lista.item(0).text()
    cap.filtro.setText("no existe")
    assert "Sin coincidencias" in cap.info.text()
    c.nuevo.click()
    assert not cap.filtro.text() and not cap.lista.item(0).isHidden()
    assert cap.fuente is None and not c.salida.isVisible()
    monkeypatch.setattr(ventanas.Ventana,"vigente",lambda self:False)
    cap.elegir(cap.lista.item(0))
    assert cap.fuente is None and cap.ultimo is None
    c.close()


def test_perdida_congelada_no_revela_edicion(aplicacion):
    c = Consola()
    c.show()
    c.enviar()
    c.modo.setCurrentIndex(4)
    cap = c.captura
    publica = QPixmap(600,340)
    publica.fill(Qt.blue)
    cap.nombre = "Presentación"
    cap.publicada = True
    c.presentar_visual(publica, "Ventana")
    c.congelar()
    privada = QPixmap(600,340)
    privada.fill(Qt.red)
    cap.recibir(privada)
    assert cap.vista.original.toImage() == privada.toImage()
    c.negro.click()
    c.congelar()
    assert c.congelada is not None
    cap.fallo()
    c.negro.click()
    c.congelar()
    assert not cap.publicada and c.salida.imagen.toImage() == publica.toImage()
    assert not c.enviar_btn.isEnabled()
    c.close()


def test_actualizacion_sin_publicar(aplicacion,monkeypatch):
    from interfaz import ventanas
    datos = []
    monkeypatch.setattr(ventanas, "disponible", lambda: True)
    monkeypatch.setattr(ventanas, "listar", lambda: list(datos))
    c = Consola()
    c.show()
    c.modo.setCurrentIndex(4)
    cap = c.captura
    assert cap.escaneo.isActive() and not c.enviar_btn.isEnabled()
    cap.filtro.setText("brave")
    datos.append(ventanas.Ventana(12,31,"Página de prueba",False,"Brave"))
    cap.explorar()
    assert not cap.lista.item(0).isHidden()
    cap.lista.setCurrentRow(0)
    datos.append(ventanas.Ventana(13,32,"Otra",True,"POWERPNT"))
    cap.explorar()
    assert cap.lista.currentItem().data(Qt.UserRole).hwnd == 12
    assert cap.lista.count() == 2 and cap.filtro.text() == "brave"
    assert not c.salida.isVisible() and cap.fuente is None
    c.modo.setCurrentIndex(0)
    assert not cap.escaneo.isActive()
    c.close()


def test_ampliar_y_volver(aplicacion, monkeypatch):
    from interfaz import ventanas
    c = Consola()
    c.show()
    c.modo.setCurrentIndex(4)
    cap = c.captura
    azul = QPixmap(640,360)
    azul.fill(Qt.blue)
    cap.recibir(azul)
    cap.ampliada.abrir()
    QTest.qWait(40)
    assert cap.ampliada.isVisible() and not c.salida.isVisible()
    QTest.keyClick(cap.ampliada, Qt.Key_Escape)
    assert not cap.ampliada.isVisible()
    c.abrir()
    cap.origen = ventanas.Ventana(1,2,"Prueba",False)
    monkeypatch.setattr(ventanas.Ventana, "vigente", lambda self: True)
    llamadas = []
    monkeypatch.setattr(ventanas, "activar_en_operador",
                        lambda v,h: llamadas.append(c.congelada is not None) or True)
    cap.publicada = True
    c.presentar_visual(azul, "Ventana")
    cap.ampliada.abrir()
    QTest.qWait(50)
    QTest.mouseClick(cap.ampliada.vista, Qt.LeftButton)
    assert llamadas == [True]
    rojo = QPixmap(640,360)
    rojo.fill(Qt.red)
    cap.recibir(rojo)
    assert cap.ampliada.vista.original.toImage() == rojo.toImage()
    cap.ampliada.salir.click()
    assert c.salida.imagen.toImage() == azul.toImage()
    assert cap.vista.original.toImage() == rojo.toImage()
    c.congelar()
    assert c.salida.imagen.toImage() == rojo.toImage()
    c.close()


def test_resolucion_con_escala():
    from interfaz.pantallas import descripcion
    from PySide6.QtCore import QRect
    from unittest.mock import Mock
    tv = Mock()
    tv.name.return_value = "LG TV"
    tv.geometry.return_value = QRect(1920,0,1280,720)
    tv.devicePixelRatio.return_value = 3.0
    assert descripcion(tv) == "LG TV · 4K UHD · 3840 × 2160 · Escala 300%"
