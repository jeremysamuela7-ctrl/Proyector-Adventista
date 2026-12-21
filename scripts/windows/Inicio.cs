using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Diagnostics;
using System.Security.Cryptography;
using System.Windows.Forms;
using System.Net;
using System.Threading.Tasks;

[assembly:AssemblyTitle("Proyector Adventista")]
[assembly:AssemblyVersion("0.16.0.3")]

class Inicio {
    const string Titulo = "Proyector Adventista · Beta 3 R3 F2 · Icono";
    const string Nombre = "ProyectorAdventista.exe";
    const string Motor = "Motor-0.16.0b3-r3-f2-icono";
    static Stream Recurso(string nombre) {
        return Assembly.GetExecutingAssembly().GetManifestResourceStream(nombre);
    }

    // Módulos de ejecución y DLL transitivas del perfil Windows x64.
    static readonly System.Collections.Generic.HashSet<string> Qt =
        new System.Collections.Generic.HashSet<string>(StringComparer.OrdinalIgnoreCase) {
        "__init__.py", "_config.py", "_git_pyside_version.py", "pyside6.abi3.dll",
        "QtCore.pyd", "QtGui.pyd", "QtNetwork.pyd", "QtWidgets.pyd", "QtMultimedia.pyd",
        "Qt6Core.dll", "Qt6Gui.dll", "Qt6Network.dll", "Qt6Widgets.dll", "Qt6Multimedia.dll", "Qt6Svg.dll",
        "msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll", "vcruntime140.dll", "vcruntime140_1.dll",
        "avcodec-63.dll", "avformat-63.dll", "avutil-61.dll", "swresample-7.dll", "swscale-10.dll",
        "plugins/platforms/qwindows.dll", "plugins/platforms/qoffscreen.dll",
        "plugins/styles/qmodernwindowsstyle.dll", "plugins/multimedia/ffmpegmediaplugin.dll",
        "plugins/multimedia/windowsmediaplugin.dll", "plugins/iconengines/qsvgicon.dll"
    };

    static bool Incluir(string nombre) {
        if (!nombre.StartsWith("PySide6/")) return true;
        string ruta = nombre.Substring("PySide6/".Length);
        return Qt.Contains(ruta) || ruta.StartsWith("support/") ||
            (ruta.StartsWith("plugins/imageformats/") && !ruta.EndsWith("qpdf.dll"));
    }

    static void Extraer(Stream entrada, string carpeta) {
        string raiz = Path.GetFullPath(carpeta) + Path.DirectorySeparatorChar;
        using (var zip = new ZipArchive(entrada, ZipArchiveMode.Read)) {
            foreach (var item in zip.Entries) {
                if (!Incluir(item.FullName)) continue;
                var ruta = Path.GetFullPath(Path.Combine(raiz, item.FullName));
                if (!ruta.StartsWith(raiz, StringComparison.OrdinalIgnoreCase))
                    throw new InvalidDataException("Ruta fuera de la carpeta.");
                if (item.Name.Length == 0) continue;
                Directory.CreateDirectory(Path.GetDirectoryName(ruta));
                item.ExtractToFile(ruta, true);
            }
        }
    }

    static void Verificar(Stream datos, string suma) {
        using (var sha = SHA256.Create()) {
            var hash = BitConverter.ToString(sha.ComputeHash(datos)).Replace("-", "");
            if (!hash.Equals(suma, StringComparison.OrdinalIgnoreCase))
                throw new InvalidDataException("Descarga incompleta o alterada. Intenta de nuevo.");
        }
        datos.Position = 0;
    }

    static void Finalizar(string origen, string destino) {
        // Un archivo recién comprobado puede permanecer ocupado unos instantes.
        for (int i = 0; ; i++) {
            try {
                Directory.Move(origen, destino);
                return;
            } catch (IOException) {
                if (i >= 8 || Directory.Exists(destino) || File.Exists(destino)) throw;
                System.Threading.Thread.Sleep(250 * (i + 1));
            }
        }
    }

    public static void Preparar(string raiz, bool instalar, Action<string> estado) {
        AppContext.SetSwitch("Switch.System.IO.UseLegacyPathHandling", false);
        AppContext.SetSwitch("Switch.System.IO.BlockLongPaths", false);
        Directory.CreateDirectory(raiz);
        string tmp = Path.Combine(raiz, ".pa-" + Guid.NewGuid().ToString("N").Substring(0,12));
        Directory.CreateDirectory(tmp);
        try {
            string motor = Path.Combine(tmp, Motor);
            ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
            using (var lista = new StreamReader(Recurso("lista")))
            using (var cliente = new WebClient()) {
                string linea;
                int numero = 0;
                while ((linea = lista.ReadLine()) != null) {
                    if (String.IsNullOrWhiteSpace(linea)) continue;
                    string[] campos = linea.Split(' ');
                    estado("Descargando componente " + (++numero) + " de 4…");
                    using (var datos = new MemoryStream(cliente.DownloadData(campos[1]))) {
                        estado("Verificando y preparando " + numero + " de 4…");
                        Verificar(datos, campos[0]);
                        Extraer(datos, motor);
                    }
                }
                if (numero != 4) throw new InvalidDataException("Faltan componentes.");
            }
            Extraer(Recurso("app"), motor);
            File.WriteAllText(Path.Combine(motor, "python313._pth"), "python313.zip\r\n.\r\n");
            estado("Comprobando el inicio de la aplicación…");
            var prueba = new ProcessStartInfo(Path.Combine(motor,"python.exe"),
                "-I -B -c \"import app, sqlite3; from PySide6.QtMultimedia import QAudioDecoder, QVideoSink; a=app.QApplication([])\"");
            prueba.UseShellExecute = false;
            prueba.CreateNoWindow = true;
            prueba.WorkingDirectory = motor;
            prueba.EnvironmentVariables["LOCALAPPDATA"] = tmp;
            using (var p = Process.Start(prueba)) {
                if (!p.WaitForExit(60000)) { p.Kill(); throw new TimeoutException(); }
                if (p.ExitCode != 0) throw new Exception("No se pudo iniciar el motor. Comprueba Windows x64 y las bibliotecas de Visual C++.");
            }
            if (instalar) {
                File.Copy(Assembly.GetExecutingAssembly().Location, Path.Combine(tmp, Nombre));
                Finalizar(tmp, Path.Combine(raiz, "0.16.0b3-r3-f2-icono"));
            } else {
                Finalizar(motor, Path.Combine(raiz, Motor));
            }
        } finally {
            if (Directory.Exists(tmp)) Directory.Delete(tmp, true);
        }
    }

    static void Abrir(string carpeta, bool portable) {
        string motor = Path.Combine(carpeta, Motor);
        var info = new ProcessStartInfo(Path.Combine(motor, "pythonw.exe"), "-I -B app.py");
        info.WorkingDirectory = motor;
        info.UseShellExecute = false;
        if (portable) info.EnvironmentVariables["LOCALAPPDATA"] = Path.Combine(carpeta, "Datos");
        using (var hijo = Process.Start(info)) {
            if (hijo.WaitForExit(2300) && hijo.ExitCode != 0)
                throw new Exception("El programa no pudo iniciarse. Prueba una carpeta nueva.");
        }
    }

    public static void Acceso(string programas, string carpeta) {
        dynamic shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
        dynamic enlace = shell.CreateShortcut(Path.Combine(programas, Titulo+".lnk"));
        enlace.TargetPath = Path.Combine(carpeta, Nombre);
        enlace.WorkingDirectory = carpeta;
        enlace.IconLocation = Path.Combine(carpeta, Nombre) + ",0";
        enlace.Save();
    }

    [STAThread]
    static void Main() {
        Application.EnableVisualStyles();
        try {
            bool instalado = String.Equals(Path.GetFileName(Application.ExecutablePath), Nombre, StringComparison.OrdinalIgnoreCase);
#if PORTABLE
            bool portable = true;
#else
            bool portable = false;
#endif
            string local = AppDomain.CurrentDomain.BaseDirectory;
            string raiz = portable ? local : Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "ProyectorAdventistaBeta");
            string destino = portable ? local : Path.Combine(raiz, "0.16.0b3-r3-f2-icono");
            if (File.Exists(Path.Combine(local, Motor, "pythonw.exe")) && (portable || instalado)) {
                Abrir(local, portable);
                return;
            }
            if (!portable && Directory.Exists(destino)) {
                if (!File.Exists(Path.Combine(destino,Nombre))) throw new IOException("La carpeta de destino ya existe. Se conserva sin cambios.");
                if (MessageBox.Show("Esta versión ya está instalada. ¿Abrirla?", Titulo, MessageBoxButtons.YesNo)==DialogResult.Yes)
                    Abrir(destino, false);
                return;
            }
            string mensaje = (portable ? "Preparar la versión portable en " : "Instalar para este usuario en ") + destino +
                "\n\nPrograma gratuito bajo GNU GPL v3, sin garantía. Qt y FFmpeg tienen licencias propias. Consulta Ajustes > Licencias y créditos.\n\nSe descargarán unos 140 MB de Python y PyPI. Reserva 1 GB libre. Después podrás usar el programa sin conexión.\n\n¿Continuar?";
            if (MessageBox.Show(mensaje, Titulo, MessageBoxButtons.YesNo, MessageBoxIcon.Question)!=DialogResult.Yes) return;
            using (var ventana = new Form {Icon=System.Drawing.Icon.ExtractAssociatedIcon(Application.ExecutablePath), Text=Titulo, Width=470, Height=145, StartPosition=FormStartPosition.CenterScreen, ControlBox=false}) {
                var texto = new Label {Dock=DockStyle.Fill, TextAlign=System.Drawing.ContentAlignment.MiddleCenter};
                ventana.Controls.Add(texto);
                ventana.Controls.Add(new ProgressBar {Dock=DockStyle.Bottom, Style=ProgressBarStyle.Marquee});
                Exception fallo = null;
                ventana.Shown += async delegate {
                    try {
                        var avance = new Progress<string>(s => texto.Text=s);
                        await Task.Run(() => Preparar(raiz, !portable, ((IProgress<string>)avance).Report));
                    } catch (Exception ex) { fallo = ex; }
                    ventana.Close();
                };
                Application.Run(ventana);
                if (fallo != null) throw fallo;
            }
            if (!portable) {
                try { Acceso(Environment.GetFolderPath(Environment.SpecialFolder.Programs), destino); }
                catch { MessageBox.Show("Abre el programa desde " + destino, Titulo); }
            }
            Abrir(destino, portable);
        } catch (Exception e) {
            MessageBox.Show(e.Message + "\nComprueba la conexión, el espacio y los permisos de escritura. Puedes volver a intentarlo.", Titulo, MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }
}


