"""Stage 07 Output END-TO-END with the REAL ACTIVE ML classifier:  PDF -> Intake -> Reading -> Understanding (ML) -> Extraction -> Interpretation -> Evidence -> Output, and the command line.

Fixtures: the six demo PDFs (evaluation/manual_review/demo_pdfs/, copies of SYNTHETIC dataset documents), the stored Reading results of the synthetic golden documents
(tests/fixtures/golden_readings/) and one fake PDF. The classifier is the active bundle: nothing is mocked and no prediction is overridden. These tests prove the chain behaves as
documented on synthetic documents; they are NOT evidence about real documents.

Run (from the project root):
    python -m pytest ragab_nlp/tests/output/test_output_integration_ml.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import hashlib
import json
import subprocess
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import output_fixtures as X  # noqa: E402

ROOT = X.ROOT
for sub in ("understanding", "understanding/classification/ml", "extraction"):
    sys.path.insert(0, str(ROOT / sub))
import extraction_stage as E  # noqa: E402
import pipeline as U  # noqa: E402

O, EV, I, R = X.O, X.EV, X.I, X.R
DEMO = ROOT / "evaluation" / "manual_review" / "demo_pdfs"
GOLD = ROOT / "tests" / "fixtures" / "golden_readings"
EXPECTED = json.loads((GOLD / "golden_expected.json").read_text(encoding="utf-8"))
STAGE = ROOT / "output" / "output_stage.py"
PY = sys.executable
RULES = O.load_rules()
# observed on the synthetic demo documents (candidates, evidence_status counts); the same counts Stage 06 reports for them
DEMOS = {"demo_A1_invoice": (37, {"location_verified": 34, "not_required": 3}), "demo_A2_invoice": (37, {"location_verified": 34, "not_required": 3}),
         "demo_B_purchase_order": (28, {"location_verified": 24, "not_required": 4}), "demo_C1_packing_slip": (29, {"location_verified": 25, "not_required": 4}),
         "demo_C2_packing_slip_wrapped": (38, {"location_verified": 29, "missing_evidence": 4, "not_required": 5})}
_CACHE = {}


def chain(name):
    if name not in _CACHE:
        _CACHE[name] = O.run_chain_pdf(DEMO / f"{name}.pdf")
    return _CACHE[name]


def cli(*args):
    p = subprocess.run([PY, str(STAGE), *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT.parent))
    return p.returncode, p.stdout, p.stderr


@pytest.fixture(scope="module")
def cfg():
    return U.load_config()


# ------------------------------------------------------------------------------------------------ the active ML configuration is unchanged
def test_active_model_and_threshold_are_reported_unchanged():
    cl = chain("demo_B_purchase_order")["output"]["classification"]
    assert cl["model_version"] == "tfidf-logreg-378bf20cb5e6" and cl["score"]["threshold"] == 0.26 and cl["method"] == "ml_tfidf_logreg"
    assert cl["score"]["kind"] == "probability_uncalibrated" and cl["score"]["calibrated"] is False and cl["document_type"] == "purchase_order" and cl["type_status"] == "detected"


# ------------------------------------------------------------------------------------------------ the five demo documents
@pytest.mark.parametrize("name", list(DEMOS))
def test_demo_documents_are_processed_and_equal_the_earlier_stages(name):
    r = chain(name)
    out, ev = r["output"], r["evidence"]
    n, by_status = DEMOS[name]
    assert out["output_status"]["processing_outcome"] == "processed", out["output_status"]["reason"]
    assert out["attention"]["candidates"] == n == ev["summary"]["records"]
    assert out["attention"]["by_evidence_status"] == by_status == ev["summary"]["evidence_status"]
    assert [c["result"] for c in out["consistency_checks"] if c["result"] == "fail"] == []
    assert O.validate_schema(out) == [] and O.forbidden_key_paths(out, RULES) == []
    assert out["output_status"]["stage_statuses"] == {"intake": "accepted", "reading": "completed", "understanding": "understood", "extraction": "extracted", "interpretation": "interpreted", "evidence": "evidenced"}
    assert out["output_status"]["source_binding"] == "bound_and_rechecked"
    ids = [c["evidence_id"] for c in X.cands(out)]
    assert ids == [q["evidence_id"] for q in ev["records"]]
    assert all(EV.resolve(ev, i, expected_source_digest=out["source_identity"]["source_digest"]["value"], expected_document_id=out["document"]["document_id"])["status"] == "resolved" for i in ids)


@pytest.mark.parametrize("name", list(DEMOS))
def test_every_raw_and_interpreted_value_is_identical_to_the_earlier_stages(name):
    r = chain(name)
    out, ext, interp = r["output"], r["extraction"], r["interpretation"]
    by_id = {c["evidence_id"]: c for c in X.cands(out)}
    diffs = 0
    for q in r["evidence"]["records"]:
        c = by_id[q["evidence_id"]]
        t = q["target"]
        if t["kind"] == "item_cell":
            en = next(x for ch in ext["items"] for row in ch["rows"] if row["row_id"] == t["row_id"] for x in row["cells"] if x["column"] == t["column_id"])
            inn = next(x for ch in interp["items"] for row in ch["rows"] if row["row_id"] == t["row_id"] for x in row["cells"] if x["field_id"] == t["column_id"])
            raw, st = en["raw_value"], en["state"]
        else:
            en = ext["header_fields"][t["field_id"]]
            inn = interp["header_fields"][t["field_id"]]
            if t["kind"] == "header_field_instance":
                en, inn = en["instances"][t["instance_index"]], inn["instances"][t["instance_index"]]
                raw, st = en["raw_value"], "extracted"
            else:
                raw, st = en["raw_value"], en["state"]
        i = c["interpreted"]
        same = (c["raw_value"], c["extraction_state"]) == (raw, st) and (i["value"], i["type"], i["unit"], i["status"], i["rule_id"], i["reason"], i["alternatives"], i["assumptions"]) == (
            inn["interpreted_value"], inn["interpreted_type"], inn["unit"], inn["interpretation_status"], inn["rule_id"], inn["reason"], inn["alternatives"], inn["assumptions"]) and i.get("currency") == inn.get("currency")
        diffs += not same
    assert diffs == 0


def test_demo_b_keeps_the_ambiguous_pound_sign_ambiguous_everywhere():
    out = chain("demo_B_purchase_order")["output"]
    cur = X.cand(out, "header/currency")
    assert cur["raw_value"] == "£" and cur["interpreted"]["status"] == "ambiguous" and cur["interpreted"]["value"] is None
    tv = X.cand(out, "header/total_value")
    assert tv["raw_value"] == "£720.60" and tv["interpreted"]["value"] == "720.60" and tv["interpreted"]["currency"]["status"] == "ambiguous" and tv["interpreted"]["currency"]["code"] is None
    assert "CURRENCY_AMBIGUOUS" in [u["code"] for u in tv["uncertainty"]] and tv["evidence"]["evidence_status"] == "location_verified"
    attn = {n["target_path"] for n in out["attention"]["needs_attention"]}
    assert {"header/currency", "header/total_value"} <= attn
    assert not any(c["interpreted"].get("currency", {}) and c["interpreted"]["currency"].get("code") for c in X.cands(out))      # no ISO code was invented anywhere


def test_demo_b_lists_the_unmapped_label_and_flags_the_uncatalogued_column():
    out = chain("demo_B_purchase_order")["output"]
    assert [u["label_quote"] for u in out["not_covered"]["unmapped_candidates"]] == ["REQUESTED BY"] and out["attention"]["unmapped_labels"] == 1
    assert out["not_covered"]["coverage"]["type"] == "purchase_order" and "UNMAPPED_LABEL" in X.codes(out)
    amount = [c for c in X.cands(out) if c["target"].get("column_id") == "col_amount"]
    assert len(amount) == 2 and all(c["target"]["catalogued"] is False and c["target"]["field_id"] == "col_amount" and "UNCATALOGUED_COLUMN" in [u["code"] for u in c["uncertainty"]] for c in amount)
    qty = [c for c in X.cands(out) if c["target"].get("column_id") == "col_quantity"]
    assert len(qty) == 2 and all(c["target"]["catalogued"] and c["target"]["field_id"] == "quantity" for c in qty)
    assert [len(t["rows"]) for t in out["item_tables"]] == [2] and out["attention"]["item_cells"] == 10


def test_demo_b_navigation_is_block_level_for_every_verified_candidate():
    out = chain("demo_B_purchase_order")["output"]
    for c in X.cands(out):
        if c["evidence"]["evidence_status"] == "location_verified":
            assert c["navigation"]["available"] and c["navigation"]["granularity"] == "block" and c["evidence"]["location_precision"] == "block"
        else:
            assert c["navigation"]["available"] is False


def test_wrapped_cells_are_missing_evidence_with_no_invented_location():
    out = chain("demo_C2_packing_slip_wrapped")["output"]
    miss = [c for c in X.cands(out) if c["evidence"]["evidence_status"] == "missing_evidence"]
    assert len(miss) == 4
    for c in miss:
        assert c["evidence"]["references"] == [] and c["navigation"]["available"] is False and c["evidence"]["page_context"]["page_number"] and c["extraction_state"] == "ambiguous"
        assert "bbox" not in json.dumps(c["evidence"]) and c["interpreted"]["value"] is None and "EVIDENCE_MISSING" in [u["code"] for u in c["uncertainty"]]


def test_safe_refusal_demo_d_has_zero_candidates_and_shows_the_uncalibrated_guess():
    r = chain("demo_D_safe_refusal") if "demo_D_safe_refusal" in _CACHE else _CACHE.setdefault("demo_D_safe_refusal", O.run_chain_pdf(DEMO / "demo_D_safe_refusal.pdf"))
    out = r["output"]
    assert out["output_status"]["processing_outcome"] == "not_processed" and "TYPE_UNRESOLVED" in X.codes(out)
    assert out["header_fields"] == [] and out["item_tables"] == [] and out["attention"]["candidates"] == 0 and out["not_covered"]["unmapped_candidates"] == []
    cl = out["classification"]
    assert cl["document_type"] is None and cl["status"] == "unresolved" and cl["predicted_type"] == "invoice" and cl["score"]["value"] < cl["score"]["threshold"] == 0.26
    assert len(cl["alternatives"]) == 3 and cl["method"] == "ml_tfidf_logreg"
    assert out["output_status"]["stage_statuses"]["extraction"] == "type_unresolved" and out["output_status"]["stage_statuses"]["evidence"] == "not_evidenced"
    assert out["source_identity"]["source_digest"]["value"] == hashlib.sha256((DEMO / "demo_D_safe_refusal.pdf").read_bytes()).hexdigest()       # identified, but nothing claimed
    assert O.validate_schema(out) == [] and X.check(out, "OUT-V8")["result"] == "pass"


def test_a_fake_pdf_is_rejected_by_intake_and_nothing_is_read(tmp_path):
    p = tmp_path / "fake.pdf"
    p.write_text("this is not a pdf", encoding="utf-8")
    out = O.run_chain_pdf(p)["output"]
    assert out["output_status"]["processing_outcome"] == "failed" and "INTAKE_REJECTED" in X.codes(out) and out["attention"]["candidates"] == 0
    assert out["output_status"]["stage_statuses"] == {"intake": "rejected", "reading": None, "understanding": None, "extraction": None, "interpretation": None, "evidence": None}
    assert O.validate_schema(out) == [] and out["pages"] == []


def test_the_chain_is_deterministic_and_ids_are_unique_across_documents():
    seen, out_ids = {}, set()
    for name in DEMOS:
        a = chain(name)["output"]
        b = O.run_chain_pdf(DEMO / f"{name}.pdf")["output"]
        assert X.dumps(a) == X.dumps(b), name
        assert not {"processed_at", "generated_at", "timestamp"} & X.keys_anywhere(a)
        out_ids.add(a["output_id"])
        for c in X.cands(a):
            assert c["evidence_id"] not in seen, (name, seen.get(c["evidence_id"]))
            seen[c["evidence_id"]] = name
    assert len(out_ids) == len(DEMOS)


def test_a_different_pdf_offered_for_demo_b_gives_rejected_inputs_with_candidates_withheld():
    r = chain("demo_B_purchase_order")
    out = O.build_output(r["reading"], r["understanding"], r["extraction"], r["interpretation"], r["evidence"], intake=r["intake"], pdf_path=DEMO / "demo_A1_invoice.pdf")
    assert out["output_status"]["processing_outcome"] == "rejected_inputs" and "SOURCE_DIGEST_MISMATCH" in X.codes(out)
    assert out["attention"]["candidates"] == 0 and out["header_fields"] == [] and out["item_tables"] == []
    a1 = hashlib.sha256((DEMO / "demo_A1_invoice.pdf").read_bytes()).hexdigest()
    assert out["source_identity"]["output_file_check"]["computed_sha256"] == a1 and out["source_identity"]["source_digest"]["value"] != a1
    first = r["evidence"]["records"][0]["evidence_id"]
    assert EV.resolve(r["evidence"], first, expected_source_digest=a1)["status"] == "version_mismatch"


def test_inputs_of_two_documents_are_rejected():
    b, a1 = chain("demo_B_purchase_order"), chain("demo_A1_invoice")
    out = O.build_output(b["reading"], b["understanding"], b["extraction"], a1["interpretation"], b["evidence"])
    assert out["output_status"]["processing_outcome"] == "rejected_inputs" and "INPUTS_DIFFERENT_DOCUMENTS" in X.codes(out) and out["attention"]["candidates"] == 0


def test_the_tampered_reference_of_a_real_document_is_invalid_and_not_navigable():
    r = chain("demo_B_purchase_order")
    ext, interp = copy.deepcopy(r["extraction"]), copy.deepcopy(r["interpretation"])
    for tree in (ext, interp):
        for e in X.F.evs(tree["header_fields"]["total_value"]):
            e["quote"] = "999.99 (tampered)"
    ev = EV.build_evidence(interp, r["reading"], ext)
    out = O.build_output(r["reading"], r["understanding"], ext, interp, ev)
    c = X.cand(out, "header/total_value")
    assert c["evidence"]["evidence_status"] == "invalid_reference" and c["navigation"]["available"] is False and out["output_status"]["processing_outcome"] == "processed"
    assert "EV-09" in " ".join(u["detail"] for u in c["uncertainty"])
    # Extraction shares one reference object between the total and its currency, so tampering with it damages exactly those two candidates and nothing else
    assert sorted(x["target"]["path"] for x in X.cands(out) if x["evidence"]["evidence_status"] == "invalid_reference") == ["header/currency", "header/total_value"]


def test_a_rotated_copy_of_demo_b_is_partially_verified_and_not_navigable(tmp_path):
    import pymupdf
    rotated = tmp_path / "rotated_b.pdf"
    doc = pymupdf.open(str(DEMO / "demo_B_purchase_order.pdf"))
    doc[0].set_rotation(90)
    doc.save(str(rotated))
    doc.close()
    out = O.run_chain_pdf(rotated)["output"]
    assert "PAGE_ROTATED" in X.codes(out) and out["attention"]["pages_rotated"] == [1]
    assert not [c for c in X.cands(out) if c["evidence"]["evidence_status"] == "location_verified"]
    assert all(c["navigation"]["available"] is False for c in X.cands(out)) and out["output_status"]["processing_outcome"] in ("processed", "partial", "not_processed")


def test_nothing_is_modified_by_assembling_the_output():
    r = chain("demo_B_purchase_order")
    snap = copy.deepcopy([r[k] for k in ("reading", "understanding", "extraction", "interpretation", "evidence")])
    before = hashlib.sha256((DEMO / "demo_B_purchase_order.pdf").read_bytes()).hexdigest()
    O.build_output(r["reading"], r["understanding"], r["extraction"], r["interpretation"], r["evidence"], intake=r["intake"], pdf_path=DEMO / "demo_B_purchase_order.pdf")
    assert [r[k] for k in ("reading", "understanding", "extraction", "interpretation", "evidence")] == snap
    assert hashlib.sha256((DEMO / "demo_B_purchase_order.pdf").read_bytes()).hexdigest() == before


# ------------------------------------------------------------------------------------------------ all stored golden documents (all supported types)
@pytest.mark.parametrize("key", sorted(EXPECTED))
def test_stored_synthetic_documents_produce_a_valid_output(key, cfg):
    rd = json.loads((GOLD / f"{key}.json").read_text(encoding="utf-8"))
    und = U.understand(rd, cfg)
    ext = E.extract(rd, und, E.load_rules())
    interp = I.interpret(copy.deepcopy(ext), I.load_rules())
    ev = EV.build_evidence(interp, rd, ext)
    out = O.build_output(rd, und, ext, interp, ev)
    assert [c["result"] for c in out["consistency_checks"] if c["result"] == "fail"] == [], key
    assert O.validate_schema(out) == [] and O.forbidden_key_paths(out, RULES) == []
    if EXPECTED[key]["pipeline_status"] in ("extracted", "partial"):
        assert out["output_status"]["processing_outcome"] in ("processed", "partial"), (key, out["output_status"]["reason"])
        assert out["attention"]["candidates"] == ev["summary"]["records"] > 0 and out["attention"]["by_evidence_status"] == ev["summary"]["evidence_status"]
    else:
        assert out["output_status"]["processing_outcome"] == "not_processed" and out["attention"]["candidates"] == 0, key
    assert not [e for e in out["errors"] if e["severity"] == "error"]


# ------------------------------------------------------------------------------------------------ command line
def test_cli_pdf_summary_exit_0_for_a_processed_document():
    code, out, err = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--summary")
    assert code == 0, err
    assert "Processing outcome: `processed`" in out and "NOT approval" in out and "ev_" in out and "£720.60" in out


def test_cli_exit_1_for_a_safe_refusal_and_a_fake_pdf(tmp_path):
    code, out, _ = cli("--pdf", DEMO / "demo_D_safe_refusal.pdf", "--summary")
    assert code == 1 and "Processing outcome: `not_processed`" in out
    fake = tmp_path / "fake.pdf"
    fake.write_text("not a pdf", encoding="utf-8")
    code, out, _ = cli("--pdf", fake, "--summary")
    assert code == 1 and "Processing outcome: `failed`" in out and "INTAKE_REJECTED" in out


def test_cli_missing_model_is_an_error_exit_2_never_a_rules_fallback(tmp_path):
    empty = tmp_path / "no_models"
    empty.mkdir()
    code, out, err = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--models-dir", empty)
    assert code == 2 and "NOT used instead" in err and out == ""


def test_cli_wrong_kind_of_json_and_unreadable_file_are_exit_2(tmp_path):
    r = chain("demo_B_purchase_order")
    ext = tmp_path / "e.json"
    ext.write_text(json.dumps(r["extraction"]), encoding="utf-8")
    files = {}
    for k in ("reading", "understanding", "extraction", "interpretation", "evidence"):
        files[k] = tmp_path / f"{k}.json"
        files[k].write_text(json.dumps(r[k]), encoding="utf-8")
    code, _, err = cli("--reading-json", ext, "--understanding-json", files["understanding"], "--extraction-json", files["extraction"], "--interpretation-json", files["interpretation"], "--evidence-json", files["evidence"])
    assert code == 2 and "Output needs the reading result" in err
    code, _, err = cli("--reading-json", tmp_path / "nope.json", "--understanding-json", files["understanding"], "--extraction-json", files["extraction"], "--interpretation-json", files["interpretation"], "--evidence-json", files["evidence"])
    assert code == 2 and "cannot read" in err
    code, _, err = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--reading-json", files["reading"])
    assert code == 2


def test_cli_json_mode_equals_pdf_mode_and_application_labels_are_echoed(tmp_path):
    r = chain("demo_B_purchase_order")
    files = {}
    for k in ("intake", "reading", "understanding", "extraction", "interpretation", "evidence"):
        files[k] = tmp_path / f"{k}.json"
        files[k].write_text(json.dumps(r[k]), encoding="utf-8")
    out_json = tmp_path / "out.json"
    code, _, err = cli("--reading-json", files["reading"], "--understanding-json", files["understanding"], "--extraction-json", files["extraction"], "--interpretation-json", files["interpretation"],
                       "--evidence-json", files["evidence"], "--intake-json", files["intake"], "--source-pdf", DEMO / "demo_B_purchase_order.pdf", "--out", out_json,
                       "--attempt-id", "att-7", "--document-version-id", "ver-3", "--processor-profile-revision", "prof-r2")
    assert code == 0, err
    got = json.loads(out_json.read_text(encoding="utf-8"))
    ref = r["output"]
    assert got["application_supplied"] == {"attempt_id": "att-7", "document_version_id": "ver-3", "processor_profile_revision": "prof-r2"}
    assert got["output_id"] == ref["output_id"]
    strip = lambda d: {k: v for k, v in d.items() if k not in ("application_supplied",)}  # noqa: E731
    assert X.dumps(strip(got)) == X.dumps(strip(ref))


def test_cli_out_report_dir_and_check_roundtrip(tmp_path):
    out_json, md = tmp_path / "07_output.json", tmp_path / "07_output_summary.md"
    code, _, err = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--report-dir", tmp_path / "rep", "--out", out_json, "--summary-out", md)
    assert code == 0, err
    doc = json.loads(out_json.read_text(encoding="utf-8"))
    kinds = {a["kind"]: a for a in doc["artifacts"]}
    assert set(kinds) == {"evidence_report_html", "evidence_annotated_pdf"}
    for a in kinds.values():
        f = tmp_path / a["file"]
        assert f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == a["sha256"] and a["belongs_to"]["source_digest"] == doc["source_identity"]["source_digest"]["value"]
    assert md.read_text(encoding="utf-8") == __import__("output_summary").render_summary(doc)
    code, out, _ = cli("--check", out_json)
    assert code == 0 and "CHECK RESULT: PASS" in out
    doc["header_fields"][0]["raw_value"] = "edited"
    bad = tmp_path / "tampered.json"
    bad.write_text(json.dumps(doc), encoding="utf-8")
    code, out, _ = cli("--check", bad)
    assert code == 1 and "CHECK RESULT: FAIL" in out and "CHK-3 fail" in out
    assert hashlib.sha256((DEMO / "demo_B_purchase_order.pdf").read_bytes()).hexdigest() == doc["source_identity"]["source_digest"]["value"]      # the original PDF is untouched
