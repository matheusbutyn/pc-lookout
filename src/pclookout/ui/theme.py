import json
import tempfile
from pathlib import Path
from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap, QFontDatabase
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication
from pclookout.config import STYLES_DIR, FONTS_DIR, ICONS_DIR

def _render_svg(filename: str, color: str, size: int) -> QPixmap:
    # Qt does not resolve "currentColor" in SVGs, so we paint it with a real color
    svg = (ICONS_DIR / filename).read_text(encoding="utf-8").replace("currentColor", color)
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return pixmap

_font_families: dict[str, str] = {
    "font_regular": "Inter",
    "font_medium": "Inter",
    "font_semibold": "Inter",
}


# load all the fonts inside of assets and map exact family names registered by the OS
def load_fonts() -> set[str]:
    families: set[str] = set()
    for pattern in ("*.ttf", "*.otf"):
        for font_path in sorted(FONTS_DIR.rglob(pattern)):
            font_id = QFontDatabase.addApplicationFont(str(font_path))
            if font_id != -1:
                loaded = QFontDatabase.applicationFontFamilies(font_id)
                families.update(loaded)
                if loaded:
                    stem = font_path.stem.lower()
                    if "semibold" in stem:
                        _font_families["font_semibold"] = loaded[0]
                    elif "medium" in stem:
                        _font_families["font_medium"] = loaded[0]
                    elif "regular" in stem:
                        _font_families["font_regular"] = loaded[0]
    return families

def load_pixmap(filename: str, color: str, size: int = 28) -> QPixmap:
    return _render_svg(filename, color, size)

# icon with two states: normal (Off) and checked (On), like the button text color
def load_icon(filename: str, color: str, checked_color: str, size: int = 64) -> QIcon:
    icon = QIcon()
    icon.addPixmap(_render_svg(filename, color, size), QIcon.Mode.Normal, QIcon.State.Off)
    icon.addPixmap(_render_svg(filename, checked_color, size), QIcon.Mode.Normal, QIcon.State.On)
    return icon

# load colors from dictionary of styles (can be dark or light)
def load_colors(name: str) -> dict[str, str]:
    return json.loads((STYLES_DIR / f"{name}.json").read_text(encoding="utf-8"))

# apply theme with colors loaded (can be dark or light)
def apply_theme(app: QApplication, name: str) -> dict[str, str]:
    # sincronize system theme
    if name == "system":
        scheme = app.styleHints().colorScheme()
        name = "light" if scheme == Qt.ColorScheme.Light else "dark"
    
    colors = load_colors(name)
    qss = (STYLES_DIR / "base.qss").read_text(encoding="utf-8")

    svg = (ICONS_DIR / "chevron-down.svg").read_text(encoding="utf-8").replace(
        "currentColor", colors["text_muted"]
    )
    chevron_path = Path(tempfile.gettempdir()) / "pclookout-chevron-down.svg"
    chevron_path.write_text(svg, encoding="utf-8")

    tokens = {
        **colors,
        **_font_families,
        "chevron_icon": chevron_path.as_posix(),
    }

    # big keys first, to "@bg" don't break "@bg_alt"
    for key in sorted(tokens, key=len, reverse=True):
        qss = qss.replace(f"@{key}", tokens[key])
    app.setStyleSheet(qss)
    return colors