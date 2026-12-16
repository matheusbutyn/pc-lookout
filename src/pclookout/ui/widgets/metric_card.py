from PySide6.QtCore import Qt, QRectF, QSize, Signal
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QToolTip, QVBoxLayout, QWidget, QPushButton


class _ScaleBar(QWidget):
    """Fixed color-scale bar (green -> yellow -> red) with a sliding circular indicator."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0.0
        self.setFixedHeight(16)

    def setValue(self, value: float) -> None:
        clamped = max(0.0, min(100.0, float(value)))
        if clamped != self._value:
            self._value = clamped
            self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        radius = 5.5
        track_height = 6.0
        left = radius
        right = max(left + 1.0, self.width() - radius)
        track_y = (self.height() - track_height) / 2.0

        track_rect = QRectF(left, track_y, right - left, track_height)
        gradient = QLinearGradient(track_rect.left(), 0, track_rect.right(), 0)
        gradient.setColorAt(0.0, QColor("#22c55e"))   # green
        gradient.setColorAt(0.5, QColor("#eab308"))   # yellow
        gradient.setColorAt(0.8, QColor("#f97316"))   # orange
        gradient.setColorAt(1.0, QColor("#ef4444"))   # red

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(gradient)
        painter.drawRoundedRect(track_rect, track_height / 2.0, track_height / 2.0)

        # sliding indicator
        cx = left + (self._value / 100.0) * (right - left)
        cy = self.height() / 2.0
        painter.setBrush(QColor("#ffffff"))
        painter.setPen(QPen(QColor("#18181b"), 2.0))
        painter.drawEllipse(QRectF(cx - radius, cy - radius, radius * 2, radius * 2))


class _InfoIcon(QLabel):
    """Small info icon that shows its tooltip immediately on hover or click (works reliably on Wayland)."""

    def enterEvent(self, event) -> None:
        if self.toolTip():
            QToolTip.showText(event.globalPosition().toPoint(), self.toolTip(), self)
        super().enterEvent(event)

    def mousePressEvent(self, event) -> None:
        if self.toolTip():
            QToolTip.showText(event.globalPosition().toPoint(), self.toolTip(), self)
        super().mousePressEvent(event)

    def leaveEvent(self, event) -> None:
        QToolTip.hideText()
        super().leaveEvent(event)

class _ArrowIcon(QPushButton):
    """Arrow icon used to navigate into the card options"""
    def enterEvent(self, event) -> None:
        if self.toolTip():
            QToolTip.showText(event.globalPosition().toPoint(), self.toolTip(), self)
        super().enterEvent(event)
        
    def mousePressEvent(self, event) -> None:
        if self.toolTip():
            QToolTip.showText(event.globalPosition().toPoint(), self.toolTip(), self)
        super().mousePressEvent(event)
        
    def leaveEvent(self, event) -> None:
        QToolTip.hideText()
        super().leaveEvent(event)


class MetricCard(QFrame):
    """Reusable summary card with title, optional subtitle/main value, variable rows, and progress bar."""

    index_changed = Signal(int)

    def __init__(
        self,
        title: str = "",
        show_main_value: bool = True,
        show_progress: bool = True,
        show_arrows: bool = False,
        parent=None,
    ):
        self._index = 0
        self._count = 1
        super().__init__(parent)
        self.setObjectName("metricCard")  # styled in base.qss

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(8)

        # header section (fixed height so title + optional subtitle align across all cards)
        header_box = QWidget()
        header_box.setFixedHeight(42)
        header_layout = QVBoxLayout(header_box)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(2)

        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(6)

        self._type_icon = QLabel()
        self._type_icon.setFixedSize(14, 14)
        self._type_icon.setScaledContents(True)

        self._title_label = QLabel(title)
        self._title_label.setObjectName("cardTitle")

        self._info_icon = _InfoIcon()
        self._info_icon.setFixedSize(14, 14)
        self._info_icon.setScaledContents(True)
        self._info_icon.setCursor(Qt.CursorShape.WhatsThisCursor)
        self._info_icon.hide()

        title_row.addWidget(self._type_icon)
        title_row.addWidget(self._title_label)
        title_row.addWidget(self._info_icon)
        title_row.addStretch()

        self._arrows: dict[str, _ArrowIcon] | None = None
        if show_arrows:
            self._arrows = {
                "left": _ArrowIcon(),
                "right": _ArrowIcon()
            }
            for side, button in self._arrows.items():
                button.setObjectName("arrowDashboard")
                button.setFixedSize(22, 22)
                button.setIconSize(QSize(14, 14))
                button.setCursor(Qt.CursorShape.PointingHandCursor)
                button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                button.clicked.connect(lambda _checked=False, s=side: self._actual_index(s))

                title_row.addWidget(button)

        header_layout.addLayout(title_row)

        self._subtitle_label = QLabel("")
        self._subtitle_label.setObjectName("cardDetail")
        header_layout.addWidget(self._subtitle_label)
        header_layout.addStretch()
        layout.addWidget(header_box)

        # main value section (fixed height so detail rows start at the same Y on every card)
        value_box = QWidget()
        value_box.setFixedHeight(36)
        value_layout = QVBoxLayout(value_box)
        value_layout.setContentsMargins(0, 0, 0, 0)
        value_layout.setSpacing(0)

        self._value_label: QLabel | None = None
        if show_main_value:
            self._value_label = QLabel("--")
            self._value_label.setObjectName("cardValue")
            value_layout.addWidget(self._value_label)
        layout.addWidget(value_box)

        # details + bottom scale bar section
        self._rows_layout = QVBoxLayout()
        self._rows_layout.setContentsMargins(0, 4, 0, 0)
        self._rows_layout.setSpacing(4)
        self._rows: dict[str, tuple[QLabel, QLabel]] = {}
        layout.addLayout(self._rows_layout)
        layout.addStretch()

        self._progress: _ScaleBar | None = None
        if show_progress:
            self._progress = _ScaleBar()
            layout.addSpacing(4)
            layout.addWidget(self._progress)

    def current_index(self) -> int:
        return self._index

    def set_item_count(self, count: int) -> None:
        self._count = max(1, count)
        if self._index >= self._count:
            self._index = self._count - 1

    def _actual_index(self, side: str) -> None:
        new_index = self._index
        if side == "left" and self._index > 0:
            new_index -= 1
        elif side == "right" and self._index < self._count - 1:
            new_index += 1
        if new_index != self._index:
            self._index = new_index
            self.index_changed.emit(self._index)

    def set_title(self, title: str) -> None:
        self._title_label.setText(title)

    def set_info_icon(self, pixmap) -> None:
        self._info_icon.setPixmap(pixmap)

    def set_type_icon(self, pixmap) -> None:
        self._type_icon.setPixmap(pixmap)

    def set_arrow_button(self, pixmap, side) -> None: 
        self._arrows[side].setIcon(pixmap)

    def set_info_tooltip(self, text: str) -> None:
        self._info_icon.setToolTip(text)
        self._info_icon.setVisible(bool(text))

    def set_subtitle(self, text: str) -> None:
        self._subtitle_label.setText(text)

    def set_labels(self, labels: dict[str, str]) -> None:
        """Create rows for new keys and update row label texts (safe to call on retranslate_ui)."""
        for key, text in labels.items():
            if key not in self._rows:
                row = QHBoxLayout()
                row.setContentsMargins(0, 0, 0, 0)
                row.setSpacing(8)

                key_label = QLabel(text)
                key_label.setObjectName("cardRowLabel")

                val_label = QLabel("--")
                val_label.setObjectName("cardRowValue")
                val_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

                row.addWidget(key_label)
                row.addStretch()
                row.addWidget(val_label)
                self._rows_layout.addLayout(row)
                self._rows[key] = (key_label, val_label)
            else:
                self._rows[key][0].setText(text)

    def update_values(
        self,
        values: dict[str, str] | None = None,
        main_value: str | None = None,
        progress: int | None = None,
    ) -> None:
        """Update displayed values without recreating widgets."""
        if main_value is not None and self._value_label is not None:
            self._value_label.setText(main_value)

        if values:
            for key, val in values.items():
                if key in self._rows:
                    self._rows[key][1].setText(val)

        if progress is not None and self._progress is not None:
            self._progress.setValue(max(0, min(100, int(progress))))
