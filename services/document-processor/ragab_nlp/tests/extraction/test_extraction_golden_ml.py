"""GOLDEN regression tests of the MVP chain with the REAL ACTIVE ML classifier:  Reading result -> Understanding (ML) -> Party roles -> Extraction.

Fixtures (tests/fixtures/golden_readings/): the Reading results of 12 documents of the SYNTHETIC dataset AyoubChLin/Company-document-dataset-v2 (copied
unchanged from the evaluation cache; origin and purpose of each in golden_expected.json). Expected values are the GENERATOR'S ANSWER KEYS, not the pipeline's
own output. The classifier is the active bundle (understanding/classification/ml/artifacts/primary): nothing is mocked, no prediction is overridden, no document-
specific output is hard-coded. Passing these tests says the MVP chain behaves as documented on these synthetic documents; it is not evidence about real documents.

Run (from the project root):
    python -m pytest ragab_nlp/tests/extraction/test_extraction_golden_ml.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
for sub in ("understanding", "extraction", "understanding/classification/ml"):
    sys.path.insert(0, str(ROOT / sub))
import extraction_stage as E  # noqa: E402
import pipeline as U  # noqa: E402
import primary_model as P  # noqa: E402

GOLD = ROOT / "tests" / "fixtures" / "golden_readings"
EXPECTED = json.loads((GOLD / "golden_expected.json").read_text(encoding="utf-8"))
RESOLVED = [k for k, v in EXPECTED.items() if v["pipeline_status"] in ("extracted", "partial")]
MVP = [k for k in RESOLVED if EXPECTED[k]["true_type"] in ("invoice", "purchase_order", "packing_slip")]


@pytest.fixture(scope="module")
def cfg():
    return U.load_config()                       # the DEFAULT configuration = the active ML classifier


@pytest.fixture(scope="module")
def rules():
    return E.load_rules()


def reading(key):
    return json.loads((GOLD / f"{key}.json").read_text(encoding="utf-8"))


def run(key, cfg, rules, declared=None):
    rd = reading(key)
    und = U.understand(rd, cfg, declared)
    return rd, und, E.extract(rd, und, rules)


def norm(x):
    return " ".join(str(x).split())


def block_text(rd, evidence):
    page = next(p for p in rd["pages"] if p["page_number"] == evidence["page_number"])
    return " ".join(b["text"] for b in page["blocks"] if b["order"] in evidence["block_orders"])


# ------------------------------------------------------------------------------------------------------ the baseline is the accepted one
def test_the_active_classifier_is_the_accepted_baseline(cfg):
    b = cfg["type_resolver"].bundle
    assert b["version"] == "tfidf-logreg-378bf20cb5e6" and b["min_probability"] == 0.26
    assert b["policy"]["features"] == "word" and b["policy"]["C"] == 1.0 and cfg["type_method"] == "ml"
    assert b["directory"] == str(P.DEFAULT_MODELS_DIR)


# ------------------------------------------------------------------------------------------------------ classification and header fields
@pytest.mark.parametrize("key", RESOLVED)
def test_ml_recognises_the_type_and_extraction_runs_under_it(key, cfg, rules):
    rd, und, ext = run(key, cfg, rules)
    tr = und["type_resolution"]
    assert tr["method"] == "ml_tfidf_logreg" and tr["status"] == "detected" and tr["ml"]["probability"] >= 0.26
    assert tr["detected_type"] == EXPECTED[key]["true_type"]
    assert ext["status"] in ("extracted", "partial") and ext["document_identity"]["document_type"] == EXPECTED[key]["true_type"]


@pytest.mark.parametrize("key", [k for k in RESOLVED if k != "train__purchase_order__20914"])
def test_core_header_values_equal_the_answer_key_as_printed(key, cfg, rules):
    _, _, ext = run(key, cfg, rules)
    for fid, want in EXPECTED[key]["answer_key_values"].items():
        f = ext["header_fields"][fid]
        assert f["state"] == "extracted", (key, fid, f["state"])
        assert norm(f["raw_value"]) == norm(want), (key, fid)              # raw value exactly as printed: no normalisation


@pytest.mark.parametrize("key", [k for k in RESOLVED])
def test_every_extracted_header_value_points_to_the_block_that_holds_it(key, cfg, rules):
    rd, _, ext = run(key, cfg, rules)
    checked = 0
    for fid, f in ext["header_fields"].items():
        if f["state"] != "extracted" or not f.get("evidence"):
            continue
        ev = f["evidence"][0]
        assert ev["page_number"] >= 1 and len(ev["bbox"]) == 4 and ev["location_precision"] == "block" and ev["document_version"] is None
        first_line = norm(str(f["raw_value"]).splitlines()[0])
        assert first_line in norm(block_text(rd, ev)), (key, fid)           # the reference really contains the printed value
        checked += 1
    assert checked >= 5


def test_sprl_issuers_are_resolved_not_ambiguous_after_the_f2_fix(cfg, rules):
    for key in ("train__invoice__17671", "train__packing_slip__23360", "train__credit_note__12"):
        _, und, ext = run(key, cfg, rules)
        assert ext["header_fields"]["supplier_name"]["state"] == "extracted"
        assert norm(ext["header_fields"]["supplier_name"]["raw_value"]).endswith("SPRL")
        assert und["parties"]["issuer"]["outcome"] == "resolved"


# ------------------------------------------------------------------------------------------------------ item rows and table columns
@pytest.mark.parametrize("key", [k for k in MVP if k not in ("test__packing_slip__4407",)])
def test_item_rows_columns_and_references_on_the_mvp_documents(key, cfg, rules):
    rd, _, ext = run(key, cfg, rules)
    rows = [r for c in ext["items"] for r in c["rows"] if r["kind"] == "row"]
    exp = EXPECTED[key]["answer_key_items"]
    assert len(rows) == exp["count"] and all(r["alignment"] == "resolved" for r in rows)
    cells = {c["column"]: c for c in rows[0]["cells"]}
    assert norm(cells["col_description"]["raw_value"]) == norm(exp["first_description"])
    qty = cells.get("col_quantity") or cells["col_shipped"]
    assert qty["raw_value"].strip() == exp["first_quantity"]
    cols = {c["column"] for c in rows[0]["cells"]}
    if EXPECTED[key]["true_type"] == "packing_slip":
        assert {"col_item_code", "col_description", "col_ordered", "col_shipped"} <= cols and "col_quantity" not in cols     # separate quantity columns stay separate
    else:
        assert {"col_item_code", "col_description", "col_quantity", "col_unit_price", "col_amount"} <= cols
    for r in rows:
        for c in r["cells"]:
            if c["state"] == "extracted" and c.get("evidence"):
                assert norm(str(c["raw_value"]).replace("-\n", "-").replace("\n", "")) in norm(block_text(rd, c["evidence"]).replace("\n", "")), c["column"]


# ------------------------------------------------------------------------------------------------------ missing, ambiguous and untested fields
def test_fields_absent_from_the_document_are_not_present_never_invented(cfg, rules):
    for key in ("test__invoice__1274", "test__purchase_order__1361"):
        f = run(key, cfg, rules)[2]["header_fields"]
        assert f["incoterms"]["state"] == "not_present" and f["incoterms"]["raw_value"] is None
    f = run("test__packing_slip__0", cfg, rules)[2]["header_fields"]
    assert f["net_weight"]["state"] == "not_present" and f["gross_weight"]["state"] == "not_present"
    assert f["total_weight"]["state"] == "extracted"                        # a TOTAL weight is a separate field and is printed
    assert run("test__invoice__1274", cfg, rules)[2]["header_fields"]["po_number"]["state"] == "not_present"


def test_a_currency_symbol_is_kept_as_printed_and_ambiguous(cfg, rules):
    for key in ("test__invoice__1274", "test__purchase_order__1361"):
        c = run(key, cfg, rules)[2]["header_fields"]["currency"]
        assert c["state"] == "ambiguous" and c["raw_value"] in ("€", "£", "$")        # no conversion to a code: Stage 5 decides


def test_wrapped_packing_slip_text_stays_ambiguous_with_the_right_value_among_the_alternatives(cfg, rules):
    key = "test__packing_slip__4407"
    _, _, ext = run(key, cfg, rules)
    rows = [r for c in ext["items"] for r in c["rows"] if r["kind"] == "row"]
    amb = [r for r in rows if r["alignment"] == "ambiguous"]
    assert len(rows) == 5 and len(amb) == EXPECTED[key]["pipeline_rows"]["ambiguous"] == 2
    cells = {c["column"]: c for c in amb[0]["cells"]}
    for col in ("col_description", "col_unit"):
        assert cells[col]["state"] == "ambiguous" and cells[col]["raw_value"] is None          # NOT silently resolved
    assert any(norm(a) == "Sirop d'érable" for a in cells["col_description"]["alternatives"] if a)
    assert any(norm(a) == "24 - 500 ml bottles" for a in cells["col_unit"]["alternatives"] if a)
    assert cells["col_ordered"]["state"] == "extracted"                                       # the unambiguous cells of the same row are still extracted


def test_known_limitation_a_supplier_name_wrapped_over_two_lines_keeps_only_its_first_line(cfg, rules):
    _, _, ext = run("train__purchase_order__20914", cfg, rules)
    got = ext["header_fields"]["supplier_name"]["raw_value"]
    want = EXPECTED["train__purchase_order__20914"]["answer_key_values"]["supplier_name"]
    assert norm(got) != norm(want) and norm(want).startswith(norm(got))       # OI-26(b): documented, deferred; the value is a true prefix, never an invented one


# ------------------------------------------------------------------------------------------------------ ML unresolved and declared-type conflicts
def test_unresolved_ml_classification_makes_no_field_claim(cfg, rules):
    rd, und, ext = run("test__invoice__0", cfg, rules)
    tr = und["type_resolution"]
    assert tr["status"] == "unresolved" and tr["detected_type"] is None and tr["reason"] == "ml_probability_below_threshold"
    assert tr["ml"]["probability"] < 0.26 and tr["ml"]["predicted_type"] == "invoice"   # the model's raw top class is shown, but nothing is claimed
    assert ext["status"] == "type_unresolved" and ext["header_fields"] == {} and ext["items"] == [] and ext["document_identity"]["document_type"] is None


def test_declared_type_conflict_is_recorded_and_the_detected_type_controls_extraction(cfg, rules):
    rd, und, ext = run("test__invoice__1274", cfg, rules, declared="Purchase Order")
    tr = und["type_resolution"]
    assert tr["declared_type"]["canonical"] == "purchase_order" and tr["declared_type"]["check"] == "conflict" and tr["ml"]["agrees_with_declared"] is False
    assert tr["conflict"]["detected"] == "invoice"
    assert ext["document_identity"]["document_type"] == "invoice" and ext["document_identity"]["declared_type"] == "purchase_order"
    assert any("conflicts" in n for n in ext["notes"]) and ext["header_fields"]["invoice_number"]["state"] == "extracted"
    agree = run("test__invoice__1274", cfg, rules, declared="Commercial Invoice")[1]["type_resolution"]
    assert agree["declared_type"]["check"] == "agrees" and agree["conflict"] is None


def test_a_declared_type_does_not_rescue_an_unresolved_document(cfg, rules):
    _, und, ext = run("test__invoice__0", cfg, rules, declared="Invoice")
    assert und["type_resolution"]["declared_type"]["check"] == "not_verified" and ext["status"] == "type_unresolved" and ext["header_fields"] == {}


# ------------------------------------------------------------------------------------------------------ regression of the other implemented types and the deferred defects
def test_credit_note_grn_and_shipping_order_keep_working_with_the_ml_runtime(cfg, rules):
    for key in ("train__credit_note__12", "test__goods_received_note__0", "validation__shipping_order__0"):
        _, und, ext = run(key, cfg, rules)
        assert ext["status"] == "extracted" and ext["document_identity"]["document_type"] == EXPECTED[key]["true_type"]
        assert norm(ext["header_fields"]["document_reference"]["raw_value"]) == norm(EXPECTED[key]["answer_key_values"]["document_reference"])


def test_f3_is_still_present_and_deferred_on_the_shipping_order(cfg, rules):
    _, _, ext = run("validation__shipping_order__0", cfg, rules)
    cols = [c for ch in ext["items"] for c in ch["column_ids"]]
    rows = [r for c in ext["items"] for r in c["rows"] if r["kind"] == "row"]
    assert None in cols and sum(r["alignment"] == "ambiguous" for r in rows) == 1       # documented, not fixed, no effect on the MVP types
