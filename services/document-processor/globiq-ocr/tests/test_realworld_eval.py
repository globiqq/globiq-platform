"""v1.0: real-world evaluation runner (realworld.evaluate) on hand-built predictions (no OCR) and, at the end, one
small end-to-end run with Tesseract on a rendered page."""
import json

import pytest
from PIL import Image

from globiq_ocr.realworld import dataset as ds
from globiq_ocr.realworld import evaluate as ev
from globiq_ocr.realworld.ground_truth import parse_gt

from helpers import text_image

MDOC = {"doc_id": "r_0123456789ab", "doc_type": "packing_list", "language": "en", "sha256": "ab" * 32,
        "quality": ["photo"], "pages": [{"page": 1, "image": "pages/r_0123456789ab/p0001.png", "width": 2000,
                                          "height": 1400, "dpi": 200}]}


def gt(fields, lines=(), status="verified"):
    raw = {"schema_version": "globiq_gt/1.0", "doc_id": MDOC["doc_id"], "doc_type": "packing_list", "language": "en",
           "annotation": {"status": status, "annotator": "a", "verified_by": "b", "verified_on": "2026-12-01"},
           "pages": [{"page": 1, "quality": ["photo"], "lines": list(lines)}], "fields": list(fields)}
    return parse_gt(raw, MDOC)


def block(i, text, bbox, conf=95.0, flags=()):
    return {"block_id": f"p1-b{i:04d}", "reading_order": i, "level": "line", "text": text, "bbox": list(bbox),
            "confidence": conf, "quality_flags": list(flags)}


def response(blocks, page_flags=()):
    return {"schema_version": "ocr_response/0.1", "document_id": "d_000000000000", "pages": [
        {"page_number": 1, "status": "text_found", "failure": None, "quality_flags": list(page_flags),
         "image": {"width": 2000, "height": 1400, "coordinate_system": "image_pixels_top_left"}, "blocks": blocks}]}


TRACE = {"pages": [{"page_number": 1, "primary_pass": "A", "secondary_pass": "B", "sharpened": False,
                    "blocks": [{"block_id": f"p1-b{i:04d}", "source_pass": "A"} for i in range(20)]}]}


def F(fid, name, text, bbox, row=None, status="visible", **kw):
    d = {"id": fid, "page": 1, "name": name, "status": status, "text": text, "bbox": bbox, **kw}
    if row is not None:
        d.update(row=row, table="items")
    return d


def score(fields, blocks, lines=(), page_flags=()):
    return ev.score_document(MDOC, gt(fields, lines), response(blocks, page_flags), TRACE)


def test_correct_value_is_located_and_accepted():
    r = score([F("f1", "cbm", "1.68", [900, 400, 980, 430], row=0)],
              [block(0, "CBM 1.68", [800, 398, 990, 432])])
    v = r["values"][0]
    assert (v["got"], v["correct"], v["decision"], v["ocr_pass"], v["confidence"]) == ("1.68", True, "accepted", "A", 95.0)
    assert v["located_by"] == "nearest_substring"


def test_value_in_an_annotated_line_is_located_by_alignment():
    lines = [{"id": "l1", "text": "Invoice No: INV-2026-0042", "bbox": [100, 100, 600, 130]}]
    r = score([F("f1", "invoice_number", "INV-2026-0042", [330, 100, 600, 130], line_id="l1")],
              [block(0, "Invoice No: INV-2026-OO42", [98, 98, 602, 132])], lines)
    v = r["values"][0]
    assert (v["got"], v["correct"], v["located_by"]) == ("INV-2026-OO42", False, "aligned")


def test_value_with_no_overlapping_block_is_missing():
    r = score([F("f1", "cbm", "1.68", [900, 400, 980, 430], row=0)], [block(0, "Total", [100, 100, 300, 130])])
    v = r["values"][0]
    assert v["got"] is None and v["decision"] == "missing"


def test_lost_decimal_point_goes_to_review_through_the_column():
    fields = [F("f1", "cbm", "15.58", [900, 300, 980, 330], row=0), F("f2", "cbm", "1.68", [900, 400, 980, 430], row=1),
              F("f3", "cbm", "13.54", [900, 500, 980, 530], row=2)]
    blocks = [block(0, "15.58", [898, 298, 982, 332]), block(1, "168", [898, 398, 982, 432]),
              block(2, "13.54", [898, 498, 982, 532])]
    r = score(fields, blocks)
    v = {x["field_id"]: x for x in r["values"]}
    assert v["f2"]["correct"] is False and v["f2"]["decision"] == "needs_review"
    assert "decimals_differ_from_column" in v["f2"]["reasons"]


def test_quantity_misread_is_caught_by_line_arithmetic():
    fields = [F("q", "quantity", "5,571", [100, 400, 200, 430], row=0), F("p", "unit_price", "12.40", [300, 400, 400, 430], row=0),
              F("a", "amount", "69,080.40", [500, 400, 700, 430], row=0)]
    blocks = [block(0, "5,971", [98, 398, 202, 432]), block(1, "12.40", [298, 398, 402, 432]),
              block(2, "69,080.40", [498, 398, 702, 432])]
    r = score(fields, blocks)
    v = {x["field_id"]: x for x in r["values"]}
    assert v["q"]["decision"] == "needs_review" and "line_arithmetic_mismatch" in v["q"]["reasons"]


def test_unreadable_field_with_confident_accepted_ocr_text_is_counted_as_dangerous():
    r = score([F("f1", "gross_weight", None, [900, 400, 1000, 430], status="unreadable")],
              [block(0, "2,575.87 kg", [898, 398, 1002, 432])])
    v = r["values"][0]
    assert v["status"] == "unreadable" and v["got"] == "2,575.87 kg" and v["decision"] == "accepted"
    assert r["summary"]["unreadable"] == {"n": 1, "ocr_text_found": 1, "accepted": 1}


def test_not_present_fields_are_counted_but_not_scored():
    r = score([F("f1", "iban", None, None, status="not_present")], [block(0, "Total", [100, 100, 300, 130])])
    assert r["values"] == [] and r["summary"]["not_present"] == 1


def test_text_metrics_need_line_annotations():
    lines = [{"id": "l1", "text": "Invoice No: INV-1", "bbox": [100, 100, 500, 130]}]
    with_lines = score([], [block(0, "Invoice No: INV-1", [98, 98, 502, 132])], lines)
    without = score([], [block(0, "Invoice No: INV-1", [98, 98, 502, 132])])
    assert with_lines["pages"][0]["text"] is not None and with_lines["pages"][0]["text"]["errors"] == 0
    assert without["pages"][0]["text"] is None


def test_summary_breaks_results_down():
    fields = [F("f1", "cbm", "1.68", [900, 400, 980, 430], row=0), F("f2", "invoice_number", "INV-1", [100, 100, 300, 130])]
    blocks = [block(0, "1.68", [898, 398, 982, 432]), block(1, "INV-7", [98, 98, 302, 132])]
    results = [score(fields, blocks)]
    agg = ev.aggregate(results)
    assert agg["fields"]["critical"]["exact"]["n"] == 1 and agg["fields"]["critical"]["exact"]["of"] == 2
    assert set(agg["by"]["doc_type"]) == {"packing_list"}
    assert set(agg["by"]["field"]) == {"cbm", "invoice_number"}
    assert set(agg["by"]["quality"]) == {"photo"}
    assert set(agg["by"]["language"]) == {"en"}
    assert set(agg["by"]["preprocessing"]) == {"pass A"}
    assert agg["review"]["documents_needing_review"]["of"] == 1


def test_draft_ground_truth_is_skipped_with_a_reason(tmp_path):
    r = ev.score_document(MDOC, gt([], status="draft"), response([]), TRACE)
    assert r["skipped"] == "ground truth not verified"


def test_run_record_has_everything_needed_to_reproduce():
    rec = ev.run_record(run_id="r1", split="dev", dataset={"name": "x", "version": "0.1", "documents": []},
                        gt_hash="abc", engine_version="5.3.4")
    for k in ("git_commit", "git_dirty", "thresholds", "limits", "dataset_name", "dataset_version", "manifest_sha256",
              "ground_truth_sha256", "evaluated_at", "bootstrap_seed", "tesseract", "python", "platform"):
        assert k in rec, k


def test_end_to_end_run_with_tesseract(tmp_path):
    root = tmp_path / "rw"
    ds.init_dataset(root, "e2e", "0.1")
    img = text_image([(80, 80, "PACKING LIST"), (80, 200, "CBM 15.58"), (80, 300, "CBM 1.68"), (80, 400, "CBM 13.54")],
                     size=(1200, 600), font_px=32)
    Image.fromarray(img).save(tmp_path / "pl.png")
    doc = ds.add_document(root, tmp_path / "pl.png", doc_type="packing_list", split="dev", language="en",
                          quality=["clean_scan"], dpi=200)
    gtp = root / "ground_truth" / f"{doc['doc_id']}.json"
    raw = json.loads(gtp.read_text())
    raw["annotation"] = {"status": "verified", "annotator": "t", "verified_by": "t", "verified_on": "2026-12-01"}
    raw["fields"] = [{"id": "c0", "page": 1, "name": "cbm", "row": 0, "table": "items", "status": "visible", "text": "15.58",
                      "bbox": [170, 195, 300, 240]}]
    gtp.write_text(json.dumps(raw))
    out = ev.evaluate(root, split="dev", run_id="t1")
    run = root / "runs" / "t1"
    assert (run / "predictions" / doc["doc_id"] / "response.json").exists()
    assert (run / "predictions" / doc["doc_id"] / "ocr_trace.json").exists()
    assert (run / "results" / "evaluation.json").exists() and (run / "results" / "run_record.json").exists()
    v = out["documents"][0]["values"][0]
    assert v["got"] == "15.58" and v["correct"]
    with pytest.raises(ValueError, match="already exists"):
        ev.evaluate(root, split="dev", run_id="t1")


def test_decimal_separator_is_inferred_from_the_ocr_text_only():
    assert ev.infer_separator(["5,971", "12.40", "69,080.40"]) == "."
    assert ev.infer_separator(["5.971", "12,40", "69.080,40"]) == ","
    assert ev.infer_separator(["5,971", "1,234"]) is None          # nothing unambiguous: no hint
    assert ev.infer_separator(["69,080.40", "69.080,40"]) is None  # conflicting: no hint


def test_loose_hand_drawn_box_still_finds_its_line():
    # the box is taller and wider than the printed value; its centre is inside the OCR line
    r = score([F("f1", "cbm", "15.58", [170, 195, 300, 240], row=0)], [block(0, "CBM 15.58", [82, 206, 251, 230])])
    assert r["values"][0]["got"] == "15.58"


def test_request_carries_no_language_hint_by_default():
    # Production requests (Ragab's samples) carry no hint, so OCR uses its default languages (eng+fra). The
    # annotated document language is metadata for the breakdowns; sending it would evaluate a different setup.
    doc = {"sha256": "ab" * 32, "language": "en",
           "pages": [{"page": 1, "image": "pages/x/p0001.png", "width": 10, "height": 10, "dpi": 300}]}
    assert "languages" not in ev.request_for(doc)
    assert ev.request_for(doc, language_hint=True)["languages"] == ["en"]


def test_lines_are_read_in_annotation_order_not_by_position():
    # Page turned upside down: in image pixels the first value of the line lies to the right of the second.
    # Annotators list lines in reading order; the evaluator must use that order, not the x position.
    lines = [{"id": "a", "text": "14.70", "bbox": [800, 500, 900, 530]},
             {"id": "b", "text": "132,681.43", "bbox": [100, 500, 300, 530]}]
    fields = [F("f1", "cbm", "14.70", [800, 500, 900, 530], row=0, line_id="a"),
              F("f2", "net_weight", "132,681.43", [100, 500, 300, 530], row=0, line_id="b")]
    r = score(fields, [block(0, "14.70 132,681.43", [90, 495, 910, 535])], lines)
    got = {v["name"]: v["got"] for v in r["values"]}
    assert got == {"cbm": "14.70", "net_weight": "132,681.43"}
    assert r["pages"][0]["text"]["errors"] == 0


def test_text_under_an_unreadable_line_is_neither_credited_nor_penalised():
    lines = [{"id": "a", "text": "Invoice No: INV-1", "bbox": [100, 100, 500, 130]},
             {"id": "s", "status": "unreadable", "bbox": [600, 300, 900, 360]}]
    blocks = [block(0, "Invoice No: INV-1", [98, 98, 502, 132]), block(1, "PAID 12 MAR", [598, 298, 902, 362])]
    r = score([F("f1", "invoice_number", "INV-1", [330, 100, 500, 130], line_id="a")], blocks, lines)
    t = r["pages"][0]["text"]
    assert t["errors"] == 0 and t["ref_chars"] == len("Invoice No: INV-1")


def test_page_with_only_unreadable_lines_has_no_text_metrics():
    lines = [{"id": "s", "status": "unreadable", "bbox": [600, 300, 900, 360]}]
    r = score([], [block(0, "PAID 12 MAR", [598, 298, 902, 362])], lines)
    assert r["pages"][0]["text"] is None


def test_review_context_does_not_depend_on_annotation_status():
    # The NLP side sees every OCR reading; whether an annotator could read a cell is unknown in production, so an
    # unreadable cell's OCR text is column context for its neighbours exactly as a readable cell's is.
    blocks = [block(0, "15.58", [898, 298, 982, 332]), block(1, "12.31", [898, 398, 982, 432]),
              block(2, "1354", [898, 498, 982, 532])]
    first = F("f1", "cbm", "15.58", [900, 300, 980, 330], row=0)
    third = F("f3", "cbm", "13.54", [900, 500, 980, 530], row=2)
    readable = score([first, F("f2", "cbm", "12.31", [900, 400, 980, 430], row=1), third], blocks)
    unreadable = score([first, F("f2", "cbm", None, [900, 400, 980, 430], row=1, status="unreadable"), third],
                       blocks)
    a = next(v for v in readable["values"] if v["key"] == "cbm#2")
    b = next(v for v in unreadable["values"] if v["key"] == "cbm#2")
    assert "decimals_differ_from_column" in a["reasons"]
    assert (b["decision"], b["reasons"]) == (a["decision"], a["reasons"])
