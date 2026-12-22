<p align="center"><img src="recursos/proyector.svg" width="88" alt=""></p>
<h1 align="center">Proyector Adventista</h1>
<p align="center">Prepara el siguiente himno, versículo o video mientras la congregación sigue viendo la bienvenida.</p>

<p align="center"><a href="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases"><img src="https://img.shields.io/github/v/release/jeremysamuela7-ctrl/Proyector-Adventista?include_prereleases&amp;label=Beta" alt="Beta"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--only-087e76" alt="GPL-3.0-only"></a> <a href="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/actions/workflows/windows.yml"><img src="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/actions/workflows/windows.yml/badge.svg?branch=main" alt="Windows CI"></a> <a href="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases"><img src="https://img.shields.io/github/downloads/jeremysamuela7-ctrl/Proyector-Adventista/total" alt="Descargas de archivos"></a></p>

<p align="center"><a href="README.en.md">English</a> &nbsp; · &nbsp; <a href="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/tag/v0.16.0-beta.3">Notas de la Beta 3</a> &nbsp; · &nbsp; <a href="docs/manual/README.md">Manual en línea</a></p>

## Descargar la Beta 3 · Windows x64 · R3-F4

| Descarga | Cómo empezar |
| --- | --- |
| **[Instalador para Windows (.exe)](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Proyector-Adventista-Setup-x64.exe)** | Ejecuta el instalador para usar el proyector en tu cuenta de Windows. |
| **[Versión portable (.zip)](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Proyector-Adventista-Portable-x64.zip)** | Extrae todo en una carpeta nueva y abre `ProyectorAdventista.exe`. Conserva la carpeta completa. |
| **[Manual de usuario (.pdf)](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Manual-Proyector-Adventista-R3.pdf)** | Consulta las capturas, los atajos y un culto de ejemplo. Dentro del programa, pulsa **F1** para abrir la ayuda sin conexión. |

No necesitas instalar Python. La primera preparación requiere internet para descargar unos 140 MB y 1 GB de espacio libre. Los dos lanzadores están sin firma digital. [Consultar sumas SHA-256](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/SHA256SUMS.txt) · [Descargar código fuente](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Proyector-Adventista-0.16.0b3-fuentes.zip)

> Esta versión preliminar está pensada para ensayos. La Biblia DEMO contiene frases de prueba y el Himnario comienza con espacios vacíos. Cada iglesia debe aportar sus propios textos, letras y grabaciones autorizados.

## Del programa del culto a la pantalla

![Programa del culto con la oración preparada y la bienvenida en pantalla](docs/manual/img/programa.png)

En esta captura, la oración inicial ya está preparada en el centro. El monitor de la derecha confirma que la congregación todavía ve la bienvenida. En **Ajustes** puedes colocar la barra arriba, abajo o a la izquierda.

<details>
<summary>Ver los cinco módulos en 15 segundos (GIF)</summary>

![Programa, Biblia, Himnario, Multimedia, Captura](docs/screenshots/recorrido.gif)

</details>

| Biblia · Vista previa por versículo | Himnario · Estrofas y reproducción |
| --- | --- |
| [![Versículo de demostración listo para proyectar](docs/manual/img/biblia.png)](docs/manual/img/biblia.png) | [![Himno de ensayo y controles de la pista](docs/manual/img/himnario.png)](docs/manual/img/himnario.png) |
| **Multimedia** · Archivos locales | **Captura** · Vista previa |
| [![Biblioteca multimedia](docs/manual/img/multimedia.png)](docs/manual/img/multimedia.png) | [![Selección de una ventana](docs/manual/img/captura.png)](docs/manual/img/captura.png) |

[Ver todas las capturas](docs/screenshots/README.md) · [Abrir el culto de ensayo](docs/manual/Culto-de-ensayo.culto)

## Primer ensayo

1. Selecciona **Ensayo en ventana** antes de proyectar. Si conectaste una única pantalla externa, el programa puede seleccionarla automáticamente. Verifica el destino antes de pulsar Proyectar.
2. En **Programa**, selecciona Bienvenida y pulsa Proyectar. Elige Oración. El monitor debe seguir mostrando la bienvenida hasta el siguiente envío.
3. En **Biblia**, busca Juan 3:16-20. Comprueba la etiqueta DEMO. Envía el primer versículo con Ctrl+Enter. Av Pág avanza en directo si el origen y la selección coinciden. Alt+flechas solo prepara. Elige pasaje completo o un versículo antes de agregarlo.
4. En **Himnario**, selecciona una posición y abre Letra y pista. Añade un texto propio y un audio local. Proyecta la portada antes de avanzar. La sincronización requiere marcas válidas para esa letra. Sin ellas, usa el avance manual.
5. En **Multimedia**, añade archivos o una carpeta, filtra y elige lista o cuadrícula. La selección prepara el contenido. Los botones Proyectar o Reproducir lo envían.
6. Guarda con Ctrl+S. Un archivo .culto puede contener texto, estilos y rutas locales. Conserva aparte los archivos referenciados. No compartas un culto real en un reporte de error.

## Preguntas frecuentes

<details>
<summary>¿Puedo ensayar sin conectar la televisión?</summary>

Sí. Selecciona **Ensayo en ventana** y confirma el destino antes de proyectar.

</details>

<details>
<summary>¿Cómo recupero un video si se desconecta el HDMI?</summary>

Al perder la pantalla, la consola guarda el tiempo del video durante la sesión. Cuando vuelva la pantalla, confirma el destino y elige **Continuar**, **Reproducir desde el inicio** o **Cancelar**. [Detalles y límites](docs/RELEASE.md).

</details>

<details>
<summary>¿Cómo cambio de lugar la barra de navegación?</summary>

En **Ajustes**, elige **Arriba**, **Abajo** o **Izquierda** y pulsa **Guardar**. La posición se recuerda por perfil.

</details>

## Uso con una segunda pantalla

Pulsa Windows + P y elige **Extender**. Confirma el nombre de la pantalla en la consola. Una salida duplicada por Windows puede revelar el escritorio. F7 muestra la imagen de espera configurada, F8 activa negro o restaura, F9 congela o reanuda y F6 detiene el audio o video. La congelación y el negro no silencian el audio. Cerrar la salida puede mostrar el escritorio del sistema.

En **Captura** selecciona una ventana, inspecciona su vista previa y pulsa Proyectar ventana. Dentro de la ventana también se comparten pestañas, mensajes y avisos visibles. Amplía la vista y haz clic para pasar a la aplicación original. Si está vinculada en directo, se congela primero. Regresa con Alt+Tab y sal de la vista ampliada con Esc. Revisa la imagen antes de reanudar. El atajo global depende de su disponibilidad en Windows.

**Ajustes** conserva la posición de la barra y las proporciones de los paneles por perfil. Las preferencias, los recursos opcionales y los borradores se guardan en el perfil local de la beta. Consulta [Datos y formatos](docs/DATOS.md).

## Límites y estado

- El diseño del texto se calcula en 1920 × 1080. Al proyectar en una salida de al menos 3840 × 2160 píxeles físicos, las letras se dibujan en 4K. Falta verificar la nitidez en una televisión real.
- Los códecs, las ventanas protegidas, las aplicaciones elevadas y el escalado de Windows pueden afectar el resultado. No se garantiza capturar todas las aplicaciones.
- Queda por validar la recuperación del punto de reproducción al reconectar físicamente el HDMI, un culto continuo de 90 minutos y la instalación en otra PC. Ensaya antes de usar la beta en público.
- La interfaz está en español. La versión inglesa corresponde a la documentación.

## Colabora con el proyecto

Al informar de un problema, incluye la versión de Windows, el número de pantallas y los pasos para repetirlo. Usa datos de ensayo.

[Reportar un error](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/issues/new?template=error.md) · [Proponer una mejora](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/issues/new?template=funcion.md) · [Guía para contribuir](CONTRIBUTING.md) · [Próximos pasos](ROADMAP.md)

Proyector Adventista nació en la mesa de sonido de una iglesia. Cuando una sola persona lleva el audio y la proyección, necesita saber de un vistazo qué viene después y qué está viendo la congregación.

## Instalación desde el código

Se necesita Windows x64 con Python 3.13 de 64 bits y acceso a internet para la primera instalación. Abre PowerShell en la raíz del código y ejecuta estos comandos. No hace falta activar el entorno ni cambiar la política de ejecución.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe app.py
~~~

Para iniciar sin consola en las siguientes ocasiones, usa el mismo comando con pythonw.exe. Alternativamente, con uv instalado, ejecuta `uv sync --frozen` y `uv run --frozen python app.py`.

## Licencia y avisos

El código original y los lanzadores se ofrecen gratuitamente bajo [GNU GPL versión 3 exclusivamente](LICENSE), sin garantía. Las dependencias y los materiales de culto conservan sus propios derechos. Consulta [los avisos](docs/THIRD_PARTY.md) y **Ajustes → Licencias y créditos**.

[Notas de la beta](docs/RELEASE.md) · [Seguridad](SECURITY.md) · [Dependencias y licencias](docs/THIRD_PARTY.md)
