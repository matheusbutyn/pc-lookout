from PySide6.QtWidgets import QWidget, QVBoxLayout, QComboBox, QFormLayout, QLabel
from PySide6.QtCore import Signal, QEvent

class SettingsView(QWidget):
    # signals must be class attributes, not created inside __init__
    theme_changed = Signal(str)    # "dark" / "light" / "system"
    language_changed = Signal(str) # "en_US" / "pt_BR" / ... / "system"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("settingsView")   # for QSS

        self._layout = QVBoxLayout(self)

        self._create_theme_combo()
        self._create_language_combo()

        self._layout.addStretch()          # push all up

        self.retranslate_ui()

    # every user-visible text is set here, so it can be redone when the language changes
    def retranslate_ui(self):
        self._theme_form.labelForField(self._theme_combo).setText(self.tr("Theme:"))
        self._theme_combo.setItemText(0, self.tr("Dark"))
        self._theme_combo.setItemText(1, self.tr("Light"))
        self._theme_combo.setItemText(2, self.tr("System"))

        self._language_form.labelForField(self._language_combo).setText(self.tr("Language:"))
        # language names stay in their own language, so only "System" is translated
        self._language_combo.setItemText(2, self.tr("System"))

    def changeEvent(self, event):
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate_ui()
        super().changeEvent(event)

    def _on_theme_changed(self):
        self.theme_changed.emit(self._theme_combo.currentData())

    def set_current_language(self, name: str):
        # blockSignals: just show the value, without emitting language_changed
        self._language_combo.blockSignals(True)
        self._language_combo.setCurrentIndex(max(self._language_combo.findData(name), 0))
        self._language_combo.blockSignals(False)

    def set_current_theme(self, name: str):
        # blockSignals: just show the value, without emitting theme_changed
        self._theme_combo.blockSignals(True)
        self._theme_combo.setCurrentIndex(max(self._theme_combo.findData(name), 0))
        self._theme_combo.blockSignals(False)

    def _on_language_changed(self):
        self.language_changed.emit(self._language_combo.currentData())

    def _create_theme_combo(self):
        self._theme_combo = QComboBox()
        self._theme_combo.addItem("", "dark")    # text (set in retranslate_ui) and value
        self._theme_combo.addItem("", "light")
        self._theme_combo.addItem("", "system")
        self._theme_combo.currentIndexChanged.connect(self._on_theme_changed)

        self._theme_form = QFormLayout()
        self._label_combo_theme = QLabel("")
        self._theme_form.addRow(self._label_combo_theme, self._theme_combo)

        self._layout.addLayout(self._theme_form)

    def _create_language_combo(self):
        self._language_combo = QComboBox()
        self._language_combo.addItem("English (United States)", "en_US")
        self._language_combo.addItem("Português (Brasil)", "pt_BR")
        self._language_combo.addItem("", "system")
        self._language_combo.currentIndexChanged.connect(self._on_language_changed)

        self._language_form = QFormLayout()
        self._label_combo_language = QLabel("")
        self._language_form.addRow(self._label_combo_language, self._language_combo)

        self._layout.addLayout(self._language_form)
