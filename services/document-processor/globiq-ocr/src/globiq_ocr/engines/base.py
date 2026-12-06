from __future__ import annotations

from typing import Protocol

import numpy as np

from ..types import Word


class OcrTimeout(Exception):
    pass


class OcrEngine(Protocol):
    name: str
    version: str
    model_digest: str

    def recognize(self, image: np.ndarray, timeout_s: float) -> list[Word]:
        """Grayscale page image in, words with pixel boxes and engine scores out."""
        ...
