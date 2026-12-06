"""OCR handoff interface 0.1: read request.json + page PNGs, write response.json.

Folder transport (HANDOFF_SPEC.md section 1). The response holds OCR output only and is checked with the
project's own validator (vendored unchanged) before it is returned or written.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

from .config import Limits, Thresholds
from .engines import OcrTimeout, TesseractEngine
from .page_ocr import CONFIDENCE_SEMANTICS, LOW_CONFIDENCE_RULE, read_page
from .safety import Code, install_redacting_logger, private_workdir
from .vendor.ocr_handoff_validator import validate_request, validate_response

log = install_redacting_logger()
Image.MAX_IMAGE_PIXELS = None  # size is checked explicitly against Limits before decoding

# request language hint (ISO 639-1) -> Tesseract model name
LANG_MAP = {"en": "eng", "fr": "fra", "de": "deu", "es": "spa", "it": "ita", "nl": "nld", "pt": "por", "tr": "tur",
            "pl": "pol", "ru": "rus", "ar": "ara", "zh": "chi_sim", "ja": "jpn", "ko": "kor"}
DEFAULT_LANGS = ["en", "fr"]  # Ragab's samples may be English or French; measured: +0.03 pt CER on English


def tesseract_lang(languages: list[str] | None, installed: set[str]) -> str:
    codes = languages or DEFAULT_LANGS
    models = [LANG_MAP.get(c.lower().split("-")[0], c) for c in codes]
    models = [m for m in dict.fromkeys(models) if m in installed]
    return "+".join(models) or "eng"


def _installed() -> set[str]:
    import pytesseract
    return set(pytesseract.get_languages(config=""))


def resolve_image(images_root: Path, rel: str) -> Path:
    """Request paths are relative, forward-slashed and must stay inside the images root."""
    if rel.startswith("/") or "\\" in rel or ".." in rel.split("/") or ":" in rel:
        raise ValueError("unsafe image path in request")
    root = images_root.resolve()
    p = (root / rel).resolve()
    if root not in p.parents:
        raise ValueError("unsafe image path in request")
    return p


def _failed(n: int, code: str, message: str, size: tuple[int, int] | None = None) -> dict:
    image = {"width": size[0], "height": size[1], "coordinate_system": "image_pixels_top_left"} if size else None
    return {"page_number": n, "status": "failed", "failure": {"code": code, "message": message}, "image": image,
            "quality_flags": [], "blocks": []}


def _page(page: dict, images_root: Path, engine, limits: Limits, th: Thresholds, trace: list | None = None) -> dict:
    n = page["page_number"]
    want_w, want_h = page["image"]["width"], page["image"]["height"]
    path = resolve_image(images_root, page["image_file"])
    if not path.is_file():
        return _failed(n, "image_unreadable", "the image file named in the request does not exist")
    if path.stat().st_size > limits.max_bytes:
        return _failed(n, "unsupported_image", "the image file is larger than the configured limit")
    try:
        with Image.open(path) as im:  # header only
            fmt, (w, h) = im.format, im.size
        if fmt != "PNG":
            return _failed(n, "unsupported_image", "the file is not a PNG image")
        if (w, h) != (want_w, want_h):
            return _failed(n, "unsupported_image",
                           f"image is {w}x{h} pixels but the request says {want_w}x{want_h}")
        if w * h / 1e6 > limits.max_megapixels:
            return _failed(n, "unsupported_image", "the image has more pixels than the configured limit")
        with Image.open(path) as im:
            im.load()
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
                bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
                im = Image.alpha_composite(bg, im)
            rgb = np.array(im.convert("RGB"))
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
        return _failed(n, "image_unreadable", "the PNG file could not be decoded")
    try:
        r = read_page(rgb, float(page["image"]["dpi"]), engine, limits, th)
    except OcrTimeout:
        return _failed(n, "timeout", "OCR did not finish within the page time limit", (w, h))
    except Exception as e:  # report, never crash the whole document
        log.warning("page_failed page=%s error=%s", n, Code(type(e).__name__))
        return _failed(n, "engine_error", f"processing error ({type(e).__name__})", (w, h))
    blocks = [{"block_id": f"p{n}-b{i:04d}", "reading_order": i, "level": "line", "text": b.text, "bbox": b.bbox,
               "confidence": b.confidence, "quality_flags": b.flags} for i, b in enumerate(r.blocks)]
    if trace is not None:  # beside the response, never in it; block ids and pass names only, no text
        trace.append({"page_number": n, **r.passes,
                      "blocks": [{"block_id": blk["block_id"], "source_pass": b.source_pass}
                                 for blk, b in zip(blocks, r.blocks)]})
    return {"page_number": n, "status": r.status, "failure": None,
            "image": {"width": r.width, "height": r.height, "coordinate_system": "image_pixels_top_left"},
            "quality_flags": r.quality_flags, "blocks": blocks}


def process_request(request: dict, images_root: Path, engine=None, limits: Limits = Limits(),
                    th: Thresholds = Thresholds(), trace: dict | None = None) -> dict:
    """The handoff 0.1 response. With `trace` (a dict), also fills it with the OCR pass of every block (v0.9):
    {"document_id", "pages": [{"page_number", "primary_pass", "secondary_pass", "sharpened", "passes_run",
    "blocks": [{"block_id", "source_pass"}]}]}. The trace holds no document text; the response is unchanged."""
    images_root = Path(images_root)
    rep = validate_request(request)
    for p in request.get("pages", []):
        resolve_image(images_root, str(p.get("image_file", "")))
    if not rep["valid"]:
        raise ValueError("invalid request: " + "; ".join(e["code"] for e in rep["errors"]))
    if engine is None:
        engine = TesseractEngine(lang=tesseract_lang(request.get("languages"), _installed()))
    old_tmp = tempfile.tempdir
    with private_workdir() as wd:
        tempfile.tempdir = str(wd)  # engine temp files stay in a private, auto-deleted folder
        try:
            tpages: list | None = [] if trace is not None else None
            pages = [_page(p, images_root, engine, limits, th, tpages) for p in request["pages"]]
        finally:
            tempfile.tempdir = old_tmp
    any_conf = any(b["confidence"] is not None for p in pages for b in p["blocks"])
    any_flag = any("low_confidence" in b["quality_flags"] for p in pages for b in p["blocks"])
    response = {
        "schema_version": "ocr_response/0.1",
        "document_id": request["document_id"],
        "engine": {"name": engine.name, "version": engine.version,
                   "confidence_semantics": CONFIDENCE_SEMANTICS.format(version=engine.version) if any_conf else None,
                   "low_confidence_rule": LOW_CONFIDENCE_RULE.format(accept=th.accept_word_conf) if any_flag else None},
        "pages": pages,
    }
    check = validate_response(response, request)
    if not check["valid"]:  # a bug on this side: never send an invalid response
        raise RuntimeError("response failed validation: " + "; ".join(e["code"] for e in check["errors"]))
    if trace is not None:
        trace.update({"document_id": request["document_id"], "pages": tpages})
    log.info("document_done pages=%s blocks=%s", len(pages), sum(len(p["blocks"]) for p in pages))
    return response


def run_folder(outgoing: Path, incoming: Path, document_id: str | None = None, trace: bool = False,
               **kw) -> dict[str, str]:
    """Answer every request under outgoing/<document_id>/request.json into incoming/<document_id>/response.json.
    With trace=True, also write incoming/<document_id>/ocr_trace.json (OCR pass per block; no text)."""
    outgoing, incoming = Path(outgoing), Path(incoming)
    results: dict[str, str] = {}
    for req_path in sorted(outgoing.glob("*/request.json")):
        request = json.loads(req_path.read_text(encoding="utf-8"))
        doc = str(request.get("document_id", ""))
        if document_id and doc != document_id:
            continue
        try:
            tr: dict | None = {} if trace else None
            response = process_request(request, outgoing, trace=tr, **kw)
        except ValueError as e:
            results[doc or req_path.parent.name] = f"REJECTED: {e}"
            continue
        target = incoming / doc
        target.mkdir(parents=True, exist_ok=True)
        (target / "response.json").write_text(json.dumps(response, indent=1, ensure_ascii=False), encoding="utf-8")
        if tr is not None:
            (target / "ocr_trace.json").write_text(json.dumps(tr, indent=1), encoding="utf-8")
        results[doc] = "VALID"
    return results
