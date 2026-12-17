from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout


class RealtimeChart(QFrame):
    """Card container for a real-time chart with icon, title, and expand button."""

    expand_requested = Signal()

    def __init__(self, title: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("realtimeChart")  # styled in base.qss
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(8)

        self._type_icon = QLabel()
        self._type_icon.setFixedSize(20, 20)
        self._type_icon.setScaledContents(True)

        self._title_label = QLabel(title)
        self._title_label.setObjectName("cardChartTitle")

        self._expand_btn = QPushButton()
        self._expand_btn.setObjectName("arrowDashboard")
        self._expand_btn.setFixedSize(24, 24)
        self._expand_btn.setIconSize(QSize(14, 14))
        self._expand_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._expand_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._expand_btn.clicked.connect(self.expand_requested.emit)

        header.addWidget(self._type_icon)
        header.addWidget(self._title_label)
        header.addStretch()
        header.addWidget(self._expand_btn)

        layout.addLayout(header)

    def set_title(self, title: str) -> None:
        self._title_label.setText(title)

    def set_type_icon(self, pixmap) -> None:
        self._type_icon.setPixmap(pixmap)

    def set_expand_icon(self, pixmap) -> None:
        self._expand_btn.setIcon(QIcon(pixmap))