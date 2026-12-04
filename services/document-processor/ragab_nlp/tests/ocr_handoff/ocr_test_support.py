"""Shared helpers for the OCR handoff tests. Everything is SYNTHETIC: PDFs are generated on the fly with PyMuPDF and the
"OCR responses" are built by hand or derived from a text layer. No real OCR engine, no dataset, no network is involved,
so these tests prove interface and integration behaviour, not OCR quality.
"""
import sys

sys.dont_write_bytecode = True

import copy
import json
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
for sub in ("ocr_integration", "reading", "understanding"):
    sys.path.insert(0, str(ROOT / sub))
import merge_pages as M  # noqa: E402
import ocr_adapter as A  # noqa: E402
import ocr_handoff_validator as V  # noqa: E402
import reading_stage  # noqa: E402
import render_pages as R  # noqa: E402

CONTRACT = ROOT / "contracts" / "ocr_handoff"
PAGE_W, PAGE_H = 595, 842

INVOICE_PAGE = [(60, 100, "INVOICE", 28), (60, 190, "Bill To", 12), (60, 230, "Acme Ltd", 12), (400, 190, "Date", 12),
                (400, 230, "Due date", 12), (60, 760, "Thank you", 10)]


def example(name):
    return json.loads((CONTRACT / name).read_text(encoding="utf-8"))


def build_pdf(path, specs):
    """specs: list of dicts. text=[(x, y, text, size)], image_only=True renders the text to a picture (no text layer),
    few_chars=True adds a picture of the page plus a tiny text layer, graphics_only=True draws a box only, rotation=0/90/180/270."""
    doc = pymupdf.open()
    for spec in specs:
        page = doc.new_page(width=PAGE_W, height=PAGE_H)
        texts = spec.get("text", [])
        if spec.get("image_only") or spec.get("few_chars"):
            scratch = pymupdf.open()
            sp = scratch.new_page(width=PAGE_W, height=PAGE_H)
            for x, y, t, size in texts:
                sp.insert_text((x, y), t, fontsize=size)
            pix = sp.get_pixmap(dpi=100, alpha=False)
            page.insert_image(page.rect, pixmap=pix)
            scratch.close()
            if spec.get("few_chars"):
                page.insert_text((72, 40), "p.1", fontsize=8)
        else:
            for x, y, t, size in texts:
                page.insert_text((x, y), t, fontsize=size)
        if spec.get("graphics_only"):
            page.draw_rect(pymupdf.Rect(50, 50, 300, 200))
        if spec.get("rotation"):
            page.set_rotation(spec["rotation"])
    doc.save(str(path))
    doc.close()
    return Path(path)


def read(path):
    return reading_stage.read_document(reading_stage.local_pdf_record(path))


def ocr_block(i, text, bbox, confidence=None, flags=(), level="line", page=1):
    return {"block_id": f"p{page}-b{i:04d}", "reading_order": i, "level": level, "text": text,
            "bbox": bbox, "confidence": confidence, "quality_flags": list(flags)}


def ocr_page(request, number, blocks=None, status="text_found", quality_flags=(), failure=None):
    req_page = next(p for p in request["pages"] if p["page_number"] == number)
    if status == "failed":
        return {"page_number": number, "status": "failed", "failure": failure or {"code": "image_unreadable", "message": "cannot decode"},
                "image": None, "quality_flags": [], "blocks": []}
    return {"page_number": number, "status": status, "failure": None,
            "image": {"width": req_page["image"]["width"], "height": req_page["image"]["height"], "coordinate_system": V.COORDINATE_SYSTEM},
            "quality_flags": list(quality_flags), "blocks": blocks if blocks is not None else []}


def response_for(request, pages, engine=None):
    return {"schema_version": V.RESPONSE_SCHEMA, "document_id": request["document_id"],
            "engine": engine or {"name": "test-engine", "version": "0.0", "confidence_semantics": "test scale 0..1",
                                 "low_confidence_rule": "test rule: below 0.5"},
            "pages": pages}


def blocks_from_text_layer(reading_page, dpi=R.DEFAULT_DPI):
    """OCR-style line blocks derived from a text-layer page (positions scaled points -> pixels). For equivalence tests."""
    k = dpi / 72.0
    out = []
    for i, b in enumerate(b for b in reading_page["blocks"] if b["type"] == "text" and b["text"].strip()):
        out.append(ocr_block(i, b["text"].strip(), [round(v * k, 1) for v in b["bbox"]], 0.99))
    return out


def prepare(tmp_path, pdf_path, include=R.DEFAULT_INCLUDE):
    """Reading + render for a PDF. Returns (reading, report) with report from render_document (None when nothing to send)."""
    reading = read(pdf_path)
    report = R.render_document(pdf_path, reading, tmp_path / "handoff", include=include)
    return reading, report


def png_chunks(path):
    data = Path(path).read_bytes()
    pos, chunks = 8, []
    while pos < len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        chunks.append(data[pos + 4:pos + 8].decode("ascii"))
        pos += 12 + length
    return chunks


def clone(obj):
    return copy.deepcopy(obj)
