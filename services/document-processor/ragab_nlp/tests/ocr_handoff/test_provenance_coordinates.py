"""Final-audit tests for OCR handoff 0.1: (1) PROVENANCE: native PDF text stays distinguishable from OCR text through merging and
through Understanding; (2) COORDINATES: the OCR pixel `bbox` is kept exactly, `bbox_points` is derived and never replaces it,
every page declares the coordinate space of its boxes, and no consumer mixes pixels with PDF points.

SYNTHETIC inputs only (generated PDFs, hand-built OCR responses). No real OCR engine is involved.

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
import pipeline as U  # noqa: E402

M, A = S.M, S.A
CONFIG = U.load_config(type_method="rules_baseline")
SPECS = [{"text": S.INVOICE_PAGE}, {"text": [(60, 100, "Credit note", 14), (60, 200, "Other text", 12)], "image_only": True},
         {"text": S.INVOICE_PAGE}]


def mixed_merged(tmp_path, rotation=0):
    pdf = S.build_pdf(tmp_path / "m.pdf", [dict(s, rotation=rotation) if rotation else s for s in SPECS])
    reading, report = S.prepare(tmp_path, pdf)
    request = report["request"]
    entry = A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    twin = S.read(S.build_pdf(tmp_path / "t.pdf", [{k: v for k, v in s.items() if k != "image_only"} for s in SPECS]))
    pages = [S.ocr_page(request, 2, S.blocks_from_text_layer(twin["pages"][1]))]
    response = S.response_for(request, pages)
    return reading, response, M.merge_document(reading, request, response, entry)


# ------------------------------------------------------------------ provenance
def test_every_page_and_block_says_where_its_text_came_from(tmp_path):
    _, _, merged = mixed_merged(tmp_path)
    assert merged["page_sources"] == {1: "text_layer", 2: "ocr", 3: "text_layer"}
    for page in merged["pages"]:
        for b in page["blocks"]:
            if b["type"] == "text":
                assert b["source"] == ("ocr" if page["text_source"] == "ocr" else "text_layer"), (page["page_number"], b)


def test_ocr_provenance_survives_a_json_round_trip(tmp_path):
    _, _, merged = mixed_merged(tmp_path)
    again = json.loads(json.dumps(merged))
    assert [p["text_source"] for p in again["pages"]] == ["text_layer", "ocr", "text_layer"]
    assert again["pages"][1]["blocks"][0]["source"] == "ocr" and again["pages"][0]["blocks"][0]["source"] == "text_layer"


def test_ocr_status_is_text_readable_but_never_loses_text_source_ocr(tmp_path):
    reading, _, merged = mixed_merged(tmp_path)
    page = merged["pages"][1]
    assert page["status"] == "text_readable" and page["text_source"] == "ocr"
    assert page["reading_before_ocr"]["status"] == "image_only" and reading["pages"][1]["status"] == "image_only"


def test_understanding_reports_the_source_of_every_page_it_used(tmp_path):
    _, _, merged = mixed_merged(tmp_path)
    result = U.understand(json.loads(json.dumps(merged)), CONFIG)
    assert result["input"]["pages_used"] == [1, 2, 3]
    assert result["input"]["page_sources"] == {1: "text_layer", 2: "ocr", 3: "text_layer"}


def test_label_matches_and_evidence_carry_the_source_per_page(tmp_path):
    _, _, merged = mixed_merged(tmp_path)
    result = U.understand(merged, CONFIG)
    by_page = {p["page_number"]: {m["text_source"] for m in p["label_matches"]} for p in result["pages"]}
    assert by_page[2] == {"ocr"} and by_page[1] == {"text_layer"} and by_page[3] == {"text_layer"}
    evidence = [e for c in result["type_resolution"]["candidates"] for e in c["evidence"]]
    assert evidence and all(e["text_source"] in ("text_layer", "ocr") for e in evidence)
    assert any(e["text_source"] == "ocr" and e["page_number"] == 2 for e in evidence)
    assert any(e["text_source"] == "text_layer" and e["page_number"] == 1 for e in evidence)


def test_title_found_only_on_an_ocr_page_is_attributed_to_ocr(tmp_path):
    pdf = S.build_pdf(tmp_path / "s.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    entry = A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    request = report["request"]
    blocks = [S.ocr_block(0, "INVOICE", [125, 190, 330, 250], 0.9)]
    merged = M.merge_document(reading, request, S.response_for(request, [S.ocr_page(request, 1, blocks)]), entry)
    result = U.understand(merged, CONFIG)
    title = [e for e in result["type_resolution"]["candidates"][0]["evidence"] if e["role"] == "title"][0]
    assert result["type_resolution"]["detected_type"] == "invoice" and title["text_source"] == "ocr"


def test_plain_reading_pages_are_reported_as_native_text(tmp_path):
    """A Reading result that never went through OCR has no text_source field; Understanding reports it as native PDF text."""
    reading = S.read(S.build_pdf(tmp_path / "t.pdf", [{"text": S.INVOICE_PAGE}]))
    assert "text_source" not in reading["pages"][0]
    result = U.understand(reading, CONFIG)
    assert result["input"]["page_sources"] == {1: "text_layer"}
    assert all(m["text_source"] == "text_layer" for p in result["pages"] for m in p["label_matches"])


def test_skipped_ocr_pages_keep_their_source_marker(tmp_path):
    pdf = S.build_pdf(tmp_path / "m.pdf", [{"text": S.INVOICE_PAGE}, {"text": S.INVOICE_PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    entry = A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    request = report["request"]
    merged = M.merge_document(reading, request, S.response_for(request, [S.ocr_page(request, 2, status="failed")]), entry)
    skipped = U.understand(merged, CONFIG)["input"]["pages_skipped"]
    assert skipped == [{"page_number": 2, "status": "ocr_failed", "needs_ocr": "yes", "text_source": "none"}]


def test_text_layer_text_is_never_copied_into_an_ocr_page_or_the_reverse(tmp_path):
    reading, response, merged = mixed_merged(tmp_path)
    ocr_texts = {b["text"] for b in merged["pages"][1]["blocks"]}
    native_texts = {b["text"] for i in (0, 2) for b in merged["pages"][i]["blocks"]}
    assert ocr_texts == {b["text"] for b in response["pages"][0]["blocks"]}
    assert not (ocr_texts & native_texts) and not any(b["source"] != "ocr" for b in merged["pages"][1]["blocks"])


# ------------------------------------------------------------------ coordinates
def test_ocr_pixel_bbox_is_preserved_exactly_and_points_are_only_derived(tmp_path):
    _, response, merged = mixed_merged(tmp_path)
    sent = sorted(response["pages"][0]["blocks"], key=lambda b: b["reading_order"])
    for got, want in zip(merged["pages"][1]["blocks"], sent):
        assert got["bbox"] == want["bbox"] and [type(v) for v in got["bbox"]] == [type(v) for v in want["bbox"]]   # same values, same types
        assert got["bbox_points"] != got["bbox"]                                                                  # derived, a different space
        assert got["bbox_points"] == pytest.approx([v * 0.48 for v in want["bbox"]], rel=0.02)
    assert merged["pages"][1]["coordinates"]["bbox_points"]["derived"] is True


def test_integer_pixel_boxes_stay_integers(tmp_path):
    pdf = S.build_pdf(tmp_path / "s.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    entry, request = A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]], report["request"]
    blocks = [S.ocr_block(0, "A", [10, 20, 110, 60], 0.9)]
    page = M.merge_document(reading, request, S.response_for(request, [S.ocr_page(request, 1, blocks)]), entry)["pages"][0]
    assert page["blocks"][0]["bbox"] == [10, 20, 110, 60] and all(isinstance(v, int) for v in page["blocks"][0]["bbox"])


def test_every_page_declares_the_space_of_its_boxes_and_page_size(tmp_path):
    _, _, merged = mixed_merged(tmp_path)
    for page in merged["pages"]:
        c = page["coordinates"]
        assert c["unit"] == c["bbox"]["unit"] == c["width_height"]["unit"] and c["origin"] == "top_left"
        assert page["text_source"] == ("ocr" if c["unit"] == "image_pixels" else "text_layer")
    ocr = merged["pages"][1]["coordinates"]
    assert ocr["unit"] == "image_pixels" and ocr["bbox_points"]["unit"] == "pdf_points" and ocr["rotation_applied_deg"] == 0
    assert (merged["pages"][1]["width"], merged["pages"][1]["height"]) == (ocr["image_width"], ocr["image_height"])
    native = merged["pages"][0]["coordinates"]
    assert native["unit"] == "pdf_points" and "OI-25" in native["note"]


def test_boxes_lie_inside_their_own_page_size_in_the_declared_unit(tmp_path):
    """No page mixes units: for an unrotated page every box fits inside that page's width/height in that page's unit."""
    _, _, merged = mixed_merged(tmp_path)
    for page in merged["pages"]:
        for b in page["blocks"]:
            if b["type"] == "text":
                x0, y0, x1, y1 = b["bbox"]
                assert 0 <= x0 <= x1 <= page["width"] * 1.01 and 0 <= y0 <= y1 <= page["height"] * 1.01, (page["page_number"], b["bbox"])


@pytest.mark.parametrize("rotation", [90, 180, 270])
def test_rotation_is_documented_and_never_alters_the_pixel_bbox(tmp_path, rotation):
    reading, response, merged = mixed_merged(tmp_path, rotation)
    page = merged["pages"][1]
    assert page["coordinates"]["rotation_applied_deg"] == rotation == reading["pages"][1]["rotation"]
    assert page["coordinates"]["displayed_page_size_points"] == [reading["pages"][1]["width"], reading["pages"][1]["height"]]
    sent = sorted(response["pages"][0]["blocks"], key=lambda b: b["reading_order"])
    assert [b["bbox"] for b in page["blocks"]] == [b["bbox"] for b in sent]
    assert any(b["bbox_points"] != pytest.approx(b["bbox"]) for b in page["blocks"])
    assert merged["pages"][0]["coordinates"]["rotation_deg"] == rotation


def test_understanding_reads_pixel_boxes_with_pixel_page_size_never_bbox_points():
    for name in ("zone_detector.py", "label_matcher.py", "classification/rule_based/type_classifier.py", "pipeline.py", "matching_view.py",
                 "type_names.py", "classification/ml/ml_type_resolver.py"):
        text = (S.ROOT / "understanding" / name).read_text(encoding="utf-8")
        assert "bbox_points" not in text, name
    assert "bbox_points" not in (S.ROOT / "reading" / "reading_stage.py").read_text(encoding="utf-8")


def test_repeated_block_detection_never_compares_pixels_with_points():
    """A text-layer page (points) and an OCR page (pixels) holding the same text at the SAME number must not count as 'repeated'."""
    text_page = {"page_number": 1, "status": "text_readable", "needs_ocr": "no", "width": 595.0, "height": 842.0, "tables": [],
                 "blocks": [{"order": 0, "type": "text", "bbox": [50.0, 100.0, 200.0, 120.0], "text": "Acme Logistics Ltd"}]}
    ocr_page = {"page_number": 2, "status": "text_readable", "needs_ocr": "no", "width": 1240.0, "height": 1755.0, "tables": [],
                "coordinates": {"unit": "image_pixels"},
                "blocks": [{"order": 0, "type": "text", "bbox": [50.0, 100.0, 400.0, 140.0], "text": "Acme Logistics Ltd"}]}
    from zone_detector import detect_zones
    zones = detect_zones([text_page, ocr_page])
    assert zones[1][0]["zone"] != "repeated" and zones[2][0]["zone"] != "repeated"
    twin = dict(ocr_page, page_number=3, blocks=[dict(ocr_page["blocks"][0])])
    again = detect_zones([ocr_page, twin])                       # two pages in the SAME unit still match, as before
    assert again[2][0]["zone"] == "repeated" and again[3][0]["zone"] == "repeated"
    plain = detect_zones([text_page, dict(text_page, page_number=2)])
    assert plain[1][0]["zone"] == "repeated"                     # plain Reading behaviour unchanged
