from hashlib import sha256
from interfaz.seguimiento import secuencia
from core.himnos import partes


def test_repetir_coro_y_edicion():
    letra = "Inicio\n\nFinal\n\n[Coro]\nRespuesta"
    marcas = {"8":{"letra":sha256(letra.encode()).hexdigest(),
                   "eventos":[[10000,0],[32000,2],[53000,1],[74000,2]]}}
    tiempos, bloques = secuencia(marcas,8,letra,partes(letra))
    assert tiempos == [10000,32000,53000,74000]
    assert [b[1] for b in bloques] == ["Inicio","Respuesta","Final","Respuesta"]
    assert not secuencia(marcas,8,"Otra letra",partes("Otra letra"))[0]


def test_manual_y_negro(aplicacion,tmp_path):
    from app import Consola
    c = Consola(tmp_path/"programa.json")
    c.show()
    c.modo.setCurrentIndex(2)
    h=c.himnos
    h.catalogo.guardar(1,"Inicio\n\nFinal","")
    h.buscar.setText("001")
    c.enviar()
    s=c.seguimiento
    h.marcas=[2000,5000]
    s.numero=1
    s.marcas=h.marcas
    s.textos=[h.texto(i) for i in range(3)]
    s.activo=True
    s.tick(1999)
    assert c.salida.text() == "HIMNO 001\n\nCanto 001"
    s.tick(2000)
    assert c.salida.text() == "Inicio"
    c.negro.click()
    s.ajuste.setValue(1)
    s.tick(4000)
    assert not c.salida.text()
    c.negro.click()
    assert c.salida.text().endswith("Final")
    s.manual(-1)
    assert not s.activo and c.salida.text().endswith("Inicio")
    s.manual(-1)
    assert c.salida.text().startswith("HIMNO 001")
    s.manual(1)
    assert c.salida.text() == "Inicio"
    c.close()
