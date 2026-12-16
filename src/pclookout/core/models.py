from dataclasses import dataclass


@dataclass(slots=True)
class CpuMetrics:
    name: str
    usage_percent: float
    freq_mhz: float | None
    temp_c: float | None


@dataclass(slots=True)
class MemoryMetrics:
    used_gb: float
    total_gb: float
    percent: float


@dataclass(slots=True)
class DiskMetrics:
    used_gb: float
    total_gb: float
    percent: float
    temp_c: float | None = None


@dataclass(slots=True)
class NetworkMetrics:
    download_mb_s: float
    upload_mb_s: float


@dataclass(slots=True)
class SystemSnapshot:
    cpu: CpuMetrics
    memory: MemoryMetrics
    disk: DiskMetrics
    network: NetworkMetrics
