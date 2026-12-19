import sys
import ctypes
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QStackedWidget, QButtonGroup, QApplication
)
from PySide6.QtCore import (Qt, QSize, QSettings, QEvent, QCoreApplication, QLocale)
from PySide6.QtGui import QIcon, QGuiApplication

from pclookout.ui.views.dashboard_view import DashboardView
from pclookout.ui.views.processes_view import ProcessesView
from pclookout.ui.views.settings_view import SettingsView

import pclookout.config as config
import pclookout.ui.theme as theme
import pclookout.ui.i18n as i18n

from pclookout.workers.monitor_worker import MonitorWorker
from pclookout.workers.process_worker import ProcessWorker

# main window, centers all widgets in it
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._resolution = {"width": config.DEFAULT_WIDTH, "height": config.DEFAULT_HEIGHT}
        
        self.resize(self.resolution_width, self.resolution_height)
        self.setMinimumWidth(self.resolution_width)
        self.setMinimumHeight(self.resolution_height)
        self.setWindowTitle(config.APP_NAME)

        # main container
        container = QWidget()
        main_layout = QHBoxLayout(container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # lateral menu
        sidebar = QWidget()
        sidebar.setObjectName("sidebar") # to style in .qss
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 16, 12, 16)
        sidebar_layout.setSpacing(4)
        self._nav_icons = []  # (button, icon file) to repaint on theme change
        self._nav_buttons = []  # to retranslate their texts

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)

        # stacked content area
        self.pages = QStackedWidget()

        # All views instantiated at once
        self.dashboard_view = DashboardView()
        self.processes_view = ProcessesView()
        self.settings_view = SettingsView()

        # listen changes in the settings view
        self.settings_view.theme_changed.connect(self.set_theme)
        self.settings_view.language_changed.connect(self.set_language)
        self.settings_view.temp_unit_changed.connect(self.set_temp_unit)

        self._add_page(self.dashboard_view, sidebar_layout, 0, "dashboard-menu-icon.svg")
        self._add_page(self.processes_view, sidebar_layout, 1, "processes-menu-icon.svg")
        self._add_page(self.settings_view, sidebar_layout, 2, "settings-menu-icon.svg")

        sidebar_layout.addStretch() # buttons pushed up

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages, stretch=1)

        self.setCentralWidget(container)
        self.nav_group.button(0).setChecked(True)

        self.retranslate_ui()

        self._monitor_worker = MonitorWorker(interval_ms=1000, parent=self)
        self._monitor_worker.metrics_updated.connect(self.dashboard_view.update_metrics)
        self._monitor_worker.start()

        self._process_worker = ProcessWorker(interval_ms=2000, parent=self)
        self._process_worker.processes_updated.connect(self.processes_view.update_processes)

        self.pages.currentChanged.connect(self._on_page_changed)

    def closeEvent(self, event):
        self._monitor_worker.stop()
        self._process_worker.stop()
        super().closeEvent(event)

    # every user-visible text is set here, so it can be redone when the language changes
    def retranslate_ui(self):
        # space gives a gap between icon and text
        self._nav_buttons[0].setText(" " + self.tr("Dashboard"))
        self._nav_buttons[1].setText(" " + self.tr("Processes"))
        self._nav_buttons[2].setText(" " + self.tr("Settings"))

    def changeEvent(self, event):
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate_ui()
        super().changeEvent(event)

    # set app theme
    def set_theme(self, name: str):
        colors = theme.apply_theme(QApplication.instance(), name)
        self.update_icons(colors)
        QSettings().setValue("theme", name)

    # set app language (widgets retranslate themselves on QEvent.LanguageChange)
    def set_language(self, name: str):
        i18n.apply_language(QApplication.instance(), name)
        QSettings().setValue("language", name)

    def set_temp_unit(self, choice: str):
        resolved = choice
        if choice == "system":
            ms = QLocale.system().measurementSystem()
            resolved = "fahrenheit" if ms == QLocale.MeasurementSystem.ImperialUSSystem else "celsius"
        self.dashboard_view.set_temperature_unit(resolved)
        QSettings().setValue("temp_unit", choice)

    # add new buttons to the vertical box
    def _add_page(self, widget: QWidget, layout: QVBoxLayout, index: int, icon_file: str):
        btn = QPushButton()  # text is set in retranslate_ui
        btn.setCheckable(True)
        btn.setIconSize(QSize(20, 20))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._nav_icons.append((btn, icon_file))
        self._nav_buttons.append(btn)
        btn.clicked.connect(lambda: self.pages.setCurrentIndex(index))

        self.nav_group.addButton(btn, index)
        layout.addWidget(btn)
        self.pages.addWidget(widget)

    def update_icons(self, colors: dict[str, str]):
        for btn, icon_file in self._nav_icons:
            # icon color when checked (see icon_checked in the theme JSON)
            checked = colors.get("icon_checked", colors["text"])
            btn.setIcon(theme.load_icon(icon_file, colors["text"], checked))
        self.settings_view.update_icons(colors)
        self.processes_view.update_icons(colors)
        self.dashboard_view.update_icons(colors)

    def _on_page_changed(self, index: int) -> None:
        if self.pages.widget(index) is self.processes_view:
            if not self._process_worker.isRunning():
                self._process_worker.start()
        else:
            if self._process_worker.isRunning():
                self._process_worker.stop()

    @property
    def resolution_width(self) -> int:
        return self._resolution["width"]

    @resolution_width.setter
    def resolution_width(self, new_resolution_width: int):
        self._resolution["width"] = new_resolution_width

    @property
    def resolution_height(self) -> int:
        return self._resolution["height"]
    
    @resolution_height.setter
    def resolution_height(self, new_resolution_height: int):
        self._resolution["height"] = new_resolution_height


def main() -> int:
    # must be set before the first QSettings() (defines where the file is saved)
    QCoreApplication.setOrganizationName(config.ORG_NAME)
    QCoreApplication.setApplicationName(config.APP_NAME)
    
    QGuiApplication.setDesktopFileName(config.DESKTOP_FILE)

    app = QApplication(sys.argv)

    # Windows verification, to apply icon
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(config.APP_ID)

    icon_name = "window-pc-lookout.ico" if sys.platform == "win32" else "logo-pc-lookout.png"
    app.setWindowIcon(QIcon(str(config.ICONS_DIR / icon_name)))  # set for all the windows

    theme_name = QSettings().value("theme", config.DEFAULT_THEME, type=str)
    if theme_name not in ("dark", "light", "system"):  # invalid/corrupted value
        theme_name = config.DEFAULT_THEME

    language_name = i18n.normalize(QSettings().value("language", config.DEFAULT_LANGUAGE, type=str))
    i18n.apply_language(app, language_name)  # before creating the window

    temp_unit = config.normalize_temp_unit(QSettings().value("temp_unit", config.DEFAULT_TEMP_UNIT, type=str))

    theme.load_fonts()                                  # load fonts before apply theme
    window = MainWindow()
    window.settings_view.set_current_theme(theme_name)  # combo shows the saved theme
    window.set_theme(theme_name)                        # applies QSS and icons

    window.settings_view.set_current_language(language_name) # combo shows the language theme
    window.settings_view.set_current_temp_unit(temp_unit)
    window.set_temp_unit(temp_unit)

    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
