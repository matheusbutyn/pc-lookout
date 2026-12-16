import platform
from pathlib import Path
import psutil


def create_windows_wmi_client():
    """Create a reusable WMI client for LibreHardwareMonitor on Windows."""
    if platform.system() != "Windows":
        return None
    try:
        import wmi

        return wmi.WMI(namespace="root\\LibreHardwareMonitor")
    except Exception:
        return None


def get_cpu_temperature(wmi_client=None) -> float | None:
    system = platform.system()

    if system == "Linux":
        temps = psutil.sensors_temperatures()
        if not temps:
            return None
        # prioritize common CPU sensors (Intel/AMD/ARM)
        for key in ("coretemp", "k10temp", "zenpower", "cpu_thermal"):
            if key in temps and temps[key]:
                return temps[key][0].current
        first_sensor = next(iter(temps.values()))
        return first_sensor[0].current if first_sensor else None

    if system == "Windows" and wmi_client is not None:
        try:
            for sensor in wmi_client.Sensor():
                if sensor.SensorType == "Temperature" and "CPU" in sensor.Name:
                    return float(sensor.Value)
        except Exception:
            return None

    return None


def _read_linux_block_temp(device: str) -> float | None:
    if not device:
        return None
    block_name = Path(device).name
    sys_block = Path("/sys/class/block") / block_name
    if not sys_block.exists():
        return None

    disk_dir = sys_block.resolve()
    # partitions have a 'partition' marker file; their parent is the physical disk
    if (disk_dir / "partition").exists():
        disk_dir = disk_dir.parent

    for pattern in ("device/hwmon*/temp1_input", "device/hwmon/hwmon*/temp1_input"):
        for temp_file in sorted(disk_dir.glob(pattern)):
            try:
                return int(temp_file.read_text(encoding="utf-8").strip()) / 1000.0
            except (OSError, ValueError):
                continue
    return None


def get_disk_temperature(device: str = "", wmi_client=None) -> float | None:
    system = platform.system()

    if system == "Linux":
        if device:
            return _read_linux_block_temp(device)
        temps = psutil.sensors_temperatures()
        if not temps:
            return None
        # nvme for NVMe SSDs, drivetemp for SATA SSDs/HDDs
        for key in ("nvme", "drivetemp"):
            if key in temps and temps[key]:
                return temps[key][0].current
        return None

    if system == "Windows" and wmi_client is not None:
        try:
            for sensor in wmi_client.Sensor():
                if sensor.SensorType == "Temperature":
                    ident = str(getattr(sensor, "Identifier", "")).lower()
                    if "/nvme/" in ident or "/hdd/" in ident:
                        return float(sensor.Value)
        except Exception:
            return None

    return None
