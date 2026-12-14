from pathlib import Path
from PySide6.QtCore import QLocale, QTranslator
from PySide6.QtWidgets import QApplication

TRANSLATIONS = Path(__file__).resolve().parent.parent / "assets" / "translations"

# the source strings in the code are in English, so en_US needs no .qm file
DEFAULT_LANGUAGE = "en_US"
SUPPORTED = ("en_US", "pt_BR")
CHOICES = SUPPORTED + ("system",)

_translator: QTranslator | None = None

# invalid/corrupted value -> "system"
def normalize(name: str) -> str:
    return name if name in CHOICES else "system"

# "system" -> best supported language for the OS locale (falls back to English)
def resolve(name: str) -> str:
    if name != "system":
        return name if name in SUPPORTED else DEFAULT_LANGUAGE
    locale_name = QLocale.system().name()          # e.g. "pt_BR", "pt_PT", "en_GB"
    if locale_name in SUPPORTED:
        return locale_name
    for lang in SUPPORTED:                         # same language, other country
        if lang.split("_")[0] == locale_name.split("_")[0]:
            return lang
    return DEFAULT_LANGUAGE

# install the translator for the chosen language; returns the language really used
# (installing/removing a translator makes Qt send QEvent.LanguageChange to the widgets)
def apply_language(app: QApplication, name: str) -> str:
    global _translator
    if _translator is not None:
        app.removeTranslator(_translator)
        _translator = None

    language = resolve(name)
    if language != DEFAULT_LANGUAGE:
        translator = QTranslator(app)
        if translator.load(str(TRANSLATIONS / f"pclookout_{language}.qm")):
            app.installTranslator(translator)
            _translator = translator
        else:
            language = DEFAULT_LANGUAGE            # .qm missing: stay in English

    QLocale.setDefault(QLocale(language))
    return language
