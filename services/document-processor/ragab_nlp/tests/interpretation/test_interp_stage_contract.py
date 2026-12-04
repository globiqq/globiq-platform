"""Stage 05 Interpretation: the stage contract, tested on HAND-BUILT Extraction records (synthetic; no Reading, no ML).

They check every interpretation status, that Extraction states are preserved and never promoted, that raw values and evidence are copied unchanged, that the input is not
modified, that the output is deterministic, and that out-of-scope fields pass through. They say nothing about extraction quality.

Run (from the project root):
    python -m pytest ragab_nlp/tests/interpretation/test_interp_stage_contract.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "interpretation"))
import interpretation_stage as I  # noqa: E402

RULES = I.load_rules()


def ev(n, quote="x"):
    return {"document_id": "doc_t", "document_version": None, "page_number": 1, "block_orders": [n], "quote": quote, "bbox": [1.0, 2.0, 3.0, 4.0], "location_precision": "block"}


def fld(fid, raw, state="extracted", n=1, **kw):
    return {"field_id": fid, "level": "header", "raw_value": raw, "state": state, "evidence": ([ev(n, str(raw))] if state in ("extracted", "ambiguous") and raw is not None else []), **kw}


def cell(col, raw, state="extracted", n=10, **kw):
    return {"column": col, "column_label": col, "field_id": None, "raw_value": raw, "state": state, "note": None, "evidence": ev(n, str(raw)) if raw is not None else None, **kw}


def extraction(header=(), rows=(), status="extracted", doc_type="invoice", reason="ok"):
    return {"stage": "extraction", "version": "0.1", "status": status, "reason": reason, "document_id": "doc_t", "source": {"local_file": "t.pdf"}, "config_version": "0.4.1",
            "document_identity": {"document_type": doc_type, "type_source": "auto_detected", "type_status": "detected"},
            "header_fields": {f["field_id"]: f for f in header},
            "items": ([{"table_ids": ["p1_t1"], "column_ids": [c["column"] for c in rows[0]], "rows": [
                {"row_id": f"p1_t1_r{i + 1}", "page_number": 1, "table_id": "p1_t1", "kind": "row", "alignment": "resolved", "cells": r} for i, r in enumerate(rows)]}] if rows else []),
            "candidates": [], "unmapped_candidates": [], "coverage": {}, "notes": []}


def rec(res, fid):
    return res["header_fields"][fid]


# ================================================================================================ every status, with rule id and version
def test_every_interpretation_status_is_produced_by_the_expected_rule():
    ext = extraction([
        fld("total_value", "1 234,50 €", n=1), fld("currency", "€", state="ambiguous", n=1),                       # interpreted / ambiguous (bare symbol)
        fld("subtotal", None, state="not_present"), fld("incoterms", None, state="not_present"),                  # not_present
        fld("dates_by_role.date", "31/04/2025", n=2),                                                             # invalid
        fld("dates_by_role.order_date", "02/12/2025", n=3),                                                       # ambiguous
        fld("tax_rate", "250 %", n=4),                                                                            # invalid (percent > 100)
        fld("total_weight", "12 lbs", n=5),                                                                       # unsupported unit
        fld("net_weight", "5 kg", n=6),                                                                           # unsupported (no rule for net weight)
        fld("freight_charge", None, state="not_applicable"),                                                      # not_applicable (propagated)
        fld("declared_value", "1 000 €", state="strange_state"),                                                  # unexpected extraction state
        fld("total_after_tax", None, state="not_processed_failed"),                                               # not_processed
        fld("supplier_name", "Acme Ltd", n=7),                                                                    # passed_through
    ])
    r = I.interpret(ext, RULES)
    expect = {"total_value": ("interpreted", "INT-A1"), "currency": ("ambiguous", "INT-C3"), "subtotal": ("not_present", "INT-S1"), "incoterms": ("not_present", "INT-S1"),
              "dates_by_role.date": ("invalid", "INT-D4"), "dates_by_role.order_date": ("ambiguous", "INT-D3"), "tax_rate": ("invalid", "INT-P2"),
              "total_weight": ("unsupported", "INT-W5"), "net_weight": ("unsupported", "INT-W6"), "freight_charge": ("not_applicable", "INT-S1"),
              "declared_value": ("unsupported", "INT-S1"), "total_after_tax": ("not_processed", "INT-S1"), "supplier_name": ("passed_through", "INT-X1")}
    for fid, (status, rule) in expect.items():
        x = rec(r, fid)
        assert x["interpretation_status"] == status and x["rule_id"] == rule, (fid, x["interpretation_status"], x["rule_id"])
        assert x["rule_version"] == "interp-0.1.0"
    assert {x["interpretation_status"] for x in r["header_fields"].values()} == set(I.STATUSES)           # all eight statuses are exercised


def test_interpreted_amounts_carry_value_type_currency_block_rule_and_evidence():
    x = rec(I.interpret(extraction([fld("total_value", "2 498,12 €", n=28)]), RULES), "total_value")
    assert x["interpreted_value"] == "2498.12" and x["interpreted_type"] == "decimal" and x["raw_value"] == "2 498,12 €" and x["extraction_state"] == "extracted"
    assert x["currency"]["status"] == "ambiguous" and x["currency"]["code"] is None and x["currency"]["symbol"] == "€"          # Q4: no code from a symbol
    assert x["evidence"][0]["block_orders"] == [28] and x["evidence"][0]["quote"] == "2 498,12 €"


# ================================================================================================ safety properties
def test_raw_values_extraction_states_and_evidence_are_copied_unchanged():
    ext = extraction([fld("total_value", "£720.60", n=31), fld("subtotal", "£665.68", n=27), fld("po_number", "PO-2015-140148", n=13)],
                     rows=[[cell("col_quantity", "44", n=40), cell("col_unit_price", "£7.27", n=41), cell("col_description", "Teatime Chocolate Biscuits", n=42)]])
    r = I.interpret(ext, RULES)
    for fid, f in ext["header_fields"].items():
        x = rec(r, fid)
        assert x["raw_value"] == f["raw_value"] and x["extraction_state"] == f["state"] and x["evidence"] == f["evidence"]
    for c_in, c_out in zip(ext["items"][0]["rows"][0]["cells"], r["items"][0]["rows"][0]["cells"]):
        assert c_out["raw_value"] == c_in["raw_value"] and c_out["extraction_state"] == c_in["state"] and c_out["evidence"] == c_in["evidence"]


def test_the_extraction_input_is_never_modified():
    ext = extraction([fld("total_value", "1,234 €"), fld("currency", "€", state="ambiguous")], rows=[[cell("col_quantity", "1")]])
    before = copy.deepcopy(ext)
    r = I.interpret(ext, RULES)
    assert ext == before
    r["header_fields"]["total_value"]["evidence"][0]["quote"] = "tampered"       # the output holds copies, not references into the input
    assert ext == before


def test_interpretation_is_deterministic_and_idempotent():
    ext = extraction([fld("total_value", "2 498,12 €"), fld("dates_by_role.date", "09.08.2024"), fld("total_weight", "12,14 kg")], rows=[[cell("col_amount", "8,27 €")]])
    a, b = I.interpret(ext, RULES), I.interpret(copy.deepcopy(ext), RULES)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    assert not any("time" in k or "processed_at" in k for k in a)                  # no timestamp: identical input gives identical output


def test_an_ambiguous_extraction_is_never_promoted_and_keeps_its_alternatives():
    ext = extraction([fld("supplier_name", None, state="ambiguous", alternatives=["Delta Components SPRL"]), fld("total_value", None, state="ambiguous", alternatives=["12,00 €", "120,0 €"])],
                     rows=[[cell("col_description", None, state="ambiguous", alternatives=["A", "A\nB"]), cell("col_quantity", "5")]])
    r = I.interpret(ext, RULES)
    for x in (rec(r, "supplier_name"), rec(r, "total_value"), r["items"][0]["rows"][0]["cells"][0]):
        assert x["interpretation_status"] == "ambiguous" and x["interpreted_value"] is None and x["rule_id"] == "INT-S1" and x["raw_value"] is None
    assert rec(r, "total_value")["alternatives"] == ["12,00 €", "120,0 €"] and r["items"][0]["rows"][0]["cells"][0]["alternatives"] == ["A", "A\nB"]
    assert r["items"][0]["rows"][0]["cells"][1]["interpretation_status"] == "interpreted"          # the unambiguous cell of the same row is still interpreted


def test_a_missing_value_is_never_zero_and_a_printed_dash_stays_empty():
    ext = extraction([fld("freight_charge", None, state="not_present", basis="no configured heading found")],
                     rows=[[cell("col_discount", "–", state="not_present", note="a printed dash: an empty cell, not a stated zero")]])
    r = I.interpret(ext, RULES)
    for x in (rec(r, "freight_charge"), r["items"][0]["rows"][0]["cells"][0]):
        assert x["interpretation_status"] == "not_present" and x["interpreted_value"] is None and x["interpreted_value"] != "0"


def test_a_bare_symbol_never_becomes_a_code_and_a_document_code_is_not_propagated():
    ext = extraction([fld("currency", "EUR", n=5), fld("total_value", "56,52 €", n=6), fld("subtotal", "50,00 EUR", n=7)])
    r = I.interpret(ext, RULES)
    assert rec(r, "currency")["interpretation_status"] == "interpreted" and rec(r, "currency")["interpreted_value"] == "EUR" and rec(r, "currency")["interpreted_type"] == "currency_code"
    assert rec(r, "total_value")["currency"]["status"] == "ambiguous" and rec(r, "total_value")["currency"]["code"] is None          # INT-C4: no propagation
    assert rec(r, "subtotal")["currency"]["status"] == "interpreted" and rec(r, "subtotal")["currency"]["code"] == "EUR" and rec(r, "subtotal")["currency"]["rule_id"] == "INT-C1"
    assert r["context"]["document_currency_code"] == "EUR" and "NOT applied" in r["context"]["document_currency_code_note"]


def test_the_euro_pound_and_dollar_symbols_all_stay_ambiguous():
    for sym in ("€", "$", "£"):
        assert rec(I.interpret(extraction([fld("currency", sym, state="ambiguous")]), RULES), "currency")["interpretation_status"] == "ambiguous"
        assert rec(I.interpret(extraction([fld("total_value", f"10,00 {sym}")]), RULES), "total_value")["currency"]["code"] is None


# ================================================================================================ context from the same document
def test_an_ambiguous_number_is_resolved_only_by_the_other_amounts_of_the_same_document():
    alone = rec(I.interpret(extraction([fld("total_value", "1,234 €")]), RULES), "total_value")
    assert alone["interpretation_status"] == "ambiguous" and alone["interpreted_value"] is None and alone["alternatives"] == ["1.234", "1234"]
    with_ctx = I.interpret(extraction([fld("total_value", "1,234 €"), fld("freight_charge", "56,52 €")]), RULES)
    x = rec(with_ctx, "total_value")
    assert x["interpretation_status"] == "interpreted" and x["interpreted_value"] == "1.234" and x["rule_id"] == "INT-A2" and x["assumptions"]
    assert with_ctx["context"]["decimal_mark_from_unambiguous_amounts"] == ","
    conflict = I.interpret(extraction([fld("total_value", "1,234 €"), fld("freight_charge", "56,52 €"), fld("subtotal", "£1.13")]), RULES)
    assert rec(conflict, "total_value")["interpretation_status"] == "ambiguous"


def test_a_date_is_resolved_only_by_another_date_of_the_same_shape_in_the_same_document():
    r = I.interpret(extraction([fld("dates_by_role.date", "05/09/2015"), fld("dates_by_role.delivery_or_pickup_date", "05/28/2015")]), RULES)
    assert rec(r, "dates_by_role.date")["interpreted_value"] == "2015-05-09" and rec(r, "dates_by_role.date")["rule_id"] == "INT-D2"
    assert rec(r, "dates_by_role.delivery_or_pickup_date")["rule_id"] == "INT-D1"
    alone = rec(I.interpret(extraction([fld("dates_by_role.date", "05/09/2015")]), RULES), "dates_by_role.date")
    assert alone["interpretation_status"] == "ambiguous" and alone["alternatives"] == ["2015-09-05", "2015-05-09"]
    dots = I.interpret(extraction([fld("dates_by_role.date", "05/09/2015"), fld("dates_by_role.order_date", "28.05.2015")]), RULES)
    assert rec(dots, "dates_by_role.date")["interpretation_status"] == "ambiguous"         # evidence of another separator does not count


# ================================================================================================ weights, quantities, percentages, scope
def test_total_weight_conversion_to_kg_follows_the_approved_rules():
    cases = {"64.25 kg": ("interpreted", "64.25", "INT-W1"), "2.5 metric ton": ("interpreted", "2500.0", "INT-W2"), "2.5 tons": ("ambiguous", None, "INT-W3"),
             "12": ("ambiguous", None, "INT-W4"), "12 lbs": ("unsupported", None, "INT-W5")}
    for raw, (status, kg, rule) in cases.items():
        x = rec(I.interpret(extraction([fld("total_weight", raw)]), RULES), "total_weight")
        assert (x["interpretation_status"], x["interpreted_value"], x["rule_id"]) == (status, kg, rule), raw
        if kg:
            assert x["unit"] == "kg" and x["interpreted_type"] == "mass_kg" and x["raw_value"] == raw and x["raw_unit"]


def test_net_gross_and_item_weights_are_never_converted_or_confused_with_total_weight():
    r = I.interpret(extraction([fld("net_weight", "5 kg"), fld("gross_weight", "6 kg"), fld("total_weight", "11 kg")], rows=[[cell("col_weight", "1,22")]]), RULES)
    assert rec(r, "total_weight")["interpreted_value"] == "11"
    for x in (rec(r, "net_weight"), rec(r, "gross_weight"), r["items"][0]["rows"][0]["cells"][0]):
        assert x["interpretation_status"] == "unsupported" and x["interpreted_value"] is None and x["rule_id"] == "INT-W6" and x["raw_value"]


def test_quantities_stay_separate_fields_and_units_are_not_interpreted():
    row = [cell("col_item_code", "BK-\nR89B"), cell("col_description", "Road bike"), cell("col_unit", "24 - 500 ml bottles"), cell("col_ordered", "38"), cell("col_shipped", "36"),
           cell("col_backordered", "2")]
    cells = {c["field_id"]: c for c in I.interpret(extraction([fld("package_count", "28")], rows=[row], doc_type="packing_slip"), RULES)["items"][0]["rows"][0]["cells"]}
    assert (cells["col_ordered"]["interpreted_value"], cells["col_shipped"]["interpreted_value"], cells["col_backordered"]["interpreted_value"]) == ("38", "36", "2")
    assert "col_quantity" not in cells                                                          # nothing is merged into a single quantity
    for col in ("col_item_code", "col_description", "col_unit"):
        assert cells[col]["interpretation_status"] == "passed_through" and cells[col]["interpreted_value"] == cells[col]["raw_value"]
    assert cells["col_item_code"]["raw_value"] == "BK-\nR89B"                                      # even a code broken at a hyphen is kept exactly


def test_a_quantity_with_text_attached_and_a_signed_quantity_are_unsupported():
    cells = I.interpret(extraction([], rows=[[cell("col_quantity", "24 pcs"), cell("col_shipped", "-3"), cell("col_ordered", "1,5")]]), RULES)["items"][0]["rows"][0]["cells"]
    assert [c["interpretation_status"] for c in cells] == ["unsupported", "unsupported", "interpreted"] and cells[2]["interpreted_value"] == "1.5"


def test_tax_rates_are_percentages_in_range_and_need_their_percent_sign():
    for raw, status, value in (("8,2 %", "interpreted", "8.2"), ("20%", "interpreted", "20"), ("0 %", "interpreted", "0"), ("100 %", "interpreted", "100"),
                               ("101 %", "invalid", None), ("8", "unsupported", None)):
        x = rec(I.interpret(extraction([fld("tax_rate", raw)]), RULES), "tax_rate")
        assert (x["interpretation_status"], x["interpreted_value"]) == (status, value), raw


def test_out_of_scope_fields_pass_through_exactly_as_extracted():
    names = ["document_reference", "invoice_number", "po_number", "supplier_name", "buyer_name", "payment_terms", "carrier", "tracking_number", "incoterms",
             "customer_or_account_id", "sales_order_number", "credit_reason", "original_invoice_reference"]
    raws = {n: f"  Value for {n}\nline 2 " for n in names}
    r = I.interpret(extraction([fld(n, raws[n], n=i) for i, n in enumerate(names)]), RULES)
    for n in names:
        x = rec(r, n)
        assert x["interpretation_status"] == "passed_through" and x["interpreted_value"] == raws[n] == x["raw_value"] and x["rule_id"] == "INT-X1"


def test_several_lines_of_one_field_are_interpreted_separately_and_the_group_status_is_the_most_severe():
    f = {"field_id": "tax_amount", "level": "header", "raw_value": None, "state": "extracted", "instances": [
        {"raw_value": "1,70 €", "label_quote": "Tax 4%", "evidence": ev(30)}, {"raw_value": "16,97 €", "label_quote": "Tax 8%", "evidence": ev(31)}]}
    g = rec(I.interpret(extraction([f]), RULES), "tax_amount")
    assert g["interpretation_status"] == "interpreted" and [i["interpreted_value"] for i in g["instances"]] == ["1.70", "16.97"]
    assert [i["evidence"]["block_orders"] for i in g["instances"]] == [[30], [31]] and [i["label_quote"] for i in g["instances"]] == ["Tax 4%", "Tax 8%"]
    f["instances"][1]["raw_value"] = "n/a"
    assert rec(I.interpret(extraction([f]), RULES), "tax_amount")["interpretation_status"] == "unsupported"


# ================================================================================================ document level
@pytest.mark.parametrize("status", ["type_unresolved", "unsupported_type", "not_processed"])
def test_a_document_extraction_claimed_nothing_for_is_refused_safely(status):
    ext = extraction([], status=status, doc_type=None if status != "unsupported_type" else "receipt", reason="r")
    r = I.interpret(ext, RULES)
    assert r["status"] == "not_interpreted" and r["header_fields"] == {} and r["items"] == [] and status in r["reason"]


def test_a_partial_extraction_is_interpreted_and_failed_pages_are_not_present_never():
    r = I.interpret(extraction([fld("total_value", "10,00 €"), fld("subtotal", None, state="not_processed_failed")], status="partial", reason="pages [2] not processed"), RULES)
    assert r["status"] == "interpreted" and "not processed" in r["reason"] and rec(r, "subtotal")["interpretation_status"] == "not_processed"


@pytest.mark.parametrize("bad", [{"stage": "reading", "pages": []}, {"stage": "interpretation"}, {}, [], "text", None])
def test_only_an_extraction_result_is_accepted_as_input(bad):
    with pytest.raises(ValueError, match="Extraction"):
        I.interpret(bad, RULES)


def test_the_original_document_identity_and_source_are_carried_over():
    ext = extraction([fld("total_value", "1,00 €")], doc_type="purchase_order")
    ext["document_identity"].update(declared_type="invoice", type_conflict={"declared": "invoice", "detected": "purchase_order"})
    r = I.interpret(ext, RULES)
    assert r["document_identity"] == ext["document_identity"] and r["source"] == ext["source"] and r["document_id"] == "doc_t" and r["extraction"]["status"] == "extracted"


def test_every_record_has_a_status_a_rule_id_and_the_rule_version_and_a_summary_is_given():
    ext = extraction([fld("total_value", "10,00 €"), fld("subtotal", None, state="not_present"), fld("supplier_name", "A")], rows=[[cell("col_quantity", "1"), cell("col_description", "x")]])
    r = I.interpret(ext, RULES)
    allrecs = list(r["header_fields"].values()) + [c for ch in r["items"] for row in ch["rows"] for c in row["cells"]]
    assert all(x["interpretation_status"] in I.STATUSES and x["rule_id"] and x["rule_version"] == "interp-0.1.0" for x in allrecs)
    assert r["summary"]["header_fields"] == {"interpreted": 1, "not_present": 1, "passed_through": 1} and r["summary"]["item_rows"] == 1


# ================================================================================================ decisions and configuration
def test_the_deferred_consistency_checks_are_not_implemented():
    r = I.interpret(extraction([fld("total_value", "10,00 €"), fld("subtotal", "8,00 €"), fld("tax_amount", "2,00 €")], rows=[[cell("col_quantity", "2"), cell("col_unit_price", "4,00 €"), cell("col_amount", "9,00 €")]]), RULES)
    assert "DEF-1" in r["deferred_enhancements"] and "DEF-2" in r["deferred_enhancements"]
    assert not any("consisten" in k.lower() or "check" in k.lower() for k in r) and "consisten" not in json.dumps(r["summary"]).lower()
    assert rec(r, "total_value")["interpretation_status"] == "interpreted"            # an inconsistent total is reported by nobody and changed by nobody


def test_the_rules_file_matches_the_code_and_the_extraction_vocabulary():
    assert set(RULES["interpretation_statuses"]) == set(I.STATUSES) and RULES["rules_version"] == "interp-0.1.0"
    assert {d["id"]: d["decision"] for d in RULES["owner_decisions_2026_11_28"]} == {"Q1": "ACCEPTED", "Q2": "ACCEPTED", "Q3": "ACCEPTED", "Q4": "ACCEPTED", "Q5": "DEFERRED", "Q6": "ACCEPTED"}
    ext_rules = json.loads((ROOT / "config" / "extraction_rules.json").read_text(encoding="utf-8"))
    header_ids = {f for t in ext_rules["type_coverage"].values() if isinstance(t, dict) for f in t["header"]}
    scoped = set(RULES["scope"]["header_amount_fields"] + RULES["scope"]["header_count_fields"] + RULES["scope"]["header_percent_fields"] + RULES["scope"]["header_total_weight_fields"]
                 + RULES["scope"]["header_weight_unsupported_fields"] + RULES["scope"]["header_currency_fields"])
    assert scoped <= header_ids, scoped - header_ids                                  # no typo: every scoped header field exists in Extraction's coverage
    used_rules = {r["id"] for r in RULES["rules"]}
    assert {"INT-A1", "INT-A2", "INT-D1", "INT-D2", "INT-D3", "INT-D4", "INT-C1", "INT-C3", "INT-W1", "INT-W2", "INT-W3", "INT-W4", "INT-W5", "INT-X1", "INT-S1"} <= used_rules
