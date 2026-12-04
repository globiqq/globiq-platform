"""Page merger (Ragab's side): combines a Reading result with the OCR response for the pages that were sent to OCR.

Rules (agreed, handoff 0.1)
  * Page level provenance. A page's text comes from exactly ONE source: the PDF text layer (Reading) or OCR. Text from both
    sources is never combined or duplicated for the same page. An OCR page replaces the Reading page; only counts of what
    Reading found are kept (`reading_before_ocr`).
  * The original page order is preserved (the merged page list is built from Reading's pages, never from the response order).
  * Only a response that passed validation against its request is merged. A rejected response changes nothing except an
    annotation saying why; the pages stay as Reading left them.
  * Pages Reading marked needs_ocr = "possible" are not sent by default; they stay flagged for review (configurable).
  * Reading itself is not modified; the merged result is a new object (deep copy).

Page status after merging (Understanding uses pages with status "text_readable" only):
  text-layer page            Reading content unchanged; annotated with text_source "text_layer" (or "none" when it has no readable
                             text), block source "text_layer" and `coordinates` (pdf_points; see OI-25 for the Reading rotation issue)
  OCR text_found             status "text_readable", needs_ocr "no", text_source "ocr"   (see ocr_adapter)
  OCR no_text_found          status "ocr_no_text_found", needs_ocr "no", text_source "none"
  OCR failed                 status "ocr_failed", needs_ocr "yes", failure {stage "ocr", code, message}, text_source "none"
  not sent / rejected        unchanged; `ocr` says why

Run (from the project root):
    python ragab_nlp/ocr_integration/merge_pages.py --reading-json reading.json --handoff-dir handoff_run --ocr-document-id d_xxx --out merged.json
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ocr_adapter as A  # noqa: E402
import ocr_handoff_validator as V  # noqa: E402

DEFAULT_INCLUDE = ("yes",)


class MergeError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


TEXT_LAYER_COORDINATES = {
    "unit": "pdf_points", "origin": "top_left",
    "bbox": {"unit": "pdf_points", "origin": "top_left", "space": "unrotated PDF page, as PyMuPDF reports text boxes",
             "provenance": "as produced by Reading, unchanged"},
    "width_height": {"unit": "pdf_points", "meaning": "displayed page size (page.rect, page rotation applied)"},
    "note": "Reading limitation, UNRESOLVED and not fixed here (OI-25): width/height are the displayed (rotated) page size but the boxes stay in "
            "unrotated space, so they only agree for pages with rotation 0. Never mix these boxes with image pixels."}


def _mark_text_layer(page):
    """Provenance and coordinate space for a page that keeps its Reading content. Native text stays distinguishable from OCR text."""
    page["text_source"] = "text_layer" if page.get("status") == "text_readable" else "none"
    page["coordinates"] = {**TEXT_LAYER_COORDINATES, "rotation_deg": page.get("rotation", 0)}
    if page["text_source"] == "text_layer":
        for b in page.get("blocks", []):
            if b.get("type") == "text":
                b.setdefault("source", "text_layer")


def _annotate_unsent(page, include):
    _mark_text_layer(page)
    needs = page.get("needs_ocr")
    if needs == "possible" and "possible" not in include:
        page["ocr"] = {"status": "not_sent_flagged_for_review",
                       "note": "Reading marked this page needs_ocr=possible; first version does not send these automatically"}
    elif needs in ("yes", "possible"):
        page["ocr"] = {"status": "not_sent", "note": "the page needs OCR but was not part of the request"}


def _summary_after_ocr(pages):
    statuses, sources = {}, {}
    for p in pages:
        statuses[p["status"]] = statuses.get(p["status"], 0) + 1
        sources[p["text_source"]] = sources.get(p["text_source"], 0) + 1
    return {"page_status_counts": statuses, "text_source_counts": sources,
            "pages_still_needing_ocr": [p["page_number"] for p in pages if p.get("needs_ocr") == "yes"],
            "pages_flagged_for_review": [p["page_number"] for p in pages if p.get("needs_ocr") == "possible"],
            "total_blocks": sum(len(p.get("blocks", [])) for p in pages)}


def merge_document(reading, request=None, response=None, id_entry=None, include_needs_ocr=DEFAULT_INCLUDE):
    """Returns the merged Reading-style result. Raises MergeError for wiring mistakes, never for a bad OCR response."""
    include = tuple(include_needs_ocr)
    merged = copy.deepcopy(reading)
    pages = merged.get("pages", [])
    by_number = {p["page_number"]: p for p in pages}
    info = {"status": "not_applicable", "document_id": None, "engine": None, "policy": {"include_needs_ocr": list(include)},
            "pages_sent": [], "pages_merged": [], "pages_no_text": [], "pages_failed": [], "validation": None}

    if request is not None:
        req_check = V.validate_request(request)
        if not req_check["valid"]:
            raise MergeError("request_invalid", json.dumps(req_check["errors"]))
        info["document_id"] = request["document_id"]
        if not id_entry or id_entry.get("reading_document_id") != reading.get("document_id"):
            raise MergeError("document_mismatch", "the id map does not link this OCR document_id to this Reading document")
        sent = [p["page_number"] for p in request["pages"]]
        if id_entry.get("pages_sent") is not None and list(id_entry["pages_sent"]) != sent:
            raise MergeError("request_mismatch", "the request's pages differ from what the id map recorded when it was rendered")
        for number in sent:
            if number not in by_number:
                raise MergeError("page_not_in_reading", f"the request names page {number}, which Reading does not have")
            if by_number[number].get("needs_ocr") not in include:
                raise MergeError("page_not_eligible", f"page {number} is not marked needs_ocr in {list(include)}; "
                                 "a text-layer page must not be replaced by OCR")
        info["pages_sent"] = sent
        info["status"] = "awaiting_response" if response is None else "merged"

    result_by_number = {}
    if request is not None and response is not None:
        check = V.validate_response(response, request)
        info["validation"] = {"valid": check["valid"], "error_codes": sorted({e["code"] for e in check["errors"]}),
                              "warnings": [w["code"] for w in check["warnings"]]}
        if not check["valid"]:
            info["status"] = "rejected"
        else:
            info["engine"] = dict(response["engine"])
            result_by_number = {p["page_number"]: p for p in response["pages"]}

    sent_set = set(info["pages_sent"])
    for index, page in enumerate(pages):
        number = page["page_number"]
        if number not in sent_set:
            _annotate_unsent(page, include)
            continue
        _mark_text_layer(page)
        if info["status"] == "awaiting_response":
            page["ocr"] = {"status": "sent_awaiting_response"}
            continue
        if info["status"] == "rejected":
            page["ocr"] = {"status": "response_rejected", "error_codes": info["validation"]["error_codes"]}
            continue
        resp_page = result_by_number[number]
        req_page = next(p for p in request["pages"] if p["page_number"] == number)
        if resp_page["status"] == "text_found":
            pages[index] = A.ocr_page_to_reading_page(resp_page, req_page, page, response["engine"])
            info["pages_merged"].append(number)
        elif resp_page["status"] == "no_text_found":
            page.update(status="ocr_no_text_found", needs_ocr="no", text_source="none",
                        ocr={"status": "no_text_found", "engine": dict(response["engine"]), "quality_flags": list(resp_page["quality_flags"])})
            info["pages_no_text"].append(number)
        else:
            page.update(status="ocr_failed", needs_ocr="yes", text_source="none",
                        failure={"stage": "ocr", "code": resp_page["failure"]["code"], "message": resp_page["failure"]["message"]},
                        ocr={"status": "failed", "engine": dict(response["engine"]), "quality_flags": list(resp_page["quality_flags"])})
            info["pages_failed"].append(number)

    merged["ocr"] = info
    merged["page_sources"] = {p["page_number"]: p["text_source"] for p in pages}
    merged["summary_after_ocr"] = _summary_after_ocr(pages)
    return merged


def merge_from_folder(reading, handoff_dir, ocr_document_id, include_needs_ocr=DEFAULT_INCLUDE):
    """Loads request, response (when present) and the private id map from a handoff folder, then merges."""
    request = json.loads(A.request_path(handoff_dir, ocr_document_id).read_text(encoding="utf-8"))
    resp_file = A.response_path(handoff_dir, ocr_document_id)
    response = json.loads(resp_file.read_text(encoding="utf-8")) if resp_file.exists() else None
    id_entry = A.load_id_map(handoff_dir).get(ocr_document_id)
    return merge_document(reading, request, response, id_entry, include_needs_ocr)


def main():
    parser = argparse.ArgumentParser(description="Merge OCR pages into a Reading result (one text source per page).")
    parser.add_argument("--reading-json", required=True)
    parser.add_argument("--handoff-dir", required=True)
    parser.add_argument("--ocr-document-id", required=True)
    parser.add_argument("--include-possible", action="store_true")
    parser.add_argument("--out", help="write the merged JSON here")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    loaded = json.loads(Path(args.reading_json).read_text(encoding="utf-8"))
    reading = loaded[0] if isinstance(loaded, list) else loaded
    include = ("yes", "possible") if args.include_possible else DEFAULT_INCLUDE
    try:
        merged = merge_from_folder(reading, args.handoff_dir, args.ocr_document_id, include)
    except MergeError as exc:
        print(f"refused: {exc}")
        sys.exit(1)
    if args.out:
        Path(args.out).write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"ocr_status": merged["ocr"]["status"], "page_sources": merged["page_sources"],
                      "summary_after_ocr": merged["summary_after_ocr"]}, indent=2))


if __name__ == "__main__":
    main()
