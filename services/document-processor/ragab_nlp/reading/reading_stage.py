"""Stage 02 - Reading.

Takes a document accepted by Intake and produces RAW, page-by-page reading
results: text, text blocks with their coordinates and order, a best-effort table
representation, and a status for every page.

Reading does not clean, normalize, translate or interpret anything, does not
classify the document, and contains NO OCR. Pages that need OCR (image-only or
likely scanned) are only flagged, with page number, status and source reference,
so that Asmaa's OCR/CV output can be attached later. Nothing here depends on
what kind of document it is, so any future Understanding approach can use the
output unchanged.

Library: PyMuPDF (already used by prepearing_for_the_project/*.py). No new dependency.

Run (from the project root):
    # 1) Reading alone, on a local PDF
    python ragab_nlp/reading/reading_stage.py --pdf pdfs_for_testing/pdf2.pdf --summary
    # 2) Reading alone, on the output of Intake (saved with --out)
    python ragab_nlp/reading/reading_stage.py --intake-json intake.json --out reading.json
    # 3) Intake -> Reading together, straight from the Hugging Face dataset
    python ragab_nlp/reading/reading_stage.py --from-dataset --config invoice --offset 0 --summary
"""
import argparse
import contextlib
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

# Page-status heuristics (operational thresholds chosen here, not from project documents).
LITTLE_TEXT_CHARS = 20      # fewer non-space characters than this counts as "little text"
MOSTLY_IMAGE = 0.5          # image area / page area from this value up counts as "mostly image"

COORDINATES_NOTE = ("PyMuPDF values exactly as returned: points (1/72 inch), page coordinates with the origin at the "
                    "top-left of the page as PyMuPDF reports them; rotation is recorded per page and not applied. "
                    "No evidence-coordinate convention has been agreed with the OCR side (open item OI-14).")


def classify_page(chars, image_coverage, image_count, drawing_count):
    """Technical readability status of one page. It says nothing about the page's meaning."""
    if chars > 0:
        if chars < LITTLE_TEXT_CHARS and image_coverage >= MOSTLY_IMAGE:
            return "likely_scanned", "yes"
        return "text_readable", "no"
    if image_count:
        return "image_only", "yes"
    if drawing_count:
        return "graphics_only", "possible"   # vector graphics and no text: text may be drawn as outlines
    return "empty", "no"


def read_page(page):
    number = page.number + 1
    result = {"page_number": number, "page_index": page.number, "status": None, "needs_ocr": None,
              "failure": None, "width": page.rect.width, "height": page.rect.height, "rotation": page.rotation,
              "text": "", "blocks": [], "tables": [], "table_error": None,
              "image_count": 0, "image_coverage": 0.0, "drawing_count": 0, "non_space_chars": 0}
    try:
        text = page.get_text("text", sort=True)
        raw_blocks = page.get_text("blocks", sort=True)
        images = page.get_image_info()
        area = max(page.rect.width * page.rect.height, 1e-9)
        coverage = min(1.0, sum(pymupdf.Rect(i["bbox"]).get_area() for i in images) / area)  # overlaps are not removed
        drawings = len(page.get_cdrawings())
        chars = sum(1 for ch in text if not ch.isspace())
        result.update(text=text, image_count=len(images), image_coverage=round(coverage, 4),
                      drawing_count=drawings, non_space_chars=chars)
        result["blocks"] = [{"order": i, "block_no": b[5], "type": "text" if b[6] == 0 else "image",
                             "bbox": [b[0], b[1], b[2], b[3]], "text": b[4] if b[6] == 0 else None}
                            for i, b in enumerate(raw_blocks)]
        result["status"], result["needs_ocr"] = classify_page(chars, coverage, len(images), drawings)
    except Exception as exc:
        result["status"], result["needs_ocr"] = "failed", "unknown"
        result["failure"] = {"code": "page_read_error", "message": f"{type(exc).__name__}: {exc}"}
        return result
    if chars > 0:  # tables are a layout-analysis result; a failure here must not fail the page
        try:
            with contextlib.redirect_stdout(sys.stderr):  # PyMuPDF prints a one-time notice to stdout; keep stdout pure JSON
                found = page.find_tables().tables
            for i, tab in enumerate(found):
                result["tables"].append({"index": i, "bbox": list(tab.bbox), "row_count": tab.row_count,
                                         "col_count": tab.col_count, "rows": tab.extract(),
                                         "method": "pymupdf.Page.find_tables"})
        except Exception as exc:
            result["table_error"] = f"{type(exc).__name__}: {exc}"
    return result


def source_ref(source, page_number=None):
    if "local_file" in source:
        ref = f"local_file:{source['local_file']}"
    else:
        ref = f"{source.get('dataset')}:{source.get('config')}:{source.get('split')}:{source.get('row_offset')}"
    return ref if page_number is None else f"{ref}#page={page_number}"


def read_document(intake_record):
    """Reading result for one Intake record. Never raises; failures are recorded with the stage that caused them."""
    source = intake_record.get("source", {})
    result = {"stage": "reading", "status": None, "failure": None,
              "document_id": intake_record.get("document_id"), "source": source,
              "intake_content_sha256": intake_record.get("metadata", {}).get("content_sha256"),
              "reader": {"library": "pymupdf", "version": pymupdf.VersionBind,
                         "text": "Page.get_text('text', sort=True) and ('blocks', sort=True): raw, uncleaned. Both sort by "
                                 "position (top-to-bottom, left-to-right), not true reading order for multi-column layouts. "
                                 "page 'text' is sorted line by line and 'blocks' block by block: same characters, but the "
                                 "sequence can differ between them.",
                         "tables": "Page.find_tables (best-effort layout analysis)",
                         "coordinates": COORDINATES_NOTE},
              "page_count": 0, "pages": [], "summary": {}, "ocr_handoff": [],
              "processed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}

    if intake_record.get("status") != "accepted":
        up = intake_record.get("failure") or {}
        result["status"] = "not_read"
        result["failure"] = {"stage": "intake", "code": "intake_not_accepted",
                             "message": f"Intake did not accept this document ({up.get('code')}: {up.get('message')})"}
        return result
    try:
        doc = pymupdf.open(intake_record["pdf_path"])
    except Exception as exc:
        result["status"] = "failed"
        result["failure"] = {"stage": "reading", "code": "cannot_open_pdf", "message": f"{type(exc).__name__}: {exc}"}
        return result

    with doc:
        result["page_count"] = doc.page_count
        for i in range(doc.page_count):
            try:
                page_result = read_page(doc.load_page(i))
            except Exception as exc:
                page_result = {"page_number": i + 1, "page_index": i, "status": "failed", "needs_ocr": "unknown",
                               "failure": {"code": "page_load_error", "message": f"{type(exc).__name__}: {exc}"},
                               "text": "", "blocks": [], "tables": []}
            result["pages"].append(page_result)

    counts = {}
    for p in result["pages"]:
        counts[p["status"]] = counts.get(p["status"], 0) + 1
    failed = [p["page_number"] for p in result["pages"] if p["status"] == "failed"]
    ocr = [p for p in result["pages"] if p["needs_ocr"] in ("yes", "possible")]
    result["ocr_handoff"] = [{"document_id": result["document_id"], "page_number": p["page_number"],
                              "status": p["status"], "needs_ocr": p["needs_ocr"],
                              "source_ref": source_ref(source, p["page_number"])} for p in ocr]
    result["summary"] = {"page_status_counts": counts, "failed_pages": failed,
                         "pages_needing_ocr": [p["page_number"] for p in ocr if p["needs_ocr"] == "yes"],
                         "pages_possibly_needing_ocr": [p["page_number"] for p in ocr if p["needs_ocr"] == "possible"],
                         "total_text_blocks": sum(len(p["blocks"]) for p in result["pages"]),
                         "total_tables": sum(len(p["tables"]) for p in result["pages"])}
    result["status"] = ("failed" if len(failed) == result["page_count"] else
                        "completed_with_failures" if failed else "completed")
    if failed:
        result["failure"] = {"stage": "reading", "code": "pages_failed", "message": f"pages not read: {failed}"}
    return result


def local_pdf_record(path):
    """Minimal stand-in for an Intake record when a local PDF is given directly (NOT validated by Intake)."""
    data = Path(path).read_bytes()
    return {"stage": "intake", "status": "accepted", "failure": None,
            "document_id": "doc_" + hashlib.sha256(data).hexdigest()[:12],
            "source": {"local_file": Path(path).name, "validated_by_intake": False},
            "metadata": {"content_sha256": hashlib.sha256(data).hexdigest(), "size_bytes": len(data)},
            "pdf_path": str(Path(path).resolve())}


def print_summary(res):
    s = res["summary"]
    print(f"{res['document_id']}  status={res['status']}  pages={res['page_count']}  "
          f"blocks={s.get('total_text_blocks')}  tables={s.get('total_tables')}  ocr_pages={s.get('pages_needing_ocr')}")
    if res["failure"]:
        print(f"   failure: {res['failure']}")
    for p in res["pages"]:
        print(f"   page {p['page_number']:>2}: {p['status']:<15} needs_ocr={p['needs_ocr']:<8} "
              f"chars={p.get('non_space_chars', '-')!s:<6} blocks={len(p['blocks']):<3} tables={len(p['tables'])} "
              f"images={p.get('image_count', '-')}")


def main():
    parser = argparse.ArgumentParser(description="Stage 02 - Reading: raw page-level PDF reading (no OCR, no interpretation).")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--pdf", help="read a local PDF directly (not validated by Intake)")
    src.add_argument("--intake-json", help="JSON file written by intake_stage.py --out")
    src.add_argument("--from-dataset", action="store_true", help="run Intake then Reading on dataset documents")
    parser.add_argument("--config", help="dataset config(s), comma separated (with --from-dataset)")
    parser.add_argument("--split", default="train", choices=("train", "validation", "test"))
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--length", type=int, default=1, help="documents per config")
    parser.add_argument("--max-mb", type=float, default=25)
    parser.add_argument("--summary", action="store_true", help="print a compact per-page summary instead of the full JSON")
    parser.add_argument("--out", help="also write the full JSON result to this file")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    if args.pdf:
        items = [{"intake": local_pdf_record(args.pdf)}]
    elif args.intake_json:
        loaded = json.loads(Path(args.intake_json).read_text(encoding="utf-8"))
        items = [{"intake": r} for r in (loaded if isinstance(loaded, list) else [loaded])]
    else:
        if not args.config:
            parser.error("--from-dataset needs --config")
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "intake"))
        import intake_stage  # sibling stage; Reading itself does not depend on it
        items = [{"intake": intake_stage.run_intake(cfg.strip(), args.split, args.offset + i, args.max_mb)}
                 for cfg in args.config.split(",") for i in range(args.length)]

    for item in items:
        item["reading"] = read_document(item["intake"])
        item["document_id"] = item["intake"].get("document_id")

    output = [it["reading"] for it in items] if not args.from_dataset else items
    if args.out:
        Path(args.out).write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.summary:
        for it in items:
            if args.from_dataset:
                print(f"[intake {it['intake']['status']}] {it['intake']['document_id']} "
                      f"{it['intake']['source'].get('file_name')} {it['intake'].get('failure') or ''}")
            print_summary(it["reading"])
    else:
        print(json.dumps(output, indent=2, ensure_ascii=False))
    ok = all(it["reading"]["status"] in ("completed",) for it in items)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
