"""Does Understanding (Phase 1 rule-based) work on pages that came from OCR? These tests ESTABLISH that, case by case; nothing
is assumed. Findings the tests pin down are listed in config/manifest.json (OI-24) and in the README.

SYNTHETIC inputs only: PDFs generated with PyMuPDF; the "OCR response" of an image-only page is derived from a text-layer twin of
the same page, so equal results mean "same layout, same labels, different source". Not a measurement of any OCR engine.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/ocr_handoff -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocr_test_support as S  # noqa: E402
import pipeline as U  # noqa: E402  (Understanding)

M, A = S.M, S.A
CONFIG = U.load_config(type_method="rules_baseline")
LETTERHEAD = (60, 40, "Acme Logistics Ltd", 12)
PAGE = S.INVOICE_PAGE + [LETTERHEAD]


def understand(reading_like):
    return U.understand(reading_like, CONFIG)


def zones_of(result, page_number=1):
    page = [p for p in result["pages"] if p["page_number"] == page_number][0]
    return [(z["block_order"], z["zone"], z["title_region"]) for z in page["zones"]]


def merged_from_twin(tmp_path, specs, name="doc"):
    """specs: pages as for build_pdf, image_only pages get their OCR response from a text-layer twin. Returns (reading, merged)."""
    pdf = S.build_pdf(tmp_path / f"{name}.pdf", specs)
    twin = S.build_pdf(tmp_path / f"{name}_twin.pdf", [{k: v for k, v in s.items() if k not in ("image_only", "few_chars")} for s in specs])
    reading, report = S.prepare(tmp_path, pdf)
    twin_reading = S.read(twin)
    request = report["request"]
    entry = A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    pages = [S.ocr_page(request, p["page_number"], S.blocks_from_text_layer(twin_reading["pages"][p["page_number"] - 1])) for p in request["pages"]]
    merged = M.merge_document(reading, request, S.response_for(request, pages), entry)
    return reading, merged, twin_reading


# ------------------------------------------------------------------ before OCR: existing behaviour
def test_scanned_document_without_ocr_is_not_understood_and_says_it_needs_ocr(tmp_path):
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": PAGE, "image_only": True}])
    result = understand(S.read(pdf))
    assert result["status"] == "not_understood" and result["reason"] == "needs_ocr"


# ------------------------------------------------------------------ after OCR: equivalence with the text-layer twin
def test_ocr_page_gives_the_same_type_and_zones_as_its_text_layer_twin(tmp_path):
    furniture = PAGE + [(60, 812, "Footer note", 9), (480, 790, "Page 1 / 2", 9)]
    reading, merged, twin = merged_from_twin(tmp_path, [{"text": furniture, "image_only": True}])
    from_ocr, from_text = understand(merged), understand(twin)
    assert from_text["type_resolution"]["detected_type"] == "invoice"
    assert from_ocr["type_resolution"]["detected_type"] == "invoice"
    assert from_ocr["status"] == "understood" and from_ocr["input"]["pages_used"] == [1]
    assert zones_of(from_ocr) == zones_of(from_text)       # same zone and same title_region for every block
    kinds = {z for _, z, _ in zones_of(from_ocr)}
    assert {"footer", "page_marker", "body"} <= kinds       # the comparison is not trivially all "body"
    assert any(title for _, _, title in zones_of(from_ocr)) and not all(title for _, _, title in zones_of(from_ocr))
    assert from_ocr["language"]["hint"] == from_text["language"]["hint"]


def test_ocr_page_evidence_points_at_ocr_blocks_with_their_text(tmp_path):
    _, merged, _ = merged_from_twin(tmp_path, [{"text": PAGE, "image_only": True}])
    result = understand(merged)
    quotes = {e["quote"] for c in result["type_resolution"]["candidates"] for e in c["evidence"]}
    assert "INVOICE" in quotes
    first = result["type_resolution"]["candidates"][0]["evidence"][0]
    assert merged["pages"][0]["blocks"][first["block_order"]]["source"] == "ocr"


# ------------------------------------------------------------------ page dimensions and coordinates
def test_ocr_page_dimensions_are_image_pixels_and_zones_follow_them(tmp_path):
    reading, merged, _ = merged_from_twin(tmp_path, [{"text": PAGE, "image_only": True}])
    page = merged["pages"][0]
    assert (page["width"], page["height"]) == (1240.0, 1755.0) != (reading["pages"][0]["width"], reading["pages"][0]["height"])
    assert page["coordinates"]["unit"] == "image_pixels" and page["coordinates"]["points_per_pixel"] == pytest.approx(0.48)


def test_zone_thresholds_apply_to_pixel_geometry(tmp_path):
    pdf = S.build_pdf(tmp_path / "s.pdf", [{"text": PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    request, entry = report["request"], A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    h = 1755
    blocks = [S.ocr_block(0, "Near top", [100, 0.30 * h, 400, 0.30 * h + 30]), S.ocr_block(1, "Just below title region", [100, 0.41 * h, 400, 0.41 * h + 30]),
              S.ocr_block(2, "Middle", [100, 0.50 * h, 400, 0.50 * h + 30]), S.ocr_block(3, "Bottom", [100, 0.95 * h, 400, 0.95 * h + 20]),
              S.ocr_block(4, "Page 1 / 2", [900, 0.80 * h, 1100, 0.80 * h + 20])]
    merged = M.merge_document(reading, request, S.response_for(request, [S.ocr_page(request, 1, blocks)]), entry)
    got = {order: (zone, title) for order, zone, title in zones_of(understand(merged))}
    assert got[0] == ("body", True) and got[1] == ("body", False) and got[2] == ("body", False)
    assert got[3][0] == "footer" and got[4][0] == "page_marker"


def test_ocr_pages_never_get_table_zones(tmp_path):
    _, merged, _ = merged_from_twin(tmp_path, [{"text": PAGE, "image_only": True}])
    zones = {z for _, z, _ in zones_of(understand(merged))}
    assert merged["pages"][0]["tables"] == []
    assert not zones & {"table", "above_table", "below_table"}, zones     # the OCR side returns no table structure; none is inferred


# ------------------------------------------------------------------ blocks without a box
def test_block_without_a_box_is_kept_in_the_page_but_ignored_by_understanding(tmp_path):
    pdf = S.build_pdf(tmp_path / "s.pdf", [{"text": PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    request, entry = report["request"], A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    blocks = [S.ocr_block(0, "INVOICE", None, 0.9), S.ocr_block(1, "Bill To", [125, 400, 250, 430], 0.9)]
    merged = M.merge_document(reading, request, S.response_for(request, [S.ocr_page(request, 1, blocks)]), entry)
    result = understand(merged)                                     # must not crash
    assert result["status"] == "understood"
    assert result["type_resolution"]["detected_type"] is None       # the title had no position, so it was not used: unresolved, not wrong
    assert "INVOICE" in merged["pages"][0]["text"] and merged["pages"][0]["ocr"]["blocks_without_position"] == 1
    assert [z[0] for z in zones_of(result)] == [1]                   # only the positioned block got a zone


def test_a_text_block_with_a_null_box_would_crash_understanding_which_is_why_it_is_retyped():
    """Characterization of existing Understanding code (not changed): a type-'text' block needs a bbox."""
    page = {"page_number": 1, "status": "text_readable", "needs_ocr": "no", "width": 1240.0, "height": 1755.0, "tables": [],
            "blocks": [{"order": 0, "type": "text", "bbox": None, "text": "INVOICE"}]}
    reading = {"status": "completed", "document_id": "x", "pages": [page], "page_count": 1}
    with pytest.raises(TypeError):
        understand(reading)


# ------------------------------------------------------------------ failed / empty OCR pages, mixed documents
def test_failed_or_empty_ocr_only_documents_are_not_understood_for_the_right_reason(tmp_path):
    pdf = S.build_pdf(tmp_path / "s.pdf", [{"text": PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    request, entry = report["request"], A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    failed = M.merge_document(reading, request, S.response_for(request, [S.ocr_page(request, 1, status="failed")]), entry)
    empty = M.merge_document(reading, request, S.response_for(request, [S.ocr_page(request, 1, status="no_text_found")]), entry)
    assert (understand(failed)["status"], understand(failed)["reason"]) == ("not_understood", "needs_ocr")
    assert (understand(empty)["status"], understand(empty)["reason"]) == ("not_understood", "no_readable_text")


def test_mixed_document_uses_both_sources_and_skips_a_failed_ocr_page(tmp_path):
    pdf = S.build_pdf(tmp_path / "m.pdf", [{"text": PAGE}, {"text": PAGE, "image_only": True}, {"text": PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    request, entry = report["request"], A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    twin = S.read(S.build_pdf(tmp_path / "t.pdf", [{"text": PAGE}]))
    pages = [S.ocr_page(request, 2, S.blocks_from_text_layer(twin["pages"][0])), S.ocr_page(request, 3, status="failed")]
    merged = M.merge_document(reading, request, S.response_for(request, pages), entry)
    result = understand(merged)
    assert result["status"] == "understood" and result["input"]["pages_used"] == [1, 2]
    assert [(s["page_number"], s["status"]) for s in result["input"]["pages_skipped"]] == [(3, "ocr_failed")]
    assert result["type_resolution"]["detected_type"] == "invoice"
    assert merged["page_sources"] == {1: "text_layer", 2: "ocr", 3: "none"}


# ------------------------------------------------------------------ what Understanding does NOT know about OCR (limitations)
def test_understanding_ignores_ocr_confidence_a_low_confidence_title_counts_fully(tmp_path):
    """LIMITATION (recorded as OI-24): confidence and quality flags are preserved in the merged page but Understanding does not use them."""
    pdf = S.build_pdf(tmp_path / "s.pdf", [{"text": PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    request, entry = report["request"], A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    blocks = [S.ocr_block(0, "INVOICE", [125, 190, 330, 250], 0.05, flags=["low_confidence"])]
    merged = M.merge_document(reading, request, S.response_for(request, [S.ocr_page(request, 1, blocks)]), entry)
    result = understand(merged)
    assert result["type_resolution"]["detected_type"] == "invoice"
    assert "confidence" not in json.dumps(result) and "low_confidence" not in json.dumps(result)
    assert merged["pages"][0]["blocks"][0]["quality_flags"] == ["low_confidence"]   # still available to later stages


def test_repeated_blocks_are_not_recognised_across_text_layer_and_ocr_pages(tmp_path):
    """LIMITATION (OI-24): the repeated-block key uses absolute y, so the same letterhead in PDF points (text layer) and in
    image pixels (OCR) is not matched. Two text-layer pages do match, which is the control."""
    text_only = S.build_pdf(tmp_path / "a.pdf", [{"text": PAGE}, {"text": PAGE}])
    control = understand(S.read(text_only))
    letter_orders = [b["order"] for b in S.read(text_only)["pages"][0]["blocks"] if b["text"].strip() == LETTERHEAD[2]]
    assert any(z == "repeated" for o, z, _ in zones_of(control, 1) if o in letter_orders)           # control: recognised
    _, merged, _ = merged_from_twin(tmp_path, [{"text": PAGE}, {"text": PAGE, "image_only": True}], name="b")
    result = understand(merged)
    for number in (1, 2):
        page = merged["pages"][number - 1]
        orders = [b["order"] for b in page["blocks"] if b["text"].strip() == LETTERHEAD[2]]
        assert orders and not any(z == "repeated" for o, z, _ in zones_of(result, number) if o in orders)


def test_understanding_module_is_unchanged_by_the_ocr_integration():
    """The integration must not edit Understanding or Reading: they are read-only inputs here."""
    for rel in ("understanding/pipeline.py", "understanding/zone_detector.py", "reading/reading_stage.py"):
        text = (S.ROOT / rel).read_text(encoding="utf-8")
        assert "ocr_adapter" not in text and "merge_pages" not in text and "text_no_position" not in text
