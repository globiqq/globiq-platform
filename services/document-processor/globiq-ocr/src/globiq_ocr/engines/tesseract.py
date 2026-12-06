from __future__ import annotations

import hashlib
import os
from pathlib import Path

import numpy as np
import pytesseract

from ..platform_paths import tessdata_dir
from ..types import Box, Word
from .base import OcrTimeout



class TesseractEngine:
    name = "tesseract"

    def __init__(self, lang: str = "eng", psm: int = 11):
        self.lang = lang
        self.psm = psm
        self.version = str(pytesseract.get_tesseract_version())
        model = tessdata_dir() / f"{lang}.traineddata"
        self.model_digest = hashlib.sha256(model.read_bytes()).hexdigest() if model.exists() else "unknown"
        self.config = f"--oem 1 --psm {psm} -c preserve_interword_spaces=1"

    def recognize(self, image: np.ndarray, timeout_s: float) -> list[Word]:
        try:
            d = pytesseract.image_to_data(image, lang=self.lang, config=self.config,
                                          output_type=pytesseract.Output.DICT, timeout=timeout_s)
        except RuntimeError as e:  # pytesseract raises RuntimeError on timeout
            if "timeout" in str(e).lower():
                raise OcrTimeout() from e
            raise
        words = []
        for i, text in enumerate(d["text"]):
            conf = float(d["conf"][i])
            text = text.strip()
            if conf < 0 or not text:
                continue
            x, y, w, h = d["left"][i], d["top"][i], d["width"][i], d["height"][i]
            words.append(Word(text, Box(float(x), float(y), float(x + w), float(y + h)), conf))
        return words
