"""Stage 05 Interpretation: executable DEMO RUNNER with real PASS/FAIL checks.

PART 1 (isolated, ids I-xx): hand-built Extraction records (SYNTHETIC) are given to the Interpretation stage; one scenario per feature or rule, with at least one negative/ambiguous case.
PART 2 (end-to-end, ids E-xx): the demo PDFs (evaluation/manual_review/demo_pdfs/, copies of SYNTHETIC dataset documents) go through the REAL chain
        PDF -> Intake (file validation) -> Reading -> Understanding (the ACTIVE ML classifier) -> Extraction -> Interpretation.

Every scenario prints the raw value next to the interpreted value, the status, the rule id and the source reference, then compares the ACTUAL result with an EXPECTED outcome written in this file.
Nothing is hard-coded to pass: a changed rule or a changed model makes the affected check FAIL. Exit code 0 only if every selected scenario passes.
This proves the documented behaviour on synthetic documents; it is not an accuracy measurement and not manual acceptance.

Run (from the project root):
    python ragab_nlp/evaluation/manual_review/run_interpretation_demo.py                  # everything
    python ragab_nlp/evaluation/manual_review/run_interpretation_demo.py --part isolated
    python ragab_nlp/evaluation/manual_review/run_interpretation_demo.py --part e2e
    python ragab_nlp/evaluation/manual_review/run_interpretation_demo.py --only I-D5      # one scenario
    python ragab_nlp/evaluation/manual_review/run_interpretation_demo.py --list
Writes evaluation/results/interpretation_demo/interpretation_demo_report.json and .md (full run only).
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for sub in ("intake", "reading", "understanding", "extraction", "interpretation"):
    sys.path.insert(0, str(ROOT / sub))
import extraction_stage  # noqa: E402
import intake_stage  # noqa: E402
import interpretation_stage as I  # noqa: E402
import pipeline  # noqa: E402
import reading_stage  # noqa: E402

DEMO_DIR = HERE / "demo_pdfs"
OUT = ROOT / "evaluation" / "results" / "interpretation_demo"
RULES = I.load_rules()


# --------------------------------------------------------------------------------------- builders for the isolated part
def _ev(n, quote):
    return {"document_id": "doc_demo", "document_version": None, "page_number": 1, "block_orders": [n], "quote": quote, "bbox": [10.0, 20.0, 30.0, 40.0], "location_precision": "block"}


def H(fid, raw, state="extracted", n=1, **kw):
    return {"field_id": fid, "level": "header", "raw_value": raw, "state": state, "evidence": [_ev(n, str(raw))] if raw is not None and state in ("extracted", "ambiguous") else [], **kw}


def C(col, raw, state="extracted", n=20, **kw):
    return {"column": col, "column_label": col, "field_id": None, "raw_value": raw, "state": state, "note": kw.pop("note", None), "evidence": _ev(n, str(raw)) if raw is not None else None, **kw}


def EX(header=(), rows=(), status="extracted", doc_type="invoice"):
    return {"stage": "extraction", "version": "0.1", "status": status, "reason": "demo", "document_id": "doc_demo", "source": {"local_file": "synthetic"},
            "document_identity": {"document_type": doc_type, "type_status": "detected"}, "header_fields": {f["field_id"]: f for f in header},
            "items": ([{"table_ids": ["t1"], "column_ids": [c["column"] for c in rows[0]], "rows": [{"row_id": f"r{i + 1}", "page_number": 1, "table_id": "t1", "kind": "row",
                                                                                                    "alignment": "resolved", "cells": r} for i, r in enumerate(rows)]}] if rows else [])}


def _find(res, ref):
    """ref: 'H:field' | 'H:field#i' (instance i) | 'C:column' (first cell of that column) | 'C:column#i' (i-th cell of that column across rows)."""
    kind, _, rest = ref.partition(":")
    name, _, idx = rest.partition("#")
    if kind == "H":
        rec = res["header_fields"][name]
        return rec["instances"][int(idx)] if idx else rec
    cells = [c for ch in res["items"] for r in ch["rows"] for c in r["cells"] if c["field_id"] == name]
    return cells[int(idx or 0)]


# Each isolated scenario: id, feature, what it shows, the Extraction input (a function), and the EXPECTED outcome per record:
#   (ref, interpretation_status, interpreted_value, rule_id[, extra checks as dict key->value])
ISOLATED = [
    ("I-A1", "Amounts", "French amount with spaces and a decimal comma", lambda: EX([H("total_value", "2 498,12 €")]), [("H:total_value", "interpreted", "2498.12", "INT-A1", {"currency.status": "ambiguous", "currency.symbol": "€", "currency.code": None})]),
    ("I-A2", "Amounts", "English amount with a decimal point and a pound sign", lambda: EX([H("total_value", "£720.60")]), [("H:total_value", "interpreted", "720.60", "INT-A1", {"currency.code": None})]),
    ("I-A3", "Amounts", "Both marks: comma = thousands, point = decimals", lambda: EX([H("total_value", "$2,356.95")]), [("H:total_value", "interpreted", "2356.95", "INT-A1", {"currency.code": None})]),
    ("I-A4", "Amounts", "Both marks, the other way round", lambda: EX([H("total_value", "1.857,80")]), [("H:total_value", "interpreted", "1857.80", "INT-A1")]),
    ("I-A5", "Amounts (ambiguous)", "'1,234' alone: 1.234 or 1234? No other amount settles it", lambda: EX([H("total_value", "1,234 €")]), [("H:total_value", "ambiguous", None, "INT-A2", {"alternatives": ["1.234", "1234"]})]),
    ("I-A6", "Amounts (resolved by the document)", "The same '1,234' next to an unambiguous '56,52 €' (comma decimals)", lambda: EX([H("total_value", "1,234 €"), H("freight_charge", "56,52 €", n=2)]),
     [("H:total_value", "interpreted", "1.234", "INT-A2"), ("H:freight_charge", "interpreted", "56.52", "INT-A1")]),
    ("I-A7", "Amounts (refused)", "Spaces that are not a thousands grouping", lambda: EX([H("total_value", "12 34 €")]), [("H:total_value", "unsupported", None, "INT-A4")]),
    ("I-A8", "Amounts (refused)", "A signed number has no approved rule", lambda: EX([H("total_value", "-5,00 €")]), [("H:total_value", "unsupported", None, "INT-A4")]),
    ("I-N1", "Empty cell", "A printed dash is an empty cell, NEVER zero", lambda: EX([], [[C("col_discount", "–", state="not_present", note="a printed dash: an empty cell, not a stated zero")]]), [("C:col_discount", "not_present", None, "INT-S1")]),
    ("I-C1", "Currency", "Explicit ISO code printed with the amount", lambda: EX([H("total_value", "56,52 EUR")]), [("H:total_value", "interpreted", "56.52", "INT-A1", {"currency.status": "interpreted", "currency.code": "EUR", "currency.rule_id": "INT-C1"})]),
    ("I-C2", "Currency", "Written currency name identifying one currency", lambda: EX([H("total_value", "56.52 euros")]), [("H:total_value", "interpreted", "56.52", "INT-A1", {"currency.code": "EUR", "currency.rule_id": "INT-C2"})]),
    ("I-C3", "Currency (ambiguous)", "A bare symbol never establishes a currency", lambda: EX([H("currency", "€", state="ambiguous")]), [("H:currency", "ambiguous", None, "INT-C3")]),
    ("I-C4", "Currency (ambiguous)", "'dollars' names several currencies", lambda: EX([H("total_value", "12.00 dollars")]), [("H:total_value", "interpreted", "12.00", "INT-A1", {"currency.status": "ambiguous", "currency.code": None})]),
    ("I-C5", "Currency (no propagation)", "A document-level 'EUR' is NOT applied to a bare-symbol amount", lambda: EX([H("currency", "EUR", n=3), H("total_value", "56,52 €", n=4)]),
     [("H:currency", "interpreted", "EUR", "INT-C1"), ("H:total_value", "interpreted", "56.52", "INT-A1", {"currency.code": None, "currency.status": "ambiguous"})]),
    ("I-D1", "Dates", "Year-first date", lambda: EX([H("dates_by_role.date", "2023-08-07")]), [("H:dates_by_role.date", "interpreted", "2023-08-07", "INT-D1")]),
    ("I-D2", "Dates", "Explicit month name (English)", lambda: EX([H("dates_by_role.date", "5 Mar 2025")]), [("H:dates_by_role.date", "interpreted", "2025-03-05", "INT-D1")]),
    ("I-D3", "Dates", "Explicit month name (French)", lambda: EX([H("dates_by_role.date", "1 janvier 2025")]), [("H:dates_by_role.date", "interpreted", "2025-01-01", "INT-D1")]),
    ("I-D4", "Dates", "Numeric date where only one order is a valid date", lambda: EX([H("dates_by_role.date", "13/02/2025")]), [("H:dates_by_role.date", "interpreted", "2025-02-13", "INT-D1")]),
    ("I-D5", "Dates (ambiguous)", "02/12/2025: day/month or month/day? Both kept, none chosen", lambda: EX([H("dates_by_role.date", "02/12/2025")]),
     [("H:dates_by_role.date", "ambiguous", None, "INT-D3", {"alternatives": ["2025-12-02", "2025-02-12"]})]),
    ("I-D6", "Dates (resolved by the document)", "The same date next to 02/23/2025, which allows only month/day (rule N7)", lambda: EX([H("dates_by_role.date", "02/12/2025"), H("dates_by_role.order_date", "02/23/2025", n=2)]),
     [("H:dates_by_role.date", "interpreted", "2025-02-12", "INT-D2"), ("H:dates_by_role.order_date", "interpreted", "2025-02-23", "INT-D1")]),
    ("I-D7", "Dates (invalid)", "31 April does not exist under any reading", lambda: EX([H("dates_by_role.date", "31/04/2025")]), [("H:dates_by_role.date", "invalid", None, "INT-D4")]),
    ("I-D8", "Dates (refused)", "A 2-digit year has no approved rule", lambda: EX([H("dates_by_role.date", "02/12/25")]), [("H:dates_by_role.date", "unsupported", None, "INT-A4")]),
    ("I-Q1", "Quantities", "Separate quantity columns stay separate; the unit is not interpreted", lambda: EX([H("package_count", "28")], [[C("col_unit", "24 - 500 ml bottles"), C("col_ordered", "38"), C("col_shipped", "36")]], doc_type="packing_slip"),
     [("H:package_count", "interpreted", "28", "INT-Q1"), ("C:col_ordered", "interpreted", "38", "INT-Q1"), ("C:col_shipped", "interpreted", "36", "INT-Q1"), ("C:col_unit", "passed_through", "24 - 500 ml bottles", "INT-X1")]),
    ("I-Q2", "Quantities (refused)", "A unit glued to a quantity is not interpreted", lambda: EX([], [[C("col_quantity", "24 pcs")]]), [("C:col_quantity", "unsupported", None, "INT-A4")]),
    ("I-P1", "Tax rates", "A percentage", lambda: EX([H("tax_rate", "8,2 %")]), [("H:tax_rate", "interpreted", "8.2", "INT-P1", {"unit": "%"})]),
    ("I-P2", "Tax rates (invalid)", "More than 100 %", lambda: EX([H("tax_rate", "250 %")]), [("H:tax_rate", "invalid", None, "INT-P2")]),
    ("I-W1", "Total weight", "kg is kept, raw value and unit preserved", lambda: EX([H("total_weight", "12,14 kg")], doc_type="packing_slip"), [("H:total_weight", "interpreted", "12.14", "INT-W1", {"unit": "kg", "raw_unit": "kg", "factor_to_kg": "1"})]),
    ("I-W2", "Total weight", "A metric tonne is converted only with explicit wording", lambda: EX([H("total_weight", "2.5 metric ton")], doc_type="packing_slip"), [("H:total_weight", "interpreted", "2500.0", "INT-W2", {"factor_to_kg": "1000"})]),
    ("I-W3", "Total weight (ambiguous)", "A bare 'tons' may be short, long or metric: no conversion", lambda: EX([H("total_weight", "2.5 tons")], doc_type="packing_slip"), [("H:total_weight", "ambiguous", None, "INT-W3")]),
    ("I-W4", "Total weight (ambiguous)", "No unit: kg is never assumed", lambda: EX([H("total_weight", "12")], doc_type="packing_slip"), [("H:total_weight", "ambiguous", None, "INT-W4")]),
    ("I-W5", "Total weight (refused)", "A unit outside the approved table (pounds)", lambda: EX([H("total_weight", "12 lbs")], doc_type="packing_slip"), [("H:total_weight", "unsupported", None, "INT-W5")]),
    ("I-W6", "Total weight (refused)", "Net weight is not Total Weight: no conversion rule", lambda: EX([H("net_weight", "5 kg"), H("total_weight", "11 kg", n=2)], doc_type="packing_slip"),
     [("H:net_weight", "unsupported", None, "INT-W6"), ("H:total_weight", "interpreted", "11", "INT-W1")]),
    ("I-X1", "Pass-through", "Names, references, payment terms and item codes stay exactly as extracted", lambda: EX([H("supplier_name", "Union Sports SAS"), H("po_number", "PO-55120", n=2), H("payment_terms", "Net 30", n=3)], [[C("col_item_code", "BK-\nR89B-44"), C("col_description", "Road-250 Black, 44")]]),
     [("H:supplier_name", "passed_through", "Union Sports SAS", "INT-X1"), ("H:po_number", "passed_through", "PO-55120", "INT-X1"), ("H:payment_terms", "passed_through", "Net 30", "INT-X1"),
      ("C:col_item_code", "passed_through", "BK-\nR89B-44", "INT-X1"), ("C:col_description", "passed_through", "Road-250 Black, 44", "INT-X1")]),
    ("I-S1", "Extraction states", "not_present stays not_present", lambda: EX([H("incoterms", None, state="not_present")]), [("H:incoterms", "not_present", None, "INT-S1")]),
    ("I-S2", "Extraction states", "not_applicable is carried over, never invented", lambda: EX([H("freight_charge", None, state="not_applicable")]), [("H:freight_charge", "not_applicable", None, "INT-S1")]),
    ("I-S3", "Extraction states", "A page Extraction could not process is not_processed, NEVER not_present", lambda: EX([H("total_value", None, state="not_processed_failed")]), [("H:total_value", "not_processed", None, "INT-S1")]),
    ("I-S4", "Extraction states (ambiguous)", "An ambiguous extraction is never promoted; alternatives kept", lambda: EX([H("total_value", None, state="ambiguous", alternatives=["12,00 €", "120,0 €"])]), [("H:total_value", "ambiguous", None, "INT-S1", {"alternatives": ["12,00 €", "120,0 €"]})]),
    ("I-S5", "Extraction states (refused)", "An unexpected extraction state interprets nothing", lambda: EX([H("total_value", "10,00 €", state="strange")]), [("H:total_value", "unsupported", None, "INT-S1")]),
    ("I-M1", "Several lines of one field", "Two tax lines are interpreted separately (never summed)", lambda: EX([{"field_id": "tax_amount", "level": "header", "raw_value": None, "state": "extracted", "instances": [
        {"raw_value": "1,70 €", "label_quote": "Tax 4%", "evidence": _ev(30, "1,70 €")}, {"raw_value": "16,97 €", "label_quote": "Tax 8%", "evidence": _ev(31, "16,97 €")}]}]),
     [("H:tax_amount#0", "interpreted", "1.70", "INT-A1"), ("H:tax_amount#1", "interpreted", "16.97", "INT-A1")]),
]
ISOLATED_DOC = [
    ("I-R1", "Safe refusal", "type_unresolved Extraction: no field is interpreted", lambda: EX([], status="type_unresolved", doc_type=None), {"status": "not_interpreted", "header_fields": {}, "items": []}),
    ("I-R2", "Safe refusal", "unsupported_type Extraction: no field is interpreted", lambda: EX([], status="unsupported_type", doc_type="receipt"), {"status": "not_interpreted", "header_fields": {}, "items": []}),
]


def _get(rec, path):
    cur = rec
    for p in path.split("."):
        cur = cur.get(p) if isinstance(cur, dict) else None
    return cur


def run_isolated(sc):
    sid, feature, what, build, expect = sc
    ext = build()
    before = copy.deepcopy(ext)
    res = I.interpret(ext, RULES)
    checks = [("input not modified", ext == before, ""), ("deterministic (second run identical)", json.dumps(res, sort_keys=True) == json.dumps(I.interpret(copy.deepcopy(ext), RULES), sort_keys=True), "")]
    lines = [f"[{sid}] {feature}: {what}"]
    for ref, status, value, rule, *extra in expect:
        rec = _find(res, ref)
        lines.append(f"    {ref:<28} raw {str(rec['raw_value'])!r:<26} -> {str(rec['interpreted_value']):<14} status {rec['interpretation_status']:<15} rule {rec['rule_id']}"
                     + (f"  | currency {rec['currency']['status']} {rec['currency'].get('code') or rec['currency'].get('symbol')}" if rec.get("currency") else "")
                     + (f"  | alternatives {rec['alternatives']}" if rec.get("alternatives") else ""))
        checks.append((f"{ref}: status == {status}", rec["interpretation_status"] == status, rec["interpretation_status"]))
        checks.append((f"{ref}: value == {value!r}", rec["interpreted_value"] == value, rec["interpreted_value"]))
        checks.append((f"{ref}: rule == {rule}", rec["rule_id"] == rule, rec["rule_id"]))
        checks.append((f"{ref}: rule_version present", rec["rule_version"] == RULES["rules_version"], rec["rule_version"]))
        for k, want in (extra[0].items() if extra else []):
            checks.append((f"{ref}: {k} == {want!r}", _get(rec, k) == want, _get(rec, k)))
    return lines, checks


def run_isolated_doc(sc):
    sid, feature, what, build, expect = sc
    res = I.interpret(build(), RULES)
    lines = [f"[{sid}] {feature}: {what}", f"    interpretation status {res['status']}: {res['reason']}"]
    return lines, [(f"{k} == {v!r}", res[k] == v, res[k]) for k, v in expect.items()]


# --------------------------------------------------------------------------------------- end-to-end part (real chain, active ML)
E2E = {  # demo file -> (id, expectation). Values are the PRINTED values of the synthetic documents, interpreted by the documented rules.
    "demo_A1_invoice.pdf": ("E-A1", "Invoice (French layout): amounts, tax rate, items; both dates ambiguous", "invoice", [
        ("H:total_value", "interpreted", "2498.12", "INT-A1"), ("H:total_before_tax", "interpreted", "2260.74", "INT-A1"), ("H:freight_charge", "interpreted", "56.52", "INT-A1"),
        ("H:tax_amount", "interpreted", "180.86", "INT-A1"), ("H:tax_rate", "interpreted", "8", "INT-P1"), ("H:currency", "ambiguous", None, "INT-C3"),
        ("H:dates_by_role.date", "ambiguous", None, "INT-D3"), ("H:dates_by_role.order_date", "ambiguous", None, "INT-D3"), ("H:po_number", "not_present", None, "INT-S1"),
        ("H:invoice_number", "passed_through", "INV-2024-53822", "INT-X1"), ("H:supplier_name", "passed_through", "Union Sports SAS", "INT-X1"),
        ("C:col_unit_price#0", "interpreted", "2247.88", "INT-A1"), ("C:col_unit_price#1", "interpreted", "8.27", "INT-A1"), ("C:col_quantity#0", "interpreted", "1", "INT-Q1"),
        ("C:col_discount#0", "not_present", None, "INT-S1")]),
    "demo_A2_invoice.pdf": ("E-A2", "Invoice (second layout)", "invoice", [
        ("H:total_value", "interpreted", "1168.55", "INT-A1"), ("H:currency", "ambiguous", None, "INT-C3"), ("H:dates_by_role.date", "ambiguous", None, "INT-D3"),
        ("C:col_amount#0", "interpreted", "1030.85", "INT-A1")]),
    "demo_B_purchase_order.pdf": ("E-B", "Purchase order: pound amounts; a date resolved by its sibling", "purchase_order", [
        ("H:total_value", "interpreted", "720.60", "INT-A1"), ("H:subtotal", "interpreted", "665.68", "INT-A1"), ("H:tax_amount", "interpreted", "54.92", "INT-A1"), ("H:tax_rate", "interpreted", "8.2", "INT-P1"),
        ("H:currency", "ambiguous", None, "INT-C3"), ("H:dates_by_role.date", "interpreted", "2015-05-09", "INT-D2"), ("H:dates_by_role.delivery_or_pickup_date", "interpreted", "2015-05-28", "INT-D1"),
        ("H:po_number", "passed_through", "PO-2015-140148", "INT-X1"), ("C:col_quantity#0", "interpreted", "44", "INT-Q1"), ("C:col_amount#1", "interpreted", "345.80", "INT-A1")]),
    "demo_C1_packing_slip.pdf": ("E-C1", "Packing slip: total weight in kg, counts, separate quantity columns", "packing_slip", [
        ("H:total_weight", "interpreted", "12.14", "INT-W1", {"unit": "kg", "raw_value": "12,14 kg"}), ("H:package_count", "interpreted", "1", "INT-Q1"), ("H:net_weight", "not_present", None, "INT-S1"),
        ("H:gross_weight", "not_present", None, "INT-S1"), ("H:dates_by_role.date", "ambiguous", None, "INT-D3"), ("C:col_ordered#0", "interpreted", "1", "INT-Q1"), ("C:col_shipped#3", "interpreted", "1", "INT-Q1")]),
    "demo_C2_packing_slip_wrapped.pdf": ("E-C2", "Packing slip with wrapped text: ambiguous cells stay ambiguous", "packing_slip", [
        ("H:package_count", "interpreted", "28", "INT-Q1"), ("H:dates_by_role.date", "interpreted", "2014-07-26", "INT-D1"), ("H:total_weight", "not_present", None, "INT-S1"),
        ("C:col_description#3", "ambiguous", None, "INT-S1"), ("C:col_unit#3", "ambiguous", None, "INT-S1"), ("C:col_description#4", "ambiguous", None, "INT-S1"),
        ("C:col_ordered#3", "interpreted", "38", "INT-Q1"), ("C:col_shipped#4", "interpreted", "43", "INT-Q1"), ("C:col_description#0", "passed_through", "Queso Cabrales", "INT-X1")]),
    "demo_D_safe_refusal.pdf": ("E-D", "Safe refusal: ML unresolved -> Extraction type_unresolved -> Interpretation not_interpreted", None, []),
}


def run_e2e(name, spec, config, ext_rules, lines_out):
    sid, what, doc_type, expect = spec
    exp_meta = json.loads((DEMO_DIR / "demo_expected.json").read_text(encoding="utf-8"))[name]
    pdf = DEMO_DIR / name
    data = pdf.read_bytes()
    meta, warnings = intake_stage.validate_pdf_bytes(data)
    reading = reading_stage.read_document(reading_stage.local_pdf_record(pdf))
    und = pipeline.understand(reading, config)
    ext = extraction_stage.extract(reading, und, ext_rules)
    ext_before = copy.deepcopy(ext)
    res = I.interpret(ext, RULES)
    tr, ml = und["type_resolution"], (und["type_resolution"].get("ml") or {})
    checks = [("file unchanged (sha256)", hashlib.sha256(data).hexdigest() == exp_meta["sha256"], ""), ("Intake validation accepts the PDF", True, f"{meta.get('page_count')} page(s), warnings {warnings}"),
              ("Extraction output not modified by Interpretation", ext == ext_before, "")]
    lines = [f"[{sid}] {what}", f"    file {name}; Intake accepted; Reading {reading['status']}; ML {tr['status']} -> {tr['detected_type']} (top-1 {ml.get('predicted_type')} p={ml.get('probability')}, "
             f"threshold {tr['decision_rule']['min_probability']}, model {ml.get('model_version')}); Extraction {ext['status']}; Interpretation {res['status']}"]
    if doc_type is None:
        checks += [("ML returns unresolved", tr["status"] == "unresolved" and tr["detected_type"] is None, tr["reason"]), ("Extraction returns type_unresolved", ext["status"] == "type_unresolved", ext["status"]),
                   ("Interpretation returns not_interpreted", res["status"] == "not_interpreted", res["status"]), ("NO field is interpreted", res["header_fields"] == {} and res["items"] == [], "")]
        lines.append(f"    {res['reason']}")
        return lines, checks, res
    checks += [("ML recognises the expected type", tr["status"] == "detected" and tr["detected_type"] == doc_type, tr["detected_type"]), ("Interpretation ran", res["status"] == "interpreted", res["status"]),
               ("document type carried over", res["document_identity"]["document_type"] == doc_type, "")]
    for ref, status, value, rule, *extra in expect:
        rec = _find(res, ref)
        src = _find_extraction(ext, ref)
        ev = rec.get("evidence")
        ev = ev[0] if isinstance(ev, list) and ev else (ev if isinstance(ev, dict) else None)
        where = f"p{ev['page_number']} block {ev['block_orders']}" if ev else "no reference (Extraction gave none)"
        lines.append(f"    {ref:<34} raw {str(rec['raw_value'])!r:<24} -> {str(rec['interpreted_value']):<12} {rec['interpretation_status']:<14} {rec['rule_id']:<7} {where}"
                     + (f"  | alternatives {rec['alternatives']}" if rec.get("alternatives") and rec["interpretation_status"] == "ambiguous" and len(str(rec['alternatives'])) < 90 else ""))
        checks += [(f"{ref}: status == {status}", rec["interpretation_status"] == status, rec["interpretation_status"]), (f"{ref}: value == {value!r}", rec["interpreted_value"] == value, rec["interpreted_value"]),
                   (f"{ref}: rule == {rule}", rec["rule_id"] == rule, rec["rule_id"]),
                   (f"{ref}: raw value and source reference identical to Extraction", rec["raw_value"] == src.get("raw_value") and rec.get("evidence") == src.get("evidence"), where)]
        for k, want in (extra[0].items() if extra else []):
            checks.append((f"{ref}: {k} == {want!r}", _get(rec, k) == want, _get(rec, k)))
    return lines, checks, res


def _find_extraction(ext, ref):
    kind, _, rest = ref.partition(":")
    name, _, idx = rest.partition("#")
    if kind == "H":
        f = ext["header_fields"][name]
        return f["instances"][int(idx)] if idx else f
    cells = [c for ch in ext["items"] for r in ch["rows"] for c in r["cells"] if c.get("column") == name]
    return cells[int(idx or 0)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=("all", "isolated", "e2e"), default="all")
    ap.add_argument("--only", help="one scenario id, e.g. I-D5 or E-B")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.only:  # an id selects its own part, so no header of an unselected part is printed
        args.part = "isolated" if args.only.startswith("I-") else "e2e"
    sys.stdout.reconfigure(encoding="utf-8")
    iso = [s for s in ISOLATED + ISOLATED_DOC]
    if args.list:
        for s in iso:
            print(f"{s[0]:<7}{s[1]:<36}{s[2]}")
        for name, spec in E2E.items():
            print(f"{spec[0]:<7}{'END-TO-END (active ML)':<36}{spec[1]}   [{name}]")
        return
    results, lines_all = [], []
    if args.part in ("all", "isolated"):
        lines_all += ["PART 1 - ISOLATED scenarios (hand-built SYNTHETIC Extraction input)", ""]
        for sc in iso:
            if args.only and sc[0] != args.only:
                continue
            ln, ch = (run_isolated_doc(sc) if sc in ISOLATED_DOC else run_isolated(sc))
            ok = all(c[1] for c in ch)
            lines_all += ln + [f"    checks {sum(c[1] for c in ch)}/{len(ch)} -> {'PASS' if ok else 'FAIL'}"] + [f"      FAILED: {c[0]} (got {c[2]!r})" for c in ch if not c[1]] + [""]
            results.append({"id": sc[0], "feature": sc[1], "passed": ok, "checks": len(ch), "failed": [c[0] for c in ch if not c[1]]})
    if args.part in ("all", "e2e"):
        try:
            config = pipeline.load_config()
        except RuntimeError as err:
            sys.exit(f"ERROR: {err}")
        ext_rules = extraction_stage.load_rules()
        b = config["type_resolver"].bundle
        lines_all += [f"PART 2 - END-TO-END with the ACTIVE ML classifier {b['version']} (threshold {b['min_probability']}); SYNTHETIC documents", ""]
        for name, spec in E2E.items():
            if args.only and spec[0] != args.only:
                continue
            ln, ch, _ = run_e2e(name, spec, config, ext_rules, lines_all)
            ok = all(c[1] for c in ch)
            lines_all += ln + [f"    checks {sum(c[1] for c in ch)}/{len(ch)} -> {'PASS' if ok else 'FAIL'}"] + [f"      FAILED: {c[0]} (got {c[2]!r})" for c in ch if not c[1]] + [""]
            results.append({"id": spec[0], "feature": "end-to-end", "passed": ok, "checks": len(ch), "failed": [c[0] for c in ch if not c[1]]})
    print("\n".join(lines_all))
    ok = all(r["passed"] for r in results) and bool(results)
    summary = f"RESULT: {sum(r['passed'] for r in results)}/{len(results)} scenarios PASS ({sum(r['checks'] for r in results)} checks)" + ("" if ok else "  -- SOME FAILED or none selected")
    print(summary)
    if not args.only and args.part == "all":
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "interpretation_demo_report.json").write_text(json.dumps({"created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "rules_version": RULES["rules_version"],
                                                                         "results": results}, indent=1, ensure_ascii=False), encoding="utf-8")
        (OUT / "interpretation_demo_report.md").write_text("# Stage 05 Interpretation demo run (SYNTHETIC)\n\n```\n" + "\n".join(lines_all) + "\n" + summary + "\n```\n", encoding="utf-8")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
