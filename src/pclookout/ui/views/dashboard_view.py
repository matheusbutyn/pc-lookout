from PySide6.QtWidgets import (QWidget, QGridLayout, QVBoxLayout, QLabel)
from PySide6.QtCore import (QEvent)
from PySide6.QtCore import Qt
class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboardView")   # para o QSS
        
        outer = QVBoxLayout(self)
        outer.setContentsMargins(36, 28, 36, 28)
        outer.setSpacing(0)
        
        # keep content within a comfortable reading width on wide windows
        content = QWidget()
        content.setMaximumWidth(720)
        layout = QGridLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        self._create_header(layout)
        
        outer.addWidget(content)
        outer.addStretch()  # push everything to the top
        
        self.retranslate_ui()

    # create settings header
    def _create_header(self, parent_layout: QGridLayout):
        header = QVBoxLayout()
        header.setSpacing(4)

        self._title_label = QLabel()
        self._title_label.setObjectName("pageTitle")

        self._subtitle_label = QLabel()
        self._subtitle_label.setObjectName("pageSubtitle")

        header.addWidget(self._title_label)
        header.addWidget(self._subtitle_label)
        parent_layout.addLayout(header, 0, 0)

    # every user-visible text is set here, so it can be redone when the language changes
    def retranslate_ui(self):
        self._title_label.setText(self.tr("Dashboard"))
        self._subtitle_label.setText(self.tr("Real-time hardware telemetry and system overview"))
    
    def changeEvent(self, event):
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate_ui()
        super().changeEvent(event)