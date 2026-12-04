"""PDF page renderer for the OCR handoff (Ragab's side). Writes the folder-based request: PNG images + request.json.

Which pages are rendered: only pages whose Reading `needs_ocr` is in DEFAULT_INCLUDE = ("yes",). Pages marked "possible" are
NOT sent automatically in this first version; they stay flagged for review. The policy is configurable
(`include=("yes", "possible")` or --include-possible) so it can be revised after testing.

Rendering: PNG, 150 dpi by default, RGB, no alpha, PyMuPDF. The image shows the page the way a viewer shows it, i.e. with the
PDF's own /Rotate applied; the applied rotation is recorded as `rotation_applied_deg`. The real pixel size (read from the
rendered pixmap, never computed) and the dpi are written to the request.

Opaque ids: document_id = "d_" + 12 random hex characters. It is unrelated to the file name, content, dataset, type or source.
The link to the real document is kept only in <handoff>/private/id_map.json, outside the folder that is shared.

Run (from the project root):
    python ragab_nlp/ocr_integration/render_pages.py --pdf some.pdf --handoff-dir handoff_run
    python ragab_nlp/ocr_integration/render_pages.py --pdf some.pdf --reading-json reading.json --handoff-dir handoff_run --include-possible
"""
import sys

sys.dont_write_bytecode = True

import argparse
import hashlib
import json
import secrets
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ocr_adapter as A  # noqa: E402
import ocr_handoff_validator as V  # noqa: E402

DEFAULT_INCLUDE = ("yes",)
DEFAULT_DPI = 150
DEFAULT_MAX_PIXELS = 40_000_000


class RenderError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def select_pages(reading, include=DEFAULT_INCLUDE):
    """Page numbers Reading marked with a needs_ocr value in `include`, in page order."""
    return [p["page_number"] for p in reading.get("pages", []) if p.get("needs_ocr") in include]


def new_document_id(existing=()):
    while True:
        candidate = "d_" + secrets.token_hex(6)
        if candidate not in existing:
            return candidate


def render_document(pdf_path, reading, handoff_dir, include=DEFAULT_INCLUDE, dpi=DEFAULT_DPI,
                    max_pixels=DEFAULT_MAX_PIXELS, languages=None):
    """Renders the pages to send to OCR. Returns None when no page qualifies, else a report with the request.

    Raises RenderError when the PDF is not the one Reading read (content hash or page count differ).
    """
    pdf_path = Path(pdf_path)
    data = pdf_path.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    expected = reading.get("intake_content_sha256")
    if expected and expected != sha:
        raise RenderError("pdf_mismatch", "the PDF's SHA-256 differs from the one Reading recorded; refusing to render another document's pages")
    wanted = select_pages(reading, include)
    if not wanted:
        return None
    handoff_dir = Path(handoff_dir)
    id_map = A.load_id_map(handoff_dir)
    document_id = new_document_id(id_map)
    out_dir = handoff_dir / A.OUTGOING / document_id
    pages, not_rendered = [], []
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        if doc.page_count != reading.get("page_count"):
            raise RenderError("pdf_mismatch", f"the PDF has {doc.page_count} pages, Reading recorded {reading.get('page_count')}")
        for number in wanted:
            page = doc.load_page(number - 1)
            displayed = page.rect
            estimated = (displayed.width * dpi / 72) * (displayed.height * dpi / 72)
            if estimated > max_pixels:
                not_rendered.append({"page_number": number, "code": "page_too_large",
                                     "message": f"about {int(estimated)} pixels at {dpi} dpi exceeds the limit {max_pixels}"})
                continue
            try:
                pix = page.get_pixmap(dpi=dpi, alpha=False)
                pix.set_dpi(dpi, dpi)
                out_dir.mkdir(parents=True, exist_ok=True)
                pix.save(str(out_dir / f"p{number:04d}.png"))
            except Exception as exc:  # recorded, never fatal for the other pages
                not_rendered.append({"page_number": number, "code": "render_error", "message": f"{type(exc).__name__}: {exc}"})
                continue
            pages.append({"page_number": number, "image_file": f"{document_id}/p{number:04d}.png",
                          "image": {"format": "png", "width": pix.width, "height": pix.height, "dpi": dpi},
                          "rotation_applied_deg": page.rotation})
    if not pages:
        return {"request": None, "request_path": None, "ocr_document_id": None, "not_rendered": not_rendered, "pages_selected": wanted}
    request = {"schema_version": V.REQUEST_SCHEMA, "document_id": document_id}
    if languages:
        request["languages"] = list(languages)
    request["pages"] = pages
    check = V.validate_request(request)
    if not check["valid"]:  # a bug in this module, never a user error
        raise RenderError("request_invalid", json.dumps(check["errors"]))
    req_path = A.request_path(handoff_dir, document_id)
    req_path.write_text(json.dumps(request, indent=2, ensure_ascii=False), encoding="utf-8")
    id_map[document_id] = {"reading_document_id": reading.get("document_id"), "pdf_sha256": sha, "dpi": dpi,
                           "include_needs_ocr": list(include), "pages_sent": [p["page_number"] for p in pages],
                           "created": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    map_path = A.id_map_path(handoff_dir)
    map_path.parent.mkdir(parents=True, exist_ok=True)
    map_path.write_text(json.dumps(id_map, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"request": request, "request_path": str(req_path), "ocr_document_id": document_id,
            "not_rendered": not_rendered, "pages_selected": wanted}


def main():
    parser = argparse.ArgumentParser(description="Render the pages that need OCR (Reading needs_ocr) to PNG + request.json.")
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--reading-json", help="Reading output for this PDF (reading_stage.py --out); read here when omitted")
    parser.add_argument("--handoff-dir", required=True)
    parser.add_argument("--include-possible", action="store_true", help="also send pages Reading marked needs_ocr=possible (off by default)")
    parser.add_argument("--dpi", type=int, default=DEFAULT_DPI)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.reading_json:
        loaded = json.loads(Path(args.reading_json).read_text(encoding="utf-8"))
        reading = loaded[0] if isinstance(loaded, list) else loaded
    else:
        sys.path.insert(0, str(HERE.parent / "reading"))
        import reading_stage
        reading = reading_stage.read_document(reading_stage.local_pdf_record(args.pdf))
    include = ("yes", "possible") if args.include_possible else DEFAULT_INCLUDE
    try:
        report = render_document(args.pdf, reading, args.handoff_dir, include=include, dpi=args.dpi)
    except RenderError as exc:
        print(f"refused: {exc}")
        sys.exit(1)
    if report is None:
        print(f"no page needs OCR (needs_ocr in {list(include)}); nothing rendered")
        return
    print(json.dumps({k: report[k] for k in ("ocr_document_id", "request_path", "pages_selected", "not_rendered")}, indent=2))


if __name__ == "__main__":
    main()
