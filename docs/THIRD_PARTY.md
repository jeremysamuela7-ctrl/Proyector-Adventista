# Dependencias, recursos y distribución

## Alcance de la revisión

Se revisaron las importaciones de Python, los paquetes instalados en Windows x64 y los componentes multimedia indicados a continuación. Las versiones corresponden al entorno observado. Cualquier cambio de plataforma, paquete o perfil de compilación exige volver a comprobar los archivos efectivamente entregados.

El repositorio de fuentes declara dependencias en [pyproject.toml](../pyproject.toml), [uv.lock](../uv.lock) y [requirements.txt](../requirements.txt). El usuario las descarga durante la instalación. Distribuir un instalador, una carpeta portable o un archivo de paquetes de Python añade obligaciones de redistribución.

La licencia del código propio sigue pendiente de aprobación. Este inventario documenta dependencias y criterios de revisión. Un paquete binario necesita además los textos completos, avisos y fuentes que correspondan a su contenido.

## Componentes de ejecución revisados

| Componente | Función y licencia observada | Qué revisar al empaquetar |
|---|---|---|
| CPython 3.13.18 | Intérprete. [PSF License Version 2 y licencias incorporadas](https://docs.python.org/3.13/license.html). | Conservar el archivo de licencia y los avisos de la distribución de Python usada. Documentar cambios si los hubiera. |
| SQLite | Motor usado con el módulo sqlite3. El proyecto declara su [código de dominio público](https://www.sqlite.org/copyright.html). | Los datos cargados en SQLite tienen titularidad independiente. |
| PySide6-Essentials, PySide6-Addons y shiboken6 6.12.1 | Los metadatos de estos paquetes indican LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only. La aplicación importa QtCore, QtGui, QtWidgets y QtMultimedia. | Verificar los archivos Qt seleccionados y sus licencias individuales. Algunas bibliotecas de Qt tienen opciones distintas. Consultar las [obligaciones de Qt](https://www.qt.io/development/open-source-lgpl-obligations), [atribuciones de Qt](https://doc.qt.io/qt-6/licenses-used-in-qt.html) y [Qt para Python](https://doc.qt.io/qtforpython-6/licenses.html). |
| imageio-ffmpeg 0.8.2 | Localización de la herramienta de miniaturas. La biblioteca Python utiliza [BSD-2-Clause](https://github.com/imageio/imageio-ffmpeg/blob/main/LICENSE). | Conservar el copyright, las condiciones y la exclusión de garantías al redistribuir la biblioteca. Revisar por separado el ejecutable que trae el paquete. |

## Dos distribuciones diferentes de FFmpeg

**Miniaturas de la biblioteca.** En el entorno Windows revisado, la herramienta externa seleccionada por imageio-ffmpeg fue `ffmpeg-win-x86_64-v9.0.2.exe`. La opción `-L` declara GPL-3.0-or-later. La salida de `-version` muestra `--enable-gpl`, `--enable-version3` y `--enable-static`, además de bibliotecas como x264 y x265. La aplicación ejecuta esta herramienta como proceso independiente. Su distribución exige revisar la [GPLv3, en particular la sección 6](https://choosealicense.com/licenses/gpl-3.0/), incluir la licencia y ofrecer el código fuente correspondiente completo mediante una modalidad válida. Deben cubrirse también componentes incorporados, cambios y archivos necesarios para la compilación. Un enlace genérico al proyecto FFmpeg resulta insuficiente para identificar esa compilación.

**Reproducción con Qt Multimedia.** En las DLL instaladas, las funciones de identificación de licencia de avcodec-63, avformat-63, avutil-61, swresample-7 y swscale-10 declararon LGPL-2.1-or-later. La configuración consultada en avcodec indica compilación compartida. Consultar las [atribuciones de FFmpeg en Qt](https://doc.qt.io/qt-6/qtmultimedia-attribution-ffmpeg.html) y la [guía oficial de FFmpeg](https://ffmpeg.org/legal.html), que incluyen condiciones de otros componentes. Los formatos de vídeo pueden estar sujetos a patentes según el uso y el territorio, como señala [Qt Multimedia](https://doc.qt.io/qt-6/qtmultimedia-index.html).

Al verificar otro entorno, identificar el ejecutable real antes de ejecutarlo. La variable `IMAGEIO_FFMPEG_EXE` puede modificar la selección. Revisar igualmente las DLL, complementos y códecs que se copien al destino, aunque sus nombres sean similares.

## Pruebas y herramientas

El grupo de desarrollo revisado usa pytest 9.2.0, pluggy 1.7.0 e iniconfig 2.3.1 bajo MIT, colorama 0.4.6 bajo BSD-3-Clause, Pygments 2.21.0 bajo BSD-2-Clause y packaging 26.4 bajo Apache-2.0 OR BSD-2-Clause. Se verificaron los metadatos y la licencia instalada de colorama. Las pruebas también importan QtTest. Evitar que estas herramientas de desarrollo se copien a la aplicación final por defecto.

## Fuentes, imágenes y recursos de culto

- La interfaz solicita Segoe UI por su nombre y permite elegir fuentes instaladas. Los iconos estándar se obtienen del estilo de Qt. Las [reglas de Microsoft](https://learn.microsoft.com/en-us/typography/fonts/font-faq) distinguen el uso de fuentes del sistema y la redistribución de sus archivos. Excluir archivos de tipografías y revisar por separado cualquier icono que se añada al instalador.
- Las capturas para documentación deben usar datos de demostración sin títulos de ventanas personales, rutas privadas, imágenes de terceros ni letras de canciones.
- Cada usuario debe contar con las autorizaciones correspondientes para sus traducciones bíblicas, catálogos, letras, marcas temporales, grabaciones, fotografías y vídeos. Mantener estos materiales fuera del repositorio y de los paquetes. La posibilidad de leer un formato local no otorga derechos sobre su contenido.

## Antes de distribuir un ejecutable

1. Construir en un entorno limpio, sin bibliotecas ni archivos personales. Inventariar cada ejecutable, DLL, complemento, recurso y redistribuible de Windows por versión, procedencia y hash. Verificar también los avisos de los componentes incluidos por herramientas de compilación e instalación.
2. Si se utiliza la opción LGPL para Qt, mantener las bibliotecas compartidas sustituibles, respetar las condiciones de modificación y depuración, proporcionar avisos visibles y textos aplicables, y habilitar el acceso al código fuente correspondiente incluidas modificaciones. Comprobar que el instalador preserve esas posibilidades. Excluir bibliotecas incompatibles o sin procedencia verificada.
3. Preparar las licencias y las fuentes de ambas variantes de FFmpeg según los archivos realmente entregados. Conservar instrucciones reproducibles para obtenerlas. Validar los enlaces desde otra computadora.
4. Revisar el paquete final en una instalación limpia. Verificar que no incluya credenciales, bases de datos, registros, capturas privadas ni contenido ajeno. Recalcular el inventario y las sumas tras cualquier cambio.

Para una primera prueba en Windows x64, [PyInstaller en carpeta](https://pyinstaller.org/en/stable/operating-mode.html) facilita inspeccionar archivos y probar la sustitución de DLL. El modo de archivo único extrae recursos temporales y complica esa inspección. La [excepción de PyInstaller](https://pyinstaller.org/en/stable/license.html) conserva las obligaciones de cada dependencia. Una alternativa es [pyside6-deploy con Nuitka en modo standalone](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-deploy.html). Requiere revisar el entorno de compilación y los complementos incluidos. Esta comparación es documental y no certifica un instalador.
