import os
import platform
import socket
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
    ProcessInfo,
)

GIB = 1024**3
MIB = 1024**2
_IGNORED_FSTYPES = {"squashfs", "tmpfs", "devtmpfs", "overlay", "autofs"}


def get_cpu_name() -> str:
    system = platform.system()

    # fast path on Linux without spawning subprocesses
    if system == "Linux":
        cpuinfo_path = Path("/proc/cpuinfo")
        if cpuinfo_path.exists():
            for line in cpuinfo_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()

    # fast path on Windows via Registry (avoids platform.processor() family/model string)
    elif system == "Windows":
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            ) as key:
                name, _ = winreg.QueryValueEx(key, "ProcessorNameString")
                if name:
                    return str(name).strip()
        except Exception:
            pass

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
        self._root_disk = os.environ.get("SystemDrive", "C:\\") if platform.system() == "Windows" else "/"

        # prime non-blocking deltas
        psutil.cpu_percent(interval=None)
        self._last_net = psutil.net_io_counters(pernic=True)
        self._last_net_time = time.monotonic()

    def _collect_disks(self) -> list[DiskMetrics]:
        disks: list[DiskMetrics] = []
        seen_devices: set[str] = set()

        for part in psutil.disk_partitions(all=False):
            if part.fstype.lower() in _IGNORED_FSTYPES:
                continue
            if part.mountpoint.startswith("/snap/") or part.mountpoint.startswith("/boot"):
                continue
            if part.device in seen_devices:
                continue
            try:
                du = psutil.disk_usage(part.mountpoint)
                sys_file = part.fstype
            except (PermissionError, OSError):
                continue

            seen_devices.add(part.device)
            disks.append(
                DiskMetrics(
                    name=part.mountpoint,
                    used_gb=du.used / GIB,
                    available_gb=(du.total-du.used) / GIB,
                    total_gb=du.total / GIB,
                    percent=du.percent,
                    sys_file=sys_file,
                    temp_c=get_disk_temperature(part.device, self._wmi_client),
                )
            )

        # keep the system root partition first
        disks.sort(key=lambda d: d.name != self._root_disk)

        if not disks:
            du = psutil.disk_usage(self._root_disk)
            disks.append(
                DiskMetrics(
                    name=self._root_disk,
                    used_gb=du.used / GIB,
                    available_gb=du.free / GIB,
                    total_gb=du.total / GIB,
                    percent=du.percent,
                    sys_file="--",
                    temp_c=get_disk_temperature(wmi_client=self._wmi_client),
                )
            )

        return disks

    def _collect_networks(self) -> list[NetworkMetrics]:
        now = time.monotonic()
        net_now = psutil.net_io_counters(pernic=True)
        stats = psutil.net_if_stats()
        elapsed = max(now - self._last_net_time, 1e-6)

        networks: list[NetworkMetrics] = []
        for nic, counters in net_now.items():
            if nic == "lo" or "loopback" in nic.lower():
                continue
            if nic in stats and not stats[nic].isup:
                continue

            prev = self._last_net.get(nic)
            if prev is None:
                down_mb_s = 0.0
                up_mb_s = 0.0
            else:
                down_mb_s = max(0.0, (counters.bytes_recv - prev.bytes_recv) / elapsed / MIB)
                up_mb_s = max(0.0, (counters.bytes_sent - prev.bytes_sent) / elapsed / MIB)


            addrs = psutil.net_if_addrs().get(nic, [])
            local_ip = next(
                (a.address for a in addrs if a.family == socket.AF_INET),
                "--",
            )
            link_speed = stats[nic].speed if nic in stats else 0
            networks.append(
                NetworkMetrics(
                    name=nic,
                    download_mb_s=down_mb_s,
                    upload_mb_s=up_mb_s,
                    local_ip=local_ip,
                    link_speed=link_speed
                    )
            )

        self._last_net = net_now
        self._last_net_time = now

        if not networks:
            networks.append(
                NetworkMetrics(
                    name="--",
                    download_mb_s=0.0,
                    upload_mb_s=0.0,
                    local_ip="--",
                    link_speed=0
                )
            )

        return networks

    def collect(self) -> SystemSnapshot:
        cpu_percent = psutil.cpu_percent(interval=None)
        cores_count = psutil.cpu_count(logical=False)
        threads_count = psutil.cpu_count(logical=True)
        processes_count = len(psutil.pids())
        freq = psutil.cpu_freq()
        cpu = CpuMetrics(
            name=self._cpu_name,
            usage_percent=cpu_percent,
            freq_mhz=freq.current if freq else None,
            max_freq=freq.max if freq else None,
            temp_c=get_cpu_temperature(self._wmi_client),
            cores=cores_count,
            threads=threads_count,
            processes=processes_count
        )

        vm = psutil.virtual_memory()
        mem_swap = psutil.swap_memory()
        memory = MemoryMetrics(
            used_gb=vm.used / GIB,
            available_gb=vm.available / GIB,
            total_gb=vm.total / GIB,
            percent=vm.percent,
            swap_used=mem_swap.percent
        )

        return SystemSnapshot(
            cpu=cpu,
            memory=memory,
            disks=self._collect_disks(),
            networks=self._collect_networks(),
        )

    def collect_processes(self) -> list[ProcessInfo]:
        processes: list[ProcessInfo] = []
        attrs = ["pid", "name", "cpu_percent", "memory_percent", "memory_info", "status"]

        for proc in psutil.process_iter(attrs):
            try:
                info = proc.info
                mem_info = info["memory_info"]
                processes.append(
                    ProcessInfo(
                        pid=info["pid"],
                        name=info["name"] or "?",
                        cpu_percent=info["cpu_percent"] or 0.0,
                        memory_mb=(mem_info.rss / MIB) if mem_info else 0.0,
                        memory_percent=info["memory_percent"] or 0.0,
                        status=info["status"] or "",
                    )
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        return processes
