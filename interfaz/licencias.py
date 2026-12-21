"""Consulta local de los avisos de la aplicación y su motor."""
from pathlib import Path
from PySide6.QtWidgets import QDialog, QVBoxLayout, QComboBox, QPlainTextEdit, QPushButton, QLabel

RAIZ = Path(__file__).resolve().parents[1]
TEXTOS = {
    "Proyector Adventista · GPL v3": "LICENSE",
    "Créditos y componentes de terceros": "docs/THIRD_PARTY.md",
    "Qt y PySide6 · LGPL v3": "LICENSES/LGPL-3.0",
    "FFmpeg de reproducción · LGPL v2.1": "LICENSES/LGPL-2.1",
    "FFmpeg · procedencia de las DLL": "LICENSES/FFmpeg-procedencia.md",
    "Atribuciones de Qt": "LICENSES/Qt-atribuciones",
    "Avisos de FFmpeg": "LICENSES/ffmpeg-9.0.2.tar.xz-LICENSE.md",
    "Avisos de zlib": "LICENSES/zlib-1.3.1.tar.gz-LICENSE",
    "Python · distribución embebida": "LICENSES/Python",
}


def mostrar_licencias(padre):
    ventana = QDialog(padre)
    ventana.setWindowTitle("Licencias y créditos")
    ventana.resize(680, 460)
    caja = QVBoxLayout(ventana)
    aviso = QLabel("Proyector Adventista · Software libre bajo GNU GPL versión 3, sin garantía. "
                   "Usa Qt mediante PySide6 y bibliotecas FFmpeg para reproducción. "
                   "Las miniaturas se generan con Qt sin ejecutar programas externos.")
    aviso.setWordWrap(True)
    caja.addWidget(aviso)
    lista = QComboBox()
    lista.addItems(list(TEXTOS))
    caja.addWidget(lista)
    cuerpo = QPlainTextEdit()
    cuerpo.setReadOnly(True)
    caja.addWidget(cuerpo, 1)

    def leer(nombre):
        try:
            texto = (RAIZ / TEXTOS[nombre]).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            texto = "No se pudo abrir el aviso. Revisa la instalación."
        cuerpo.setPlainText(texto)

    lista.currentTextChanged.connect(leer)
    leer(lista.currentText())
    cerrar = QPushButton("Cerrar")
    cerrar.clicked.connect(ventana.accept)
    caja.addWidget(cerrar)
    ventana.exec()
    ventana.deleteLater()
