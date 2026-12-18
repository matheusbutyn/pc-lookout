from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import QEvent
import pclookout.ui.theme as theme

class ProcessesView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("processesView")  # for QSS
        
        outer = QVBoxLayout(self)
        outer.setContentsMargins(36, 28, 36, 28)
        outer.setSpacing(0)
        
        # keep content within a comfortable reading width on wide windows
        content = QWidget()
        content.setMaximumWidth(720)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        self._create_header(layout)

        outer.addWidget(content)
        outer.addStretch()  # push everything to the top

        self.retranslate_ui()

    # create processes header
    def _create_header(self, parent_layout: QVBoxLayout):
        header = QVBoxLayout()
        header.setSpacing(4)

        line = QHBoxLayout()

        self._processes_icon = QLabel()
        self._processes_icon.setFixedSize(28, 28)
        self._processes_icon.setScaledContents(True)

        self._title_label = QLabel()
        self._title_label.setObjectName("pageTitle")

        self._subtitle_label = QLabel()
        self._subtitle_label.setObjectName("pageSubtitle")

        header.addWidget(self._title_label)
        header.addWidget(self._subtitle_label)

        line.addWidget(self._processes_icon)
        line.addLayout(header)
        parent_layout.addLayout(line)

    def update_icons(self, colors: dict[str, str]) -> None:
        pixmap = theme.load_pixmap("processes-menu-icon.svg", colors["text_muted"], size=28)
        self._processes_icon.setPixmap(pixmap)

    # every user-visible text is set here, so it can be redone when the language changes
    def retranslate_ui(self):
        self._title_label.setText(self.tr("Processes"))
        self._subtitle_label.setText(self.tr("Sortable table with search and closure of processes"))

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate_ui()
        super().changeEvent(event)