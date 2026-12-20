from core.lotes import carpeta, letras_db, preparar
from core.himnos import Catalogo, partes
import sqlite3


def test_directorio(tmp_path):
    for nombre in ["instrumental","cantado","acapella"]:
        ruta = tmp_path/nombre
        ruta.mkdir()
        for i in range(1,615):
            (ruta/f"{i:03} - prueba.mp3").write_bytes(b"ejemplo")
    (tmp_path/"003.txt").write_text("Letra", encoding="utf8")
    (tmp_path/"004.wav").write_bytes(b"duplicado")
    cat = Catalogo(tmp_path/"programa.json")
    cat.guardar(3, "Personal", "")
    datos, cuenta, duplicados = preparar(carpeta(tmp_path), cat.datos)
    assert cuenta == {"audio":613,"letra":0} and duplicados == [4]
    assert datos[3]["letra"] == "Personal" and "instrumental" in datos[3]["audio"]
    assert not cat.datos[3]["audio"]
    cat.guardar_lote(datos)
    assert Catalogo(tmp_path/"programa.json").datos == datos
    assert not sum(preparar(carpeta(tmp_path), datos)[1].values())


def test_sqlite(tmp_path):
    ruta = tmp_path/"himnario.db"
    db = sqlite3.connect(ruta)
    db.executescript("""
    CREATE TABLE hymn(id,number,versionId);
    CREATE TABLE verse(id,number,hymnId);
    CREATE TABLE verseContent(verseId,ordering,content);
    INSERT INTO hymn VALUES(8,1,1);
    INSERT INTO verse VALUES(1,0,8),(2,1,8);
    INSERT INTO verseContent VALUES(1,1,'Respuesta'),(2,2,'Dos'),(2,1,'Uno');
    """)
    db.close()
    datos, cuenta, _ = preparar(letras_db(ruta), {})
    assert cuenta["letra"] == 1
    assert partes(datos[1]["letra"]) == [("Estrofa 1","Uno\nDos"), ("Coro","Respuesta")]
