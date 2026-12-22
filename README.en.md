# Proyector Adventista

**Beta 3 · R3-F4 · Windows x64** · [Español](README.md) · [Release notes](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/tag/v0.16.0-beta.3)

Prepare the next hymn, Bible reading or video while the congregation keeps seeing the current slide. The operator interface and manual are in Spanish.

## Download Beta 3

| Download | How to use it |
| --- | --- |
| **[Windows installer (.exe)](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Proyector-Adventista-Setup-x64.exe)** | Run the installer for your Windows account. |
| **[Portable version (.zip)](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Proyector-Adventista-Portable-x64.zip)** | Extract everything into a new folder and run `ProyectorAdventista.exe`. Keep the folder intact. |
| **[User manual in Spanish (.pdf)](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Manual-Proyector-Adventista-R3.pdf)** | Follow the illustrated guide, keyboard shortcuts and sample service. Press **F1** for offline help. |

No separate Python installation is needed. Both launchers are unsigned. First setup needs internet for about 140 MB of downloads and 1 GB of free space. [Verify SHA-256 checksums](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/SHA256SUMS.txt) · [Source package](https://github.com/jeremysamuela7-ctrl/Proyector-Adventista/releases/download/v0.16.0-beta.3/Proyector-Adventista-0.16.0b3-fuentes.zip)

> This prerelease is for rehearsal. The Bible uses synthetic demo text. The hymnal starts with empty slots. Supply your own authorized texts, lyrics and recordings.

## Operator console

The opening prayer is ready in the center while the welcome remains on the audience screen. Move the navigation bar to the top, bottom or left in **Ajustes**.

![Service schedule, opening prayer preview and live welcome](docs/manual/img/programa.png)

| Bible · Verse preview | Hymnal · Playback controls |
| --- | --- |
| ![Demo verse ready to send](docs/manual/img/biblia.png) | ![Rehearsal hymn and playback controls](docs/manual/img/himnario.png) |

[Full gallery](docs/screenshots/README.md) · [Online manual in Spanish](docs/manual/README.md) · [Sample service](docs/manual/Culto-de-ensayo.culto)

## Install from source

Use 64-bit Python 3.13 on Windows x64. An internet connection is needed to install dependencies. From the project root in PowerShell run the following commands.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe app.py
~~~

Use pythonw.exe for subsequent launches without a console. Alternatively run `uv sync --frozen` followed by `uv run --frozen python app.py`.

## Video recovery

Keep the console open after losing the display. When the TV reconnects, confirm the destination and choose **Continuar** to resume from the saved position, **Reproducir desde el inicio** to restart, or **Cancelar** to discard it. The position is kept only for this session.

## Navigation

In **Ajustes**, select **Arriba** (top), **Abajo** (bottom) or **Izquierda** (left) and press **Guardar**. Each profile remembers its own position.

## First rehearsal

1. Select **Ensayo en ventana** before sending content. A single external display may be selected automatically. Always check the destination.
2. In **Programa**, project Bienvenida, then select Oración. Check that the output monitor still shows Bienvenida. Drag items to reorder them and use Ctrl+S to save the schedule. Media files remain external references.
3. In **Biblia**, enter Juan 3:16-20 and verify the DEMO label. Ctrl+Enter sends the first verse. Page Down advances live only when the preview matches the published source. Alt+arrows only prepare. Add one verse or the whole passage as separate items.
4. In **Himnario**, select a slot and use Letra y pista to add original text and local audio. Project the title before advancing. Automatic lyrics require compatible timing data. Manual navigation remains available.
5. In **Multimedia**, import files or folders, filter and choose list or grid view. Selecting prepares an item. Use Proyectar or Reproducir to send it.
6. Use **Ajustes** to choose a workspace and save panel sizes. The beta uses its own local profile. See [Data formats in Spanish](docs/DATOS.md).

## External displays and limits

Use Windows + P and choose Extend. Check the target before sending. F7 displays a configured standby image, F8 toggles black, F9 freezes or resumes the picture and F6 stops playback. Freeze and black do not mute audio. Closing the output may expose the Windows desktop.

In **Captura**, review the selected window before sharing. Visible notifications and tabs are also captured. Clicking the enlarged preview activates the original application and freezes a linked live capture first. Use Alt+Tab to return and Esc to exit the enlarged preview. Check the frame before resuming.

Text uses a 1920 × 1080 layout and renders at 4K on outputs of at least 3840 × 2160 physical pixels. Windows 4K output was checked on an LG TV. Visual inspection of the physical panel is still pending. Codec support, protected windows, elevated applications and DPI scaling vary by machine. Resuming video after a physical HDMI reconnection, a continuous 90-minute service and installation on another PC still require testing. Rehearse before live use.

[Roadmap](ROADMAP.md) · [Security](SECURITY.md) · [Dependencies](docs/THIRD_PARTY.md)

Original code and launchers are available free of charge under [GNU GPL version 3 only](LICENSE), without warranty. Dependencies and worship materials retain their own terms.
