from PySide6.QtCore import QThread, Signal
from pclookout.collectors.system import SystemCollector


class ProcessWorker(QThread):
    """Background thread that periodically collects system processes without blocking the UI."""

    processes_updated = Signal(object)  # emits SystemSnapshot

    def __init__(self, interval_ms: int = 2000, parent=None):
        super().__init__(parent)
        self._interval_ms = max(250, interval_ms)

    def run(self) -> None:
        collector = SystemCollector()
        while not self.isInterruptionRequested():
            self.processes_updated.emit(collector.collect_processes())
            # sleep in short slices so stop() returns promptly on app exit
            remaining = self._interval_ms
            while remaining > 0 and not self.isInterruptionRequested():
                step = min(100, remaining)
                self.msleep(step)
                remaining -= step

    def stop(self) -> None:
        self.requestInterruption()
        self.wait()
