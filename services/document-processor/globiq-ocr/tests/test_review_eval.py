"""Evaluation of review decisions for critical values (fields.py / review_eval.py)."""
from globiq_ocr.evaluation.fields import category_of, summarize_fields
from globiq_ocr.evaluation.metrics import score_page
from globiq_ocr.evaluation.review_eval import decision_rates


def B(i, text, bbox, flags=(), conf=96.0):
    return {"block_id": f"b{i}", "reading_order": i, "level": "line", "text": text, "bbox": bbox, "confidence": conf,
            "quality_flags": list(flags)}


def F(name, value, idx):
    return {"name": name, "value": value, "item_index": idx, "category": category_of(name)}


def score(block_text, value, item_text, name="total_value", flags=(), conf=96.0, page_flags=()):
    its = [{"text": item_text, "box_px": [100, 100, 500, 130]}]
    pg = {"status": "text_found", "quality_flags": list(page_flags), "blocks": [B(0, block_text, [98, 98, 502, 132], flags, conf)]}
    return score_page(pg, its, fields=[F(name, value, 0)])["fields"]


def dec(f, name="total_value", scenario="convention"):
    return f["counts"][name]["decision"][scenario]


def test_correct_clean_value_is_accepted_correct():
    d = dec(score("Total: 1,234.56", "1,234.56", "Total: 1,234.56"))
    assert d["accepted_correct"] == 1 and sum(d.values()) == 1


def test_wrong_but_well_formed_value_on_a_clean_line_is_the_dangerous_case():
    d = dec(score("Total: 1,284.56", "1,234.56", "Total: 1,234.56"))
    assert d["accepted_wrong"] == 1


def test_wrong_value_on_a_flagged_line_goes_to_review():
    d = dec(score("Total: 1,284.56", "1,234.56", "Total: 1,234.56", flags=["low_confidence"]))
    assert d["needs_review_wrong"] == 1


def test_lost_decimal_point_is_rejected_when_the_money_convention_is_known():
    f = score("Total: 123456", "1,234.56", "Total: 1,234.56")
    assert dec(f)["rejected_wrong"] == 1
    assert dec(f, scenario="no_hints")["accepted_wrong"] == 1  # without the convention it is a plausible number


def test_correct_value_on_a_blurry_page_is_review_burden_not_an_error():
    d = dec(score("Total: 1,234.56", "1,234.56", "Total: 1,234.56", page_flags=["blurry"]))
    assert d["needs_review_correct"] == 1


def test_value_without_a_covering_line_is_missing():
    its = [{"text": "Total: 1,234.56", "box_px": [100, 100, 500, 130]}]
    pg = {"status": "text_found", "quality_flags": [], "blocks": [B(0, "Seller", [100, 900, 300, 930])]}
    f = score_page(pg, its, fields=[F("total_value", "1,234.56", 0)])["fields"]
    assert dec(f)["missing"] == 1


def test_wrong_accepted_values_are_listed_with_their_decision():
    f = score("Total: 1,284.56", "1,234.56", "Total: 1,234.56")
    e = f["errors"][0]
    assert e["decision"] == "accepted" and e["got"] == "1,284.56"


def test_table_cell_exact_block_is_counted():
    its = [{"text": "51.41", "box_px": [100, 100, 160, 120]}, {"text": "PCS", "box_px": [20, 100, 60, 120]}]
    pg = {"status": "text_found", "quality_flags": [],
          "blocks": [B(0, "PCS", [19, 99, 61, 121]), B(1, "51.41", [99, 99, 161, 121])]}
    f = score_page(pg, its, fields=[F("unit_price#0", "51.41", 0)])["fields"]
    assert f["table_cells"] == {"n": 1, "exact_block": 1}
    pg["blocks"] = [B(0, "PCS 51.41", [19, 99, 161, 121])]
    f = score_page(pg, its, fields=[F("unit_price#0", "51.41", 0)])["fields"]
    assert f["table_cells"] == {"n": 1, "exact_block": 0}


def test_summary_rates_and_intervals():
    counts = {"accepted_correct": 90, "accepted_wrong": 1, "needs_review_correct": 5, "needs_review_wrong": 3,
              "rejected_correct": 0, "rejected_wrong": 1, "missing": 2}
    r = decision_rates(counts)
    assert r["wrong"] == 5
    assert r["warning_recall"]["n"] == 4 and r["warning_recall"]["of"] == 5
    assert r["warning_precision"]["n"] == 4 and r["warning_precision"]["of"] == 9
    assert r["accepted_accuracy"]["n"] == 90 and r["accepted_accuracy"]["of"] == 91
    assert r["auto_accept_rate"]["n"] == 91 and r["auto_accept_rate"]["of"] == 102
    lo, hi = r["warning_recall"]["ci95"]
    assert 0.0 < lo < 0.8 < hi <= 1.0


def test_summarize_fields_aggregates_critical_decisions():
    f1 = score("Total: 1,234.56", "1,234.56", "Total: 1,234.56")
    f2 = score("Total: 1,284.56", "1,234.56", "Total: 1,234.56", flags=["low_confidence"])
    s = summarize_fields([f1, f2])
    d = s["critical"]["decision"]["convention"]
    assert d["counts"]["accepted_correct"] == 1 and d["counts"]["needs_review_wrong"] == 1
    assert d["warning_recall"]["rate"] == 1.0
    assert s["by_field"]["total_value"]["decision"]["convention"]["counts"]["accepted_correct"] == 1


def test_same_value_in_another_format_is_counted_apart_from_a_wrong_value():
    # '8911 46 92' for printed '8911.46.92': a different transcription of the same HS code
    f = score("HS: 8911 46 92", "8911.46.92", "HS: 8911.46.92", name="hs_code#0")
    d = dec(f, name="hs_code#0")
    assert d["accepted_equivalent"] == 1 and d["accepted_wrong"] == 0
    r = decision_rates(d)
    assert r["wrong"] == 0 and r["wrong_transcriptions"] == 1
    assert r["accepted_accuracy"]["n"] == 1 and r["accepted_exact"]["n"] == 0


def test_lost_decimal_point_in_a_measure_is_a_wrong_value_not_a_format_difference():
    f = score("CBM: 2180", "21.80", "CBM: 21.80", name="cbm")
    d = dec(f, name="cbm")
    # v0.8 accepted it (accepted_wrong); v0.9 sends an integer measure with no known convention to review
    assert d["needs_review_wrong"] == 1 and d["accepted_wrong"] == 0
    assert d["accepted_equivalent"] == 0 and d["needs_review_equivalent"] == 0


def _page_with(values, refs, name="cbm"):
    its, blocks, fields = [], [], []
    for k, (v, r) in enumerate(zip(values, refs)):
        y = 100 + 60 * k
        its.append({"text": r, "box_px": [100, y, 300, y + 30]})
        blocks.append(B(k, v, [98, y - 2, 302, y + 32]))
        fields.append(F(f"{name}#{k}", r, k))
    return score_page({"status": "text_found", "quality_flags": [], "blocks": blocks}, its, fields=fields)["fields"]


def test_column_context_catches_a_lost_decimal_point_among_its_neighbours():
    # v0.9 regression: '1.68' read '168' in a column of two-decimal volumes
    f = _page_with(["15.58", "168", "13.54"], ["15.58", "1.68", "13.54"])
    assert dec(f, name="cbm#1")["needs_review_wrong"] == 1
    assert dec(f, name="cbm#0")["accepted_correct"] == 1 and dec(f, name="cbm#2")["accepted_correct"] == 1
    assert next(e for e in f["errors"] if e["name"] == "cbm#1")["decision"] == "needs_review"


def test_quantity_column_decisions_do_not_use_decimal_context():
    f = _page_with(["7,920", "100", "25"], ["7,520", "100", "25"], name="quantity")
    assert dec(f, name="quantity#0")["accepted_wrong"] == 1   # a 5 read as 9: not a precision problem


def test_review_inputs_are_recorded_only_on_request():
    from globiq_ocr.evaluation import review_eval as rv
    assert "review_inputs" not in _page_with(["15.58", "168"], ["15.58", "1.68"])
    rv.RECORD_INPUTS = True
    try:
        f = _page_with(["15.58", "168", "13.54"], ["15.58", "1.68", "13.54"])
    finally:
        rv.RECORD_INPUTS = False
    rec = next(x for x in f["review_inputs"] if x["name"] == "cbm#1")
    assert rec["column"] == ["15.58", "13.54"] and rec["got"] == "168" and rec["wrong"]


def _invoice_line(q, p, a, refs=("5,571", "12.40", "69,080.40")):
    its, blocks, fields = [], [], []
    for k, (name, v, r) in enumerate(zip(("quantity#0", "unit_price#0", "amount#0"), (q, p, a), refs)):
        x = 100 + 300 * k
        its.append({"text": r, "box_px": [x, 100, x + 200, 130]})
        blocks.append(B(k, v, [x - 2, 98, x + 202, 132]))
        fields.append(F(name, r, k))
    return score_page({"status": "text_found", "quality_flags": [], "blocks": blocks}, its, fields=fields)["fields"]


def test_line_arithmetic_catches_a_misread_quantity():
    # v0.9 regression: '5,571' read '5,971' with confidence 95-96 was auto-accepted in v0.8
    f = _invoice_line("5,971", "12.40", "69,080.40")
    assert dec(f, name="quantity#0")["needs_review_wrong"] == 1
    assert dec(f, name="unit_price#0")["needs_review_correct"] == 1   # the price of catching it: the line goes to review
    assert dec(f, name="amount#0")["needs_review_correct"] == 1


def test_consistent_line_stays_accepted():
    f = _invoice_line("5,571", "12.40", "69,080.40")
    assert all(dec(f, name=n)["accepted_correct"] == 1 for n in ("quantity#0", "unit_price#0", "amount#0"))


def test_total_is_not_checked_when_a_line_amount_is_hidden():
    # v0.9 Stage 2 finding: an amount under a stamp (not visible) made the visible amounts look complete
    its = [{"text": "100.00", "box_px": [100, 100, 300, 130]},
           {"text": "200.00", "box_px": [100, 200, 300, 230], "occluded": True},
           {"text": "300.00", "box_px": [100, 300, 300, 330]}]
    blocks = [B(0, "100.00", [98, 98, 302, 132]), B(2, "300.00", [98, 298, 302, 332])]
    fields = [F("amount#0", "100.00", 0), F("amount#1", "200.00", 1), F("total_value", "300.00", 2)]
    f = score_page({"status": "text_found", "quality_flags": [], "blocks": blocks}, its, fields=fields)["fields"]
    assert dec(f, name="total_value")["accepted_correct"] == 1


def test_review_reasons_are_counted_for_wrong_and_correct_values():
    # v0.9 Stage 3: the report shows which rule sends which values to review
    f1 = score("Total: 1,234.56", "1,234.56", "Total: 1,234.56", page_flags=["blurry"])            # correct, page only
    f2 = score("Total: 1,284.56", "1,234.56", "Total: 1,234.56", flags=["low_confidence"], conf=60)  # wrong, two reasons
    s = summarize_fields([f1, f2])
    r = s["critical"]["decision_reasons"]["convention"]
    assert r["page_blurry"] == {"wrong": 0, "correct": 1, "only_wrong": 0, "only_correct": 1}
    assert r["line_low_confidence"] == {"wrong": 1, "correct": 0, "only_wrong": 0, "only_correct": 0}
    assert r["confidence_below_threshold"]["wrong"] == 1
