from collections import deque
from typing import Callable
from PySide6.QtCharts import QCategoryAxis, QChart, QChartView, QLineSeries, QValueAxis
from PySide6.QtCore import QMargins, QPointF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
import pclookout.ui.theme as theme

_SERIES_PALETTE = ("bg-menu-btn", "accent")


class ChartDetailView(QWidget):
    """Full-screen detail page for a single real-time chart."""

    back_requested = Signal()

    def __init__(
        self,
        y_min: float = 0.0,
        y_max: float = 100.0,
        unit: str = "%",
        series_keys: tuple[str, ...] = ("value",),
        max_points: int = 60,
        parent=None,
    ):
        super().__init__(parent)
        self._max_points = max_points
        self._unit = unit
        self._transform: Callable[[float], float] = lambda v: v

        outer = QVBoxLayout(self)
        outer.setContentsMargins(36, 28, 36, 28)
        outer.setSpacing(20)

        # Header: icon + title/subtitle + right-aligned back button
        line = QHBoxLayout()
        self._icon_label = QLabel()
        self._icon_label.setFixedSize(28, 28)
        self._icon_label.setScaledContents(True)

        header = QVBoxLayout()
        header.setSpacing(4)
        self._title_label = QLabel()
        self._title_label.setObjectName("pageTitle")
        self._subtitle_label = QLabel()
        self._subtitle_label.setObjectName("pageSubtitle")
        header.addWidget(self._title_label)
        header.addWidget(self._subtitle_label)

        self._back_btn = QPushButton()
        self._back_btn.setObjectName("backButton")
        self._back_btn.setIconSize(QSize(16, 16))
        self._back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._back_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._back_btn.clicked.connect(self.back_requested.emit)

        line.addWidget(self._icon_label)
        line.addLayout(header)
        line.addStretch()
        line.addWidget(self._back_btn, alignment=Qt.AlignmentFlag.AlignVCenter)
        outer.addLayout(line)

        # Chart card
        card = QFrame()
        card.setObjectName("chartCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 12, 12, 12)

        self._chart = QChart()
        self._chart.setMargins(QMargins(8, 8, 8, 8))
        self._chart.legend().setVisible(len(series_keys) > 1)
        self._chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)

        self._axis_x = QValueAxis()
        self._axis_x.setRange(0, max_points - 1)
        self._axis_x.setLabelsVisible(False)
        self._axis_x.setTickCount(7)

        # QCategoryAxis avoids QtCharts QValueAxis.setLabelFormat() UTF-8 mangling of "°"
        self._axis_y = QCategoryAxis()
        self._axis_y.setLabelsPosition(QCategoryAxis.AxisLabelsPosition.AxisLabelsPositionOnValue)
        self.set_y_axis(y_min, y_max, unit)

        self._chart.addAxis(self._axis_x, Qt.AlignmentFlag.AlignBottom)
        self._chart.addAxis(self._axis_y, Qt.AlignmentFlag.AlignLeft)

        self._series: dict[str, QLineSeries] = {}
        self._history: dict[str, deque[float]] = {}
        for key in series_keys:
            series = QLineSeries()
            series.setName(key)
            self._chart.addSeries(series)
            series.attachAxis(self._axis_x)
            series.attachAxis(self._axis_y)
            self._series[key] = series
            self._history[key] = deque(maxlen=max_points)

        self._chart_view = QChartView(self._chart)
        self._chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._chart_view.setFrameShape(QFrame.Shape.NoFrame)
        card_layout.addWidget(self._chart_view)

        outer.addWidget(card, stretch=1)

    def set_header(self, title: str, subtitle: str, back_text: str) -> None:
        self._title_label.setText(title)
        self._subtitle_label.setText(subtitle)
        self._back_btn.setText(" " + back_text)

    def set_series_names(self, names: dict[str, str]) -> None:
        for key, label in names.items():
            if key in self._series:
                self._series[key].setName(label)

    def set_icons(self, page_pixmap, back_pixmap) -> None:
        self._icon_label.setPixmap(page_pixmap)
        self._back_btn.setIcon(QIcon(back_pixmap))

    def apply_theme(self, colors: dict[str, str]) -> None:
        surface = QColor(colors["surface"])
        border = QColor(colors["border"])
        muted = QColor(colors["text_muted"])

        self._chart.setBackgroundBrush(surface)
        self._chart.setPlotAreaBackgroundVisible(False)
        self._chart_view.setBackgroundBrush(surface)
        self._chart.legend().setLabelColor(QColor(colors["text"]))
        self._chart.legend().setFont(theme.get_font("medium", 12))

        axis_font = theme.get_font("regular", 11)
        grid_pen = QPen(border, 1)
        for axis in (self._axis_x, self._axis_y):
            axis.setLinePen(grid_pen)
            axis.setGridLinePen(grid_pen)
            axis.setLabelsColor(muted)
            axis.setLabelsFont(axis_font)

        for idx, series in enumerate(self._series.values()):
            color_key = _SERIES_PALETTE[idx % len(_SERIES_PALETTE)]
            series.setPen(QPen(QColor(colors[color_key]), 2.5))

    def set_y_axis(self, y_min: float, y_max: float, unit: str) -> None:
        self._unit = unit
        for label in list(self._axis_y.categoriesLabels()):
            self._axis_y.remove(label)
        self._axis_y.setRange(y_min, y_max)
        steps = 4
        for i in range(steps + 1):
            val = y_min + (y_max - y_min) * (i / steps)
            self._axis_y.append(f"{val:.0f} {unit}", val)

    def set_transform(self, fn: Callable[[float], float]) -> None:
        self._transform = fn
        for key, hist in self._history.items():
            offset = self._max_points - len(hist)
            self._series[key].replace([QPointF(offset + i, fn(v)) for i, v in enumerate(hist)])

    def add_points(self, values: dict[str, float | None]) -> None:
        for key, val in values.items():
            if key not in self._history or val is None:
                continue
            hist = self._history[key]
            hist.append(float(val))
            offset = self._max_points - len(hist)
            self._series[key].replace(
                [QPointF(offset + i, self._transform(v)) for i, v in enumerate(hist)]
            )