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
TEMP_UNIT = "\u00b0C"  # U+00B0 degree sign (avoid U+00BA ordinal indicator)


def format_temp(temp_c: float | None) -> str:
    return f"{temp_c:.0f} {TEMP_UNIT}" if temp_c is not None else "--"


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