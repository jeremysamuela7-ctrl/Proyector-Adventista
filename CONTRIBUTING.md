# Cómo colaborar

Esta beta está en revisión. El código propio se distribuye bajo GPL-3.0-only. Aporta solo cambios que puedas ofrecer bajo estos términos y excluye materiales privados o de terceros sin autorización.

1. Describe el flujo que quieres mejorar y qué debe permanecer en pantalla.
2. Reproduce el problema en Ensayo en ventana con datos ficticios. No compartas programas, bases o capturas reales.
3. Para verificar cambios autorizados, usa Windows x64, Python 3.13 y la instalación del README. Ejecuta las pruebas en PowerShell.

~~~powershell
.\.venv\Scripts\python.exe -m pip install pytest==9.2.0
.\.venv\Scripts\python.exe -m pytest -q
~~~

Con uv también puedes ejecutar `uv run --frozen python -m pytest -q`. El entorno de pruebas utiliza un perfil temporal y Qt sin pantalla física. Los ensayos de conectores, audio físico, capturas y pantallas deben registrarse aparte.

Mantén la lógica de datos en core y los controles Qt en interfaz. Evita añadir otra responsabilidad a Consola. Toda corrección de directo debe comprobar el estado antes y después de cambiar de módulo. Consulta [Seguridad](SECURITY.md) y [Distribución](docs/RELEASE.md).
