"""Tests for the page merger and the OCR adapter (merge_pages.py, ocr_adapter.py), including coordinate conversion.

SYNTHETIC PDFs and hand-built OCR responses only. They test integration rules (one text source per page, page order,
rejection of bad responses, preservation of low-confidence text), not OCR accuracy.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/ocr_handoff -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
import random
from pathlib import Path

import numpy as np
import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocr_test_support as S  # noqa: E402

M, A, R, V = S.M, S.A, S.R, S.V

TITLE_BLOCK = lambda i=0, page=1: S.ocr_block(i, "INVOICE", [125.0, 190.0, 330.0, 250.0], 0.98, page=page)  # noqa: E731


@pytest.fixture
def scanned(tmp_path):
    """A 1-page image-only PDF, its Reading result, the rendered request and the id map entry."""
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    entry = A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    return reading, report["request"], entry


@pytest.fixture
def mixed(tmp_path):
    """text page, scanned page, text page, mostly-image page with a few characters."""
    pdf = S.build_pdf(tmp_path / "mixed.pdf", [{"text": S.INVOICE_PAGE}, {"text": S.INVOICE_PAGE, "image_only": True},
                                               {"text": [(60, 100, "Page two text layer", 14)]},
                                               {"text": S.INVOICE_PAGE, "few_chars": True}])
    reading, report = S.prepare(tmp_path, pdf)
    entry = A.load_id_map(tmp_path / "handoff")[report["ocr_document_id"]]
    return reading, report["request"], entry


def good_response(request, **text_by_page):
    pages = []
    for p in request["pages"]:
        n = p["page_number"]
        pages.append(S.ocr_page(request, n, [S.ocr_block(0, text_by_page.get(f"p{n}", f"OCR TEXT PAGE {n}"), [100, 100, 400, 140], 0.9, page=n)]))
    return S.response_for(request, pages)


# ------------------------------------------------------------------ valid merge
def test_valid_response_replaces_the_page_and_records_the_source(scanned):
    reading, request, entry = scanned
    response = S.response_for(request, [S.ocr_page(request, 1, [TITLE_BLOCK(), S.ocr_block(1, "Bill To", [125, 400, 250, 430], 0.95)],
                                                   quality_flags=["skewed"])])
    merged = M.merge_document(reading, request, response, entry)
    page = merged["pages"][0]
    assert merged["ocr"]["status"] == "merged" and merged["ocr"]["pages_merged"] == [1]
    assert page["status"] == "text_readable" and page["needs_ocr"] == "no" and page["text_source"] == "ocr"
    assert page["text"] == "INVOICE\nBill To"
    assert page["reading_before_ocr"] == {"status": "image_only", "needs_ocr": "yes", "non_space_chars": 0}
    assert page["ocr"]["quality_flags"] == ["skewed"] and page["ocr"]["engine"]["name"] == "test-engine"
    assert page["tables"] == []                                    # OCR side does not return tables; none are inferred


def test_reading_input_is_not_modified_by_merging(scanned):
    reading, request, entry = scanned
    before = json.dumps(reading, sort_keys=True)
    M.merge_document(reading, request, good_response(request), entry)
    assert json.dumps(reading, sort_keys=True) == before


def test_ocr_text_is_kept_exactly_as_read(scanned):
    reading, request, entry = scanned
    odd = "  Inv0ice No. 12 3 / ﬁ  "
    response = S.response_for(request, [S.ocr_page(request, 1, [S.ocr_block(0, odd, [10, 10, 300, 40], 0.8)])])
    block = M.merge_document(reading, request, response, entry)["pages"][0]["blocks"][0]
    assert block["text"] == odd                                    # no strip, no normalization, no correction


def test_no_request_means_nothing_to_merge_but_pages_get_a_source(tmp_path):
    pdf = S.build_pdf(tmp_path / "t.pdf", [{"text": S.INVOICE_PAGE}, {"graphics_only": True}])
    reading = S.read(pdf)
    merged = M.merge_document(reading)
    assert merged["ocr"]["status"] == "not_applicable"
    assert merged["page_sources"] == {1: "text_layer", 2: "none"}
    assert merged["pages"][1]["ocr"]["status"] == "not_sent_flagged_for_review"


# ------------------------------------------------------------------ low confidence, failed, empty
def test_low_confidence_text_is_preserved_and_flagged_not_dropped(scanned):
    reading, request, entry = scanned
    response = S.response_for(request, [S.ocr_page(request, 1, [
        S.ocr_block(0, "INVOICE", [125, 190, 330, 250], 0.97),
        S.ocr_block(1, "1O0O", [125, 300, 330, 330], 0.31, flags=["low_confidence"]),
        S.ocr_block(2, "???", [125, 340, 330, 360], 0.05, flags=["low_confidence", "unreadable_region"])])])
    merged = M.merge_document(reading, request, response, entry)
    page = merged["pages"][0]
    assert page["status"] == "text_readable"                       # low confidence is not a failed page
    assert [b["text"] for b in page["blocks"]] == ["INVOICE", "1O0O", "???"]
    assert page["blocks"][1]["quality_flags"] == ["low_confidence"] and page["blocks"][1]["confidence"] == 0.31
    assert page["blocks"][2]["quality_flags"] == ["low_confidence", "unreadable_region"]
    assert page["ocr"]["low_confidence_blocks"] == 2
    assert "1O0O" in page["text"] and "???" in page["text"]


def test_failed_ocr_page_is_recorded_and_still_needs_ocr(scanned):
    reading, request, entry = scanned
    response = S.response_for(request, [S.ocr_page(request, 1, status="failed", failure={"code": "engine_crash", "message": "boom"})])
    merged = M.merge_document(reading, request, response, entry)
    page = merged["pages"][0]
    assert page["status"] == "ocr_failed" and page["needs_ocr"] == "yes" and page["text_source"] == "none"
    assert page["failure"] == {"stage": "ocr", "code": "engine_crash", "message": "boom"}
    assert merged["ocr"]["pages_failed"] == [1] and merged["summary_after_ocr"]["pages_still_needing_ocr"] == [1]


def test_empty_ocr_page_is_not_a_failure_and_not_text(scanned):
    reading, request, entry = scanned
    response = S.response_for(request, [S.ocr_page(request, 1, status="no_text_found", quality_flags=["low_contrast"])])
    merged = M.merge_document(reading, request, response, entry)
    page = merged["pages"][0]
    assert page["status"] == "ocr_no_text_found" and page["needs_ocr"] == "no" and page["failure"] is None
    assert page["text_source"] == "none" and page["ocr"]["quality_flags"] == ["low_contrast"]
    assert merged["ocr"]["pages_no_text"] == [1] and merged["ocr"]["pages_failed"] == []


def test_failed_page_does_not_affect_other_pages(mixed):
    reading, request, entry = mixed
    response = S.response_for(request, [S.ocr_page(request, 2, status="failed"), S.ocr_page(request, 4, [TITLE_BLOCK(0, 4)])])
    merged = M.merge_document(reading, request, response, entry)
    assert [p["status"] for p in merged["pages"]] == ["text_readable", "ocr_failed", "text_readable", "text_readable"]
    assert merged["page_sources"] == {1: "text_layer", 2: "none", 3: "text_layer", 4: "ocr"}


# ------------------------------------------------------------------ mixed PDFs, order, one source per page
def test_mixed_pdf_keeps_page_order_and_one_source_per_page(mixed):
    reading, request, entry = mixed
    merged = M.merge_document(reading, request, good_response(request), entry)
    assert [p["page_number"] for p in merged["pages"]] == [1, 2, 3, 4]
    assert merged["page_sources"] == {1: "text_layer", 2: "ocr", 3: "text_layer", 4: "ocr"}
    assert merged["summary_after_ocr"]["text_source_counts"] == {"text_layer": 2, "ocr": 2}
    for number in (1, 3):                                          # text-layer pages are untouched
        assert merged["pages"][number - 1]["text"] == reading["pages"][number - 1]["text"]
        assert all(b.get("source") != "ocr" for b in merged["pages"][number - 1]["blocks"])
    assert merged["pages"][1]["text"] == "OCR TEXT PAGE 2"


def test_text_layer_text_is_not_duplicated_into_an_ocr_page(mixed):
    reading, request, entry = mixed
    assert reading["pages"][3]["status"] == "likely_scanned" and "p.1" in reading["pages"][3]["text"]   # few chars in the text layer
    merged = M.merge_document(reading, request, good_response(request, p4="OCR ONLY"), entry)
    assert merged["pages"][3]["text"] == "OCR ONLY" and "p.1" not in merged["pages"][3]["text"]
    assert merged["pages"][3]["reading_before_ocr"]["non_space_chars"] > 0       # only the count is kept, not the text


def test_response_pages_in_any_order_still_merge_in_original_order(mixed):
    reading, request, entry = mixed
    response = good_response(request)
    response["pages"].reverse()
    merged = M.merge_document(reading, request, response, entry)
    assert merged["ocr"]["status"] == "merged"
    assert [p["page_number"] for p in merged["pages"]] == [1, 2, 3, 4]
    assert merged["pages"][1]["text"] == "OCR TEXT PAGE 2" and merged["pages"][3]["text"] == "OCR TEXT PAGE 4"


def test_possible_pages_stay_flagged_unless_the_policy_includes_them(tmp_path):
    pdf = S.build_pdf(tmp_path / "v.pdf", [{"graphics_only": True}, {"text": S.INVOICE_PAGE, "image_only": True}])
    reading = S.read(pdf)
    merged = M.merge_document(reading)
    assert merged["summary_after_ocr"]["pages_flagged_for_review"] == [1]
    assert merged["pages"][0]["ocr"]["status"] == "not_sent_flagged_for_review"
    # when the policy includes "possible", such a page can be sent and merged
    handoff = tmp_path / "h"
    report = R.render_document(pdf, reading, handoff, include=("yes", "possible"))
    entry = A.load_id_map(handoff)[report["ocr_document_id"]]
    response = good_response(report["request"])
    merged = M.merge_document(reading, report["request"], response, entry, include_needs_ocr=("yes", "possible"))
    assert merged["page_sources"] == {1: "ocr", 2: "ocr"}


def test_page_that_needs_ocr_but_was_not_sent_is_flagged(tmp_path):
    pdf = S.build_pdf(tmp_path / "s.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}, {"text": S.INVOICE_PAGE, "image_only": True}])
    reading = S.read(pdf)
    report = R.render_document(pdf, reading, tmp_path / "h", max_pixels=10 ** 9)
    request = json.loads(json.dumps(report["request"]))
    request["pages"] = request["pages"][:1]                        # page 2 never reached the OCR side
    entry = A.load_id_map(tmp_path / "h")[report["ocr_document_id"]] | {"pages_sent": [1]}
    merged = M.merge_document(reading, request, good_response(request), entry)
    assert merged["pages"][1]["ocr"]["status"] == "not_sent" and merged["summary_after_ocr"]["pages_still_needing_ocr"] == [2]


# ------------------------------------------------------------------ rejected responses and wiring mistakes
def rejected(reading, request, entry, response):
    merged = M.merge_document(reading, request, response, entry)
    assert merged["ocr"]["status"] == "rejected"
    # nothing from the response was merged: pages are exactly what Reading produced (plus annotations)
    for before, after in zip(reading["pages"], merged["pages"]):
        assert after["text"] == before["text"] and after["status"] == before["status"]
        assert after["text_source"] == ("text_layer" if before["status"] == "text_readable" else "none")
        assert all(b.get("source") != "ocr" for b in after["blocks"])
    return merged


def test_mismatched_response_document_id_is_rejected(scanned):
    reading, request, entry = scanned
    response = good_response(request)
    response["document_id"] = "d_000000000000"
    merged = rejected(reading, request, entry, response)
    assert "document_id_mismatch" in merged["ocr"]["validation"]["error_codes"]
    assert merged["pages"][0]["ocr"]["status"] == "response_rejected"


def test_missing_page_rejects_the_whole_response(mixed):
    reading, request, entry = mixed
    response = good_response(request)
    del response["pages"][-1]
    merged = rejected(reading, request, entry, response)
    assert "page_missing" in merged["ocr"]["validation"]["error_codes"]


def test_duplicate_page_rejects_the_whole_response(scanned):
    reading, request, entry = scanned
    response = good_response(request)
    response["pages"].append(S.clone(response["pages"][0]))
    merged = rejected(reading, request, entry, response)
    assert "page_duplicate" in merged["ocr"]["validation"]["error_codes"]


def test_wrong_image_size_rejects_the_response(scanned):
    reading, request, entry = scanned
    response = good_response(request)
    response["pages"][0]["image"]["height"] += 1
    merged = rejected(reading, request, entry, response)
    assert "image_size_mismatch" in merged["ocr"]["validation"]["error_codes"]


def test_id_map_for_another_reading_document_is_a_wiring_error(scanned, tmp_path):
    reading, request, entry = scanned
    other = S.build_pdf(tmp_path / "other.pdf", [{"text": [(60, 100, "RECEIPT", 28)]}])
    with pytest.raises(M.MergeError) as exc:
        M.merge_document(S.read(other), request, good_response(request), entry)
    assert exc.value.code == "document_mismatch"
    with pytest.raises(M.MergeError):
        M.merge_document(reading, request, good_response(request), None)


def test_request_naming_a_page_reading_does_not_have_is_a_wiring_error(scanned):
    reading, request, entry = scanned
    request = S.clone(request)
    request["pages"][0]["page_number"] = 7
    with pytest.raises(M.MergeError) as exc:
        M.merge_document(reading, request, None, entry | {"pages_sent": [7]})
    assert exc.value.code == "page_not_in_reading"


def test_a_text_layer_page_can_never_be_replaced_by_ocr(mixed):
    reading, request, entry = mixed
    request = S.clone(request)
    request["pages"][0]["page_number"] = 1            # page 1 has a readable text layer (needs_ocr "no")
    with pytest.raises(M.MergeError) as exc:
        M.merge_document(reading, request, None, entry | {"pages_sent": [1, 4]})
    assert exc.value.code == "page_not_eligible"


def test_request_that_differs_from_what_was_rendered_is_a_wiring_error(mixed):
    reading, request, entry = mixed
    with pytest.raises(M.MergeError) as exc:
        M.merge_document(reading, request, None, entry | {"pages_sent": [2]})
    assert exc.value.code == "request_mismatch"


def test_response_not_yet_received_leaves_pages_awaiting(scanned):
    reading, request, entry = scanned
    merged = M.merge_document(reading, request, None, entry)
    assert merged["ocr"]["status"] == "awaiting_response" and merged["pages"][0]["ocr"]["status"] == "sent_awaiting_response"
    assert merged["pages"][0]["status"] == "image_only"


def test_merge_from_folder_round_trip_and_cli(tmp_path):
    import subprocess
    pdf = S.build_pdf(tmp_path / "m.pdf", [{"text": S.INVOICE_PAGE}, {"text": S.INVOICE_PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    doc_id = report["ocr_document_id"]
    resp_dir = tmp_path / "handoff" / "incoming" / doc_id
    resp_dir.mkdir(parents=True)
    (resp_dir / "response.json").write_text(json.dumps(good_response(report["request"])), encoding="utf-8")
    merged = M.merge_from_folder(reading, tmp_path / "handoff", doc_id)
    assert merged["page_sources"] == {1: "text_layer", 2: "ocr"}
    (tmp_path / "reading.json").write_text(json.dumps(reading), encoding="utf-8")
    out = subprocess.run([sys.executable, "-I", str(S.ROOT / "ocr_integration" / "merge_pages.py"), "--reading-json", str(tmp_path / "reading.json"),
                          "--handoff-dir", str(tmp_path / "handoff"), "--ocr-document-id", doc_id, "--out", str(tmp_path / "m.json")],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert json.loads((tmp_path / "m.json").read_text(encoding="utf-8"))["ocr"]["status"] == "merged"


# ------------------------------------------------------------------ coordinate conversion
def test_points_per_pixel_at_150_dpi():
    assert A.points_per_pixel(150) == pytest.approx(0.48)


def test_pixel_box_scales_to_points_without_rotation():
    box = A.image_bbox_to_page_points([150, 300, 450, 600], (1240, 1755), (595, 842), 0)
    assert box == pytest.approx([150 * 595 / 1240, 300 * 842 / 1755, 450 * 595 / 1240, 600 * 842 / 1755])
    assert box == pytest.approx([72.0, 143.9, 216.0, 288.0], abs=0.3)


@pytest.mark.parametrize("rotation", [90, 180, 270])
def test_derotation_matches_pymupdf_matrices(rotation):
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    page.set_rotation(rotation)
    displayed = (page.rect.width, page.rect.height)
    rng = random.Random(rotation)
    for _ in range(25):
        x, y = rng.uniform(0, displayed[0]), rng.uniform(0, displayed[1])
        expected = pymupdf.Point(x, y) * page.derotation_matrix
        got = A.displayed_point_to_unrotated(x, y, displayed, rotation)
        assert got == pytest.approx((expected.x, expected.y), abs=1e-3)   # PyMuPDF matrices are float32


@pytest.mark.parametrize("rotation", [0, 90, 180, 270])
def test_ink_found_in_the_rendered_image_converts_to_reading_text_coordinates(tmp_path, rotation):
    """End to end on real pixels: render a rotated text-layer page, find the black ink in the PNG-sized pixmap, convert the
    box to points and check that it lies inside the box Reading reports for that text (Reading: unrotated page space)."""
    pdf = S.build_pdf(tmp_path / "t.pdf", [{"text": [(200, 300, "INVOICE", 40)], "rotation": rotation}])
    reading = S.read(pdf)
    page_info = reading["pages"][0]
    with pymupdf.open(pdf) as doc:
        pix = doc[0].get_pixmap(dpi=150, alpha=False)
    pixels = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    ys, xs = np.where(pixels.min(axis=2) < 128)
    ink = [float(xs.min()), float(ys.min()), float(xs.max() + 1), float(ys.max() + 1)]
    converted = A.image_bbox_to_page_points(ink, (pix.width, pix.height), (page_info["width"], page_info["height"]), rotation)
    block = [b for b in page_info["blocks"] if b["text"].strip() == "INVOICE"][0]["bbox"]
    tolerance = 3.0
    assert converted[0] >= block[0] - tolerance and converted[1] >= block[1] - tolerance
    assert converted[2] <= block[2] + tolerance and converted[3] <= block[3] + tolerance
    assert (converted[2] - converted[0]) > 0.6 * (block[2] - block[0])          # and it is the same text, not a speck
    # the same conversion is what the adapter stores next to the pixel box
    req_page ={"page_number": 1, "image": {"width": pix.width, "height": pix.height, "dpi": 150}, "rotation_applied_deg": rotation}
    resp_page = {"page_number": 1, "status": "text_found", "failure": None, "quality_flags": [],
                 "image": {"width": pix.width, "height": pix.height, "coordinate_system": V.COORDINATE_SYSTEM},
                 "blocks": [S.ocr_block(0, "INVOICE", ink, 0.9)]}
    built = A.ocr_page_to_reading_page(resp_page, req_page, page_info, {"name": "t", "version": "1"})
    assert built["blocks"][0]["bbox"] == ink and built["blocks"][0]["bbox_points"] == pytest.approx(converted)
    assert built["coordinates"]["rotation_applied_deg"] == rotation and built["width"] == pix.width and built["height"] == pix.height


def test_block_without_box_has_no_points_and_is_typed_text_no_position(scanned):
    reading, request, entry = scanned
    response = S.response_for(request, [S.ocr_page(request, 1, [TITLE_BLOCK(), S.ocr_block(1, "Amount due", None)])])
    page = M.merge_document(reading, request, response, entry)["pages"][0]
    assert [b["type"] for b in page["blocks"]] == ["text", "text_no_position"]
    assert page["blocks"][1]["bbox"] is None and page["blocks"][1]["bbox_points"] is None
    assert page["ocr"]["blocks_without_position"] == 1 and "Amount due" in page["text"]
    assert page["blocks"][0]["bbox_points"] == pytest.approx([125 * 595 / 1240, 190 * 842 / 1755, 330 * 595 / 1240, 250 * 842 / 1755])


def test_reading_order_decides_block_order_not_list_order(scanned):
    reading, request, entry = scanned
    blocks = [S.ocr_block(2, "third", [1, 1, 5, 5]), S.ocr_block(0, "first", [1, 1, 5, 5]), S.ocr_block(1, "second", [1, 1, 5, 5])]
    page = M.merge_document(reading, request, S.response_for(request, [S.ocr_page(request, 1, blocks)]), entry)["pages"][0]
    assert [b["text"] for b in page["blocks"]] == ["first", "second", "third"]
    assert [b["order"] for b in page["blocks"]] == [0, 1, 2] and [b["ocr_reading_order"] for b in page["blocks"]] == [0, 1, 2]
