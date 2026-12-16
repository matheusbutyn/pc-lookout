from PySide6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QLabel
from PySide6.QtCore import QEvent
from pclookout.core.models import SystemSnapshot
import pclookout.ui.theme as theme
from pclookout.ui.widgets.metric_card import MetricCard


class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboardView")  # for QSS

        outer = QVBoxLayout(self)
        outer.setContentsMargins(36, 28, 36, 28)
        outer.setSpacing(20)

        self._create_header(outer)

        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(16)

        self.cpu_card = MetricCard(show_main_value=True, show_progress=True)
        self.ram_card = MetricCard(show_main_value=True, show_progress=True)
        self.disk_card = MetricCard(show_main_value=True, show_progress=True)
        self.network_card = MetricCard(show_main_value=False, show_progress=False)

        # 4 summary cards side by side
        grid.addWidget(self.cpu_card, 0, 0)
        grid.addWidget(self.ram_card, 0, 1)
        grid.addWidget(self.disk_card, 0, 2)
        grid.addWidget(self.network_card, 0, 3)

        for col in range(4):
            grid.setColumnStretch(col, 1)

        outer.addLayout(grid)
        outer.addStretch()  # push everything to the top

        self.retranslate_ui()

    def update_icons(self, colors: dict[str, str]) -> None:
        pixmap = theme.load_pixmap("info-icon.svg", colors["text_muted"], size=28)
        for card in (self.cpu_card, self.ram_card, self.disk_card, self.network_card):
            card.set_info_icon(pixmap)

        pixmap_type_cpu = theme.load_pixmap("cpu-icon.svg", colors["text_muted"], size=28)
        pixmap_type_ram = theme.load_pixmap("memory-icon.svg", colors["text_muted"], size=28)
        pixmap_type_disk = theme.load_pixmap("disk-icon.svg", colors["text_muted"], size=28)
        pixmap_type_network = theme.load_pixmap("network-icon.svg", colors["text_muted"], size=28)

        self.cpu_card.set_type_icon(pixmap_type_cpu)
        self.ram_card.set_type_icon(pixmap_type_ram)
        self.disk_card.set_type_icon(pixmap_type_disk)
        self.network_card.set_type_icon(pixmap_type_network)

    def update_metrics(self, snapshot: SystemSnapshot) -> None:
        cpu = snapshot.cpu
        self.cpu_card.set_subtitle(cpu.name)
        self.cpu_card.update_values(
            values={
                "clock": f"{cpu.freq_mhz:.0f} MHz" if cpu.freq_mhz is not None else "--",
                "temp": f"{cpu.temp_c:.0f} °C" if cpu.temp_c is not None else "--",
            },
            main_value=f"{cpu.usage_percent:.0f}%",
            progress=round(cpu.usage_percent),
        )

        mem = snapshot.memory
        self.ram_card.update_values(
            values={
                "used": f"{mem.used_gb:.1f} GB",
                "total": f"{mem.total_gb:.1f} GB",
            },
            main_value=f"{mem.percent:.0f}%",
            progress=round(mem.percent),
        )

        disk = snapshot.disk
        self.disk_card.update_values(
            values={
                "used": f"{disk.used_gb:.0f} / {disk.total_gb:.0f} GB",
                "temp": f"{disk.temp_c:.0f} °C" if disk.temp_c is not None else "--",
            },
            main_value=f"{disk.percent:.0f}%",
            progress=round(disk.percent),
        )

        net = snapshot.network
        self.network_card.update_values(
            values={
                "down": f"{net.download_mb_s:.2f} MB/s",
                "up": f"{net.upload_mb_s:.2f} MB/s",
            },
        )

    def _create_header(self, parent_layout: QVBoxLayout) -> None:
        header = QVBoxLayout()
        header.setSpacing(4)

        self._title_label = QLabel()
        self._title_label.setObjectName("pageTitle")

        self._subtitle_label = QLabel()
        self._subtitle_label.setObjectName("pageSubtitle")

        header.addWidget(self._title_label)
        header.addWidget(self._subtitle_label)
        parent_layout.addLayout(header)

    # every user-visible text is set here, so it can be redone when the language changes
    def retranslate_ui(self) -> None:
        self._title_label.setText(self.tr("Dashboard"))
        self._subtitle_label.setText(self.tr("Real-time hardware telemetry and system overview"))

        self.cpu_card.set_title(self.tr("CPU"))
        self.cpu_card.set_info_tooltip(
            self.tr("Overall CPU usage across all logical cores, current frequency, and package temperature.")
        )
        self.cpu_card.set_labels({
            "clock": self.tr("Clock"),
            "temp": self.tr("Temperature"),
        })

        self.ram_card.set_title(self.tr("Memory"))
        self.ram_card.set_info_tooltip(
            self.tr("Shows usable OS memory. Hardware-reserved RAM (such as integrated GPU memory) is excluded.")
        )
        self.ram_card.set_labels({
            "used": self.tr("Used"),
            "total": self.tr("Total"),
        })

        self.disk_card.set_title(self.tr("Disk"))
        self.disk_card.set_info_tooltip(
            self.tr("Shows the main system partition in binary GiB (1024³ bytes), excluding other partitions like EFI or swap.")
        )
        self.disk_card.set_labels({
            "used": self.tr("Used"),
            "temp": self.tr("Temperature"),
        })

        self.network_card.set_title(self.tr("Network"))
        self.network_card.set_info_tooltip(
            self.tr("Real-time download and upload throughput across active network interfaces.")
        )
        self.network_card.set_labels({
            "down": self.tr("Download"),
            "up": self.tr("Upload"),
        })

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate_ui()
        super().changeEvent(event)
