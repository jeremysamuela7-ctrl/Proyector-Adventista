"""Genera dos lanzadores para Windows x64 con los recursos propios incluidos."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
import os
import sys
import subprocess
import tempfile

base = Path(__file__).resolve().parent
raiz = base.parents[1]
destino = Path(sys.argv[1]).resolve()

csc = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
instalador = destino / "Proyector-Adventista-Setup-x64.exe"
portable = destino / "Proyector-Adventista-Portable-x64.zip"
fuentes = destino / "Proyector-Adventista-0.16.0b3-fuentes.zip"
avisos = [raiz/"LICENSE", *[raiz/"LICENSES"/n for n in (
    "FFmpeg-procedencia.md",
    "LGPL-2.1",
    "LGPL-3.0",
    "Python",
    "Qt-atribuciones",
    "ffmpeg-9.0.2.tar.xz-LICENSE.md",
    "zlib-1.3.1.tar.gz-LICENSE",
)], raiz/"docs/THIRD_PARTY.md"]
codigo = [raiz/"app.py", *sorted((raiz/"core").rglob("*.py")), *sorted((raiz/"interfaz").rglob("*.py"))]
recursos = avisos + [base/n for n in ("Inicio.cs", "compilar.py", "dependencias.lock")]
recursos += [raiz/n for n in ("docs/RELEASE.md", "requirements.txt", "pyproject.toml", "uv.lock")]
manual = [raiz/"docs/manual"/n for n in (
    "Culto-de-ensayo.culto",
    "Manual-Proyector-Adventista-R3.pdf",
    "README.md",
    "img/ajustes.png",
    "img/biblia.png",
    "img/captura.png",
    "img/diseno.png",
    "img/himnario.png",
    "img/multimedia.png",
    "img/programa.png",
    "img/salida.png",
)]
documentos = [raiz/n for n in (
    "README.md",
    "README.en.md",
    "CHANGELOG.md",
    "ROADMAP.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "docs/DATOS.md",
    "docs/screenshots/README.md",
    "docs/screenshots/biblia.png",
    "docs/screenshots/captura.png",
    "docs/screenshots/himnario.png",
    "docs/screenshots/multimedia.png",
    "docs/screenshots/portada.png",
    "docs/screenshots/programa.png",
    "docs/screenshots/recorrido.gif",
)]
icono = raiz / "recursos/proyector.ico"
recursos += [icono, raiz / "recursos/proyector.svg"]
recursos += manual
faltantes = [str(p.relative_to(raiz)) for p in recursos + documentos if not p.is_file() or not p.stat().st_size]
if faltantes:
    raise SystemExit("Faltan archivos obligatorios: " + ", ".join(faltantes))
destino.mkdir(parents=True, exist_ok=False)
with ZipFile(fuentes, "x", ZIP_DEFLATED) as z:
    for ruta in codigo + recursos + documentos + sorted((raiz/"pruebas").glob("*.py")) + [raiz/"scripts/instalar.py"]:
        z.write(ruta, ruta.relative_to(raiz))
with tempfile.TemporaryDirectory() as tmp:
    app = Path(tmp) / "app.zip"
    with ZipFile(app, "w", ZIP_DEFLATED) as z:
        for ruta in codigo + recursos:
            z.write(ruta, ruta.relative_to(raiz))
    exe = Path(tmp)/"ProyectorAdventista.exe"
    for salida, modo in [(instalador,"SETUP"), (exe,"PORTABLE")]:
        subprocess.run([csc,"/nologo","/codepage:65001","/platform:x64","/target:winexe",
            "/win32icon:"+str(icono), "/r:System.Drawing.dll", "/optimize+", "/r:System.IO.Compression.dll","/r:System.IO.Compression.FileSystem.dll",
            "/define:"+modo, "/out:"+str(salida), "/resource:"+str(app)+",app",
            "/resource:dependencias.lock,lista","Inicio.cs"],cwd=base,check=True)
    with ZipFile(portable,"w",ZIP_DEFLATED) as z:
        z.write(exe,exe.name)
        for ruta in avisos + manual:
            z.write(ruta, ruta.relative_to(raiz))
        z.writestr("LEEME.txt", "Extrae todo en una carpeta corta y propia. Abre ProyectorAdventista.exe con internet la primera vez.\r\nPulsa F1 en la consola para consultar el manual sin conexión.\r\nDespués conserva la carpeta completa, incluidos Motor y Datos. No compartas tus datos personales.\r\n")
for paquete, obligatorios in ((fuentes, recursos + documentos + codigo), (portable, avisos + manual)):
    with ZipFile(paquete) as z:
        if z.testzip():
            raise SystemExit(f"Paquete dañado: {paquete.name}")
        for ruta in obligatorios:
            nombre = ruta.relative_to(raiz).as_posix()
            if z.read(nombre) != ruta.read_bytes():
                raise SystemExit(f"Contenido incorrecto en {paquete.name}: {nombre}")
(destino/"SHA256SUMS.txt").write_text("".join(
    hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n"
    for p in (instalador, portable, fuentes)), encoding="ascii")
