from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QLineEdit, QPlainTextEdit
from app import Consola
from core import programa


def test_preparada_y_en_pantalla(aplicacion, tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.enviar()
    a = c.actividades
    original = c.lista.currentItem()
    imagen = c.salida.imagen.toImage()
    c.duplicar()
    copia = c.lista.currentItem()
    assert a.visible().item is original and "En pantalla" not in a.detalle(copia)
    c.ordenar(-1)
    assert c.lista.item(1) is original
    assert "Preparada" in a.detalle(copia)
    c.lista.setCurrentItem(original)

    def modificar():
        dialogo = QApplication.activeModalWidget()
        dialogo.findChild(QLineEdit).setText("Apertura")
        dialogo.findChild(QPlainTextEdit).setPlainText("Texto nuevo")
        dialogo.accept()

    QTimer.singleShot(10, modificar)
    a.botones[2].click()
    assert "Editada" in a.detalle(original)
    assert a.visible().nombre == "Bienvenida"
    assert c.salida.imagen.toImage() == imagen
    assert c.filas()[1][:2] == ["Apertura", "Texto nuevo"]
    c.enviar()
    assert "Editada" not in a.detalle(original)
    assert a.visible().nombre == "Apertura"
    c.ordenar(0)
    assert a.visible().nombre == "Apertura"
    assert c.salida.text() == "Texto nuevo"
    c.close()


def test_congelada_y_negro(aplicacion, tmp_path):
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.enviar()
    a = c.actividades
    c.congelar()
    c.lista.setCurrentRow(1)
    c.enviar()
    assert a.visible().nombre == "Bienvenida"
    c.negro.click()
    assert a.visible().item is None
    c.negro.click()
    assert a.visible().nombre == "Bienvenida"
    c.congelar()
    assert a.visible().nombre == "Oración"
    c.salida.close()
    assert a.visible().item is None
    c.close()


def test_sustituir_lectura(aplicacion, tmp_path):
    ruta = tmp_path/"programa.json"
    c = Consola(ruta)
    c.show()
    c.seleccionar_recurso(1)
    c.biblia.consulta.setText("Juan 3:16")
    c.biblia.iniciar()
    c.agregar()
    c.ordenar(-1)
    c.enviar()
    anterior = c.salida.text()
    c.actividades.cambiar_recurso()
    c.modo.setCurrentIndex(0)
    assert c.actividades.sustituir is None and c.lista.count() == 5
    c.actividades.cambiar_recurso()
    c.biblia.consulta.setText("Juan 3:17-18")
    c.biblia.iniciar()
    c.nuevo.click()
    assert c.lista.currentRow() == 3 and c.modo.currentIndex() == 0
    assert [f[0] for f in c.filas()[3:]] == ["Juan 3:17","Juan 3:18","Despedida"]
    assert programa.cargar(ruta) == c.filas()
    assert c.salida.text() == anterior and c.actividades.visible().nombre == "Juan 3:16"
    c.close()

def test_imagen_y_espera(aplicacion, tmp_path):
    from PySide6.QtGui import QPixmap
    from PySide6.QtCore import Qt
    c = Consola(tmp_path/"programa.json")
    c.show()
    ruta = tmp_path/"semana.png"
    foto = QPixmap(80, 40)
    foto.fill(Qt.blue)
    foto.save(str(ruta))
    c.anadir_fila(["Semana de gratitud", "", str(ruta)])
    c.lista.setCurrentRow(4)
    c.enviar()
    c.lista.setCurrentRow(1)
    assert c.actividades.visible().item is c.lista.item(4)
    c.fondo = foto
    c.mostrar_espera()
    assert c.actividades.visible().item is None
    assert c.actividades.visible().nombre == "Imagen de espera"
    c.close()
