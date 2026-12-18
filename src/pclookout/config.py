import sys
from pathlib import Path

APP_NAME = "PCLookout"
ORG_NAME = "PCLookout"
APP_ID = "PCLookout.PCLookout"
DESKTOP_FILE = "pclookout"

DEFAULT_WIDTH = 1280
DEFAULT_HEIGHT = 720
DEFAULT_THEME = "system"
DEFAULT_LANGUAGE = "system"
DEFAULT_TEMP_UNIT = "system"
TEMP_UNIT = "\u00b0C"  # U+00B0 degree sign (avoid U+00BA ordinal indicator)
TEMP_UNIT_CHOICES = ("celsius", "fahrenheit", "system")
TEMP_SYMBOLS = {"celsius": "\u00b0C", "fahrenheit": "\u00b0F"}


def normalize_temp_unit(choice: str) -> str:
    return choice if choice in TEMP_UNIT_CHOICES else DEFAULT_TEMP_UNIT


def convert_temp(temp_c: float, unit: str = "celsius") -> float:
    return temp_c * 9.0 / 5.0 + 32.0 if unit == "fahrenheit" else temp_c


def format_temp(temp_c: float | None, unit: str = "celsius") -> str:
    if temp_c is None:
        return "--"
    symbol = TEMP_SYMBOLS.get(unit, TEMP_UNIT)
    return f"{convert_temp(temp_c, unit):.0f} {symbol}"


def get_assets_dir() -> Path:
    # when packaged by PyInstaller (--onefile)
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)
        # verify 'pclookout/assets' and 'assets' in temporary root
        if (base / "pclookout" / "assets").exists():
            return base / "pclookout" / "assets"
        return base / "assets"

    # in development (src/pclookout/config.py -> src/pclookout/assets)
    return Path(__file__).resolve().parent / "assets"


ASSETS_DIR = get_assets_dir()
STYLES_DIR = ASSETS_DIR / "styles"
ICONS_DIR = ASSETS_DIR / "icons"
FONTS_DIR = ASSETS_DIR / "fonts"
TRANSLATIONS_DIR = ASSETS_DIR / "translations"

STYLES_DIR = ASSETS_DIR / "styles"
ICONS_DIR = ASSETS_DIR / "icons"
FONTS_DIR = ASSETS_DIR / "fonts"
TRANSLATIONS_DIR = ASSETS_DIR / "translations"