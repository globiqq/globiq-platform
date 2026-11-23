"""Small builders for test inputs."""
from __future__ import annotations

import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from globiq_ocr.platform_paths import sans_font

FONT = sans_font()


def text_pdf(path: Path, pages: list[list[tuple[float, float, str]]], size: int = 11) -> Path:
    """Born-digital PDF. Each page: list of (x_pt, y_from_top_pt, text)."""
    c = canvas.Canvas(str(path), pagesize=A4)
    w, h = A4
    for lines in pages:
        c.setFont("Helvetica", size)
        for x, y, t in lines:
            c.drawString(x, h - y, t)
        c.showPage()
    c.save()
    return path


def text_image(lines: list[tuple[int, int, str]], size=(2480, 3508), font_px: int = 42) -> np.ndarray:
    """White RGB page (A4 at 300 DPI) with black text at pixel positions."""
    img = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, font_px)
    for x, y, t in lines:
        d.text((x, y), t, fill="black", font=f)
    return np.array(img)


def save_png(arr: np.ndarray, path: Path) -> Path:
    Image.fromarray(arr).save(path)
    return path


def image_pdf(path: Path, arrs: list[np.ndarray], dpi: int = 300) -> Path:
    imgs = [Image.fromarray(a) for a in arrs]
    imgs[0].save(path, save_all=True, append_images=imgs[1:], resolution=dpi)
    return path
