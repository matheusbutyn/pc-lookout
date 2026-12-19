import psutil
from PySide6.QtCore import (
    QAbstractTableModel,
    QEvent,
    QModelIndex,
    QSortFilterProxyModel,
    Qt,
)
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)
from pclookout.core.models import ProcessInfo
import pclookout.ui.theme as theme

_COL_PID = 0
_COL_NAME = 1
_COL_CPU = 2
_COL_MEM_MB = 3
_COL_MEM_PCT = 4
_COL_STATUS = 5
_RIGHT_ALIGNED = {_COL_PID, _COL_CPU, _COL_MEM_MB, _COL_MEM_PCT}


class _ProcessTableModel(QAbstractTableModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._processes: list[ProcessInfo] = []
        self._headers = ["PID", "Name", "CPU", "Memory", "Memory %", "Status"]

    def set_headers(self, headers: list[str]) -> None:
        self._headers = headers
        self.headerDataChanged.emit(Qt.Orientation.Horizontal, 0, len(headers) - 1)

    def set_processes(self, processes: list[ProcessInfo]) -> None:
        self.beginResetModel()
        self._processes = processes
        self.endResetModel()

    def process_at(self, row: int) -> ProcessInfo | None:
        if 0 <= row < len(self._processes):
            return self._processes[row]
        return None

    def find_row_by_pid(self, pid: int) -> int:
        for i, proc in enumerate(self._processes):
            if proc.pid == pid:
                return i
        return -1

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self._processes)

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self._headers)

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            if 0 <= section < len(self._headers):
                return self._headers[section]
        return None

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        proc = self._processes[index.row()]
        col = index.column()

        if role == Qt.ItemDataRole.DisplayRole:
            if col == _COL_PID:
                return str(proc.pid)
            if col == _COL_NAME:
                return proc.name
            if col == _COL_CPU:
                return f"{proc.cpu_percent:.1f}%"
            if col == _COL_MEM_MB:
                return f"{proc.memory_mb:.1f} MB"
            if col == _COL_MEM_PCT:
                return f"{proc.memory_percent:.1f}%"
            if col == _COL_STATUS:
                return proc.status

        elif role == Qt.ItemDataRole.UserRole:
            if col == _COL_PID:
                return proc.pid
            if col == _COL_NAME:
                return proc.name.lower()
            if col == _COL_CPU:
                return proc.cpu_percent
            if col == _COL_MEM_MB:
                return proc.memory_mb
            if col == _COL_MEM_PCT:
                return proc.memory_percent
            if col == _COL_STATUS:
                return proc.status.lower()

        elif role == Qt.ItemDataRole.TextAlignmentRole:
            if col in _RIGHT_ALIGNED:
                return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            return int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        return None


class _ProcessFilterProxy(QSortFilterProxyModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._query = ""
        self.setSortRole(Qt.ItemDataRole.UserRole)
        self.setDynamicSortFilter(True)

    def set_query(self, text: str) -> None:
        self._query = text.strip().lower()
        self.invalidateFilter()

    def filterAcceptsRow(self, source_row: int, source_parent: QModelIndex) -> bool:
        if not self._query:
            return True
        model: _ProcessTableModel = self.sourceModel()
        proc = model.process_at(source_row)
        if proc is None:
            return False
        return self._query in proc.name.lower() or self._query in str(proc.pid)


class ProcessesView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("processesView")  # for QSS

        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 28, 36, 28)
        layout.setSpacing(16)

        self._create_header(layout)
        self._create_toolbar(layout)
        self._create_table(layout)

        self._update_count_label()
        self.retranslate_ui()

    def _create_header(self, parent_layout: QVBoxLayout) -> None:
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

    def _create_toolbar(self, parent_layout: QVBoxLayout) -> None:
        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)

        self._search_input = QLineEdit()
        self._search_input.setObjectName("searchInput")
        self._search_input.setClearButtonEnabled(True)
        self._search_input.setMaximumWidth(320)
        self._search_input.textChanged.connect(self._on_search_changed)

        self._count_label = QLabel()
        self._count_label.setObjectName("cardDetail")

        self._end_btn = QPushButton()
        self._end_btn.setObjectName("dangerButton")
        self._end_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._end_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._end_btn.setEnabled(False)
        self._end_btn.clicked.connect(self._on_end_process)

        toolbar.addWidget(self._search_input)
        toolbar.addWidget(self._count_label)
        toolbar.addStretch()
        toolbar.addWidget(self._end_btn)
        parent_layout.addLayout(toolbar)

    def _create_table(self, parent_layout: QVBoxLayout) -> None:
        card = QFrame()
        card.setObjectName("tableCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(0, 0, 0, 0)

        self._model = _ProcessTableModel(self)
        self._proxy = _ProcessFilterProxy(self)
        self._proxy.setSourceModel(self._model)

        self._table = QTableView()
        self._table.setObjectName("processTable")
        self._table.setModel(self._proxy)
        self._table.setSortingEnabled(True)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setShowGrid(False)
        self._table.setFrameShape(QFrame.Shape.NoFrame)
        self._table.verticalHeader().setVisible(False)
        self._table.verticalHeader().setDefaultSectionSize(32)

        header = self._table.horizontalHeader()
        header.setHighlightSections(False)
        header.setSectionResizeMode(_COL_PID, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(_COL_NAME, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(_COL_CPU, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(_COL_MEM_MB, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(_COL_MEM_PCT, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(_COL_STATUS, QHeaderView.ResizeMode.ResizeToContents)

        # default sort by CPU descending
        self._table.sortByColumn(_COL_CPU, Qt.SortOrder.DescendingOrder)
        self._table.selectionModel().selectionChanged.connect(self._on_selection_changed)

        card_layout.addWidget(self._table)
        parent_layout.addWidget(card, stretch=1)

    def _selected_process(self) -> ProcessInfo | None:
        indexes = self._table.selectionModel().selectedRows()
        if not indexes:
            return None
        source_index = self._proxy.mapToSource(indexes[0])
        return self._model.process_at(source_index.row())

    def _on_selection_changed(self) -> None:
        self._end_btn.setEnabled(self._selected_process() is not None)

    def _on_search_changed(self, text: str) -> None:
        self._proxy.set_query(text)
        self._update_count_label()

    def _update_count_label(self) -> None:
        shown = self._proxy.rowCount()
        total = self._model.rowCount()
        if shown == total:
            self._count_label.setText(self.tr("%1 processes").replace("%1", str(total)))
        else:
            self._count_label.setText(
                self.tr("%1 of %2 processes").replace("%1", str(shown)).replace("%2", str(total))
            )

    def _on_end_process(self) -> None:
        proc = self._selected_process()
        if proc is None:
            return

        reply = QMessageBox.question(
            self,
            self.tr("End Process"),
            self.tr("Terminate '%1' (PID %2)?")
            .replace("%1", proc.name)
            .replace("%2", str(proc.pid)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            psutil.Process(proc.pid).terminate()
        except psutil.NoSuchProcess:
            QMessageBox.information(
                self,
                self.tr("Process Not Found"),
                self.tr("Process %1 is no longer running.").replace("%1", str(proc.pid)),
            )
        except psutil.AccessDenied:
            QMessageBox.warning(
                self,
                self.tr("Access Denied"),
                self.tr("You do not have permission to terminate '%1' (PID %2).")
                .replace("%1", proc.name)
                .replace("%2", str(proc.pid)),
            )

    def update_icons(self, colors: dict[str, str]) -> None:
        pixmap = theme.load_pixmap("processes-menu-icon.svg", colors["text_muted"], size=28)
        self._processes_icon.setPixmap(pixmap)

    def update_processes(self, processes: list[ProcessInfo]) -> None:
        selected = self._selected_process()
        selected_pid = selected.pid if selected is not None else None

        self._model.set_processes(processes)
        self._update_count_label()

        # restore selection on the same PID after refreshing
        if selected_pid is not None:
            src_row = self._model.find_row_by_pid(selected_pid)
            if src_row != -1:
                proxy_idx = self._proxy.mapFromSource(self._model.index(src_row, 0))
                if proxy_idx.isValid():
                    self._table.selectRow(proxy_idx.row())
                    return
        self._end_btn.setEnabled(False)

    # every user-visible text is set here, so it can be redone when the language changes
    def retranslate_ui(self) -> None:
        self._title_label.setText(self.tr("Processes"))
        self._subtitle_label.setText(self.tr("Sortable table with search and closure of processes"))
        self._search_input.setPlaceholderText(self.tr("Search by name or PID..."))
        self._end_btn.setText(self.tr("End Process"))

        self._model.set_headers([
            self.tr("PID"),
            self.tr("Name"),
            self.tr("CPU"),
            self.tr("Memory"),
            self.tr("Memory %"),
            self.tr("Status"),
        ])
        self._update_count_label()

    def changeEvent(self, event) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate_ui()
        super().changeEvent(event)
