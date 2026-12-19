<h1>
  <img src="src/pclookout/assets/icons/logo-pc-lookout.png" width="32" align="absmiddle" alt="PCLookout logo" />
  PCLookout
</h1>

> **Status:** Alpha (`v0.1.0-alpha.4`) — in active development.

Real-time hardware and system monitor built with Python and PySide6.

## Features (Alpha)

- **Dashboard:** live summary cards (1s interval) for CPU, Memory, Disk, and Network throughput, plus CPU and NVMe/SATA disk temperatures (via `psutil` on Linux; LibreHardwareMonitor on Windows).
- **Realtime Charts:** full-screen live history charts (60s window) for CPU usage, Memory/Swap usage, and CPU/Disk temperatures.
- **Processes:** sortable table with live refresh (only while visible), search by name or PID, and process termination with confirmation.
- **Temperature Units:** Celsius (`°C`), Fahrenheit (`°F`), and System locale auto-detection.
- **Themes:** Dark, Light, and System-synced themes.
- **Languages:** English (`en_US`), Portuguese (`pt_BR`), and System locale auto-detection.

## Screenshots

### Dashboard
![Dashboard](docs/1-dashboard.png)

### Processes
![Processes](docs/2-processes.png)

### Settings
![Settings](docs/3-settings.png)

### CPU Chart
![Cpu Chart](docs/4-cpu-chart.png)

### Memory Chart
![Memory Chart](docs/5-memory-chart.png)

### Temperatures Chart
![Temperatures Chart](docs/6-temperature-chart.png)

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
