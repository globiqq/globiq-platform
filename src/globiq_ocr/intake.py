"""File validation before any decoding (spec sections 4 and 12)."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image

from .config import Limits

Image.MAX_IMAGE_PIXELS = None  # limits are enforced here, explicitly


class IntakeRejected(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class IntakeResult:
    fmt: str
    sha256: str
    n_bytes: int
    n_pages: int


def _sniff(head: bytes) -> str | None:
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if head.lstrip()[:5] == b"%PDF-":
        return "pdf"
    return None


def validate_file(path: Path, limits: Limits) -> IntakeResult:
    path = Path(path)
    n_bytes = path.stat().st_size
    if n_bytes > limits.max_bytes:
        raise IntakeRejected("too_large")
    data = path.read_bytes()
    fmt = _sniff(data[:1024])
    if fmt is None:
        raise IntakeRejected("unsupported_format")
    digest = hashlib.sha256(data).hexdigest()

    if fmt == "pdf":
        if b"/Encrypt" in data:
            raise IntakeRejected("encrypted_pdf")
        try:
            doc = pdfium.PdfDocument(data)
        except pdfium.PdfiumError as e:
            raise IntakeRejected("encrypted_pdf" if "password" in str(e).lower() else "malformed_file")
        try:
            n_pages = len(doc)
            if n_pages == 0:
                raise IntakeRejected("malformed_file")
            if n_pages > limits.max_pages:
                raise IntakeRejected("too_many_pages")
            for i in range(n_pages):
                w_pt, h_pt = doc[i].get_size()
                mp = (w_pt / 72 * limits.dpi) * (h_pt / 72 * limits.dpi) / 1e6
                if mp > limits.max_megapixels:
                    raise IntakeRejected("image_too_large")
        finally:
            doc.close()
        return IntakeResult(fmt, digest, n_bytes, n_pages)

    try:
        with Image.open(path) as im:  # lazy: reads the header only
            w, h = im.size
    except Exception:
        raise IntakeRejected("malformed_file")
    if w * h / 1e6 > limits.max_megapixels:
        raise IntakeRejected("image_too_large")
    try:
        with Image.open(path) as im:
            im.verify()
    except Exception:
        raise IntakeRejected("malformed_file")
    return IntakeResult(fmt, digest, n_bytes, 1)
