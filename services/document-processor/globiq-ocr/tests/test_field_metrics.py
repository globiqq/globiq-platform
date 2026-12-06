"""Field-level transcription and warning metrics. A financial value counts as right only if it is identical."""
from globiq_ocr.evaluation.fields import (category_of, field_refs_for_document, score_field_value,
                                          summarize_fields)
from globiq_ocr.evaluation.metrics import score_page


def B(i, text, bbox, flags=()):
    return {"block_id": f"b{i}", "reading_order": i, "level": "line", "text": text, "bbox": bbox, "confidence": 90.0,
            "quality_flags": list(flags)}


def page(*blocks):
    return {"status": "text_found", "quality_flags": [], "blocks": list(blocks)}


def F(name, value, idx):
    return {"name": name, "value": value, "item_index": idx, "category": category_of(name)}


def test_categories_come_from_the_field_dictionary():
    assert category_of("invoice_number") == "identifier" and category_of("iban") == "identifier"
    assert category_of("total_value") == "amount" and category_of("unit_price#3") == "amount"
    assert category_of("quantity#0") == "quantity" and category_of("gross_weight") == "quantity"
    assert category_of("shipped_on_board_date") == "date" and category_of("currency") == "currency"
    assert category_of("item_code#1") == "identifier" and category_of("amount#2") == "amount"
    assert category_of("vessel") == "other"


def one(text, value, block_text, flags=(), extra_items=()):
    its = [{"text": text, "box_px": [100, 100, 500, 130]}, *extra_items]
    r = score_page(page(B(0, block_text, [98, 98, 502, 132], flags)), its, fields=[F("f", value, 0)])
    return r["fields"]


def test_exact_value_is_correct():
    f = one("Invoice No: INV-2026-1717", "INV-2026-1717", "Invoice No: INV-2026-1717")
    assert f["counts"]["f"]["correct"] == 1 and f["counts"]["f"]["n"] == 1


def test_o_for_zero_in_iban_is_incorrect_and_unflagged_is_a_false_negative():
    f = one("IBAN: GB09QLPP21218148541625", "GB09QLPP21218148541625", "IBAN: GBO9QLPP21218148541625")
    c = f["counts"]["f"]
    assert c["incorrect"] == 1 and c["warn"] == {"tp": 0, "fp": 0, "fn": 1, "tn": 0}
    assert f["errors"][0]["got"] == "GBO9QLPP21218148541625" and f["errors"][0]["flagged"] is False


def test_flagged_wrong_value_is_a_true_positive():
    c = one("Total: 18.19", "18.19", "Total: 1819", flags=["low_confidence"])["counts"]["f"]
    assert c["incorrect"] == 1 and c["warn"]["tp"] == 1


def test_wrong_currency_symbol_is_incorrect():
    assert one("Total: $1,200.00", "$1,200.00", "Total: €1,200.00")["counts"]["f"]["incorrect"] == 1


def test_space_inside_amount_is_incorrect_but_tagged_whitespace_only():
    f = one("TOTAL DUE: EUR 608,422.56", "EUR 608,422.56", "TOTAL DUE: EUR 608, 422.56")
    assert f["counts"]["f"]["incorrect"] == 1 and f["counts"]["f"]["whitespace_only"] == 1


def test_appended_digit_is_incorrect():
    assert one("Invoice: INV-1", "INV-1", "Invoice: INV-12")["counts"]["f"]["incorrect"] == 1


def test_value_judged_by_its_own_position_not_by_a_lookalike_elsewhere_on_the_line():
    # the block reads "INV-1 P0-2": the first value is right, the second is wrong (zero read for the letter O)
    its = [{"text": "INV-1", "box_px": [100, 100, 200, 130]}, {"text": "PO-2", "box_px": [220, 100, 320, 130]}]
    r = score_page(page(B(0, "INV-1 P0-2", [98, 98, 322, 132])), its, fields=[F("a", "INV-1", 0), F("b", "PO-2", 1)])
    assert r["fields"]["counts"]["a"]["correct"] == 1 and r["fields"]["counts"]["b"]["incorrect"] == 1


def test_missing_field_stays_in_the_denominator():
    its = [{"text": "Qty", "box_px": [600, 200, 660, 230]}, {"text": "1,040", "box_px": [600, 250, 700, 280]}]
    r = score_page(page(B(0, "Qty", [600, 200, 660, 230])), its, fields=[F("quantity#0", "1,040", 1)])
    s = summarize_fields([r["fields"]])
    q = s["by_category"]["quantity"]
    assert q["n"] == 1 and q["missing"] == 1 and q["correct"] == 0
    assert q["exact_match"] == {"n": 0, "of": 1, "rate": 0.0} and q["precision"]["rate"] is None


def test_occluded_field_is_counted_as_not_visible():
    its = [{"text": "Total: 5.00", "box_px": [100, 100, 300, 130], "occluded": True}]
    r = score_page(page(B(0, "Total: 5.0#", [100, 100, 300, 130])), its, fields=[F("total_value", "5.00", 0)])
    s = summarize_fields([r["fields"]])["by_category"]["amount"]
    assert s["n"] == 1 and s["not_visible"] == 1 and s["exact_match"]["of"] == 1 and s["exact_match_visible"]["of"] == 0


def test_summary_rates_by_hand():
    pages = []
    for block_text in ("A: 1.00", "A: 1.00", "A: 7.00", "A: 1.00"):
        its = [{"text": "A: 1.00", "box_px": [0, 0, 100, 10]}]
        flags = ["low_confidence"] if block_text == "A: 7.00" else []
        pages.append(score_page(page(B(0, block_text, [0, 0, 100, 10], flags)), its,
                                fields=[F("total_value", "1.00", 0)])["fields"])
    s = summarize_fields(pages)["by_category"]["amount"]
    assert (s["correct"], s["incorrect"], s["missing"]) == (3, 1, 0)
    assert s["exact_match"]["rate"] == 0.75 and s["precision"]["rate"] == 0.75 and s["recall"]["rate"] == 0.75
    assert s["warn"]["recall"]["rate"] == 1.0 and s["warn"]["precision"]["rate"] == 1.0


def test_score_field_value_extends_to_token_edges():
    assert score_field_value("Invoice: INV-1", "Invoice: INV-1", 9, 14) == ("correct", "INV-1")
    assert score_field_value("Invoice: INV-1", "Invoice: INV-12", 9, 14) == ("incorrect", "INV-12")
    assert score_field_value("a 23,552.08", "a 23,552.08 25", 2, 11) == ("correct", "23,552.08")


def test_field_refs_map_values_to_printed_items():
    base = {"items": [[{"text": "B/L No: MAEU1", "box_px": [10, 10, 200, 30]},
                       {"text": "Hapag-Lloyd", "box_px": [10, 40, 200, 60]}]],
            "fields": {"bl_number": {"raw_text": "MAEU1", "page": 0, "box_px": [100, 10, 200, 30]},
                       "carrier": {"raw_text": "Hapag-Lloyd", "page": 0, "box_px": [10, 40, 200, 60]},
                       "iban": {"raw_text": None, "page": None, "box_px": None}}}
    refs, unmapped = field_refs_for_document(base)
    assert unmapped == 0
    assert refs[1] == [{"name": "bl_number", "value": "MAEU1", "item_index": 0, "category": "identifier"},
                       {"name": "carrier", "value": "Hapag-Lloyd", "item_index": 1, "category": "other"}]


def test_critical_character_error_rate_by_hand():
    pages = []
    cases = [("A: GB09", "GB09", "A: GBO9", ()),     # 1 edit over 4 characters
             ("A: 18.19", "18.19", "A: 1819", ()),  # 1 edit over 5
             ("A: 7.00", "7.00", "A: 7.00", ())]    # 0 over 4
    for printed, value, read, flags in cases:
        its = [{"text": printed, "box_px": [0, 0, 100, 10]}]
        pages.append(score_page(page(B(0, read, [0, 0, 100, 10], flags)), its,
                                fields=[F("total_value", value, 0)])["fields"])
    its = [{"text": "Qty", "box_px": [0, 0, 50, 10]}, {"text": "42", "box_px": [0, 40, 50, 50]}]
    pages.append(score_page(page(B(0, "Qty", [0, 0, 50, 10])), its, fields=[F("total_value", "42", 1)])["fields"])
    its = [{"text": "A: 5.00", "box_px": [0, 0, 100, 10], "occluded": True}]
    pages.append(score_page(page(B(0, "A: 5.0#", [0, 0, 100, 10])), its, fields=[F("total_value", "5.00", 0)])["fields"])
    s = summarize_fields(pages)["by_category"]["amount"]
    # missing "42" counts as 2 deletions; the occluded value is excluded from the character rate
    assert s["cer"] == {"edits": 4, "ref_len": 15, "rate": round(4 / 15, 4)}
