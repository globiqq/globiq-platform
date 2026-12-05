"""Comparison input validation, pair eligibility and relationship provenance (requirements 1-3).

Run (from the folder that contains ragab_nlp/):  python -m pytest ragab_nlp/tests/comparison -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import json
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparison_support as S  # noqa: E402

from comparison.engine import compare as CE  # noqa: E402
from comparison.models import vocabulary as V  # noqa: E402
from comparison.pairing import pair_policy as PP  # noqa: E402
from comparison.validation import input_validation as IV  # noqa: E402


def codes(result):
    return {r["code"] for r in result["eligibility"]["reasons"]}


# ------------------------------------------------------------------------------------------------------------- 1. input validation
def test_golden_outputs_are_valid_inputs():
    for name in ("grn_base", "po_base", "inv_base", "ps_base", "so_base", "cn_full"):
        v = IV.validate_output_document(S.golden(name))
        assert v["usable"], (name, v["issues"])
        assert [c["result"] for c in v["checks"]] == ["pass"] * 5


def test_not_a_json_object_is_refused_not_raised():
    v = IV.validate_output_document([1, 2])
    assert not v["usable"] and v["issues"][0]["code"] == "INPUT_INVALID"


def test_unknown_schema_version_is_refused_never_guessed():
    a, b = S.clone("grn_base"), S.clone("po_base")
    a["schema"]["version"] = "out-9.9"
    r = S.compare(a, b)
    assert r["eligibility"]["status"] == V.REFUSED and "INPUT_INVALID" in codes(r)
    assert r["findings"] == [] and r["overall_assessment"]["status"] == V.S_NOT_RUN


def test_tampered_output_is_detected_by_the_content_identity():
    a, b = S.clone("grn_base"), S.clone("po_base")
    S.header(a, "po_number")["raw_value"] = "PO000000"  # changed WITHOUT recomputing output_id
    r = S.compare(a, b)
    assert r["eligibility"]["status"] == V.REFUSED
    assert any("CHK-3" in x["detail"] for x in r["eligibility"]["reasons"])


def test_missing_digest_is_refused():
    a, b = S.clone("grn_base"), S.clone("po_base")
    a["source_identity"]["source_digest"]["value"] = None
    S.refresh(a)
    r = S.compare(a, b)
    assert r["eligibility"]["status"] == V.REFUSED and "INPUT_INVALID" in codes(r)


def test_unreadable_file_is_reported_as_invalid_input(tmp_path):
    good = tmp_path / "a.json"
    good.write_text(json.dumps(S.golden("grn_base")), encoding="utf-8")
    r = CE.compare_files(good, tmp_path / "does_not_exist.json", claim=PP.claim_unresolved())
    assert r["eligibility"]["status"] == V.REFUSED
    assert any("cannot read" in x["detail"] for x in r["eligibility"]["reasons"])


def test_invalid_json_file_is_reported(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    good = tmp_path / "a.json"
    good.write_text(json.dumps(S.golden("grn_base")), encoding="utf-8")
    r = CE.compare_files(good, bad, claim=PP.claim_unresolved())
    assert r["eligibility"]["status"] == V.REFUSED and "INPUT_INVALID" in codes(r)


# ------------------------------------------------------------------------------------------------------------- 2. pair eligibility
PAIR_DOCS = {"grn_po": ("grn_base", "po_base"), "invoice_packing_slip": ("inv_base", "ps_base"), "invoice_shipping_order": ("inv_base", "so_base"),
             "packing_slip_shipping_order": ("ps_base", "so_base"), "credit_note_invoice": ("cn_full", "inv_base")}


@pytest.mark.parametrize("pair_id", sorted(PAIR_DOCS))
def test_each_configured_pair_is_derived_from_the_document_types(pair_id):
    x, y = (S.golden(n) for n in PAIR_DOCS[pair_id])
    r = S.compare(x, y)
    assert r["eligibility"]["status"] == V.ELIGIBLE, r["eligibility"]
    assert r["pair"]["pair_id"] == pair_id


@pytest.mark.parametrize("pair_id", sorted(PAIR_DOCS))
def test_input_order_does_not_change_the_pair_or_the_findings(pair_id):
    x, y = (S.golden(n) for n in PAIR_DOCS[pair_id])
    r1, r2 = S.compare(x, y), S.compare(y, x)
    assert r1["pair"]["pair_id"] == r2["pair"]["pair_id"]
    assert S.outcomes(r1) == S.outcomes(r2)
    assert [f["sides"]["A"]["document_type"] for f in r1["findings"]] == [f["sides"]["A"]["document_type"] for f in r2["findings"]]


def test_the_rule_catalogue_adds_no_pair():
    cat = {p["id"] for p in PP.load_pair_catalogue()["pairs"]}
    assert cat == {"invoice_packing_slip", "invoice_shipping_order", "packing_slip_shipping_order", "credit_note_invoice", "grn_po"}
    assert set(PP.load_rules()["pairs"]) == cat
    for pid, rp in PP.load_rules()["pairs"].items():
        assert [rp["A"], rp["B"]] == next(p["types"] for p in PP.load_pair_catalogue()["pairs"] if p["id"] == pid)


@pytest.mark.parametrize("a,b", [("po_base", "inv_base"), ("cn_full", "po_base"), ("grn_base", "inv_base"), ("ps_base", "po_base"), ("so_base", "cn_full")])
def test_unsupported_combinations_are_refused_not_added(a, b):
    x, y = S.golden(a), S.golden(b)
    r = S.compare(x, y)
    assert r["eligibility"]["status"] == V.REFUSED and "PAIR_NOT_CONFIGURED" in codes(r)
    assert r["pair"] is None and r["findings"] == []


def test_two_documents_of_the_same_type_are_refused():
    x, y = S.clone("inv_base"), S.clone("inv_base")
    S.new_digest(y, "a")
    S.refresh(y)
    r = S.compare(x, y)
    assert "PAIR_NOT_CONFIGURED" in codes(r)


def test_explicit_pair_id_must_fit_the_documents():
    r = S.compare(S.golden("grn_base"), S.golden("po_base"), pair_id="invoice_packing_slip")
    assert "PAIR_TYPES_MISMATCH" in codes(r)
    r = S.compare(S.golden("grn_base"), S.golden("po_base"), pair_id="not_a_pair")
    assert "PAIR_NOT_CONFIGURED" in codes(r)


def test_the_same_pdf_is_not_compared_with_itself():
    r = S.compare(S.golden("grn_base"), S.clone("grn_base"))
    assert "SAME_DOCUMENT" in codes(r) and r["eligibility"]["status"] == V.REFUSED


def test_packing_slip_is_not_equated_with_packing_list():
    x = S.clone("ps_base")
    x["classification"]["document_type"] = "packing_list"
    S.refresh(x)
    r = S.compare(x, S.golden("inv_base"))
    assert r["eligibility"]["status"] == V.REFUSED and "PAIR_NOT_CONFIGURED" in codes(r)


def test_classifier_refusal_is_preserved_and_nothing_is_compared():
    r = S.compare(S.golden("REFUSED_DEMO_D"), S.golden("po_base"))
    reason = next(x for x in r["eligibility"]["reasons"] if x["code"] == "DOCUMENT_NOT_PROCESSED")
    assert "unresolved" in reason["detail"] and "0.26" in reason["detail"]
    assert r["findings"] == [] and r["overall_assessment"]["result_category"] is None
    assert r["processing_quality"]["first"]["processing_outcome"] == "not_processed"


# ------------------------------------------------------------------------------------------------------------- 3. relationship provenance
def test_synthetic_fixture_assumption_runs_and_is_never_verified():
    r = S.compare(S.golden("grn_base"), S.golden("po_base"))
    rel = r["relationship"]
    assert rel["mode"] == V.REL_SYNTHETIC and rel["independently_verified"] is False
    assert "NOT verified" in rel["label"] and "NOT proof" not in rel["label"]
    assert any("does not say the contents agree" in c for c in rel["caveats"])


def test_the_assumption_does_not_hide_a_real_discrepancy():
    g = S.clone("grn_base")
    S.set_value(S.header(g, "po_number"), "PO999999")
    S.refresh(g)
    r = S.compare(g, S.golden("po_base"))
    assert S.outcomes(r)["GP-01"] == V.MISMATCH and r["overall_assessment"]["result_category"] == V.C_POTENTIAL_MISMATCH


def test_fixture_claim_is_bound_to_the_document_bytes():
    g, p = S.golden("grn_base"), S.golden("po_base")
    other = S.clone("po_base")
    S.new_digest(other, "b")
    S.refresh(other)
    cl = S.claim(g, p, pair_id="grn_po")  # lists the ORIGINAL digests only
    r = CE.compare_documents(g, other, claim=cl, pair_id="grn_po")
    assert "RELATIONSHIP_CLAIM_INVALID" in codes(r)


def test_fixture_claim_needs_synthetic_true_and_the_right_pair():
    g, p = S.golden("grn_base"), S.golden("po_base")
    r = CE.compare_documents(g, p, claim=S.claim(g, p, synthetic=False))
    assert "RELATIONSHIP_CLAIM_INVALID" in codes(r)
    r = CE.compare_documents(g, p, claim=S.claim(g, p, pair_id="invoice_packing_slip"), pair_id=None)
    assert "RELATIONSHIP_CLAIM_INVALID" in codes(r)


def test_dataset_candidate_needs_the_experimental_flag():
    g, p = S.golden("grn_base"), S.golden("po_base")
    r = S.compare(g, p, rel_mode=V.REL_DATASET)
    assert "EXPERIMENTAL_MODE_REQUIRED" in codes(r) and r["eligibility"]["status"] == V.REFUSED
    r = S.compare(g, p, rel_mode=V.REL_DATASET, experimental=True)
    assert r["eligibility"]["status"] == V.ELIGIBLE
    assert r["relationship"]["mode"] == V.REL_DATASET and r["relationship"]["independently_verified"] is False
    assert "EXPERIMENTAL" in r["relationship"]["label"] and "RELATIONSHIP_EXPERIMENTAL_UNVERIFIED" in r["overall_assessment"]["qualifiers"]


def test_unresolved_relationship_refuses_an_authoritative_comparison():
    r = CE.compare_documents(S.golden("grn_base"), S.golden("po_base"), claim=None)
    assert r["relationship"]["mode"] == V.REL_UNRESOLVED and "RELATIONSHIP_UNRESOLVED" in codes(r)
    assert r["findings"] == [] and r["overall_assessment"]["status"] == V.S_NOT_RUN


def test_matching_reference_numbers_never_create_a_relationship():
    # identical clean documents, NO declared relationship: the engine must not link them by their equal PO number
    r = CE.compare_documents(S.golden("grn_base"), S.golden("po_base"))
    assert r["eligibility"]["status"] == V.REFUSED and r["findings"] == []


def test_no_verified_relationship_mode_exists():
    assert set(V.RELATIONSHIP_MODES) == {"synthetic_fixture_assumed", "dataset_candidate_unverified", "unresolved"}
    assert not any("verified" in m and "unverified" not in m for m in V.RELATIONSHIP_MODES)


def test_three_axes_are_reported_separately_never_as_one_flag():
    r = S.compare(S.golden("grn_base"), S.golden("po_base"))
    assert {"relationship", "overall_assessment", "processing_quality"} <= set(r)
    assert r["relationship"]["mode"] != r["overall_assessment"]["result_category"]
    assert r["processing_quality"]["A"]["processing_outcome"] == "processed"


def test_audit_manifest_claim_carries_the_audit_category_without_upgrading_it(tmp_path):
    m = {"sets": [{"set": "S9", "pair": "grn_po", "dataset_pair_status": "CATEGORY_3_similar_documents_relationship_not_confirmed", "title": "t",
                   "documents": [{"sha256_original_bytes": "a" * 64}, {"sha256_original_bytes": "b" * 64}]}]}
    p = tmp_path / "m.json"
    p.write_text(json.dumps(m), encoding="utf-8")
    c = PP.claim_from_audit(p, "S9")
    assert c["mode"] == V.REL_DATASET and c["source"]["audit_category"] == 3
    with pytest.raises(KeyError):
        PP.claim_from_audit(p, "S10")
