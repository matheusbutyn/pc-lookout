<h1>
  <img src="src/pclookout/assets/icons/logo-pc-lookout.png" width="32" align="absmiddle" alt="PCLookout logo" />
  PCLookout
</h1>

> **Status:** Alpha (`v0.1.0-alpha.2`) — in active development.

Real-time hardware and system monitor built with Python and PySide6.

## Features (Alpha)

- **Dashboard:** live summary cards (1s interval) for CPU, Memory, Disk, and Network throughput, plus CPU and NVMe/SATA disk temperatures (via `psutil` on Linux; LibreHardwareMonitor on Windows).
- **Themes:** Dark, Light, and System-synced themes.
- **Languages:** English (`en_US`), Portuguese (`pt_BR`), and System locale auto-detection.

## Screenshots

### Dashboard
![Dashboard](docs/1-dashboard.png)

### Settings
![Settings](docs/2-settings.png)

## Running from source

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e .
python scripts/translations.py release
pclookout
```

## Building a standalone executable

```bash
pip install pyinstaller
python scripts/translations.py release
python scripts/build.py
```

The generated executable is placed in `dist/`.

## License

[MIT](LICENSE)
