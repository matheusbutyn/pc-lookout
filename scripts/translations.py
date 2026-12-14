"""Update (.ts) and compile (.qm) the Qt translations.

    python scripts/translations.py update    # extract self.tr(...) strings into the .ts files
    python scripts/translations.py release   # compile .ts -> .qm (what the app loads)

To add a language: add it to LANGUAGES here and to SUPPORTED in ui/i18n.py.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "src" / "pclookout"
TRANSLATIONS = PACKAGE / "assets" / "translations"
LANGUAGES = ["pt_BR"]  # en_US is the source language, it needs no file


def tool(name: str) -> str:
    # looks in PATH, then next to the running python (the venv's bin folder)
    found = shutil.which(name) or shutil.which(name, path=str(Path(sys.executable).parent))
    if not found:
        sys.exit(f"{name} not found. Is PySide6 installed in this environment?")
    return found


def update() -> None:
    sources = [str(p) for p in sorted(PACKAGE.rglob("*.py"))]
    for lang in LANGUAGES:
        ts = TRANSLATIONS / f"pclookout_{lang}.ts"
        subprocess.run([tool("pyside6-lupdate"), *sources, "-ts", str(ts)], check=True)


def release() -> None:
    for lang in LANGUAGES:
        ts = TRANSLATIONS / f"pclookout_{lang}.ts"
        qm = ts.with_suffix(".qm")
        subprocess.run([tool("pyside6-lrelease"), str(ts), "-qm", str(qm)], check=True)


if __name__ == "__main__":
    actions = {"update": update, "release": release}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        sys.exit(__doc__)
    actions[sys.argv[1]]()
