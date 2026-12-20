# Notas de la candidata v0.16.0-beta.2

Versión de Python 0.16.0b2. Objetivo inicial de distribución: **código fuente para Windows x64**. Las versiones empaquetadas permanecen en revisión privada. No hay publicación ni instalador firmado.

La beta usa un perfil independiente. No busca ni migra archivos de instalaciones anteriores. Se inicia con referencias sintéticas DEMO si no hay una base compatible y válida. Consulta [Datos](DATOS.md) y [Cambios](../CHANGELOG.md).

## Compilación de ensayo

Desde un entorno virtual de Windows x64 activo, instalado según el README, usa una carpeta de destino nueva.

~~~powershell
python -m pip install pyinstaller==6.22.3
python scripts/compilar.py dist
python scripts/empaquetar_instalador.py dist
Get-FileHash dist\ProyectorAdventistaBeta-win64.zip -Algorithm SHA256
~~~

La primera orden de compilación genera una carpeta ejecutable, su ZIP y SHA256SUMS.txt. La segunda genera InstalarBeta.exe. El instalador requiere el ZIP contiguo de la misma compilación. Comprueba su huella y solicita confirmación antes de extraerlo en una carpeta versionada bajo %LOCALAPPDATA%\Programs\ProyectorAdventistaBeta. No reemplaza versiones anteriores. Para retirar la instalación de prueba, cierra la aplicación y retira únicamente esa carpeta de versión. El perfil de datos permanece separado.

La versión portable permite ejecutar el programa desde la carpeta extraída, pero escribe el perfil en Windows. El hash permite comprobar integridad, no autentica al autor. No redistribuyas estos paquetes sin revisar [los requisitos de terceros](THIRD_PARTY.md).

La automatización de Windows ejecuta pruebas en cambios y solicitudes de integración. La compilación requiere ejecución manual del flujo. No contiene pasos de publicación ni de carga de binarios.
