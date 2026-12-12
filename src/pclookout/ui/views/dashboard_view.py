from PySide6.QtWidgets import QWidget, QGridLayout
class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboardView")   # para o QSS
        layout = QGridLayout(self)