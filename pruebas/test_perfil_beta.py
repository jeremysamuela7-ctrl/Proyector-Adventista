import json
import sqlite3
from contextlib import closing

import pytest

from app import Consola
from core import programa
from core.biblia import Biblia, crear_esquema, LIBROS
from core.himnos import cargar_titulos


def test_perfil_sin_datos_y_archivos_invalidos(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    ruta = programa.ruta_local()
    assert ruta.parent == tmp_path / "ProyectorAdventistaBeta"
    with closing(Biblia().db) as db:
        assert "demostración" in db.execute("SELECT texto FROM versos LIMIT 1").fetchone()[0]
    assert not ruta.parent.exists()
    ruta.parent.mkdir()
    nombres = ["biblia.sqlite", "titulos.json", "himnos.json", "lecturas.json", "programa.json"]
    for nombre in nombres:
        ruta.with_name(nombre).write_bytes(b"invalido")
    c = Consola(ruta)
    assert c.biblia.version == "DEMO" and c.himnos.error
    assert c.ruta is None
    c.close()
    for nombre in nombres:
        assert ruta.with_name(nombre).read_bytes() == b"invalido"


def test_titulos_propios(tmp_path):
    ruta = tmp_path / "titulos.json"
    ruta.write_text(json.dumps({"001":"Prueba", "2":"", "0":"X", "614":"Final"}))
    titulos = cargar_titulos(ruta)
    assert len(titulos) == 614 and titulos[1] == "Prueba"
    assert titulos[2] == "Canto 002" and titulos[614] == "Final"


def test_base_sintetica_autorizada_solo_lectura(tmp_path):
    ruta = tmp_path / "biblia.sqlite"
    with closing(sqlite3.connect(ruta)) as db, db:
        crear_esquema(db)
        for libro, nombre in enumerate(LIBROS):
            cap, v = (3,16) if nombre == "Juan" else (1,1)
            db.execute("INSERT INTO versos VALUES (NULL,?,?,?,?)", (libro,cap,v,"Frase ficticia"))
        db.execute("INSERT INTO frases(frases) VALUES('rebuild')")
    b = Biblia(ruta)
    assert b.version == "LOCAL"
    assert len(b.buscar("Frase ficticia")) == len(LIBROS)
    assert b.buscar("Juan 3:16")[0][-1] == "Frase ficticia"
    with closing(b.db), pytest.raises(sqlite3.OperationalError):
        b.db.execute("DELETE FROM versos")


@pytest.mark.parametrize("meta", [
    "//equipo/compartida/foto.jpg",
    {"fondo": "//equipo/compartida/fondo.png"},
    {"tipo": "lectura", "cita": "Prueba", "estilo": {"fondo":"//equipo/compartida/fondo.png"}},
])
def test_culto_no_carga_referencias_de_red(tmp_path, meta):
    ruta = tmp_path / "entrada.culto"
    ruta.write_text(json.dumps([["Actividad", "Ensayo", meta]]))
    with pytest.raises(ValueError, match="locales"):
        programa.cargar(ruta)
