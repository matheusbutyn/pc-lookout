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
        self.disk_card = MetricCard(show_main_value=True, show_progress=True, show_arrows=True)
        self.network_card = MetricCard(show_main_value=False, show_progress=False, show_arrows=True)
        self._last_snapshot: SystemSnapshot | None = None

        self.disk_card.index_changed.connect(lambda _idx: self._refresh_disk_card())
        self.network_card.index_changed.connect(lambda _idx: self._refresh_network_card())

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

        pixmap_left_arrow = theme.load_pixmap("chevron-left.svg", colors["text_muted"], size=28)
        pixmap_right_arrow = theme.load_pixmap("chevron-right.svg", colors["text_muted"], size=28)

        self.cpu_card.set_type_icon(pixmap_type_cpu)
        self.ram_card.set_type_icon(pixmap_type_ram)
        self.disk_card.set_type_icon(pixmap_type_disk)
        self.network_card.set_type_icon(pixmap_type_network)

        self.disk_card.set_arrow_button(pixmap_left_arrow, "left")
        self.disk_card.set_arrow_button(pixmap_right_arrow, "right")

        self.network_card.set_arrow_button(pixmap_left_arrow, "left")
        self.network_card.set_arrow_button(pixmap_right_arrow, "right")

    def update_metrics(self, snapshot: SystemSnapshot) -> None:
        self._last_snapshot = snapshot

        cpu = snapshot.cpu
        self.cpu_card.set_subtitle(cpu.name)
        self.cpu_card.update_values(
            values={
                "clock": f"{cpu.freq_mhz:.0f} MHz" if cpu.freq_mhz is not None else "--",
                "max_clock": f"{cpu.max_freq:.0f} MHz" if cpu.max_freq is not None else "--",
                "temp": f"{cpu.temp_c:.0f} °C" if cpu.temp_c is not None else "--",
                "cores": f"{cpu.cores}",
                "threads": f"{cpu.threads}",
                "processes": f"{cpu.processes}"
            },
            main_value=f"{cpu.usage_percent:.0f}%",
            progress=round(cpu.usage_percent),
        )

        mem = snapshot.memory
        self.ram_card.update_values(
            values={
                "used": f"{mem.used_gb:.1f} GB",
                "available": f"{mem.available_gb:.1f} GB",
                "total": f"{mem.total_gb:.1f} GB",
                "swap": f"{mem.swap_used:.1f} %",
            },
            main_value=f"{mem.percent:.0f}%",
            progress=round(mem.percent),
        )

        self._refresh_disk_card()
        self._refresh_network_card()

    def _refresh_disk_card(self) -> None:
        if self._last_snapshot is None or not self._last_snapshot.disks:
            return
        disks = self._last_snapshot.disks
        self.disk_card.set_item_count(len(disks))
        disk = disks[min(self.disk_card.current_index(), len(disks) - 1)]
        self.disk_card.set_subtitle(disk.name)
        self.disk_card.update_values(
            values={
                "used": f"{disk.used_gb:.0f} GB",
                "available": f"{disk.available_gb:.0f} GB",
                "total": f"{disk.total_gb:.0f} GB",
                "sys_file": disk.sys_file,
                "temp": f"{disk.temp_c:.0f} °C" if disk.temp_c is not None else "--",
            },
            main_value=f"{disk.percent:.0f}%",
            progress=round(disk.percent),
        )

    def _refresh_network_card(self) -> None:
        if self._last_snapshot is None or not self._last_snapshot.networks:
            return
        networks = self._last_snapshot.networks
        self.network_card.set_item_count(len(networks))
        net = networks[min(self.network_card.current_index(), len(networks) - 1)]
        self.network_card.set_subtitle(net.name)
        self.network_card.update_values(
            values={
                "down": f"{net.download_mb_s:.2f} MB/s",
                "up": f"{net.upload_mb_s:.2f} MB/s",
                "local_ip": net.local_ip,
                "link_speed": f"{net.link_speed} Mbps" if net.link_speed > 0 else "--",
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
            "max_clock": self.tr("Maximum Clock"),
            "temp": self.tr("Temperature"),
            "cores": self.tr("Cores"),
            "threads": self.tr("Threads"),
            "processes": self.tr("Processes")
        })

        self.ram_card.set_title(self.tr("Memory"))
        self.ram_card.set_info_tooltip(
            self.tr("Shows usable OS memory. Hardware-reserved RAM (such as integrated GPU memory) is excluded.")
        )
        self.ram_card.set_labels({
            "used": self.tr("Used"),
            "available": self.tr("Available"),
            "total": self.tr("Total"),
            "swap": self.tr("Swap Used")
        })

        self.disk_card.set_title(self.tr("Disk"))
        self.disk_card.set_info_tooltip(
            self.tr("Shows the main system partition in binary GiB (1024³ bytes), excluding other partitions like EFI or swap.")
        )
        self.disk_card.set_labels({
            "used": self.tr("Used"),
            "available": self.tr("Available"),
            "total": self.tr("Total"),
            "sys_file": self.tr("File System"),
            "temp": self.tr("Temperature"),
        })

        self.network_card.set_title(self.tr("Network"))
        self.network_card.set_info_tooltip(
            self.tr("Real-time download and upload throughput across active network interfaces.")
        )
        self.network_card.set_labels({
            "down": self.tr("Download"),
            "up": self.tr("Upload"),
            "local_ip": self.tr("Local IP"),
            "link_speed": self.tr("Link Speed")
        })

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate_ui()
        super().changeEvent(event)
