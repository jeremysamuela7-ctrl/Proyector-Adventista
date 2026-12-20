# Perfil y recursos locales

La beta usa %LOCALAPPDATA%\ProyectorAdventistaBeta en Windows. Al cerrar el programa puedes respaldar esa carpeta y, por separado, los archivos multimedia originales. El perfil de otra instalación no se migra automáticamente.

## Lecturas

Sin biblia.sqlite compatible, la aplicación usa una base en memoria con textos originales de prueba y referencias parciales. Una base dañada puede producir el mismo resultado. Comprueba siempre la etiqueta DEMO o LOCAL. LOCAL describe la procedencia del archivo, no certifica su edición, exactitud o derechos.

Para instalar datos propios, cierra la consola, respalda tu perfil y coloca una base compatible en esa carpeta. Usa una base local autocontenida, cerrada y de procedencia conocida. No se incluyen enlaces a traducciones. El esquema se define en [core/biblia.py](../core/biblia.py). La tabla versos usa id secuencial desde 1, libro de 0 a 65 según LIBROS, cap y v positivos y texto. El índice frases usa SQLite FTS5. Se comprueban el orden, los 66 libros y la referencia Juan 3:16 de la plantilla. Una tabla fuente con columna aviso es opcional. Estos controles no prueban que la edición esté completa.

## Cantos y programas

- Las posiciones 001 a 614 son identificadores. El archivo opcional titulos.json es un objeto UTF-8 que relaciona números con nombres propios, por ejemplo `{"1":"Canto de ensayo"}`.
- Para probar el importador, crea un 001.txt con estrofas originales separadas por líneas en blanco y, opcionalmente, un 001.wav propio. Revisa el resumen antes de importar. Se omiten coincidencias ambiguas. Una pista numerada no garantiza que corresponda a la letra.
- himnos.json guarda el catálogo del usuario. tiempos.json es opcional. Cada secuencia utiliza la huella SHA-256 de la letra y pares de tiempo en milisegundos e índice de bloque desde cero. Si faltan marcas válidas, usa manual. El número 439 conserva la excepción manual heredada.
- programa.json es el borrador. Cultos contiene los programas con nombre. multimedia.json enlaza archivos locales. Apariencia, favoritos, historial, imágenes de espera y miniaturas pueden revelar información privada.
- Evita abrir archivos de origen desconocido. No incluyas tu perfil en el repositorio.
