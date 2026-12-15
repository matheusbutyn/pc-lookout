import os
import shutil
import subprocess
import sys
from pathlib import Path
from pclookout.config import APP_NAME, ASSETS_DIR, DESKTOP_FILE


def install_linux_desktop(exe_path: Path) -> None:
    """Register icon and .desktop entry for the current Linux user (needed on Wayland)."""
    data_home = Path.home() / ".local" / "share"
    icons_dir = data_home / "icons" / "hicolor" / "512x512" / "apps"
    apps_dir = data_home / "applications"
    icons_dir.mkdir(parents=True, exist_ok=True)
    apps_dir.mkdir(parents=True, exist_ok=True)

    icon_src = ASSETS_DIR / "icons" / "logo-pc-lookout.png"
    if icon_src.exists():
        shutil.copy2(icon_src, icons_dir / f"{DESKTOP_FILE}.png")

    desktop_file = apps_dir / f"{DESKTOP_FILE}.desktop"
    desktop_file.write_text(
        f"[Desktop Entry]\n"
        f"Type=Application\n"
        f"Name={APP_NAME}\n"
        f"Comment=Real-time hardware and system monitoring\n"
        f"Exec={exe_path}\n"
        f"Icon={DESKTOP_FILE}\n"
        f"Categories=System;Monitor;\n"
        f"Terminal=false\n",
        encoding="utf-8",
    )

    if shutil.which("update-desktop-database"):
        subprocess.run(["update-desktop-database", str(apps_dir)], check=False)

def build() -> None:
    ROOT_DIR = Path(__file__).resolve().parent.parent
    SRC_ENTRY = ROOT_DIR / "src" / "pclookout" / "main.py"
    DIST_DIR = ROOT_DIR / "dist"
    BUILD_DIR = ROOT_DIR / "build"

    # clean old builds 
    for folder in (DIST_DIR, BUILD_DIR):
        if folder.exists():
            shutil.rmtree(folder)

    is_windows = sys.platform == "win32"
    sep = ";" if is_windows else ":"

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name",
        APP_NAME,
        "--paths",
        str(ROOT_DIR / "src"),
    ]

    # keeps subdirectory 'pclookout/assets' inside of sys._MEIPASS
    dest_folder = "pclookout/assets" if "src" in ASSETS_DIR.parts else "assets"
    cmd.extend(["--add-data", f"{ASSETS_DIR}{sep}{dest_folder}"])

    # icon specific by platform
    if is_windows:
        icon_file = ASSETS_DIR / "icons" / "window-pc-lookout.ico"
        if icon_file.exists():
            cmd.extend(["--icon", str(icon_file)])
    else:
        icon_file = ASSETS_DIR / "icons" / "logo-pc-lookout.png"
        if icon_file.exists():
            cmd.extend(["--icon", str(icon_file)])

    cmd.append(str(SRC_ENTRY))

    print(f"Starting build for {sys.platform}...")
    subprocess.run(cmd, cwd=ROOT_DIR, check=True)

    if sys.platform.startswith("linux"):
        install_linux_desktop(DIST_DIR / APP_NAME)

    print(f"\nBuild finished! Executable generated in: {DIST_DIR}")


if __name__ == "__main__":
    build()