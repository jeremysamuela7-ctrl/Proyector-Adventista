# Licencias y créditos · Proyector Adventista

El código original de Proyector Adventista, incluidos los lanzadores y scripts propios, se distribuye bajo [GNU GPL versión 3 exclusivamente](../LICENSE), SPDX GPL-3.0-only. Puedes usarlo, estudiarlo, modificarlo y redistribuirlo conforme a esa licencia. Se entrega sin garantía. El proyecto ofrece su edición oficial gratuitamente. No se transfieren derechos sobre marcas, Biblias, letras, grabaciones ni contenidos del usuario.

## Windows x64 · candidata local 0.16.0b3

El instalador y la versión portable incluyen los textos y el código propio. La compilación genera también un ZIP de fuentes con los scripts de construcción. Conserva estos archivos juntos. La descarga inicial usa [versiones y huellas fijas](../scripts/windows/dependencias.lock). Windows aporta .NET Framework y Windows Script Host. No se instala Python en el sistema.

- CPython 3.13.17 embebido, [licencia y avisos de Python](../LICENSES/Python). La configuración python313._pth restringe la búsqueda al motor local.
- PySide6, Shiboken y Qt 6.12.1, The Qt Company y colaboradores. Se conservan bibliotecas dinámicas sustituibles. Consulta [LGPL v3](../LICENSES/LGPL-3.0) junto con [GPL v3](../LICENSE), los metadatos de cada paquete y las [atribuciones de Qt](https://doc.qt.io/qt-6/licenses-used-in-qt.html). Se permite sustituir las bibliotecas compatibles y depurar sus modificaciones. El filtro de Inicio.cs conserva Core, Gui, Widgets, Network, Multimedia, SVG, DLL auxiliares y complementos para Windows, imágenes y reproducción. El filtro reduce el contenido instalado después de la descarga. El desarrollo usa también QtTest.
- Reproducción con Qt Multimedia y FFmpeg, autores del proyecto FFmpeg. Las cinco DLL consultadas declaran [LGPL v2.1 o posterior](../LICENSES/LGPL-2.1). Consulta las [atribuciones de Qt Multimedia](https://doc.qt.io/qt-6/qtmultimedia-attribution-ffmpeg.html).

## Evidencias de origen · revisión local R3-F1


Se contrastaron los módulos base, multimedia, formatos de imagen, SVG y Qt para Python con los archivos oficiales de la versión 6.12.1 y sus huellas SHA-256. Consulta [atribuciones recopiladas](../LICENSES/Qt-atribuciones). El inventario incluye también plataformas opcionales y no demuestra que todos los componentes estén vinculados.

El código de construcción de Qt se consultó en la revisión 88bc9efbe213208113439d7cb3e119469784f363. Las huellas de [FFmpeg 9.0.2](https://ffmpeg.org/releases/ffmpeg-9.0.2.tar.gz) y [zlib 1.3.1](https://zlib.net/fossils/zlib-1.3.1.tar.gz) coinciden con las registradas en los [scripts de Windows](https://github.com/qt/qt5/tree/88bc9efbe213208113439d7cb3e119469784f363/coin/provisioning/common/windows). Consulta [licencias de FFmpeg](../LICENSES/ffmpeg-9.0.2.tar.xz-LICENSE.md) y [zlib](../LICENSES/zlib-1.3.1.tar.gz-LICENSE).


## Antes de compartir una carpeta con el motor ya instalado

El motor puede incluir archivos del usuario y componentes de terceros. Sigue pendiente comprobar las atribuciones transitivas y el acceso al código fuente correspondiente exacto con opciones, parches y scripts para cada binario redistribuido. Los enlaces generales y los hashes de descarga por sí solos no satisfacen esa revisión.

## Inventario del entorno de desarrollo y antecedentes

## Componentes de ejecución revisados

| Componente | Función y licencia observada | Qué revisar al empaquetar |
|---|---|---|
| CPython 3.13.18 | Intérprete. [PSF License Version 2 y licencias incorporadas](https://docs.python.org/3.13/license.html). | Conservar el archivo de licencia y los avisos de la distribución de Python usada. Documentar cambios si los hubiera. |
| SQLite | Motor usado con el módulo sqlite3. El proyecto declara su [código de dominio público](https://www.sqlite.org/copyright.html). | Los datos cargados en SQLite tienen titularidad independiente. |
| PySide6-Essentials, PySide6-Addons y shiboken6 6.12.1 | Los metadatos de estos paquetes indican LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only. La aplicación importa QtCore, QtGui, QtWidgets y QtMultimedia. | Verificar los archivos Qt seleccionados y sus licencias individuales. Algunas bibliotecas de Qt tienen opciones distintas. Consultar las [obligaciones de Qt](https://www.qt.io/development/open-source-lgpl-obligations), [atribuciones de Qt](https://doc.qt.io/qt-6/licenses-used-in-qt.html) y [Qt para Python](https://doc.qt.io/qtforpython-6/licenses.html). |

## FFmpeg compartido de Qt Multimedia

Consulta el [inventario de cinco DLL](../LICENSES/FFmpeg-procedencia.md). Las vistas previas utilizan Qt para imágenes, video y audio sin invocar un proceso de conversión independiente.


**Reproducción con Qt Multimedia.** En las DLL instaladas, las funciones de identificación de licencia de avcodec-63, avformat-63, avutil-61, swresample-7 y swscale-10 declararon LGPL-2.1-or-later. La configuración consultada en avcodec indica compilación compartida. Consultar las [atribuciones de FFmpeg en Qt](https://doc.qt.io/qt-6/qtmultimedia-attribution-ffmpeg.html) y la [guía oficial de FFmpeg](https://ffmpeg.org/legal.html), que incluyen condiciones de otros componentes. Los formatos de vídeo pueden estar sujetos a patentes según el uso y el territorio, como señala [Qt Multimedia](https://doc.qt.io/qt-6/qtmultimedia-index.html).


## Pruebas y herramientas

El grupo de desarrollo revisado usa pytest 9.2.0, pluggy 1.7.0 e iniconfig 2.3.1 bajo MIT, colorama 0.4.6 bajo BSD-3-Clause, Pygments 2.21.0 bajo BSD-2-Clause y packaging 26.4 bajo Apache-2.0 OR BSD-2-Clause. Se verificaron los metadatos y la licencia instalada de colorama. Las pruebas también importan QtTest. Evitar que estas herramientas de desarrollo se copien a la aplicación final por defecto.

## Fuentes, imágenes y recursos de culto

- La interfaz solicita Segoe UI por su nombre y permite elegir fuentes instaladas. Los iconos estándar se obtienen del estilo de Qt. Las [reglas de Microsoft](https://learn.microsoft.com/en-us/typography/fonts/font-faq) distinguen el uso de fuentes del sistema y la redistribución de sus archivos. Excluir archivos de tipografías y revisar por separado cualquier icono que se añada al instalador.
- Las capturas para documentación deben usar datos de demostración sin títulos de ventanas personales, rutas privadas, imágenes de terceros ni letras de canciones.
- Cada usuario debe contar con las autorizaciones correspondientes para sus traducciones bíblicas, catálogos, letras, marcas temporales, grabaciones, fotografías y vídeos. Mantener estos materiales fuera del repositorio y de los paquetes. La posibilidad de leer un formato local no otorga derechos sobre su contenido.

## Antes de distribuir un ejecutable

1. Construir en un entorno limpio, sin bibliotecas ni archivos personales. Inventariar cada ejecutable, DLL, complemento, recurso y redistribuible de Windows por versión, procedencia y hash. Verificar también los avisos de los componentes incluidos por herramientas de compilación e instalación.
2. Si se utiliza la opción LGPL para Qt, mantener las bibliotecas compartidas sustituibles, respetar las condiciones de modificación y depuración, proporcionar avisos visibles y textos aplicables, y habilitar el acceso al código fuente correspondiente incluidas modificaciones. Comprobar que el instalador preserve esas posibilidades. Excluir bibliotecas incompatibles o sin procedencia verificada.
3. Preparar las licencias y las fuentes de las bibliotecas compartidas de FFmpeg según los archivos realmente entregados. Conservar instrucciones reproducibles para obtenerlas. Validar los enlaces desde otra computadora.
4. Revisar el paquete final en una instalación limpia. Verificar que no incluya credenciales, bases de datos, registros, capturas privadas ni contenido ajeno. Recalcular el inventario y las sumas tras cualquier cambio.

Para una primera prueba en Windows x64, [PyInstaller en carpeta](https://pyinstaller.org/en/stable/operating-mode.html) facilita inspeccionar archivos y probar la sustitución de DLL. El modo de archivo único extrae recursos temporales y complica esa inspección. La [excepción de PyInstaller](https://pyinstaller.org/en/stable/license.html) conserva las obligaciones de cada dependencia. Una alternativa es [pyside6-deploy con Nuitka en modo standalone](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-deploy.html). Requiere revisar el entorno de compilación y los complementos incluidos. Esta comparación es documental y no certifica un instalador.
