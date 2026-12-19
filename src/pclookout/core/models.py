from dataclasses import dataclass


@dataclass(slots=True)
class CpuMetrics:
    name: str
    usage_percent: float
    freq_mhz: float | None
    max_freq: float | None
    temp_c: float | None
    cores: int
    threads: int 
    processes: int


@dataclass(slots=True)
class MemoryMetrics:
    used_gb: float
    available_gb: float
    total_gb: float
    percent: float
    swap_used: float


@dataclass(slots=True)
class DiskMetrics:
    name: str
    used_gb: float
    available_gb: float
    total_gb: float
    percent: float
    sys_file: str
    temp_c: float | None = None


@dataclass(slots=True)
class NetworkMetrics:
    name: str
    download_mb_s: float
    upload_mb_s: float
    local_ip: str
    link_speed: int


@dataclass(slots=True)
class SystemSnapshot:
    cpu: CpuMetrics
    memory: MemoryMetrics
    disks: list[DiskMetrics]
    networks: list[NetworkMetrics]

@dataclass(slots=True)
class ProcessInfo:
    pid: int
    name: str
    cpu_percent: float
    memory_mb: float
    memory_percent: float
    status: str
