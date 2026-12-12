from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QStackedWidget, QButtonGroup
)
from pclookout.ui.views.dashboard_view import DashboardView
from pclookout.ui.views.settings_view import SettingsView
import pclookout.ui.theme as theme

# main window, centers all widgets in it
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._resolution = {"width": 1280, "height": 720}
        
        self.resize(self.resolution_width, self.resolution_height)
        self.setMinimumWidth(self.resolution_width)
        self.setMinimumHeight(self.resolution_height)
        self.setWindowTitle("PCLookout")

        # main container
        container = QWidget()
        main_layout = QHBoxLayout(container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # lateral menu
        sidebar = QWidget()
        sidebar.setObjectName("sidebar") # to style in .qss
        sidebar_layout = QVBoxLayout(sidebar)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)

        # stacked content area
        self.pages = QStackedWidget()

        # All views instantiated at once
        self.dashboard_view = DashboardView()
        self.settings_view = SettingsView()

        self._add_page("Dashboard", self.dashboard_view, sidebar_layout, index=0)
        self._add_page("Configurações", self.settings_view, sidebar_layout, index=1)

        sidebar_layout.addStretch() # buttons pushed up

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages, stretch=1)

        self.setCentralWidget(container)
        self.nav_group.button(0).setChecked(True)

    # add new buttons to the vertical box
    def _add_page(self, title: str, widget: QWidget, layout: QVBoxLayout, index: int):
        btn = QPushButton(title)
        btn.setCheckable(True)
        btn.clicked.connect(lambda: self.pages.setCurrentIndex(index))

        self.nav_group.addButton(btn, index)
        layout.addWidget(btn)
        self.pages.addWidget(widget)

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
    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    theme.apply_theme(app, "dark")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
