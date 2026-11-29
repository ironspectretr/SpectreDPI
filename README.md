# (Spectre)DPI

Modern Windows 11 Acrylic GUI for GoodbyeDPI with system tray control, blacklist management, silent startup, and an optional local web control panel.

## Features

- **Windows 11 Acrylic Glass UI:** Dark Glass and Light Glass themes, smooth tab transitions, and full English / Turkish language support.
- **Built-in Core Manager:** One-click download and verification of `goodbyedpi.exe` and `WinDivert` binaries from `cagritaskn/GoodbyeDPI-Turkey`, `ValdikSS/GoodbyeDPI`, or any custom GitHub repository—or link an existing local folder.
- **Profiles & Blacklist Filtering:** Built-in parameter presets, custom command-line arguments, and a toggle between **All Traffic** and **Blacklist Domains Only** (with `.txt` import and automatic domain sanitization).
- **Silent Windows Startup & State Persistence:** Uses Windows Task Scheduler to start silently in the system tray without UAC prompts and automatically restores your last active DPI state after a reboot.
- **System Tray & Temporary Pause:** Quick tray actions (Run, Stop, Pause for 5/15/60 minutes or until manually resumed) and double-click to restore the main window.
- **Local Web Control Panel:** Optional HTTP server for managing DPI and viewing live logs from a browser or mobile device on the same network, secured with a per-session API token.
- **Clean Process & Driver Cleanup:** Uses a Windows Job Object and automatic `WinDivert` service cleanup so no orphaned processes or drivers remain when the application exits.

## Installation & Usage

### Pre-built Release (Recommended)

1. Download the latest `.zip` archive from the **Releases** page.
2. Right-click the `.zip` file → **Properties** → check **Unblock** → **Apply**, then extract it to a permanent folder.
3. Run `SpectreDPI.exe` (Administrator privileges are required for the `WinDivert` driver).
4. Open the **Core** tab to download a GoodbyeDPI release (or select a local folder), then start filtering from the **Overview** tab.

> **Note:** Configuration files, `blacklist.txt`, and downloaded core binaries are stored in `%LOCALAPPDATA%\(Spectre)DPI`.

### Running from Source

```powershell
git clone [https://github.com/ironspectretr/SpectreDPI.git](https://github.com/ironspectretr/SpectreDPI.git)
cd SpectreDPI
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Building with Nuitka

```powershell
pip install nuitka
python -m nuitka --standalone --enable-plugin=pyside6 --windows-console-mode=disable --windows-uac-admin --windows-icon-from-ico=assets/MainLogo.ico --include-data-dir=assets=assets --output-filename=SpectreDPI.exe --product-name="SpectreDPI" --company-name="IronSpectre" --file-version=1.0.0 --product-version=1.0.0 main.py
```

## Compatibility & Security Notes

- **Government & Institutional Portals:** In All Traffic mode, certain websites, government portals (`.gov`, etc.), banking platforms, or online services may fail to load properly. Switch to **Blacklist** mode in the **Lists** tab or temporarily pause DPI when needed.
- **Anti-Cheat Systems:** Kernel-level anti-cheat engines (Vanguard, FACEIT AC, BattlEye, Easy Anti-Cheat, etc.) may conflict with the `WinDivert` driver. Stop DPI from the system tray before launching competitive online games.
- **LAN Web Panel Access:** The web panel is disabled by default and binds strictly to `localhost`. Enabling local network access allows other devices on the same Wi-Fi/LAN to control SpectreDPI—only enable this on trusted private networks.

## Disclaimer & Ethical Use

This software is provided strictly for lawful, educational, and ethical purposes.

- **Prohibited Use:** SpectreDPI must **not** be used for malicious activities, unlawful acts, unauthorized access, or causing harm or disruption to third parties or systems.
- **User Responsibility:** All legal, administrative, and technical responsibility arising from the use or misuse of this software rests **solely and entirely with the user**.
- **No Liability:** The author and contributors provide this project "as is" without warranty of any kind and assume no liability for any damages, policy violations, or legal consequences resulting from its use.

## License

This project is licensed under the [MIT License](LICENSE).

Underlying DPI binaries from [GoodbyeDPI](https://github.com/ValdikSS/GoodbyeDPI) and [GoodbyeDPI-Turkey](https://github.com/cagritaskn/GoodbyeDPI-Turkey) remain subject to their respective licenses.
---

*Developed with assistance from Gemini.*
