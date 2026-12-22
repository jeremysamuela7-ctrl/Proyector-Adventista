# Proyector Adventista · Beta 3 R3-F4

Candidata para Windows x64 · 0.16.0b3 · etiqueta propuesta `v0.16.0-beta.3`

Esta beta está destinada a ensayos. Incluye el manual sin conexión con **F1**, un culto de 18 actividades, vistas previas multimedia con Qt y avisos de terceros en **Ajustes → Licencias y créditos**. No contiene traducciones bíblicas comerciales, letras ni pistas del himnario.

## Navegación

Abre **Ajustes → Posición de la barra de navegación** y elige **Arriba**, **Abajo** o **Izquierda**. Pulsa Guardar. Cada perfil conserva su posición. Los ajustes anteriores siguen siendo válidos.

## Qué descargar

| Archivo | Uso |
| --- | --- |
| Proyector-Adventista-Setup-x64.exe | Instalación por usuario y acceso directo. |
| Proyector-Adventista-Portable-x64.zip | Prueba aislada. Extrae todo en una carpeta nueva con escritura y ejecuta ProyectorAdventista.exe. |
| Proyector-Adventista-0.16.0b3-fuentes.zip | Fuentes, pruebas, manual y herramientas para reconstruir los lanzadores. |
| SHA256SUMS.txt | Huellas de los tres archivos anteriores. |

Los lanzadores **no tienen firma digital**. Comprueba el origen y compara la huella con la línea correspondiente de SHA256SUMS.txt de la misma compilación. Si difiere, no abras el archivo. La suma verifica integridad y por sí sola no acredita la identidad del autor.

~~~powershell
Get-FileHash .\Proyector-Adventista-Setup-x64.exe -Algorithm SHA256
Get-FileHash .\Proyector-Adventista-Portable-x64.zip -Algorithm SHA256
~~~

## Instalación y datos

La primera preparación requiere internet, unos 140 MB de descarga y 1 GB libre. Se comprueban cuatro descargas mediante [huellas fijas](../scripts/windows/dependencias.lock). No hace falta instalar Python por separado. Después puedes trabajar sin conexión con contenido local.

El instalador usa `%LOCALAPPDATA%\Programs\ProyectorAdventistaBeta\0.16.0b3-r3-f4` y comparte el perfil beta de Windows. Si ya existe esa misma revisión, ofrece abrirla y no sustituye el motor. Para probar una recompilación usa una portable en una carpeta nueva. Para sustituir una instalación de ensayo, cierra la aplicación y conserva una copia del perfil y de la carpeta anterior fuera de la ruta de instalación antes de volver a ejecutar el instalador. No abras dos revisiones a la vez.

La portable conserva el perfil en Datos, junto al motor. Conserva toda la carpeta para uso personal. Para compartir, usa únicamente el ZIP original sin inicializar. Consulta [datos locales](DATOS.md) y [avisos de terceros](THIRD_PARTY.md).

## Si se desconecta el HDMI durante un video

La salida se cierra y el video se detiene. Mantén abierta la consola y reconecta la TV en modo Extender. Comprueba la pantalla indicada en el diálogo. Si hay varias, elige el destino. **Continuar** abre la salida y reproduce desde el tiempo guardado. **Reproducir desde el inicio** vuelve a cero. **Cancelar** o Esc descarta el punto y mantiene la salida cerrada.

La posición se guarda solo en esta sesión, también si el video estaba pausado. Al elegir continuar se inicia la reproducción. El archivo debe seguir en su ubicación. Si no permite saltar a otro punto, utiliza el inicio. F6, abrir otra salida o iniciar otro medio cancela la recuperación. Faltan pruebas con una desconexión física de esta revisión.

## Comprobación antes del culto

1. Abre F1, guarda el ejemplo, cierra con Esc y ábrelo con Ctrl+O. Elige Ensayo en ventana.
2. Proyecta la bienvenida. Prepara la actividad siguiente y verifica que la salida se mantiene. F9 congela la imagen y F8 alterna negro. El audio puede continuar. F6 detiene la reproducción.
3. En Windows usa Extender y revisa el destino antes de enviar contenido. Cerrar la salida puede mostrar el escritorio.

En la LG de prueba a 3840 × 2160 y escala 300 % se verificaron la salida de Windows, la captura de Brave y PowerPoint y la congelación. La salida externa recupera su posición si la barra de tareas se superpone. La comprobación es periódica y pueden aparecer superposiciones transitorias. Quedan pendientes la inspección visual del panel físico, desconexión y reconexión de HDMI, una sesión de 90 minutos y otra PC.

## Reconstrucción local

Desde las fuentes en Windows x64 con Python 3.13 y el compilador de .NET Framework, usa un destino que todavía no exista. Para instalar las dependencias de prueba sigue el [README](../README.md).

~~~powershell
python -m pip install --require-hashes -r requirements.txt
python -m pip install pytest==9.2.0
python -m pytest -q
python scripts/windows/compilar.py dist
~~~

El flujo de Windows ejecuta estas pruebas y verifica los paquetes sin publicarlos. Los scripts históricos de PyInstaller no producen esta distribución. Las huellas deben regenerarse en cada compilación.
