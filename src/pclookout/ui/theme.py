import json
from pathlib import Path
from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap, QFontDatabase
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication

# get styles folder
STYLES = Path(__file__).resolve().parent.parent / "assets" / "styles"
FONTS_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
ICONS = STYLES.parent / "icons"

def _render_svg(filename: str, color: str, size: int) -> QPixmap:
    # Qt does not resolve "currentColor" in SVGs, so we paint it with a real color
    svg = (ICONS / filename).read_text(encoding="utf-8").replace("currentColor", color)
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return pixmap

# load all the fonts inside of assets
def load_fonts() -> set[str]:
    families: set[str] = set()
    for pattern in ("*.ttf", "*.otf"):
        for font_path in sorted(FONTS_DIR.rglob(pattern)):
            font_id = QFontDatabase.addApplicationFont(str(font_path))
            if font_id != -1:
                families.update(QFontDatabase.applicationFontFamilies(font_id))
    return families

# icon with two states: normal (Off) and checked (On), like the button text color
def load_icon(filename: str, color: str, checked_color: str, size: int = 64) -> QIcon:
    icon = QIcon()
    icon.addPixmap(_render_svg(filename, color, size), QIcon.Mode.Normal, QIcon.State.Off)
    icon.addPixmap(_render_svg(filename, checked_color, size), QIcon.Mode.Normal, QIcon.State.On)
    return icon

# load colors from dictionary of styles (can be dark or light)
def load_colors(name: str) -> dict[str, str]:
    return json.loads((STYLES / f"{name}.json").read_text(encoding="utf-8"))

# apply theme with colors loaded (can be dark or light)
def apply_theme(app: QApplication, name: str) -> dict[str, str]:
    # sincronize system theme
    if name == "system":
        scheme = app.styleHints().colorScheme()
        name = "light" if scheme == Qt.ColorScheme.Light else "dark"
    
    colors = load_colors(name)
    qss = (STYLES / "base.qss").read_text(encoding="utf-8")

    # big keys first, to "@bg" don't break "@bg_alt"
    for key in sorted(colors, key=len, reverse=True):
        qss = qss.replace(f"@{key}", colors[key])
    app.setStyleSheet(qss)
    return colors