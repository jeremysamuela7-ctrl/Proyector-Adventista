import os
from tempfile import TemporaryDirectory
from pathlib import Path

import pytest

# Aislar el catálogo y la Biblia antes de importar módulos de la aplicación.
_perfil = TemporaryDirectory(prefix="proyector-pruebas-")
os.environ["LOCALAPPDATA"] = _perfil.name
os.environ["QT_QPA_PLATFORM"] = "offscreen"
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication


@pytest.fixture(scope="session", autouse=True)
def aplicacion():
    app = QApplication.instance() or QApplication([])
    if not QFontDatabase.families():
        fuentes = Path(os.environ["WINDIR"]) / "Fonts"
        for fuente in ("segoeui.ttf", "seguisb.ttf"):
            assert QFontDatabase.addApplicationFont(str(fuentes / fuente)) >= 0
    yield app
