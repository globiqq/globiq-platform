"""Scoring the field validator on OCR output: every critical value gets exactly one outcome per scenario."""
from globiq_ocr.evaluation.fields import category_of, summarize_fields
from globiq_ocr.evaluation.metrics import score_page
from globiq_ocr.evaluation.validation_eval import SCENARIOS, VALIDATOR_TYPE, outcome


def test_every_critical_field_name_has_a_validator_type():
    from globiq_ocr.evaluation.trade_fields import FIELDS
    critical = [n for n in list(FIELDS) + ["item_code", "amount"] if category_of(n) != "other"]
    assert critical and all(n in VALIDATOR_TYPE for n in critical)
    assert set(SCENARIOS) == {"no_hints", "convention"}


def o(name, ref, got, flagged=False):
    return outcome(name, ref, got, flagged)


def test_outcomes_by_hand():
    assert o("invoice_number", "INV-1", "INV-1") == {"no_hints": "accepted_correct", "convention": "accepted_correct"}
    assert o("iban", "GB09QLPP21218148541625", "GBO9QLPP21218148541625")["no_hints"] == "fixed"
    assert o("shipped_on_board_date", "25 Jul 2026", "25 jul 2026")["no_hints"] == "format_equivalent"
    # decimal point lost: undetectable without the convention, caught with it
    r = o("unit_price", "51.41", "5141")
    assert r == {"no_hints": "silent_error", "convention": "caught"}
    # separator repaired but a digit is also wrong: the correction is wrong
    assert o("unit_price", "1,234.56", "1.284.56")["no_hints"] == "wrong_correction"
    assert o("currency", "USD", "USO")["no_hints"] == "caught"
    assert o("unit_price", "1,234.56", None) == {"no_hints": "missing", "convention": "missing"}
    # a reference value the validator itself rejects is a false rejection, whatever the OCR read
    assert o("shipped_on_board_date", "05/07/2026", "05/07/2026")["no_hints"] == "false_rejection"


def B(i, text, bbox, flags=()):
    return {"block_id": f"b{i}", "reading_order": i, "level": "line", "text": text, "bbox": bbox, "confidence": 90.0,
            "quality_flags": list(flags)}


def F(name, value, idx):
    return {"name": name, "value": value, "item_index": idx, "category": category_of(name)}


def test_summary_counts_and_rates_by_hand():
    pages = []
    cases = [("Price: 51.41", "51.41", "Price: 5141", False),        # silent (no hints) / caught (convention)
             ("Price: 7.00", "7.00", "Price: 7.00", False),          # accepted correct
             ("Price: 2,500.00", "2,500.00", "Price: 2.500.00", False)]  # fixed: repair on an unflagged line
    for printed, value, read, flag in cases:
        its = [{"text": printed, "box_px": [0, 0, 200, 20]}]
        page = {"status": "text_found", "quality_flags": [],
                "blocks": [B(0, read, [0, 0, 200, 20], ["low_confidence"] if flag else [])]}
        pages.append(score_page(page, its, fields=[F("unit_price", value, 0)])["fields"])
    its = [{"text": "Qty", "box_px": [0, 0, 50, 20]}, {"text": "9.99", "box_px": [0, 40, 50, 60]}]
    page = {"status": "text_found", "quality_flags": [], "blocks": [B(0, "Qty", [0, 0, 50, 20])]}
    pages.append(score_page(page, its, fields=[F("unit_price", "9.99", 1)])["fields"])  # missing
    s = summarize_fields(pages)["critical"]["validation"]
    nh, cv = s["no_hints"], s["convention"]
    assert (nh["accepted_correct"], nh["fixed"], nh["silent_error"], nh["missing"]) == (1, 1, 1, 1)
    assert nh["accuracy"] == {"n": 2, "of": 4, "rate": 0.5}               # raw exact match is 1 / 4
    assert nh["silent_wrong"] == {"n": 1, "of": 3, "rate": 0.3333}        # of 3 accepted values
    assert nh["undetected_errors"] == {"n": 1, "of": 2, "rate": 0.5}      # 2 wrong values, 1 neither flagged nor caught
    assert (cv["caught"], cv["silent_error"]) == (1, 0)
    assert cv["accuracy"]["n"] == 2 and cv["review"] == {"n": 1, "of": 3, "rate": 0.3333}
    assert cv["undetected_errors"] == {"n": 0, "of": 2, "rate": 0.0}
