"""Stage 06 Evidence END-TO-END with the REAL ACTIVE ML classifier:  Reading -> Understanding (ML) -> Extraction -> Interpretation -> Evidence.

Fixtures: the stored Reading results of the SYNTHETIC golden documents (tests/fixtures/golden_readings/, shared with Stage 04/05 tests) and the six demo PDFs
(evaluation/manual_review/demo_pdfs/). The classifier is the active bundle: nothing is mocked and no prediction is overridden. These tests prove the chain behaves as documented
on synthetic documents; they are NOT evidence about real documents.

Run (from the project root):
    python -m pytest ragab_nlp/tests/evidence/test_evidence_integration_ml.py -q -p no:cacheprovider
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
import evidence_fixtures as F  # noqa: E402

ROOT = F.ROOT
for sub in ("understanding", "understanding/classification/ml"):
    sys.path.insert(0, str(ROOT / sub))
import extraction_stage as E  # noqa: E402
import pipeline as U  # noqa: E402

EV, I, R = F.EV, F.I, F.R
GOLD = ROOT / "tests" / "fixtures" / "golden_readings"
DEMO = ROOT / "evaluation" / "manual_review" / "demo_pdfs"
EXPECTED = json.loads((GOLD / "golden_expected.json").read_text(encoding="utf-8"))
RESOLVED = [k for k, v in EXPECTED.items() if v["pipeline_status"] in ("extracted", "partial")]
REFUSED = [k for k, v in EXPECTED.items() if v["pipeline_status"] not in ("extracted", "partial")]
STAGE = ROOT / "evidence" / "evidence_stage.py"
PY = sys.executable


@pytest.fixture(scope="module")
def cfg():
    return U.load_config()


@pytest.fixture(scope="module")
def rules():
    return E.load_rules(), I.load_rules()


def chain_reading(rd, cfg, rules):
    und = U.understand(rd, cfg)
    ext = E.extract(rd, und, rules[0])
    interp = I.interpret(copy.deepcopy(ext), rules[1])
    return und, ext, interp, EV.build_evidence(interp, rd, ext)


def chain_pdf(pdf, cfg, rules):
    rd = R.read_document(R.local_pdf_record(pdf))
    return (rd,) + chain_reading(rd, cfg, rules)


def cli(*args):
    p = subprocess.run([PY, str(STAGE), *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT.parent))
    return p.returncode, p.stdout, p.stderr


# ------------------------------------------------------------------------------------------------ the active ML configuration is unchanged
def test_active_model_and_threshold_are_unchanged(cfg):
    rd = json.loads((GOLD / f"{RESOLVED[0]}.json").read_text(encoding="utf-8"))
    und = U.understand(rd, cfg)
    ml = und["type_resolution"]["ml"]
    assert ml["model_version"] == "tfidf-logreg-378bf20cb5e6" and und["type_resolution"]["decision_rule"]["min_probability"] == 0.26
    assert und["type_resolution"]["method"] == "ml_tfidf_logreg"


# ------------------------------------------------------------------------------------------------ stored synthetic documents (all six types)
@pytest.mark.parametrize("key", RESOLVED)
def test_every_real_reference_validates_on_stored_readings(key, cfg, rules):
    rd = json.loads((GOLD / f"{key}.json").read_text(encoding="utf-8"))
    und, ext, interp, res = chain_reading(rd, cfg, rules)
    assert res["status"] == "evidenced", (key, res["reason"])
    s = res["summary"]
    assert s["failed_checks"] == {}, (key, s["failed_checks"])
    assert "invalid_reference" not in s["evidence_status"]
    n_fields = sum(len(f["instances"]) if f.get("instances") else 1 for f in interp["header_fields"].values())
    n_cells = sum(len(r["cells"]) for ch in interp["items"] for r in ch["rows"])
    assert s["records"] == n_fields + n_cells == len(res["records"]) == len(res["index"])
    for r in res["records"]:
        state, ist = r["value_status"]["extraction_state"], r["value_status"]["interpretation_status"]
        if r["references"]:
            assert r["evidence_status"] in ("location_verified", "location_partially_verified")
        elif state in ("not_present", "not_applicable"):
            assert r["evidence_status"] == "not_required"
        elif state == "not_processed_failed":
            assert r["evidence_status"] == "not_available"
        else:
            assert r["evidence_status"] == "missing_evidence" and r["location_precision"] == "none", (key, r["target"]["path"], state)
        assert r["document"]["source_digest"] == rd["intake_content_sha256"] and r["document"]["document_id"] == rd["document_id"]
        if r["target"]["kind"] == "header_field":
            assert r["candidate"]["raw_value"] == interp["header_fields"][r["target"]["field_id"]].get("raw_value")
        if r["references"]:
            assert r["location_precision"] == "block"


@pytest.mark.parametrize("key", RESOLVED[:4])
def test_earlier_stage_outputs_are_not_modified_by_evidence(key, cfg, rules):
    rd = json.loads((GOLD / f"{key}.json").read_text(encoding="utf-8"))
    und = U.understand(rd, cfg)
    ext = E.extract(rd, und, rules[0])
    interp = I.interpret(copy.deepcopy(ext), rules[1])
    snap = copy.deepcopy((rd, ext, interp))
    EV.build_evidence(interp, rd, ext)
    assert (rd, ext, interp) == snap


@pytest.mark.parametrize("key", REFUSED)
def test_unresolved_or_unsupported_documents_are_refused_without_records(key, cfg, rules):
    rd = json.loads((GOLD / f"{key}.json").read_text(encoding="utf-8"))
    _, _, interp, res = chain_reading(rd, cfg, rules)
    assert interp["status"] == "not_interpreted"
    assert res["status"] == "not_evidenced" and res["records"] == [] and res["index"] == {}


def test_ids_are_deterministic_and_unique_across_documents(cfg, rules):
    seen = {}
    for key in RESOLVED:
        rd = json.loads((GOLD / f"{key}.json").read_text(encoding="utf-8"))
        a, b = chain_reading(rd, cfg, rules)[3], chain_reading(rd, cfg, rules)[3]
        assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True), key
        for eid in a["index"]:
            assert eid not in seen, (key, seen.get(eid))
            seen[eid] = key
    assert len(seen) > 300


# ------------------------------------------------------------------------------------------------ the six demo PDFs
DEMOS = {  # observed 2026-11-29: (records, references, distinct references, evidence_status counts)
    "demo_A1_invoice": (37, 35, 28, {"location_verified": 34, "not_required": 3}),
    "demo_A2_invoice": (37, 35, 28, {"location_verified": 34, "not_required": 3}),
    "demo_B_purchase_order": (28, 27, 22, {"location_verified": 24, "not_required": 4}),
    "demo_C1_packing_slip": (29, 26, 21, {"location_verified": 25, "not_required": 4}),
    "demo_C2_packing_slip_wrapped": (38, 30, 24, {"location_verified": 29, "missing_evidence": 4, "not_required": 5}),
}


@pytest.mark.parametrize("name", list(DEMOS))
def test_demo_pdfs_end_to_end(name, cfg, rules):
    pdf = DEMO / f"{name}.pdf"
    rd, und, ext, interp, res = chain_pdf(pdf, cfg, rules)
    n, refs, distinct, counts = DEMOS[name]
    assert res["status"] == "evidenced"
    assert (res["summary"]["records"], res["summary"]["references"], res["summary"]["distinct_references"], res["summary"]["evidence_status"]) == (n, refs, distinct, counts)
    assert res["source_identity"]["source_digest"]["value"] == hashlib.sha256(pdf.read_bytes()).hexdigest()
    assert und["type_resolution"]["ml"]["model_version"] == "tfidf-logreg-378bf20cb5e6"


def test_demo_reference_total_is_153_and_all_verified(cfg, rules):
    total = verified = 0
    for name in DEMOS:
        res = chain_pdf(DEMO / f"{name}.pdf", cfg, rules)[-1]
        for r in res["records"]:
            for x in r["references"]:
                total += 1
                verified += x["reference_status"] == "location_verified"
    assert (total, verified) == (153, 153)


def test_ambiguous_wrapped_cells_have_no_evidence_but_keep_identity(cfg, rules):
    res = chain_pdf(DEMO / "demo_C2_packing_slip_wrapped.pdf", cfg, rules)[-1]
    miss = [r for r in res["records"] if r["evidence_status"] == "missing_evidence"]
    assert [r["target"]["path"] for r in miss] == ["item/p1_t1/p1_t1_r4/col_description", "item/p1_t1/p1_t1_r4/col_unit", "item/p1_t1/p1_t1_r5/col_description", "item/p1_t1/p1_t1_r5/col_unit"]
    for r in miss:
        assert r["value_status"]["interpretation_status"] == "ambiguous" and r["references"] == [] and r["page_context"]["page_number"] == 1 and r["candidate"]["alternatives"]


def test_purchase_order_headers_and_item_rows(cfg, rules):
    res = chain_pdf(DEMO / "demo_B_purchase_order.pdf", cfg, rules)[-1]
    by = {r["target"]["path"]: r for r in res["records"]}
    po = by["header/po_number"]
    assert po["candidate"]["raw_value"] == "PO-2015-140148" and po["evidence_status"] == "location_verified" and po["references"][0]["as_given"]["page_number"] == 1
    cur = by["header/currency"]                       # a bare '£' is ambiguous (rule Q4) but its location is valid: separate statuses
    assert cur["value_status"]["interpretation_status"] == "ambiguous" and cur["evidence_status"] == "location_verified"
    assert by["header/total_value"]["candidate"]["interpreted_value"] == "720.60"
    cells = [r for r in res["records"] if r["target"]["kind"] == "item_cell"]
    assert len(cells) == 10 and {r["target"]["row_id"] for r in cells} == {"p1_t1_r1", "p1_t1_r2"} and all(r["evidence_status"] == "location_verified" for r in cells)


def test_safe_refusal_pdf(cfg, rules):
    rd, und, ext, interp, res = chain_pdf(DEMO / "demo_D_safe_refusal.pdf", cfg, rules)
    assert und["type_resolution"]["status"] == "unresolved" and res["status"] == "not_evidenced" and res["records"] == []
    assert res["source_identity"]["source_digest"]["value"]                         # the document itself is still identified


def test_a_document_cannot_be_evidenced_with_another_documents_reading(cfg, rules):
    _, _, ext_a, interp_a, _ = chain_pdf(DEMO / "demo_A1_invoice.pdf", cfg, rules)
    rd_b = R.read_document(R.local_pdf_record(DEMO / "demo_B_purchase_order.pdf"))
    res = EV.build_evidence(interp_a, rd_b, ext_a)
    assert res["status"] == "rejected_inputs" and res["records"] == []


def test_evidence_of_one_file_is_invalid_against_a_changed_file(cfg, rules, tmp_path):
    pdf = DEMO / "demo_B_purchase_order.pdf"
    rd, und, ext, interp, _ = chain_pdf(pdf, cfg, rules)
    changed = tmp_path / "demo_B_changed.pdf"
    changed.write_bytes(pdf.read_bytes() + b"\n% a later edit")
    res = EV.build_evidence(interp, rd, ext, pdf_path=changed)
    assert res["source_identity"]["source_file_check"]["status"] == "digest_mismatch"
    with_refs = [r for r in res["records"] if r["references"]]
    assert len(with_refs) == 24 and all(r["evidence_status"] == "invalid_reference" for r in with_refs)
    assert res["source_identity"]["evidence_source_version"] == "sha256:" + hashlib.sha256(pdf.read_bytes()).hexdigest()      # never switched to the new file


def test_real_rotated_copy_of_a_demo_pdf_is_partially_verified_and_not_drawn(cfg, rules, tmp_path):
    import pymupdf
    sys.path.insert(0, str(ROOT / "evidence"))
    import evidence_render as RN
    src = DEMO / "demo_B_purchase_order.pdf"
    rot = tmp_path / "rot.pdf"
    with pymupdf.open(src) as doc:
        doc[0].set_rotation(90)
        doc.save(str(rot))
    rd, und, ext, interp, res = chain_pdf(rot, cfg, rules)
    assert rd["pages"][0]["rotation"] == 90 and res["status"] == "evidenced"
    with_refs = [r for r in res["records"] if r["references"]]
    assert len(with_refs) == 24 and all(r["evidence_status"] == "location_partially_verified" for r in with_refs)
    assert res["summary"]["failed_checks"] == {} and res["summary"]["unavailable_checks"] == {"EV-11": 27}
    info = RN.write_annotated_pdf(res, rd, rot, tmp_path / "rot_annotated.pdf")
    assert info["boxes_drawn"] == 0 and any("OI-25" in s for s in info["skipped"])


# ------------------------------------------------------------------------------------------------ command line
def test_cli_pdf_summary_and_json(tmp_path):
    out = tmp_path / "ev.json"
    code, so, se = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--summary", "--out", out)
    assert code == 0 and "evidenced (ok)  type=purchase_order" in so and "28 records" in so and "location_verified = source LOCATION support only" in so
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["stage"] == "evidence" and data["summary"]["evidence_status"] == {"location_verified": 24, "not_required": 4}
    code2, so2, _ = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--out", tmp_path / "ev2.json", "--summary")
    assert code2 == 0 and (tmp_path / "ev2.json").read_bytes() == out.read_bytes()      # the CLI output is byte-identical across runs (no timestamps)


def test_cli_safe_refusal_exit_1():
    code, so, _ = cli("--pdf", DEMO / "demo_D_safe_refusal.pdf", "--summary")
    assert code == 1 and "not_evidenced" in so


def test_cli_missing_model_is_an_error_not_a_fallback(tmp_path):
    empty = tmp_path / "no_models"
    empty.mkdir()
    code, so, se = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--models-dir", empty, "--summary")
    assert code == 2 and "ERROR" in se and "NOT used instead" in se and so == ""


def test_cli_clear_errors(tmp_path):
    code, _, se = cli("--reading-json", tmp_path / "nofile.json", "--extraction-json", tmp_path / "x.json", "--interpretation-json", tmp_path / "y.json")
    assert code == 2 and "ERROR: cannot read" in se and "Traceback" not in se
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"stage": "reading"}), encoding="utf-8")
    code, _, se = cli("--reading-json", bad, "--extraction-json", bad, "--interpretation-json", bad)
    assert code == 2 and "needs the interpretation result" in se and "Traceback" not in se
    code, _, se = cli("--summary")
    assert code == 2 and "give --pdf" in se
    code, _, se = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--reading-json", bad)
    assert code == 2 and "not both" in se


def test_cli_stored_json_files_digest_check_and_report(cfg, rules, tmp_path):
    pdf = DEMO / "demo_B_purchase_order.pdf"
    rd, und, ext, interp, _ = chain_pdf(pdf, cfg, rules)
    files = {}
    for name, obj in (("reading", rd), ("extraction", ext), ("interpretation", interp)):
        files[name] = tmp_path / f"{name}.json"
        files[name].write_text(json.dumps([obj], ensure_ascii=False), encoding="utf-8-sig")      # a list holding one result, saved with a byte-order mark
    args = ("--reading-json", files["reading"], "--extraction-json", files["extraction"], "--interpretation-json", files["interpretation"])
    code, so, _ = cli(*args, "--source-pdf", pdf, "--summary", "--report-dir", tmp_path / "rep")
    assert code == 0 and "file check: verified" in so and (tmp_path / "rep" / "evidence_report.html").exists()
    assert (tmp_path / "rep" / "demo_B_purchase_order_evidence_annotated.pdf").exists()
    changed = tmp_path / "changed.pdf"
    changed.write_bytes(pdf.read_bytes() + b"\n% edit")
    code, so, _ = cli(*args, "--source-pdf", changed, "--summary", "--report-dir", tmp_path / "rep2")
    assert code == 0 and "file check: digest_mismatch" in so and "invalid_reference" in so and "IC-3 fail" in so
    assert not (tmp_path / "rep2" / "changed_evidence_annotated.pdf").exists()                  # no highlight on another file
    html = (tmp_path / "rep2" / "evidence_report.html").read_text(encoding="utf-8")
    assert "<img" not in html and "differs from the evidence" in html
