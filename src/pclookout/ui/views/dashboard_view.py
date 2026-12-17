from PySide6.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy, QStackedWidget
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from pclookout.core.models import SystemSnapshot
import pclookout.ui.theme as theme

from pclookout.ui.widgets.metric_card import MetricCard
from pclookout.ui.widgets.realtime_chart import RealtimeChart

class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        # stacking charts and the main dashboard
        self._stack = QStackedWidget()
        root.addWidget(self._stack)

        self._create_overview_page()

        self._create_cpu_page()

        self._create_memory_page()

        self._create_temperature_page()

        # works regardless of which child widget currently has keyboard focus
        esc = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        esc.setContext(Qt.ShortcutContext.WindowShortcut)
        esc.activated.connect(self._exit_chart_focus)

        self.retranslate_ui()

    def _create_overview_page(self):
        # page 0: the main data
        overview_page = QWidget()
        overview_page.setObjectName("overviewPage")  # for QSS
        outer = QVBoxLayout(overview_page)
        outer.setContentsMargins(36, 28, 36, 28)
        outer.setSpacing(20)        

        self._create_header_overview(outer)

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

        self._cpu_chart_card = RealtimeChart()
        self._memory_chart_card = RealtimeChart()
        self._temperature_chart_card = RealtimeChart()

        outer.addLayout(grid)

        charts_section = QVBoxLayout()
        charts_section.setContentsMargins(0, 4, 0, 0)
        charts_section.setSpacing(12)

        title_chart_box = QHBoxLayout()
        title_chart_box.setContentsMargins(0, 0, 0, 0)
        title_chart_box.setSpacing(8)
        self._graphic_icon = QLabel()
        self._graphic_icon.setFixedSize(18, 18)
        self._graphic_icon.setScaledContents(True)
        self._text_charts = QLabel("")
        self._text_charts.setObjectName("sectionTitle")
        self._text_charts.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        title_chart_box.addWidget(self._graphic_icon)
        title_chart_box.addWidget(self._text_charts)
        title_chart_box.addStretch()
        charts_section.addLayout(title_chart_box)

        # 3 chart cards side by side
        charts_row = QHBoxLayout()
        charts_row.setContentsMargins(0, 0, 0, 0)
        charts_row.setSpacing(16)
        charts_row.addWidget(self._cpu_chart_card, stretch=1)
        charts_row.addWidget(self._memory_chart_card, stretch=1)
        charts_row.addWidget(self._temperature_chart_card, stretch=1)
        charts_section.addLayout(charts_row)

        self._cpu_chart_card.expand_requested.connect(lambda: self._stack.setCurrentIndex(1))
        self._memory_chart_card.expand_requested.connect(lambda: self._stack.setCurrentIndex(2))
        self._temperature_chart_card.expand_requested.connect(lambda: self._stack.setCurrentIndex(3))

        outer.addLayout(charts_section)
        outer.addStretch()  # push everything to the top

        self._stack.addWidget(overview_page)

    def _create_cpu_page(self):
        cpu_page = QWidget()
        cpu_page.setObjectName("cpuPage")  # for QSS
        outer = QVBoxLayout(cpu_page)
        outer.setContentsMargins(36, 28, 36, 28)
        outer.setSpacing(20)        
        
        self._create_header_cpu(outer)

        outer.addStretch()  # push everything to the top

        self._stack.addWidget(cpu_page)
        
    def _create_memory_page(self):
        memory_page = QWidget()
        memory_page.setObjectName("memoryPage")  # for QSS
        outer = QVBoxLayout(memory_page)
        outer.setContentsMargins(36, 28, 36, 28)
        outer.setSpacing(20)        
                
        self._create_header_memory(outer)
        
        outer.addStretch()  # push everything to the top
        
        self._stack.addWidget(memory_page)
        
    def _create_temperature_page(self):
        temperature_page = QWidget()
        temperature_page.setObjectName("temperaturePage")  # for QSS
        outer = QVBoxLayout(temperature_page)
        outer.setContentsMargins(36, 28, 36, 28)
        outer.setSpacing(20)        
                
        self._create_header_temperature(outer)
        
        outer.addStretch()  # push everything to the top
        
        self._stack.addWidget(temperature_page)

    def update_icons(self, colors: dict[str, str]) -> None:
        pixmap_dashboard = theme.load_pixmap("dashboard-menu-icon.svg", colors["text_muted"], size=28)
        self._dashboard_icon.setPixmap(pixmap_dashboard)

        pixmap = theme.load_pixmap("info-icon.svg", colors["text_muted"], size=28)
        for card in (self.cpu_card, self.ram_card, self.disk_card, self.network_card):
            card.set_info_icon(pixmap)

        pixmap_type_cpu = theme.load_pixmap("cpu-icon.svg", colors["text_muted"], size=28)
        pixmap_type_ram = theme.load_pixmap("memory-icon.svg", colors["text_muted"], size=28)
        pixmap_type_disk = theme.load_pixmap("disk-icon.svg", colors["text_muted"], size=28)
        pixmap_type_network = theme.load_pixmap("network-icon.svg", colors["text_muted"], size=28)

        pixmap_chart_cpu = theme.load_badged_pixmap("chart-line-icon.svg", "cpu-icon.svg", colors["text_muted"], size=28)
        pixmap_chart_memory = theme.load_badged_pixmap("chart-line-icon.svg", "memory-icon.svg", colors["text_muted"], size=28)
        pixmap_chart_temp = theme.load_badged_pixmap("chart-line-icon.svg", "thermometer-icon.svg", colors["text_muted"], size=28)

        pixmap_graphic = theme.load_pixmap("chart-line-icon.svg", colors["text_muted"], size=28)
        pixmap_maximize = theme.load_pixmap("maximize-icon.svg", colors["text_muted"], size=28)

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

        self._graphic_icon.setPixmap(pixmap_graphic)

        self._cpu_chart_card.set_type_icon(pixmap_chart_cpu)
        self._memory_chart_card.set_type_icon(pixmap_chart_memory)
        self._temperature_chart_card.set_type_icon(pixmap_chart_temp)

        self._cpu_page_icon.setPixmap(pixmap_chart_cpu)
        self._memory_page_icon.setPixmap(pixmap_chart_memory)
        self._temperature_page_icon.setPixmap(pixmap_chart_temp)

        for chart in (self._cpu_chart_card, self._memory_chart_card, self._temperature_chart_card):
            chart.set_expand_icon(pixmap_maximize)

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

    def _create_header_overview(self, parent_layout: QVBoxLayout) -> None:
        header = QVBoxLayout()
        header.setSpacing(4)

        line = QHBoxLayout()
        
        self._dashboard_icon = QLabel()
        self._dashboard_icon.setFixedSize(28, 28)
        self._dashboard_icon.setScaledContents(True)

        self._title_label = QLabel()
        self._title_label.setObjectName("pageTitle")

        self._subtitle_label = QLabel()
        self._subtitle_label.setObjectName("pageSubtitle")

        header.addWidget(self._title_label)
        header.addWidget(self._subtitle_label)

        line.addWidget(self._dashboard_icon)
        line.addLayout(header)
        parent_layout.addLayout(line)

    def _create_header_cpu(self, parent_layout: QVBoxLayout) -> None:
        header = QVBoxLayout()
        header.setSpacing(4)
    
        line = QHBoxLayout()
            
        self._cpu_page_icon = QLabel()
        self._cpu_page_icon.setFixedSize(28, 28)
        self._cpu_page_icon.setScaledContents(True)
    
        self._title_cpu_label = QLabel()
        self._title_cpu_label.setObjectName("pageTitle")
    
        self._subtitle_cpu_label = QLabel()
        self._subtitle_cpu_label.setObjectName("pageSubtitle")
    
        header.addWidget(self._title_cpu_label)
        header.addWidget(self._subtitle_cpu_label)
    
        line.addWidget(self._cpu_page_icon)
        line.addLayout(header)
        parent_layout.addLayout(line)

    def _create_header_memory(self, parent_layout: QVBoxLayout) -> None:
        header = QVBoxLayout()
        header.setSpacing(4)
        
        line = QHBoxLayout()
                
        self._memory_page_icon = QLabel()
        self._memory_page_icon.setFixedSize(28, 28)
        self._memory_page_icon.setScaledContents(True)
        
        self._title_memory_label = QLabel()
        self._title_memory_label.setObjectName("pageTitle")
        
        self._subtitle_memory_label = QLabel()
        self._subtitle_memory_label.setObjectName("pageSubtitle")
        
        header.addWidget(self._title_memory_label)
        header.addWidget(self._subtitle_memory_label)
        
        line.addWidget(self._memory_page_icon)
        line.addLayout(header)
        parent_layout.addLayout(line)

    def _create_header_temperature(self, parent_layout: QVBoxLayout) -> None:
        header = QVBoxLayout()
        header.setSpacing(4)
        
        line = QHBoxLayout()
                
        self._temperature_page_icon = QLabel()
        self._temperature_page_icon.setFixedSize(28, 28)
        self._temperature_page_icon.setScaledContents(True)
        
        self._title_temperature_label = QLabel()
        self._title_temperature_label.setObjectName("pageTitle")
        
        self._subtitle_temperature_label = QLabel()
        self._subtitle_temperature_label.setObjectName("pageSubtitle")
        
        header.addWidget(self._title_temperature_label)
        header.addWidget(self._subtitle_temperature_label)
        
        line.addWidget(self._temperature_page_icon)
        line.addLayout(header)
        parent_layout.addLayout(line)

    # every user-visible text is set here, so it can be redone when the language changes
    def retranslate_ui(self) -> None:
        self._title_label.setText(self.tr("Dashboard"))
        self._subtitle_label.setText(self.tr("Real-time hardware telemetry and system overview"))

        self._title_cpu_label.setText(self.tr("CPU Usage Chart"))
        self._subtitle_cpu_label.setText(self.tr("Real-time processor load and clock history"))

        self._title_memory_label.setText(self.tr("Memory Usage Chart"))
        self._subtitle_memory_label.setText(self.tr("Real-time RAM and swap allocation history"))

        self._title_temperature_label.setText(self.tr("Temperature Chart"))
        self._subtitle_temperature_label.setText(self.tr("Real-time CPU and storage thermal sensors"))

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

        self._text_charts.setText(self.tr("Realtime Charts"))
        self._cpu_chart_card.set_title(self.tr("CPU Usage"))
        self._memory_chart_card.set_title(self.tr("Memory Usage"))
        self._temperature_chart_card.set_title(self.tr("Temperatures"))

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate_ui()
        super().changeEvent(event)

    def _exit_chart_focus(self) -> None:
        if self._stack.currentIndex() > 0:
            self._stack.setCurrentIndex(0)