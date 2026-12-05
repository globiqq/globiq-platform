"""End-to-end: synthetic PDFs -> the seven EXISTING, unchanged stages (the real seven-stage walkthrough runner) -> Document Comparison.

Nothing is mocked: each PDF goes through Intake, Reading, Understanding (the primary ML classifier, threshold 0.26), Extraction, Interpretation, Evidence and Output. A document the classifier refuses
stays refused. The outputs go to a temporary folder; nothing is written into the repository.

Run (from the folder that contains ragab_nlp/):  python -m pytest ragab_nlp/tests/comparison/test_e2e_pipeline.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparison_support as S  # noqa: E402

from comparison.engine import compare as CE  # noqa: E402
from comparison.models import vocabulary as V  # noqa: E402
from comparison.pairing import pair_policy as PP  # noqa: E402

ROOT = S.ROOT
FIX = ROOT / "evaluation" / "comparison_fixtures"
RUNNER = ROOT / "evaluation" / "manual_review" / "run_seven_stage_walkthrough.py"
DOCS = ["grn_base", "po_base", "grn_ordered_differs", "grn_partial", "inv_base", "ps_base", "ps_partial", "so_base", "so_missing_cell", "REFUSED_DEMO_D"]


@pytest.fixture(scope="module")
def stage_outputs(tmp_path_factory):
    base = tmp_path_factory.mktemp("e2e")
    tmp = tmp_path_factory.mktemp("tmpdir")
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", TEMP=str(tmp), TMP=str(tmp))

    def run(doc):
        out = base / doc
        out.mkdir()
        p = subprocess.run([sys.executable, str(RUNNER), "--pdf", str(FIX / "pdfs" / (doc + ".pdf")), "--out", str(out)], cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        return doc, p.returncode, out / "07_output.json", p.stdout[-600:]

    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(run, DOCS))
    for doc, rc, path, tail in res:
        assert path.exists(), "seven-stage run produced no Output for %s (exit %s):\n%s" % (doc, rc, tail)
    return {doc: path for doc, rc, path, tail in res}


def manifest_claim(case_id):
    return PP.claim_from_fixture_manifest(FIX / "manifests" / (case_id + ".json"))


def run_case(outs, case_id, a, b):
    m = json.loads((FIX / "manifests" / (case_id + ".json")).read_text(encoding="utf-8"))
    return CE.compare_files(outs[a], outs[b], claim=manifest_claim(case_id), pair_id=m["pair_id"])


def test_fixture_pdfs_are_the_deterministic_rendering_of_their_specification():
    rc = subprocess.run([sys.executable, str(FIX / "build_fixtures.py"), "--check"], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace").returncode
    assert rc == 0
    idx = json.loads((FIX / "manifests" / "FIXTURE_INDEX.json").read_text(encoding="utf-8"))
    for doc, sha in idx["documents"].items():
        assert hashlib.sha256((FIX / "pdfs" / (doc + ".pdf")).read_bytes()).hexdigest() == sha


def test_every_output_is_a_valid_stage_07_document_bound_to_its_pdf(stage_outputs):
    for doc, path in stage_outputs.items():
        o = json.loads(path.read_text(encoding="utf-8"))
        assert [c["result"] for c in S.O.validate_output(o)] == ["pass"] * 5, doc
        assert o["source_identity"]["source_digest"]["value"] == hashlib.sha256((FIX / "pdfs" / (doc + ".pdf")).read_bytes()).hexdigest()


def test_the_golden_outputs_are_not_stale(stage_outputs):
    for doc, path in stage_outputs.items():
        g = S.GOLDEN / (doc + ".07_output.json")
        if g.exists():
            assert json.loads(g.read_text(encoding="utf-8"))["output_id"] == json.loads(path.read_text(encoding="utf-8"))["output_id"], doc


def test_classifier_refusal_is_preserved_end_to_end(stage_outputs):
    o = json.loads(stage_outputs["REFUSED_DEMO_D"].read_text(encoding="utf-8"))
    assert o["output_status"]["processing_outcome"] == "not_processed" and o["classification"]["document_type"] is None
    assert o["classification"]["score"]["threshold"] == 0.26 and o["classification"]["score"]["value"] < 0.26
    m = json.loads((FIX / "manifests" / "G11_refused_document.json").read_text(encoding="utf-8"))
    r = CE.compare_files(stage_outputs["REFUSED_DEMO_D"], stage_outputs["po_base"], claim=manifest_claim("G11_refused_document"), pair_id=m["pair_id"])
    assert r["eligibility"]["status"] == V.REFUSED and r["findings"] == [] and r["overall_assessment"]["status"] == V.S_NOT_RUN
    assert "DOCUMENT_NOT_PROCESSED" in [x["code"] for x in r["eligibility"]["reasons"]]


def test_matching_grn_and_po_are_matched_within_the_checked_scope(stage_outputs):
    r = run_case(stage_outputs, "G01_grn_po_matched", "grn_base", "po_base")
    assert r["overall_assessment"]["result_category"] == V.C_MATCHED and S.outcomes(r)["GP-01"] == V.MATCH
    assert r["relationship"]["independently_verified"] is False and [c["result"] for c in __import__("comparison.validation.result_check", fromlist=["x"]).validate_result(r)] == ["pass"] * 4


def test_a_genuine_quantity_discrepancy_is_reported_under_an_assumed_relationship(stage_outputs):
    r = run_case(stage_outputs, "G03_grn_ordered_quantity_differs", "grn_ordered_differs", "po_base")
    f = S.finding(r, "GP-12:TI-M101")
    assert f["outcome"] == V.MISMATCH and (f["sides"]["A"]["raw_value"], f["sides"]["B"]["raw_value"]) == ("500", "550")
    assert r["overall_assessment"]["result_category"] == V.C_POTENTIAL_MISMATCH


def test_a_partial_receipt_and_a_partial_shipment_are_left_to_a_human(stage_outputs):
    r = run_case(stage_outputs, "G04_grn_partial_receipt", "grn_partial", "po_base")
    assert S.finding(r, "GP-13:TI-M101")["outcome"] == V.REQUIRES_REVIEW
    r = run_case(stage_outputs, "IP04_invoice_packing_partial_shipment", "inv_base", "ps_partial")
    f = S.finding(r, "IP-12:BK-R201")
    assert f["outcome"] == V.REQUIRES_REVIEW and f["reason_codes"] == ["PARTIAL_SHIPMENT_DOCUMENTED"]


def test_same_template_invoice_and_packing_slip_are_still_compared_by_values_not_layout(stage_outputs):
    r = run_case(stage_outputs, "IP01_invoice_packing_same_template", "inv_base", "ps_base")
    assert r["overall_assessment"]["result_category"] == V.C_MATCHED and r["pair"]["pair_id"] == "invoice_packing_slip"


def test_a_suspicious_table_row_is_never_called_matched(stage_outputs):
    r = run_case(stage_outputs, "IS03_invoice_shipping_order_suspicious_row", "inv_base", "so_missing_cell")
    assert r["overall_assessment"]["result_category"] == V.C_INSUFFICIENT and not any(f["outcome"] == V.MISMATCH for f in r["findings"])
    assert r["processing_quality"]["B"]["untrusted_table_rows"]


def test_the_shipping_order_issuer_gap_is_visible(stage_outputs):
    r = run_case(stage_outputs, "IS01_invoice_shipping_order_matched", "inv_base", "so_base")
    f = S.finding(r, "IS-02")
    assert f["outcome"] == V.MISSING_VALUE and f["sides"]["B"]["present"] is False
