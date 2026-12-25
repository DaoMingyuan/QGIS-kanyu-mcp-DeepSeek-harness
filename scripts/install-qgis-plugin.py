from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shutil
import sys


ROOT = Path(__file__).resolve().parents[1]


def default_qgis4_home() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))) / "QGIS" / "QGIS4"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "QGIS" / "QGIS4"
    return Path.home() / ".local" / "share" / "QGIS" / "QGIS4"


def install_plugin(qgis4_home: str | Path | None = None, profile: str = "default", source: str | Path | None = None) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", profile):
        raise ValueError("QGIS profile must contain only letters, digits, underscore or hyphen")
    home = Path(qgis4_home) if qgis4_home is not None else default_qgis4_home()
    source_path = Path(source) if source is not None else ROOT / "qgis_plugin" / "QGISMCP"
    if not (source_path / "metadata.txt").is_file():
        raise FileNotFoundError(f"QGISMCP metadata not found: {source_path}")
    target = home / "profiles" / profile / "python" / "plugins" / "QGISMCP"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        source_path,
        target,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git", ".superpowers"),
    )
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Install QGISMCP into a QGIS4 user profile")
    parser.add_argument("--qgis4-home", help="QGIS4 settings directory; defaults to the current user's standard location")
    parser.add_argument("--qgis-root", help="Optional QGIS installation root to validate before installation")
    parser.add_argument("--profile", default="default", help="QGIS4 profile name")
    parser.add_argument("--source", help="QGISMCP source directory; defaults to this repository")
    args = parser.parse_args()
    if args.qgis_root:
        root = Path(args.qgis_root)
        launcher = root / "bin" / ("python-qgis.bat" if sys.platform == "win32" else "python-qgis")
        if not launcher.exists():
            raise FileNotFoundError(f"QGIS Python launcher not found: {launcher}")
    target = install_plugin(args.qgis4_home, args.profile, args.source)
    print(f"QGISMCP installed: {target}")


if __name__ == "__main__":
    main()
