"""v1.0: critical error classification (realworld.errors) and error records."""
import pytest

from globiq_ocr.realworld.errors import CATEGORIES, classify, error_records


def V(gt, got, name="amount", vtype="amount", decision="accepted", reasons=(), **kw):
    v = {"doc_id": "r_x", "page": 1, "field_id": "f1", "name": name, "category": "amount", "critical": True,
         "status": "visible", "gt": gt, "got": got, "correct": got == gt, "equivalent": False, "decision": decision,
         "reasons": list(reasons), "validation_status": "valid", "confidence": 95.0, "ocr_pass": "A",
         "quality": ["photo"], "preprocessing": "pass A", "located_by": "nearest_substring", "blocks_on_value": 1,
         "other_values_in_block": 0, "lines_in_block": None, "line_box_iou": None, "validator_type": vtype}
    v.update(kw)
    return v


@pytest.mark.parametrize("gt,got,expected", [
    ("1.68", "168", "missing_decimal_point"),
    ("6,569.84", "6,969.84", "incorrect_digit"),
    ("INV-0042", "INV-OO42", "confused_characters"),
    ("SL781883", "SL78183", "missing_characters"),
    ("12.40", "12.405", "extra_characters"),
    ("8911.46.92", "8911 46 92", "separator_changed"),
    ("INV - 42", "INV-42", "whitespace"),
    ("$1,234.56", "€1,234.56", "incorrect_currency"),
])
def test_character_level_categories(gt, got, expected):
    vtype = "identifier" if gt[0].isalpha() else "hs_code" if gt.count(".") == 2 else "amount"
    assert expected in classify(V(gt, got, vtype=vtype))


def test_hs_code_dots_are_not_decimal_points():
    assert classify(V("8911.46.92", "89114692", name="hs_code", vtype="hs_code")) == ["separator_changed"]
    assert classify(V("1.68", "168", name="cbm", vtype="measure")) == ["missing_decimal_point"]


def test_wrong_date_is_also_an_incorrect_date():
    assert {"incorrect_date", "incorrect_digit"} <= set(classify(V("25 Jul 2026", "26 Jul 2026", name="invoice_date",
                                                                   vtype="date")))


def test_missing_short_number_is_its_own_category():
    assert classify(V("26", None, name="quantity", vtype="measure")) == ["missing_short_numeric"]
    assert classify(V("INV-2026-0042", None, name="invoice_number", vtype="identifier")) == ["missing_value"]


def test_layout_categories():
    assert "merged_cells" in classify(V("1.68", "1.68 4", other_values_in_block=1))
    assert "fragmented" in classify(V("INV-2026-0042", "INV-2026", blocks_on_value=2))
    assert "incorrect_bbox" in classify(V("1.68", "1.6", line_box_iou=0.2))


def test_every_category_is_documented():
    assert {"missing_decimal_point", "incorrect_digit", "confused_characters", "missing_characters",
            "extra_characters", "incorrect_currency", "incorrect_date", "merged_cells", "fragmented",
            "missing_short_numeric", "incorrect_bbox", "missing_value", "whitespace", "separator_changed"} <= set(CATEGORIES)


def test_error_records_keep_the_full_context_and_detection_flags():
    vals = [V("1.68", "168", name="cbm", vtype="measure", decision="needs_review",
              reasons=["decimals_differ_from_column"]),
            V("6,569.84", "6,969.84"),                                                       # silent
            V("7,520", "7,920", name="quantity", vtype="measure", decision="needs_review", reasons=["page_blurry"]),
            V("1.00", "1.00")]                                                               # correct: no record
    recs = error_records(vals)
    assert len(recs) == 3
    a, b, c = recs
    assert (a["validation_detected"], a["sent_to_review"]) == (True, True)
    assert (b["validation_detected"], b["sent_to_review"], b["silent"]) == (False, False, True)
    assert (c["validation_detected"], c["sent_to_review"]) == (False, True)   # caught by OCR evidence, not validation
    for k in ("gt", "got", "field", "field_type", "doc_id", "page", "confidence", "ocr_pass", "categories", "reasons"):
        assert k in a


def test_unreadable_value_accepted_from_ocr_is_recorded():
    v = V(None, "2,575.87", name="gross_weight", vtype="measure", status="unreadable", correct=None)
    recs = error_records([v])
    assert recs[0]["categories"] == ["text_where_annotator_could_not_read"] and recs[0]["silent"]


def test_parts_in_the_wrong_order_are_broken_reading_order():
    cats = classify(V("MSCU 1234567", "1234567 MSCU", name="container_number", vtype="container"))
    assert cats[0] == "broken_reading_order" and "incorrect_digit" not in cats
