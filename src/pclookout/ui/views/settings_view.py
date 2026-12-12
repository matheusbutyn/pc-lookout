from PySide6.QtWidgets import QWidget, QVBoxLayout
class SettingsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("settingsView")   # para o QSS
        layout = QVBoxLayout(self)