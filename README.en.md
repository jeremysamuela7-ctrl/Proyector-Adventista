<p align="center"><img src="recursos/proyector.svg" width="88" alt=""></p>
<h1 align="center">Proyector Adventista</h1>
<p align="center">Prepare the next hymn, verse or video while the welcome stays on the congregation’s screen.</p>

<p align="center"><a href="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases"><img src="https://img.shields.io/github/v/release/jeremysamuela7-ctrl/Proyector-Adventista?include_prereleases&amp;label=Beta" alt="Beta"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0--only-087e76" alt="GPL-3.0-only"></a> <a href="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/actions/workflows/windows.yml"><img src="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/actions/workflows/windows.yml/badge.svg?branch=main" alt="Windows CI"></a> <a href="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases"><img src="https://img.shields.io/github/downloads/jeremysamuela7-ctrl/Proyector-Adventista/total" alt="Asset downloads"></a></p>

<p align="center"><a href="README.md">Español</a> &nbsp; · &nbsp; <a href="https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/tag/v0.16.0-beta.3">Beta 3 release notes</a> &nbsp; · &nbsp; <a href="docs/manual/README.md">Spanish manual</a></p>

## Download Beta 3 · Windows x64 · R3-F4

| Download | How to use it |
| --- | --- |
| **[Windows installer (.exe)](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Proyector-Adventista-Setup-x64.exe)** | Run the installer for your Windows account. |
| **[Portable version (.zip)](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Proyector-Adventista-Portable-x64.zip)** | Extract everything into a new folder and run `ProyectorAdventista.exe`. Keep the folder intact. |
| **[User manual in Spanish (.pdf)](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Manual-Proyector-Adventista-R3.pdf)** | Follow the illustrated guide, keyboard shortcuts and sample service. Press **F1** for offline help. |

No separate Python installation is needed. Both launchers are unsigned. First setup needs internet for about 140 MB of downloads and 1 GB of free space. [Verify SHA-256 checksums](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/SHA256SUMS.txt) · [Source package](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Proyector-Adventista-0.16.0b3-fuentes.zip)

> This prerelease is for rehearsal. The Bible uses synthetic demo text. The hymnal starts with empty slots. Supply your own authorized texts, lyrics and recordings.

## From service plan to screen

![Service schedule, opening prayer preview and live welcome](docs/manual/img/programa.png)

The opening prayer is ready in the center while the welcome remains on the audience screen. Move the navigation bar to the top, bottom or left in **Ajustes**.

<details>
<summary>Watch the five modules in 15 seconds (GIF)</summary>

![Programa, Biblia, Himnario, Multimedia, Captura](docs/screenshots/recorrido.gif)

</details>

| Bible · Verse preview | Hymnal · Playback controls |
| --- | --- |
| [![Demo verse ready to send](docs/manual/img/biblia.png)](docs/manual/img/biblia.png) | [![Rehearsal hymn and playback controls](docs/manual/img/himnario.png)](docs/manual/img/himnario.png) |
| **Multimedia** · Local files | **Window capture** · Preview |
| [![Media library](docs/manual/img/multimedia.png)](docs/manual/img/multimedia.png) | [![Window selection](docs/manual/img/captura.png)](docs/manual/img/captura.png) |

[Full gallery](docs/screenshots/README.md) · [Sample service](docs/manual/Culto-de-ensayo.culto)

## First rehearsal

1. Select **Ensayo en ventana** before sending content. A single external display may be selected automatically. Always check the destination.
2. In **Programa**, project Bienvenida, then select Oración. Check that the output monitor still shows Bienvenida. Drag items to reorder them and use Ctrl+S to save the schedule. Media files remain external references.
3. In **Biblia**, enter Juan 3:16-20 and verify the DEMO label. Ctrl+Enter sends the first verse. Page Down advances live only when the preview matches the published source. Alt+arrows only prepare. Add one verse or the whole passage as separate items.
4. In **Himnario**, select a slot and use Letra y pista to add original text and local audio. Project the title before advancing. Automatic lyrics require compatible timing data. Manual navigation remains available.
5. In **Multimedia**, import files or folders, filter and choose list or grid view. Selecting prepares an item. Use Proyectar or Reproducir to send it.
6. Use **Ajustes** to choose a workspace and save panel sizes. The beta uses its own local profile. See [Data formats in Spanish](docs/DATOS.md).

## Frequently asked questions

<details>
<summary>Can I rehearse without a TV?</summary>

Yes. Select **Ensayo en ventana** and check the destination before projecting.

</details>

<details>
<summary>How do I resume a video after HDMI disconnects?</summary>

Keep the console open after losing the display. When the TV reconnects, confirm the destination and choose **Continuar** to resume from the saved position, **Reproducir desde el inicio** to restart, or **Cancelar** to discard it. The position is kept only for this session.

</details>

<details>
<summary>How do I move the navigation bar?</summary>

In **Ajustes**, select **Arriba** (top), **Abajo** (bottom) or **Izquierda** (left) and press **Guardar**. Each profile remembers its own position.

</details>

## External displays and limits

Use Windows + P and choose Extend. Check the target before sending. F7 displays a configured standby image, F8 toggles black, F9 freezes or resumes the picture and F6 stops playback. Freeze and black do not mute audio. Closing the output may expose the Windows desktop.

In **Captura**, review the selected window before sharing. Visible notifications and tabs are also captured. Clicking the enlarged preview activates the original application and freezes a linked live capture first. Use Alt+Tab to return and Esc to exit the enlarged preview. Check the frame before resuming.

Text uses a 1920 × 1080 layout and renders at 4K on outputs of at least 3840 × 2160 physical pixels. Windows 4K output was checked on an LG TV. Visual inspection of the physical panel is still pending. Codec support, protected windows, elevated applications and DPI scaling vary by machine. Resuming video after a physical HDMI reconnection, a continuous 90-minute service and installation on another PC still require testing. Rehearse before live use.

## Get involved

When reporting a problem, include your Windows version, display count and steps to reproduce it. Use demo data.

[Report a bug](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/issues/new?template=error.md) · [Suggest a feature](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/issues/new?template=funcion.md) · [Contribution guide](CONTRIBUTING.md) · [Roadmap](ROADMAP.md)

Proyector Adventista grew out of work at a church sound desk. When one person handles both sound and projection, they need to see what comes next and what the congregation sees right now.

## Install from source

Use 64-bit Python 3.13 on Windows x64. An internet connection is needed to install dependencies. From the project root in PowerShell run the following commands.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe app.py
~~~

Use pythonw.exe for subsequent launches without a console. Alternatively run `uv sync --frozen` followed by `uv run --frozen python app.py`.

## License and notices

Original code and launchers are available free of charge under [GNU GPL version 3 only](LICENSE), without warranty. Dependencies and worship materials retain their own terms.

[Security](SECURITY.md) · [Dependencies](docs/THIRD_PARTY.md)
