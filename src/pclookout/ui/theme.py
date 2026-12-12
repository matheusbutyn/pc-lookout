import json
from pathlib import Path
from PySide6.QtWidgets import QApplication

# get styles folder
STYLES = Path(__file__).resolve().parent.parent / "assets" / "styles"

# load colors from dictionary of styles (can be dark or light)
def load_colors(name: str) -> dict[str, str]:
    return json.loads((STYLES / f"{name}.json").read_text(encoding="utf-8"))

# apply theme with colors loaded (can be dark or light)
def apply_theme(app: QApplication, name: str) -> dict[str, str]:
    colors = load_colors(name)
    qss = (STYLES / "base.qss").read_text(encoding="utf-8")
    # big keys first, to "@bg" don't break "@bg_alt"
    for key in sorted(colors, key=len, reverse=True):
        qss = qss.replace(f"@{key}", colors[key])
    app.setStyleSheet(qss)
    return colors