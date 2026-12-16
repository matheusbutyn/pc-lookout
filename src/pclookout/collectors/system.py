import os
import platform
import time
from pathlib import Path
import psutil

from pclookout.collectors.sensors import (
    create_windows_wmi_client,
    get_cpu_temperature,
    get_disk_temperature,
)
from pclookout.core.models import (
    CpuMetrics,
    DiskMetrics,
    MemoryMetrics,
    NetworkMetrics,
    SystemSnapshot,
)

GIB = 1024**3
MIB = 1024**2


def get_cpu_name() -> str:
    # fast path on Linux without spawning subprocesses
    if platform.system() == "Linux":
        cpuinfo_path = Path("/proc/cpuinfo")
        if cpuinfo_path.exists():
            for line in cpuinfo_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()

    try:
        from cpuinfo import get_cpu_info

        brand = get_cpu_info().get("brand_raw")
        if brand:
            return brand
    except Exception:
        pass

    return platform.processor() or "CPU"


class SystemCollector:
    """Collects non-blocking hardware metrics using psutil."""

    def __init__(self) -> None:
        self._cpu_name = get_cpu_name()
        self._wmi_client = create_windows_wmi_client()
        self._disk_path = os.environ.get("SystemDrive", "C:\\") if platform.system() == "Windows" else "/"

        # prime non-blocking deltas
        psutil.cpu_percent(interval=None)
        self._last_net = psutil.net_io_counters()
        self._last_net_time = time.monotonic()

    def collect(self) -> SystemSnapshot:
        cpu_percent = psutil.cpu_percent(interval=None)
        freq = psutil.cpu_freq()
        cpu = CpuMetrics(
            name=self._cpu_name,
            usage_percent=cpu_percent,
            freq_mhz=freq.current if freq else None,
            temp_c=get_cpu_temperature(self._wmi_client),
        )

        vm = psutil.virtual_memory()
        memory = MemoryMetrics(
            used_gb=vm.used / GIB,
            total_gb=vm.total / GIB,
            percent=vm.percent,
        )

        du = psutil.disk_usage(self._disk_path)
        disk = DiskMetrics(
            used_gb=du.used / GIB,
            total_gb=du.total / GIB,
            percent=du.percent,
            temp_c=get_disk_temperature(self._wmi_client),
        )

        now = time.monotonic()
        net_now = psutil.net_io_counters()
        elapsed = max(now - self._last_net_time, 1e-6)
        down_mb_s = max(0.0, (net_now.bytes_recv - self._last_net.bytes_recv) / elapsed / MIB)
        up_mb_s = max(0.0, (net_now.bytes_sent - self._last_net.bytes_sent) / elapsed / MIB)
        self._last_net = net_now
        self._last_net_time = now

        network = NetworkMetrics(
            download_mb_s=down_mb_s,
            upload_mb_s=up_mb_s,
        )

        return SystemSnapshot(cpu=cpu, memory=memory, disk=disk, network=network)
