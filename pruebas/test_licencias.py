from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QComboBox, QPlainTextEdit
from interfaz.licencias import TEXTOS, mostrar_licencias
from interfaz import multimedia


def test_avisos_locales(aplicacion):
    leidos = []

    def revisar():
        dialogo = aplicacion.activeModalWidget()
        try:
            lista = dialogo.findChild(QComboBox)
            campo = dialogo.findChild(QPlainTextEdit)
            for i in range(lista.count()):
                lista.setCurrentIndex(i)
                leidos.append(campo.toPlainText())
        finally:
            dialogo.reject()

    QTimer.singleShot(0, revisar)
    mostrar_licencias(None)
    assert len(leidos) == len(TEXTOS)
    assert all(len(t) > 500 for t in leidos)
    assert "Version 3, 29 June 2007" in leidos[0]


def test_cola_tras_video_danado(aplicacion, tmp_path):
    from PySide6.QtGui import QPixmap
    from PySide6.QtTest import QTest
    b = multimedia.Biblioteca(tmp_path / "programa.json")
    malo = tmp_path / "roto.mp4"
    malo.write_bytes(b"archivo incompleto")
    bueno = tmp_path / "foto.png"
    assert QPixmap(32, 32).save(str(bueno))
    b.agregar([malo, bueno])
    for _ in range(200):
        if not b.activo and not b.cola:
            break
        QTest.qWait(20)
    assert not b.activo and not b.cola
    assert str(bueno) in b.cache and str(malo) not in b.cache
    b.cerrar()
    b.close()
