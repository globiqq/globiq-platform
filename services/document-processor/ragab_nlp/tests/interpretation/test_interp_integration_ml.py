"""Stage 05 Interpretation END-TO-END with the REAL ACTIVE ML classifier:  Reading result -> Understanding (ML) -> Party roles -> Extraction -> Interpretation.

Fixtures: the Reading results of the SYNTHETIC golden documents (tests/fixtures/golden_readings/, shared with the Stage 04 golden tests). The classifier is the active bundle
(nothing is mocked, no prediction overridden). Expected values are written out explicitly below and agree with the generator's answer keys (printed amounts, dates, weights).
These tests prove the chain behaves as documented on synthetic documents; they are not evidence about real documents.

Run (from the project root):
    python -m pytest ragab_nlp/tests/interpretation/test_interp_integration_ml.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
for sub in ("understanding", "extraction", "interpretation", "understanding/classification/ml"):
    sys.path.insert(0, str(ROOT / sub))
import extraction_stage as E  # noqa: E402
import interpretation_stage as I  # noqa: E402
import pipeline as U  # noqa: E402

GOLD = ROOT / "tests" / "fixtures" / "golden_readings"
EXPECTED = json.loads((GOLD / "golden_expected.json").read_text(encoding="utf-8"))
RESOLVED = [k for k, v in EXPECTED.items() if v["pipeline_status"] in ("extracted", "partial")]


@pytest.fixture(scope="module")
def cfg():
    return U.load_config()                              # DEFAULT = the active ML classifier


@pytest.fixture(scope="module")
def rules():
    return E.load_rules(), I.load_rules()


def chain(key, cfg, rules, declared=None):
    rd = json.loads((GOLD / f"{key}.json").read_text(encoding="utf-8"))
    und = U.understand(rd, cfg, declared)
    ext = E.extract(rd, und, rules[0])
    before = copy.deepcopy(ext)
    out = I.interpret(ext, rules[1])
    assert ext == before                                # Interpretation never touches the Extraction output
    return und, ext, out


def hdr(out, fid):
    return out["header_fields"][fid]


def cells(out, col):
    return [c for ch in out["items"] for r in ch["rows"] for c in r["cells"] if c["field_id"] == col]


def test_the_active_ml_classifier_is_unchanged(cfg):
    b = cfg["type_resolver"].bundle
    assert b["version"] == "tfidf-logreg-378bf20cb5e6" and b["min_probability"] == 0.26 and b["policy"]["C"] == 1.0 and cfg["type_method"] == "ml"


# ================================================================================================ contract on every resolved document
@pytest.mark.parametrize("key", RESOLVED)
def test_every_resolved_document_is_interpreted_with_raw_values_states_and_evidence_unchanged(key, cfg, rules):
    und, ext, out = chain(key, cfg, rules)
    assert und["type_resolution"]["method"] == "ml_tfidf_logreg" and out["status"] == "interpreted" and out["document_identity"] == ext["document_identity"]
    assert set(out["header_fields"]) == set(ext["header_fields"])                          # no field invented, none dropped
    for fid, f in ext["header_fields"].items():
        x = hdr(out, fid)
        assert x["extraction_state"] == f["state"] and x["rule_version"] == "interp-0.1.0"
        if not f.get("instances"):
            assert x["raw_value"] == f["raw_value"] and x["evidence"] == f["evidence"], fid
            assert x["interpretation_status"] in I.STATUSES and x["rule_id"]
            if f["state"] == "ambiguous":
                assert x["interpretation_status"] == "ambiguous" and x["interpreted_value"] is None            # never promoted
            if f["state"] == "not_present":
                assert x["interpretation_status"] == "not_present" and x["interpreted_value"] is None
    rows_in = [r for ch in ext["items"] for r in ch["rows"] if r["kind"] == "row"]
    rows_out = [r for ch in out["items"] for r in ch["rows"]]
    assert len(rows_in) == len(rows_out)
    for ri, ro in zip(rows_in, rows_out):
        assert ro["alignment"] == ri["alignment"] and len(ro["cells"]) == len(ri["cells"])
        for ci, co in zip(ri["cells"], ro["cells"]):
            assert co["raw_value"] == ci["raw_value"] and co["extraction_state"] == ci["state"] and co["evidence"] == ci.get("evidence") and co["rule_id"] and co["rule_version"]
            if ci["state"] == "ambiguous":
                assert co["interpretation_status"] == "ambiguous" and co["interpreted_value"] is None and co["alternatives"] == ci.get("alternatives")
                assert co["evidence"] is None and "evidence" not in ci            # Extraction 0.1 gives an ambiguous item cell no reference: none is invented here


@pytest.mark.parametrize("key", RESOLVED)
def test_interpreted_values_are_machine_candidates_never_confirmed_currency_codes(key, cfg, rules):
    out = chain(key, cfg, rules)[2]
    for fid, x in out["header_fields"].items():
        if x.get("currency"):
            assert x["currency"]["code"] is None and x["currency"]["status"] == "ambiguous", (key, fid)       # every dataset amount carries a bare symbol
    assert hdr(out, "currency")["interpretation_status"] == "ambiguous" if "currency" in out["header_fields"] else True


def test_interpretation_is_idempotent_end_to_end(cfg, rules):
    a = chain("test__invoice__1274", cfg, rules)[2]
    b = chain("test__invoice__1274", cfg, rules)[2]
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


# ================================================================================================ the three MVP types: explicit expected outcomes
def test_invoice_french_layout_amounts_tax_items_and_open_dates(cfg, rules):
    out = chain("test__invoice__1274", cfg, rules)[2]
    assert out["document_identity"]["document_type"] == "invoice"
    assert [hdr(out, f)["interpreted_value"] for f in ("total_value", "total_after_tax", "total_before_tax", "freight_charge", "tax_amount")] == ["2498.12", "2498.12", "2260.74", "56.52", "180.86"]
    assert hdr(out, "total_value")["raw_value"] == "2 498,12 €" and hdr(out, "total_value")["rule_id"] == "INT-A1"
    assert hdr(out, "tax_rate")["interpreted_value"] == "8" and hdr(out, "tax_rate")["unit"] == "%"
    assert hdr(out, "currency")["interpretation_status"] == "ambiguous" and hdr(out, "total_value")["currency"]["symbol"] == "€"
    for fid, alts in (("dates_by_role.date", ["2024-08-09", "2024-09-08"]), ("dates_by_role.order_date", ["2024-08-02", "2024-02-08"])):
        assert hdr(out, fid)["interpretation_status"] == "ambiguous" and hdr(out, fid)["alternatives"] == alts and hdr(out, fid)["interpreted_value"] is None
    assert [c["interpreted_value"] for c in cells(out, "col_unit_price")] == ["2247.88", "8.27", "4.59"] and [c["interpreted_value"] for c in cells(out, "col_quantity")] == ["1", "1", "1"]
    assert {c["interpretation_status"] for c in cells(out, "col_discount")} == {"not_present"} and all(c["interpreted_value"] is None for c in cells(out, "col_discount"))
    assert hdr(out, "po_number")["interpretation_status"] == "not_present" and hdr(out, "supplier_name")["interpreted_value"] == "Union Sports SAS"
    assert hdr(out, "invoice_number")["interpretation_status"] == "passed_through" and hdr(out, "invoice_number")["interpreted_value"] == "INV-2024-53822"


def test_invoice_dates_are_resolved_only_when_the_same_document_gives_evidence(cfg, rules):
    out = chain("train__invoice__17671", cfg, rules)[2]            # '05.09.2024' next to '29.08.2024' (a dot date that can only be day.month)
    assert hdr(out, "dates_by_role.order_date")["interpreted_value"] == "2024-08-29" and hdr(out, "dates_by_role.order_date")["rule_id"] == "INT-D1"
    d = hdr(out, "dates_by_role.date")
    assert d["raw_value"] == "05.09.2024" and d["interpreted_value"] == "2024-09-05" and d["rule_id"] == "INT-D2" and d["assumptions"]
    assert out["context"]["numeric_date_order_by_separator"] == {".": "dmy"}
    assert hdr(out, "total_value")["interpreted_value"] == "3564.96"


def test_purchase_order_pound_amounts_and_a_date_resolved_by_its_sibling(cfg, rules):
    out = chain("test__purchase_order__1361", cfg, rules)[2]
    assert out["document_identity"]["document_type"] == "purchase_order"
    assert [hdr(out, f)["interpreted_value"] for f in ("total_value", "subtotal", "tax_amount")] == ["720.60", "665.68", "54.92"] and hdr(out, "tax_rate")["interpreted_value"] == "8.2"
    assert hdr(out, "total_value")["currency"]["symbol"] == "£" and hdr(out, "total_value")["currency"]["code"] is None
    assert hdr(out, "dates_by_role.date")["raw_value"] == "05/09/2015" and hdr(out, "dates_by_role.date")["interpreted_value"] == "2015-05-09" and hdr(out, "dates_by_role.date")["rule_id"] == "INT-D2"
    assert hdr(out, "dates_by_role.delivery_or_pickup_date")["interpreted_value"] == "2015-05-28"
    assert [c["interpreted_value"] for c in cells(out, "col_quantity")] == ["44", "35"] and [c["interpreted_value"] for c in cells(out, "col_unit_price")] == ["7.27", "9.88"]
    assert [c["interpreted_value"] for c in cells(out, "col_amount")] == ["319.88", "345.80"]
    assert hdr(out, "po_number")["interpretation_status"] == "passed_through" and hdr(out, "incoterms")["interpretation_status"] == "not_present"


def test_packing_slip_total_weight_in_kg_counts_and_separate_quantity_columns(cfg, rules):
    out = chain("test__packing_slip__0", cfg, rules)[2]
    assert out["document_identity"]["document_type"] == "packing_slip"
    w = hdr(out, "total_weight")
    assert w["raw_value"] == "12,14 kg" and w["interpreted_value"] == "12.14" and w["unit"] == "kg" and w["rule_id"] == "INT-W1" and w["factor_to_kg"] == "1" and w["raw_unit"] == "kg"
    assert hdr(out, "package_count")["interpreted_value"] == "1" and hdr(out, "net_weight")["interpretation_status"] == "not_present" and hdr(out, "gross_weight")["interpretation_status"] == "not_present"
    assert hdr(out, "dates_by_role.date")["interpretation_status"] == "ambiguous"
    assert [c["interpreted_value"] for c in cells(out, "col_ordered")] == ["1"] * 4 and [c["interpreted_value"] for c in cells(out, "col_shipped")] == ["1"] * 4
    assert cells(out, "col_quantity") == []                                                  # ordered and shipped are never merged into one quantity
    assert "total_value" not in out["header_fields"]                                         # a packing slip prints no amount: Interpretation invents none


def test_packing_slip_wrapped_text_stays_ambiguous_and_the_clean_cells_are_still_interpreted(cfg, rules):
    out = chain("test__packing_slip__4407", cfg, rules)[2]
    desc, unit = cells(out, "col_description"), cells(out, "col_unit")
    amb = [c for c in desc + unit if c["interpretation_status"] == "ambiguous"]
    assert len(amb) == 4 and all(c["interpreted_value"] is None and c["raw_value"] is None and len([a for a in c["alternatives"] if a]) >= 2 for c in amb)
    assert [c["interpreted_value"] for c in cells(out, "col_ordered")] == ["16", "27", "40", "38", "43"] and [c["interpreted_value"] for c in cells(out, "col_shipped")] == ["16", "27", "40", "38", "43"]
    assert hdr(out, "package_count")["interpreted_value"] == "28" and hdr(out, "dates_by_role.date")["interpreted_value"] == "2014-07-26"


# ================================================================================================ safe refusal and declared types
def test_an_unresolved_document_gets_no_interpreted_field(cfg, rules):
    und, ext, out = chain("test__invoice__0", cfg, rules)
    assert und["type_resolution"]["status"] == "unresolved" and ext["status"] == "type_unresolved"
    assert out["status"] == "not_interpreted" and out["header_fields"] == {} and out["items"] == [] and "type_unresolved" in out["reason"]
    assert out["document_identity"]["document_type"] is None


def test_a_declared_type_does_not_rescue_an_unresolved_document_and_a_conflict_is_carried_over(cfg, rules):
    assert chain("test__invoice__0", cfg, rules, declared="Invoice")[2]["status"] == "not_interpreted"
    out = chain("test__invoice__1274", cfg, rules, declared="Purchase Order")[2]
    assert out["status"] == "interpreted" and out["document_identity"]["document_type"] == "invoice" and out["document_identity"]["declared_type"] == "purchase_order"
    assert out["document_identity"]["type_conflict"]["detected"] == "invoice"


def test_a_known_extraction_limitation_is_passed_on_not_repaired(cfg, rules):
    und, ext, out = chain("train__purchase_order__20914", cfg, rules)
    x = hdr(out, "supplier_name")
    assert x["interpretation_status"] == "passed_through" and x["interpreted_value"] == x["raw_value"] == ext["header_fields"]["supplier_name"]["raw_value"]       # OI-26(b): still the first line only


# ================================================================================================ the other supported types (regression)
def test_credit_note_grn_and_shipping_order_are_interpreted_without_breaking(cfg, rules):
    cn = chain("train__credit_note__12", cfg, rules)[2]
    assert hdr(cn, "total_value")["interpreted_value"] == "744.95" and hdr(cn, "tax_rate")["interpreted_value"] == "9.6" and hdr(cn, "dates_by_role.date")["interpretation_status"] == "ambiguous"
    assert [c["interpreted_value"] for c in cells(cn, "col_quantity")] == ["2", "2"]
    grn = chain("test__goods_received_note__0", cfg, rules)[2]
    assert hdr(grn, "dates_by_role.date")["interpreted_value"] == "2025-04-28" and hdr(grn, "dates_by_role.order_date")["interpreted_value"] == "2025-04-16"      # explicit month names
    assert [c["interpreted_value"] for c in cells(grn, "col_received")] == ["3", "3"] and [c["interpreted_value"] for c in cells(grn, "col_rejected")] == ["0", "0"]
    so = chain("validation__shipping_order__0", cfg, rules)[2]
    assert hdr(so, "total_weight")["interpreted_value"] == "11.53" and hdr(so, "total_weight")["rule_id"] == "INT-W1" and hdr(so, "dates_by_role.date")["interpreted_value"] == "2025-05-22"
    assert sum(c["interpretation_status"] == "ambiguous" for ch in so["items"] for r in ch["rows"] for c in r["cells"]) >= 1          # the deferred F-3 ambiguity is carried, not hidden


# ================================================================================================ command line
def cli(*args):
    return subprocess.run([sys.executable, "-I", str(ROOT / "interpretation" / "interpretation_stage.py"), *args], capture_output=True, text=True, encoding="utf-8")


def test_cli_end_to_end_on_a_reading_result(tmp_path):
    run = cli("--reading-json", str(GOLD / "test__purchase_order__1361.json"), "--out", str(tmp_path / "i.json"), "--summary")
    assert run.returncode == 0 and "interpreted (ok)" in run.stdout and "720.60" in run.stdout and "INT-D2" in run.stdout
    saved = json.loads((tmp_path / "i.json").read_text(encoding="utf-8"))
    assert saved[0]["stage"] == "interpretation" and saved[0]["document_identity"]["document_type"] == "purchase_order"


def test_cli_refusal_exit_code_and_missing_model_error(tmp_path):
    run = cli("--reading-json", str(GOLD / "test__invoice__0.json"), "--summary")
    assert run.returncode == 1 and "not_interpreted" in run.stdout
    run = cli("--reading-json", str(GOLD / "test__invoice__0.json"), "--models-dir", str(tmp_path / "none"))
    assert run.returncode == 2 and "NOT used instead" in run.stderr and run.stdout.strip() == ""


def test_cli_interprets_an_extraction_json_without_loading_any_model(tmp_path, cfg, rules):
    rd = json.loads((GOLD / "test__packing_slip__0.json").read_text(encoding="utf-8"))
    ext = E.extract(rd, U.understand(rd, cfg), rules[0])
    (tmp_path / "e.json").write_text(json.dumps([ext], ensure_ascii=False), encoding="utf-8")
    run = cli("--extraction-json", str(tmp_path / "e.json"), "--summary")
    assert run.returncode == 0 and "12.14" in run.stdout


def test_cli_clear_errors_instead_of_tracebacks(tmp_path):
    run = cli("--extraction-json", str(tmp_path / "missing.json"), "--summary")
    assert run.returncode == 2 and run.stderr.startswith("ERROR:") and "Traceback" not in run.stderr and run.stdout.strip() == ""
    (tmp_path / "wrong.json").write_text('{"stage": "reading"}', encoding="utf-8")
    run = cli("--extraction-json", str(tmp_path / "wrong.json"))
    assert run.returncode == 2 and "stage == 'extraction'" in run.stderr and "Traceback" not in run.stderr
    (tmp_path / "bad.json").write_text("not json", encoding="utf-8")
    run = cli("--extraction-json", str(tmp_path / "bad.json"))
    assert run.returncode == 2 and "Traceback" not in run.stderr


def test_cli_accepts_a_json_file_saved_with_a_byte_order_mark(tmp_path):
    """Windows PowerShell 5.1 and Notepad may write a UTF-8 BOM; a hand-edited sample must still be read."""
    ext = {"stage": "extraction", "version": "0.1", "status": "type_unresolved", "reason": "x", "document_id": "d", "source": {}, "document_identity": {}, "header_fields": {}, "items": []}
    (tmp_path / "bom.json").write_bytes(b"\xef\xbb\xbf" + json.dumps(ext).encode("utf-8"))
    run = cli("--extraction-json", str(tmp_path / "bom.json"), "--summary")
    assert run.returncode == 1 and "not_interpreted" in run.stdout and "Traceback" not in run.stderr
