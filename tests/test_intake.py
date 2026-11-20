import struct
import zlib

import pytest
from pypdf import PdfReader, PdfWriter

from globiq_ocr.config import Limits
from globiq_ocr.intake import IntakeRejected, validate_file
from helpers import text_pdf, text_image, save_png


def _reason(path, limits=Limits()):
    with pytest.raises(IntakeRejected) as e:
        validate_file(path, limits)
    return e.value.reason


def test_format_from_content_not_extension(tmp_path):
    pdf = text_pdf(tmp_path / "a.pdf", [[(72, 72, "INVOICE")]])
    disguised = tmp_path / "a.png"
    disguised.write_bytes(pdf.read_bytes())
    r = validate_file(disguised, Limits())
    assert r.fmt == "pdf" and r.n_pages == 1 and len(r.sha256) == 64


def test_png_accepted(tmp_path):
    p = save_png(text_image([(100, 100, "Hello")]), tmp_path / "x.png")
    r = validate_file(p, Limits())
    assert r.fmt == "png" and r.n_pages == 1


def test_unsupported(tmp_path):
    p = tmp_path / "x.png"
    p.write_bytes(b"PK\x03\x04 not an image")
    assert _reason(p) == "unsupported_format"


def test_too_large(tmp_path):
    p = save_png(text_image([(100, 100, "Hello")]), tmp_path / "x.png")
    assert _reason(p, Limits(max_bytes=100)) == "too_large"


def test_malformed_pdf(tmp_path):
    pdf = text_pdf(tmp_path / "a.pdf", [[(72, 72, "INVOICE")]])
    bad = tmp_path / "bad.pdf"
    bad.write_bytes(pdf.read_bytes()[:200])
    assert _reason(bad) == "malformed_file"


def test_encrypted_pdf(tmp_path):
    pdf = text_pdf(tmp_path / "a.pdf", [[(72, 72, "INVOICE")]])
    w = PdfWriter()
    for page in PdfReader(pdf).pages:
        w.add_page(page)
    w.encrypt("secret")
    enc = tmp_path / "enc.pdf"
    with open(enc, "wb") as f:
        w.write(f)
    assert _reason(enc) == "encrypted_pdf"


def test_too_many_pages(tmp_path):
    pdf = text_pdf(tmp_path / "a.pdf", [[(72, 72, f"p{i}")] for i in range(51)])
    assert _reason(pdf) == "too_many_pages"


def test_huge_dimensions_rejected_without_decoding(tmp_path):
    # PNG header claiming 20000 x 20000 with a tiny body.
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 20000, 20000, 8, 2, 0, 0, 0)) \
        + chunk(b"IDAT", zlib.compress(b"\x00")) + chunk(b"IEND", b"")
    p = tmp_path / "big.png"
    p.write_bytes(data)
    assert _reason(p) == "image_too_large"
