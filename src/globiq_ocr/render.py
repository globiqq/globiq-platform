"""Turn an accepted file into page images (and PDF text-layer words when present)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pdfplumber
import pypdfium2 as pdfium
from PIL import Image

from .config import Limits
from .intake import IntakeResult
from .types import Box, Word

MIN_TEXT_LAYER_CHARS = 20
_EXIF_ROT = {3: 180, 6: 90, 8: 270}


@dataclass
class PageImage:
    index: int
    rgb: np.ndarray
    dpi: int
    text_words: list[Word] | None
    exif_rotation: int = 0
    dpi_source: str = "render"  # render | metadata | estimated_from_size


def _to_rgb(im: Image.Image) -> np.ndarray:
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    return np.array(im.convert("RGB"))


def _image_page(path: Path) -> PageImage:
    with Image.open(path) as im:
        rot = _EXIF_ROT.get(im.getexif().get(0x0112, 1), 0)
        meta = im.info.get("dpi")
        rgb = _to_rgb(im)
    h, w = rgb.shape[:2]
    if meta and 72 <= float(meta[0]) <= 1200:
        dpi, src = int(round(float(meta[0]))), "metadata"
    else:
        # assume an A4/Letter page: long side ~11.5 in
        dpi, src = int(round(max(h, w) / 11.5)), "estimated_from_size"
    return PageImage(0, rgb, dpi, None, rot, src)


def _text_words(pl_page, dpi: int) -> list[Word] | None:
    words = pl_page.extract_words(keep_blank_chars=False, use_text_flow=False)
    if sum(len(w["text"]) for w in words) < MIN_TEXT_LAYER_CHARS:
        return None
    s = dpi / 72.0
    return [Word(w["text"], Box(w["x0"] * s, w["top"] * s, w["x1"] * s, w["bottom"] * s), None)
            for w in words]


def load_pages(path: Path, intake: IntakeResult, limits: Limits) -> list[PageImage]:
    if intake.fmt != "pdf":
        return [_image_page(path)]
    pages: list[PageImage] = []
    doc = pdfium.PdfDocument(str(path))
    try:
        with pdfplumber.open(str(path)) as pl:
            for i in range(len(doc)):
                bmp = doc[i].render(scale=limits.dpi / 72.0)
                rgb = np.array(bmp.to_pil().convert("RGB"))
                pages.append(PageImage(i, rgb, limits.dpi, _text_words(pl.pages[i], limits.dpi)))
    finally:
        doc.close()
    return pages
