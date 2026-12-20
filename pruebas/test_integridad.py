import hashlib

import pytest

from interfaz.seguimiento import secuencia
from scripts.instalar import instalar
from zipfile import ZipFile


def test_marcas_invalidas_conservan_manual():
    bloques = [("Inicio", "Ensayo")]
    firma = hashlib.sha256(b"Ensayo").hexdigest()
    for eventos in [None, [], [[50, -1]], [[2, 0], [1, 0]], [[1, 3]], [[1, 0.5]], [["x", 0]]]:
        datos = {"1": {"letra": firma, "eventos": eventos}}
        assert secuencia(datos, 1, "Ensayo", bloques) == ([], bloques)


def test_instalador_no_sobrescribe(tmp_path):
    paquete = tmp_path/"prueba.zip"
    destino = tmp_path/"beta"
    with ZipFile(paquete, "w") as z:
        z.writestr("ProyectorAdventistaBeta.exe", b"ensayo")
    with pytest.raises(ValueError):
        instalar(paquete, destino, "hash incorrecto")
    assert not destino.exists()
    digest = hashlib.sha256(paquete.read_bytes()).hexdigest()
    instalar(paquete, destino, digest)
    assert (destino/"ProyectorAdventistaBeta.exe").read_bytes() == b"ensayo"
    with pytest.raises(FileExistsError):
        instalar(paquete, destino, digest)
