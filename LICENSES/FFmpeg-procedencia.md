# FFmpeg en Proyector Adventista · Beta 3 R3 para Windows x64

El programa usa código del proyecto [FFmpeg](https://ffmpeg.org/). Los derechos pertenecen a sus autores y a los de las bibliotecas incorporadas. La GPL-3.0-only del código del Proyector no sustituye las condiciones de esos componentes.

## Qué recibe el usuario

Los lanzadores descargan los paquetes desde los sitios originales durante la preparación inicial. En [dependencias.lock](../scripts/windows/dependencias.lock) se registran URL y SHA-256 de los paquetes de descarga. Las huellas siguientes son de archivos extraídos, comprobados tanto en la instalación aislada como en la portable inicializada. Una carpeta con el motor preparado ya contiene binarios de terceros y puede incluir datos privados. No usarla como paquete público.

## Reproducción mediante Qt Multimedia

PySide6 6.12.1 proporciona bibliotecas compartidas. Las cinco funciones de licencia consultadas declaran LGPL 2.1 o posterior. Los números de versión de las DLL corresponden a sus API, no a la versión general de FFmpeg. Se verificaron las opciones de enlace compartido sin habilitar GPL. Se preserva la posibilidad de sustituir bibliotecas compatibles. Véanse [LGPL 2.1](LGPL-2.1), [avisos de FFmpeg](ffmpeg-9.0.2.tar.xz-LICENSE.md), [zlib](zlib-1.3.1.tar.gz-LICENSE) y [atribuciones de Qt](Qt-atribuciones).

| Biblioteca | Versión | SHA-256 |
|---|---|---|
| avcodec-63.dll | 63.1.102 | cb98da8cfb48a024ab9ecb3345357687fd8075cb2f1d94ea8e9bdd8c8e321990 |
| avformat-63.dll | 63.1.102 | 0c543c985e37cb9551cdfb9074762ae036c17127771675e433cb6fea54b815e2 |
| avutil-61.dll | 61.1.102 | 88186deb35a4e019af148ab2aaabe90ebf2050f2527ac6c02f621a38427f8be9 |
| swresample-7.dll | 7.1.102 | 06c092e757b2b2e8615563c408da765ae9a35f24d2424134a58be66d429f6371 |
| swscale-10.dll | 10.1.102 | 73fac94967c613be01f43a6d82676c629e4a81b975314790c882ca2f61481c24 |

Las fuentes [FFmpeg 9.0.2](https://ffmpeg.org/releases/ffmpeg-9.0.2.tar.gz) y [zlib 1.3.1](https://zlib.net/fossils/zlib-1.3.1.tar.gz) coinciden con las huellas de los scripts de [Qt para Windows](https://github.com/qt/qt5/tree/88bc9efbe213208113439d7cb3e119469784f363/coin/provisioning/common/windows). Consultar install-ffmpeg-common.ps1, install-ffmpeg-msvc.ps1, zlib.ps1 y ../shared/ffmpeg_config_options.txt. No se realizó una reconstrucción binaria independiente.

## Uso en las miniaturas

El lector de imágenes es QImageReader. Para obtener fotogramas y muestras de audio se usan QMediaPlayer, QVideoSink y QAudioDecoder. QPainter dibuja la onda. El programa no descarga ni invoca un ejecutable externo de FFmpeg. La lista anterior corresponde a las bibliotecas de Qt Multimedia y su complemento ffmpegmediaplugin.dll.

## Verificación de la instalación

Desde la carpeta del motor en PowerShell se pueden consultar las huellas de las cinco DLL.

~~~powershell
Get-FileHash -Algorithm SHA256 -Path ./PySide6/av*.dll, ./PySide6/sw*.dll
~~~

Comparar cada biblioteca con la tabla, comprobar las funciones de versión, licencia y configuración y repetir la revisión si se cambia de plataforma, paquete o proveedor. Conservar los avisos y el acceso al código correspondiente al redistribuir binarios. Consultar la [guía de FFmpeg](https://ffmpeg.org/legal.html).
