from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QLabel, QFrame
)
from PySide6.QtCore import Signal, QEvent, Qt
import pclookout.ui.theme as theme


class SettingsView(QWidget):
    # signals must be class attributes, not created inside __init__
    theme_changed = Signal(str)     # "dark" / "light" / "system"
    language_changed = Signal(str)  # "en_US" / "pt_BR" / ... / "system"
    temp_unit_changed = Signal(str) # "celsius" / "fahrenheit" / "system"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("settingsView")  # for QSS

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
        self._create_appearance_section(layout)

        outer.addWidget(content)
        outer.addStretch()  # push everything to the top

        self.retranslate_ui()

    # create settings header
    def _create_header(self, parent_layout: QVBoxLayout):
        header = QVBoxLayout()
        header.setSpacing(4)

        line = QHBoxLayout()

        self._settings_icon = QLabel()
        self._settings_icon.setFixedSize(28, 28)
        self._settings_icon.setScaledContents(True)

        self._title_label = QLabel()
        self._title_label.setObjectName("pageTitle")

        self._subtitle_label = QLabel()
        self._subtitle_label.setObjectName("pageSubtitle")

        header.addWidget(self._title_label)
        header.addWidget(self._subtitle_label)

        line.addWidget(self._settings_icon)
        line.addLayout(header)
        parent_layout.addLayout(line)

    # create appearance section, including theme and language boxes 
    def _create_appearance_section(self, parent_layout: QVBoxLayout):
        section = QVBoxLayout()
        section.setSpacing(8)

        self._appearance_title = QLabel()
        self._appearance_title.setObjectName("sectionTitle")
        section.addWidget(self._appearance_title)

        card = QFrame()
        card.setObjectName("settingsCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(0)

        self._theme_combo = QComboBox()
        self._theme_combo.addItem("", "dark")
        self._theme_combo.addItem("", "light")
        self._theme_combo.addItem("", "system")
        self._theme_combo.currentIndexChanged.connect(self._on_theme_changed)
        self._theme_title, self._theme_desc = self._add_setting_row(card_layout, self._theme_combo)

        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        card_layout.addWidget(divider)

        self._language_combo = QComboBox()
        self._language_combo.addItem("English (United States)", "en_US")
        self._language_combo.addItem("Português (Brasil)", "pt_BR")
        self._language_combo.addItem("", "system")
        self._language_combo.currentIndexChanged.connect(self._on_language_changed)
        self._lang_title, self._lang_desc = self._add_setting_row(card_layout, self._language_combo)

        divider2 = QFrame()
        divider2.setObjectName("divider")
        divider2.setFixedHeight(1)
        card_layout.addWidget(divider2)

        self._temp_combo = QComboBox()
        self._temp_combo.addItem("", "celsius")
        self._temp_combo.addItem("", "fahrenheit")
        self._temp_combo.addItem("", "system")
        self._temp_combo.currentIndexChanged.connect(self._on_temp_unit_changed)
        self._temp_title, self._temp_desc = self._add_setting_row(card_layout, self._temp_combo)

        section.addWidget(card)
        parent_layout.addLayout(section)

    def update_icons(self, colors: dict[str, str]) -> None:
        pixmap = theme.load_pixmap("settings-menu-icon.svg", colors["text_muted"], size=28)
        self._settings_icon.setPixmap(pixmap)

    # configure layout presets for all settings cards
    def _add_setting_row(self, card_layout: QVBoxLayout, control: QWidget) -> tuple[QLabel, QLabel]:
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(18, 14, 18, 14)
        row_layout.setSpacing(16)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)

        title = QLabel()
        title.setObjectName("settingTitle")
        desc = QLabel()
        desc.setObjectName("settingDesc")

        text_col.addWidget(title)
        text_col.addWidget(desc)

        control.setFixedWidth(210)
        control.setCursor(Qt.CursorShape.PointingHandCursor)

        row_layout.addLayout(text_col, stretch=1)
        row_layout.addWidget(control)
        card_layout.addWidget(row)
        return title, desc

    # every user-visible text is set here, so it can be redone when the language changes
    def retranslate_ui(self):
        self._title_label.setText(self.tr("Settings"))
        self._subtitle_label.setText(self.tr("Customize appearance and preferences"))
        self._appearance_title.setText(self.tr("Appearance"))

        self._theme_title.setText(self.tr("Theme"))
        self._theme_desc.setText(self.tr("Application color scheme"))
        self._theme_combo.setItemText(0, self.tr("Dark"))
        self._theme_combo.setItemText(1, self.tr("Light"))
        self._theme_combo.setItemText(2, self.tr("System"))

        self._lang_title.setText(self.tr("Language"))
        self._lang_desc.setText(self.tr("Interface language"))
        # language names stay in their own language, so only "System" is translated
        self._language_combo.setItemText(2, self.tr("System"))

        self._temp_title.setText(self.tr("Temperature Unit"))
        self._temp_desc.setText(self.tr("Temperatures in Celsius or Fahrenheit"))
        self._temp_combo.setItemText(0, self.tr("Celsius (°C)"))
        self._temp_combo.setItemText(1, self.tr("Fahrenheit (°F)"))
        self._temp_combo.setItemText(2, self.tr("System"))

    def changeEvent(self, event):
        if event.type() == QEvent.Type.LanguageChange:
            self.retranslate_ui()
        super().changeEvent(event)

    def _on_theme_changed(self):
        self.theme_changed.emit(self._theme_combo.currentData())

    def _on_language_changed(self):
        self.language_changed.emit(self._language_combo.currentData())

    def _on_temp_unit_changed(self):
        self.temp_unit_changed.emit(self._temp_combo.currentData())

    def set_current_temp_unit(self, name: str):
        self._temp_combo.blockSignals(True)
        self._temp_combo.setCurrentIndex(max(self._temp_combo.findData(name), 0))
        self._temp_combo.blockSignals(False)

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
