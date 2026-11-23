"""Locate bundled fonts and Tesseract language data on Linux and Windows."""
from __future__ import annotations

import os
from pathlib import Path

IS_WINDOWS = os.name == "nt"
# Project root is three levels above this file: src/globiq_ocr/platform_paths.py
FONT_DIR = Path(__file__).resolve().parents[2] / "fonts"


def bundled_font(filename: str) -> str:
    """Path of a font shipped in the project's fonts/ folder. Same file on every OS."""
    path = FONT_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"bundled font missing: {path}")
    return str(path)


def sans_font(bold: bool = False) -> str:
    """DejaVu Sans, the font the edge-cut detector was tuned with."""
    return bundled_font("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")


def tessdata_dir() -> Path:
    """Folder holding *.traineddata. TESSDATA_PREFIX wins, then the OS default."""
    env = os.environ.get("TESSDATA_PREFIX")
    if env:
        return Path(env)
    if IS_WINDOWS:
        return Path(r"C:\Program Files\Tesseract-OCR\tessdata")
    return Path("/usr/share/tesseract-ocr/5/tessdata")
