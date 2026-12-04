"""Stage 07 Output - core tests on small REAL stage results (real PDF, real Reading, real Interpretation and Evidence; hand-built Extraction and a stub Understanding).

They prove the documented behaviour of the assembler and its cross-stage checks on synthetic data: positive, negative, regression and determinism cases. They are not an accuracy measurement.

Run (from the project root):
    python -m pytest ragab_nlp/tests/output/test_output_core.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import hashlib
import json
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import output_fixtures as X  # noqa: E402

F, O, EV, I = X.F, X.O, X.EV, X.I
RULES = O.load_rules()
FORBIDDEN = set(RULES["forbidden_keys"])


@pytest.fixture()
def d(tmp_path):
    return X.docs(tmp_path)


@pytest.fixture()
def built(d):
    out, ev = X.build(d)
    return out, ev, d


# ------------------------------------------------------------------------------------------------ the happy path
def test_clean_document_is_processed_with_every_check_passing(built):
    out, ev, _ = built
    assert out["output_status"]["processing_outcome"] == "processed"
    assert out["output_status"]["human_review"] is None
    assert [c["result"] for c in out["consistency_checks"] if c["result"] == "fail"] == []
    assert {c["check"] for c in out["consistency_checks"]} == set(RULES["consistency_checks"])
    assert out["schema"]["version"] == "out-0.1" and out["schema"]["provisional"] is True


def test_native_stage_statuses_are_preserved_unchanged(built):
    out, ev, d = built
    s = out["output_status"]["stage_statuses"]
    assert s == {"intake": None, "reading": "completed", "understanding": "understood", "extraction": "extracted", "interpretation": "interpreted", "evidence": "evidenced"}


def test_every_evidence_record_appears_exactly_once_with_its_unchanged_id(built):
    out, ev, _ = built
    ids = [c["evidence_id"] for c in X.cands(out)]
    assert ids == [r["evidence_id"] for r in ev["records"]]
    assert len(set(ids)) == len(ids) == ev["summary"]["records"] == len(ev["index"])


def test_evidence_status_counts_equal_stage_06_summary(built):
    out, ev, _ = built
    assert out["attention"]["by_evidence_status"] == ev["summary"]["evidence_status"]
    assert out["attention"]["candidates"] == ev["summary"]["records"]


def test_raw_values_and_states_equal_extraction(built):
    out, ev, d = built
    for c in out["header_fields"]:
        t = c["target"]
        node = d["ext"]["header_fields"][t["field_id"]]
        node = node["instances"][t["instance_index"]] if t["kind"] == "header_field_instance" else node
        assert c["raw_value"] == node["raw_value"]
        if t["kind"] == "header_field":
            assert c["extraction_state"] == node["state"]
    for tab in out["item_tables"]:
        for r in tab["rows"]:
            src = next(x for ch in d["ext"]["items"] for x in ch["rows"] if x["row_id"] == r["row_id"])
            assert [(c["target"]["column_id"], c["raw_value"], c["extraction_state"]) for c in r["cells"]] == [(x["column"], x["raw_value"], x["state"]) for x in src["cells"]]


def test_interpreted_values_currency_and_assumptions_equal_interpretation(built):
    out, ev, d = built
    for c in out["header_fields"]:
        t = c["target"]
        if t["kind"] != "header_field":
            continue
        node = d["interp"]["header_fields"][t["field_id"]]
        i = c["interpreted"]
        assert (i["value"], i["type"], i["unit"], i["status"], i["rule_id"], i["reason"]) == (node["interpreted_value"], node["interpreted_type"], node["unit"], node["interpretation_status"], node["rule_id"], node["reason"])
        assert i["assumptions"] == node["assumptions"] and i["alternatives"] == node["alternatives"]
        assert i.get("currency") == node.get("currency")           # the currency object is carried unchanged (or absent in both)


def test_total_value_keeps_the_currency_object_interpretation_gave_it(built):
    out, ev, d = built
    cur = X.cand(out, "header/total_value")["interpreted"]["currency"]
    assert cur == d["interp"]["header_fields"]["total_value"]["currency"] and cur["code"] is None      # no code is invented (the real-PDF case with a bare symbol is in the ML integration tests)


def test_ambiguous_currency_stays_ambiguous_and_is_flagged(built):
    out, *_ = built
    c = X.cand(out, "header/currency")
    assert c["interpreted"]["status"] == "ambiguous" and c["interpreted"]["value"] is None and c["value_status"]["interpretation_status"] == "ambiguous"
    assert "CURRENCY_AMBIGUOUS" in [u["code"] for u in c["uncertainty"]]
    ids = [n["evidence_id"] for n in out["attention"]["needs_attention"]]
    assert c["evidence_id"] in ids
    assert c["evidence"]["evidence_status"] == "location_verified"       # a valid location does not make the value confirmed


def test_missing_value_is_not_zero_and_is_not_required_evidence(built):
    out, *_ = built
    c = X.cand(out, "header/incoterms")
    assert c["raw_value"] is None and c["extraction_state"] == "not_present" and c["interpreted"]["value"] is None
    assert c["evidence"]["evidence_status"] == "not_required" and c["evidence"]["references"] == [] and c["navigation"]["available"] is False


def test_conflicting_candidates_stay_separate_and_unmerged(built):
    out, *_ = built
    a, b = X.cand(out, "header/tax_amount#0"), X.cand(out, "header/tax_amount#1")
    assert (a["raw_value"], b["raw_value"]) == ("10.00", "12.00") and a["evidence_id"] != b["evidence_id"]
    assert a["target"]["kind"] == b["target"]["kind"] == "header_field_instance" and (a["target"]["instance_index"], b["target"]["instance_index"]) == (0, 1)
    assert not any(c["target"]["path"] == "header/tax_amount" for c in out["header_fields"])


def test_item_table_row_and_cell_identity_are_kept(built):
    out, ev, d = built
    assert [t["table_ids"] for t in out["item_tables"]] == [["p1_t1"], ["p2_t1"]]
    r1 = out["item_tables"][0]["rows"][0]
    assert (r1["row_id"], r1["table_id"], r1["page_number"], r1["alignment"]) == ("p1_t1_r1", "p1_t1", 1, "resolved")
    assert [c["target"]["path"] for c in r1["cells"]] == ["item/p1_t1/p1_t1_r1/col_quantity", "item/p1_t1/p1_t1_r1/col_description"]
    assert out["item_tables"][1]["rows"][0]["cells"][0]["evidence"]["references"][0]["as_given"]["page_number"] == 2


def test_ambiguous_wrapped_cell_has_missing_evidence_and_no_invented_location(built):
    out, *_ = built
    c = X.cand(out, "item/p1_t1/p1_t1_r2/col_description")
    assert c["evidence"]["evidence_status"] == "missing_evidence" and c["evidence"]["references"] == [] and c["evidence"]["location_precision"] == "none"
    assert c["evidence"]["page_context"]["page_number"] == 1 and c["navigation"] == {"available": False, "granularity": "none", "reason": c["navigation"]["reason"]}
    assert "bbox" not in json.dumps(c["evidence"]) and "EVIDENCE_MISSING" in [u["code"] for u in c["uncertainty"]]
    assert c["interpreted"]["alternatives"] and c["interpreted"]["value"] is None


def test_verified_candidate_offers_block_level_navigation_only(built):
    out, *_ = built
    c = X.cand(out, "header/total_value")
    assert c["navigation"]["available"] is True and c["navigation"]["granularity"] == "block" and c["evidence"]["location_precision"] == "block"
    assert c["evidence"]["references"][0]["as_given"]["bbox"] and c["evidence"]["references"][0]["checks"]


def test_provenance_of_stage_versions_and_rules_is_preserved(built):
    out, ev, _ = built
    c = X.cand(out, "header/total_value")
    assert c["provenance"] == next(r for r in ev["records"] if r["evidence_id"] == c["evidence_id"])["provenance"]
    sv = out["stage_versions"]
    assert sv["evidence"] == {"version": "0.1", "rules_version": "ev-0.1.0"} and sv["interpretation"]["rules_version"] == "interp-0.1.0"
    assert sv["output"] == {"stage_version": "0.1", "rules_version": "out-0.1.0", "schema_version": "out-0.1"}


def test_classification_carries_the_uncalibrated_score_and_statement(built):
    out, *_ = built
    cl = out["classification"]
    assert cl["document_type"] == "invoice" and cl["score"]["kind"] == "probability_uncalibrated" and cl["score"]["calibrated"] is False and cl["score"]["threshold"] == 0.26
    assert [a["type"] for a in cl["alternatives"]] == ["invoice", "receipt", "quote"] and "UNCALIBRATED" in cl["note"]


def test_source_identity_is_the_exact_pdf_digest_and_application_version_stays_null(built):
    out, ev, d = built
    sha = hashlib.sha256(Path(d["pdf"]).read_bytes()).hexdigest()
    si = out["source_identity"]
    assert si["source_digest"]["value"] == sha and si["evidence_source_version"] == f"sha256:{sha}" and si["application_document_version"] is None
    assert out["document"]["document_id"] == d["reading"]["document_id"] == si["document_id"]
    assert out["output_status"]["source_binding"] == "bound_not_rechecked" and "SOURCE_NOT_RECHECKED" in X.codes(out) and "APPLICATION_VERSION_NOT_SUPPLIED" in X.codes(out)


def test_pages_report_status_ocr_and_rotation(built):
    out, *_ = built
    assert [(p["page_number"], p["status"], p["needs_ocr"], p["rotation"]) for p in out["pages"]] == [(1, "text_readable", "no", 0), (2, "text_readable", "no", 0)]


# ------------------------------------------------------------------------------------------------ outcomes other than processed
def test_candidate_not_processed_gives_partial_not_missing(tmp_path):
    d = X.docs(tmp_path, clean=False)              # freight_charge has state not_processed_failed
    out, ev = X.build(d)
    c = X.cand(out, "header/freight_charge")
    assert out["output_status"]["processing_outcome"] == "partial"
    assert c["extraction_state"] == "not_processed_failed" and c["evidence"]["evidence_status"] == "not_available" and "CANDIDATE_NOT_PROCESSED" in [u["code"] for u in c["uncertainty"]]
    assert c["extraction_state"] != "not_present" and c["raw_value"] is None


def test_invalid_reference_is_kept_flagged_and_never_navigable(tmp_path):
    d = X.docs(tmp_path)

    def bad_quote(hdr, items, which):
        for e in X.F.evs(hdr["total_value"]):
            e["quote"] = "999.99 (tampered)"
    d2 = F.both(d, bad_quote)
    d2["und"] = d["und"]
    out, ev = X.build(d2)
    c = X.cand(out, "header/total_value")
    assert c["evidence"]["evidence_status"] == "invalid_reference" and c["navigation"]["available"] is False and c["raw_value"] == "720.60"
    assert "EVIDENCE_INVALID_REFERENCE" in [u["code"] for u in c["uncertainty"]] and "EV-09" in c["uncertainty"][-1]["detail"]
    assert [x["target"]["path"] for x in X.cands(out) if x["evidence"]["evidence_status"] == "invalid_reference"] == ["header/total_value"]          # exactly the damaged candidate
    assert out["output_status"]["processing_outcome"] == "processed"             # one invalid location does not fail the document
    assert out["attention"]["by_evidence_status"]["invalid_reference"] == 1


def test_rotated_page_is_partially_verified_and_not_navigable(tmp_path):
    d = X.docs(tmp_path, rotate_page2=True)
    out, ev = X.build(d)
    c = X.cand(out, "item/p2_t1/p2_t1_r1/col_quantity")
    assert c["evidence"]["evidence_status"] == "location_partially_verified" and c["navigation"]["available"] is False and "OI-25" in c["navigation"]["reason"]
    assert "PAGE_ROTATED" in X.codes(out) and out["attention"]["pages_rotated"] == [2] and out["output_status"]["processing_outcome"] == "processed"
    assert X.cand(out, "header/total_value")["navigation"]["available"] is True        # the unrotated page is unaffected


def test_scanned_page_simulated_gives_partial_and_is_not_recorded_as_missing(tmp_path):
    d = X.docs(tmp_path)
    d["reading"]["pages"][1].update(status="image_only", needs_ocr="yes")
    out, ev = X.build(d)
    assert out["output_status"]["processing_outcome"] == "partial" and "PAGE_NEEDS_OCR" in X.codes(out) and out["attention"]["pages_needing_ocr"] == [2]
    c = X.cand(out, "item/p2_t1/p2_t1_r1/col_quantity")
    assert c["evidence"]["evidence_status"] == "location_partially_verified" and c["navigation"]["available"] is False


def test_digest_mismatch_in_evidence_rejects_inputs_and_withholds_candidates(tmp_path):
    d = X.docs(tmp_path)
    other = Path(tmp_path) / "changed.pdf"
    other.write_bytes(Path(d["pdf"]).read_bytes() + b"\n% a later edit")
    out, ev = X.build(d, evidence_pdf=other)
    assert out["output_status"]["processing_outcome"] == "rejected_inputs" and out["output_status"]["source_binding"] == "digest_mismatch"
    assert out["header_fields"] == [] and out["item_tables"] == [] and out["attention"]["candidates"] == 0
    assert "SOURCE_DIGEST_MISMATCH" in X.codes(out) and out["source_identity"]["evidence_file_check"]["status"] == "digest_mismatch"
    assert out["source_identity"]["source_digest"]["value"] == hashlib.sha256(Path(d["pdf"]).read_bytes()).hexdigest()   # never migrated to the other file


def test_digest_mismatch_found_by_output_itself(tmp_path):
    d = X.docs(tmp_path)
    other = Path(tmp_path) / "changed.pdf"
    other.write_bytes(Path(d["pdf"]).read_bytes() + b"x")
    out, ev = X.build(d, pdf_path=other)
    assert out["output_status"]["processing_outcome"] == "rejected_inputs" and out["source_identity"]["output_file_check"]["status"] == "digest_mismatch"
    assert X.check(out, "OUT-V6")["result"] == "fail" and out["header_fields"] == []


def test_offered_pdf_that_matches_is_bound_and_rechecked(built, d):
    out, ev = X.build(d, pdf_path=d["pdf"])
    assert out["output_status"]["source_binding"] == "bound_and_rechecked" and X.check(out, "OUT-V6")["result"] == "pass" and "SOURCE_NOT_RECHECKED" not in X.codes(out)
    assert out["output_status"]["processing_outcome"] == "processed"


def test_stage_results_of_different_documents_are_rejected(d):
    ev = F.evidence(d)
    und = copy.deepcopy(d["und"])
    und["document_id"] = "doc_other0000000"
    out = O.build_output(d["reading"], und, d["ext"], d["interp"], ev)
    assert out["output_status"]["processing_outcome"] == "rejected_inputs" and "INPUTS_DIFFERENT_DOCUMENTS" in X.codes(out) and X.check(out, "OUT-V1")["result"] == "fail"
    assert out["header_fields"] == [] and out["item_tables"] == []


def test_evidence_that_rejected_its_inputs_is_rejected_here_too(d):
    interp = copy.deepcopy(d["interp"])
    interp["document_id"] = "doc_other0000000"
    ev = EV.build_evidence(interp, copy.deepcopy(d["reading"]), copy.deepcopy(d["ext"]))
    assert ev["status"] == "rejected_inputs"
    out = O.build_output(d["reading"], d["und"], d["ext"], interp, ev)
    assert out["output_status"]["processing_outcome"] == "rejected_inputs" and out["attention"]["candidates"] == 0


@pytest.mark.parametrize("status,code", [("type_unresolved", "TYPE_UNRESOLVED"), ("unsupported_type", "TYPE_UNSUPPORTED")])
def test_safe_refusal_has_zero_candidates(d, status, code):
    ext = {"stage": "extraction", "version": "0.1", "status": status, "reason": status.replace("_", " "), "document_id": d["reading"]["document_id"], "source": d["reading"]["source"], "config_version": "0.4.1",
           "document_identity": {"document_type": None, "type_source": None, "type_status": "unresolved", "document_reference": None, "document_version": None, "type_conflict": None, "declared_type": None},
           "header_fields": {}, "items": [], "candidates": [{"label_id": "lbl_x", "label_quote": "Number", "value_raw": "X-1"}], "unmapped_candidates": [], "coverage": {}, "notes": [], "summary": {}}
    interp = I.interpret(copy.deepcopy(ext), I.load_rules())
    ev = EV.build_evidence(interp, d["reading"], ext)
    und = X.understanding_stub(d["reading"], detected=False, probability=0.2)
    out = O.build_output(d["reading"], und, ext, interp, ev)
    assert out["output_status"]["processing_outcome"] == "not_processed" and code in X.codes(out)
    assert out["header_fields"] == [] and out["item_tables"] == [] and out["attention"]["candidates"] == 0 and out["not_covered"]["unmapped_candidates"] == []
    assert out["classification"]["document_type"] is None and out["classification"]["predicted_type"] == "invoice" and out["classification"]["status"] == "unresolved"
    assert out["output_status"]["stage_statuses"]["interpretation"] == "not_interpreted" and out["output_status"]["stage_statuses"]["evidence"] == "not_evidenced"
    assert X.check(out, "OUT-V8")["result"] == "pass"


def test_intake_rejection_fails_with_nothing_downstream():
    intake = {"stage": "intake", "status": "rejected", "failure": {"code": "not_a_pdf", "message": "no '%PDF-' header"}, "document_id": "doc_abcdef012345", "file_name": "x.pdf",
              "size_bytes": 17, "content_sha256": "ab" * 32}
    out = O.build_output(None, intake=intake)
    assert out["output_status"]["processing_outcome"] == "failed" and "INTAKE_REJECTED" in X.codes(out) and out["attention"]["candidates"] == 0
    assert out["output_status"]["stage_statuses"]["intake"] == "rejected" and out["output_status"]["stage_statuses"]["reading"] is None
    assert out["source_identity"]["source_digest"]["value"] == "ab" * 32 and out["pages"] == [] and not [c for c in out["consistency_checks"] if c["result"] == "fail"]


def test_reading_failure_is_failed_not_empty_document(d):
    rd = {"stage": "reading", "status": "failed", "failure": {"stage": "reading", "code": "cannot_open_pdf", "message": "boom"}, "document_id": "doc_abcdef012345", "source": {"local_file": "x.pdf"},
          "intake_content_sha256": "cd" * 32, "page_count": 0, "pages": [], "summary": {}}
    out = O.build_output(rd)
    assert out["output_status"]["processing_outcome"] == "failed" and "READING_FAILED" in X.codes(out) and "boom" in out["output_status"]["reason"] and out["attention"]["candidates"] == 0


def test_unknown_stage_status_is_surfaced_as_failed_never_success(d):
    ev = F.evidence(d)
    interp = copy.deepcopy(d["interp"])
    interp["status"] = "interpreted_with_magic"
    out = O.build_output(d["reading"], d["und"], d["ext"], interp, ev)
    assert out["output_status"]["processing_outcome"] == "failed" and "UNKNOWN_STAGE_STATUS" in X.codes(out)


def test_later_stage_not_completed_is_failed(d):
    ev = F.evidence(d)
    ev2 = copy.deepcopy(ev)
    ev2.update(status="not_evidenced", reason="forced", records=[], index={})
    out = O.build_output(d["reading"], d["und"], d["ext"], d["interp"], ev2)
    assert out["output_status"]["processing_outcome"] == "failed" and "STAGE_NOT_COMPLETED" in X.codes(out) and out["attention"]["candidates"] == 0


def test_extraction_not_processed_without_ocr_is_failed_and_with_ocr_is_not_processed(d):
    ext = copy.deepcopy(d["ext"])
    ext.update(status="not_processed", reason="no readable page", header_fields={}, items=[])
    interp = I.interpret(copy.deepcopy(ext), I.load_rules())
    ev = EV.build_evidence(interp, d["reading"], ext)
    assert O.build_output(d["reading"], d["und"], ext, interp, ev)["output_status"]["processing_outcome"] == "failed"
    rd = copy.deepcopy(d["reading"])
    for p in rd["pages"]:
        p.update(status="image_only", needs_ocr="yes")
    ev = EV.build_evidence(interp, rd, ext)
    out = O.build_output(rd, d["und"], ext, interp, ev)
    assert out["output_status"]["processing_outcome"] == "not_processed" and {"EXTRACTION_NOT_PROCESSED", "PAGE_NEEDS_OCR"} <= set(X.codes(out))


# ------------------------------------------------------------------------------------------------ the cross-stage checks catch contradictions (negative)
def _built_with_tamper(d, tamper):
    ev = F.evidence(d)
    ext, interp, und = copy.deepcopy(d["ext"]), copy.deepcopy(d["interp"]), d["und"]
    tamper(ev, ext, interp)
    return O.build_output(d["reading"], und, ext, interp, ev)


@pytest.mark.parametrize("name,tamper,failing", [
    ("evidence raw value differs from Extraction", lambda ev, e, i: ev["records"][0]["candidate"].__setitem__("raw_value", "TAMPERED"), "OUT-V3"),
    ("evidence interpreted value differs from Interpretation", lambda ev, e, i: ev["records"][0]["candidate"].__setitem__("interpreted_value", "999"), "OUT-V4"),
    ("evidence record dropped but still in summary", lambda ev, e, i: ev["records"].pop(), "OUT-V2"),
    ("an Extraction candidate that Evidence never saw", lambda ev, e, i: (e["header_fields"].__setitem__("po_number", {"field_id": "po_number", "level": "header", "raw_value": "PO-1", "state": "extracted", "evidence": None})), "OUT-V9"),
])
def test_a_contradiction_between_stages_fails_the_document_and_withholds_candidates(d, name, tamper, failing):
    out = _built_with_tamper(d, tamper)
    assert X.check(out, failing)["result"] == "fail", name
    assert out["output_status"]["processing_outcome"] == "failed" and "CONSISTENCY_CHECK_FAILED" in X.codes(out)
    assert out["header_fields"] == [] and out["item_tables"] == [] and out["attention"]["candidates"] == 0 and "withheld" in out["output_status"]["reason"]


def test_an_evidence_id_that_does_not_resolve_fails_check_v5(d):
    def t(ev, e, i):
        idx = ev["index"][ev["records"][0]["evidence_id"]]
        idx["source_digest"] = "0" * 64
    out = _built_with_tamper(d, t)
    assert X.check(out, "OUT-V5")["result"] == "fail" and out["output_status"]["processing_outcome"] == "failed"


def test_resolve_semantics_of_stage_06_are_used_unchanged(built):
    out, ev, d = built
    eid = X.cands(out)[0]["evidence_id"]
    assert EV.resolve(ev, eid, expected_source_digest=out["source_identity"]["source_digest"]["value"])["status"] == "resolved"
    assert EV.resolve(ev, eid, expected_source_digest="f" * 64)["status"] == "version_mismatch"


# ------------------------------------------------------------------------------------------------ vocabulary: no approval, match, finding, comparison, eligibility, success
def test_no_forbidden_key_exists_anywhere(built):
    out, *_ = built
    assert X.keys_anywhere(out).isdisjoint(FORBIDDEN)
    assert O.forbidden_key_paths(out, RULES) == []
    assert "success" not in out["output_status"] and not [k for k in X.keys_anywhere(out) if k.lower() in ("approved", "approval", "match", "finding", "findings", "comparison", "success")]


def test_top_level_keys_are_exactly_the_documented_ones(built):
    out, *_ = built
    assert set(out) == {"schema", "output_id", "output_status", "document", "source_identity", "application_supplied", "classification", "pages", "reading_summary", "header_fields", "item_tables",
                        "not_covered", "interpretation_context", "attention", "consistency_checks", "errors", "artifacts", "stage_versions", "semantics"}
    assert not {"comparison", "findings", "future_only", "eligibility"} & set(out)


@pytest.mark.parametrize("bad", ["approved", "match", "findings", "comparison", "success", "eligible", "decision", "future_only", "comparison_ready"])
def test_the_scanner_finds_a_forbidden_key_at_any_depth(built, bad):
    out, *_ = built
    t = copy.deepcopy(out)
    t["header_fields"][0]["evidence"][bad] = True
    assert O.forbidden_key_paths(t, RULES)


def test_human_review_must_be_null(built):
    out, *_ = built
    t = copy.deepcopy(out)
    t["output_status"]["human_review"] = {"by": "someone"}
    assert O.forbidden_key_paths(t, RULES)


# ------------------------------------------------------------------------------------------------ application-supplied identifiers
def test_application_slots_are_null_by_default(built):
    out, *_ = built
    assert out["application_supplied"] == {"attempt_id": None, "document_version_id": None, "processor_profile_revision": None}


def test_a_passed_label_is_echoed_and_changes_no_identity(d):
    plain, ev = X.build(d)
    given, _ = X.build(d, application_supplied={"attempt_id": "att-123", "document_version_id": "ver-9", "processor_profile_revision": "profile-r1"})
    assert given["application_supplied"] == {"attempt_id": "att-123", "document_version_id": "ver-9", "processor_profile_revision": "profile-r1"}
    assert given["output_id"] == plain["output_id"]                                                   # a content identity: labels do not enter it
    assert given["source_identity"] == plain["source_identity"] and given["source_identity"]["application_document_version"] is None
    assert [c["evidence_id"] for c in X.cands(given)] == [c["evidence_id"] for c in X.cands(plain)]
    assert {k: v for k, v in given.items() if k != "application_supplied"} == {k: v for k, v in plain.items() if k != "application_supplied"}


@pytest.mark.parametrize("bad", [{"nonsense": "x"}, {"attempt_id": ""}, {"attempt_id": "  "}, {"attempt_id": "a\nb"}, {"attempt_id": "x" * 129}, {"attempt_id": 12}, {"document_version_id": ["v"]}])
def test_malformed_application_labels_are_a_caller_error(d, bad):
    with pytest.raises(ValueError):
        X.build(d, application_supplied=bad)


def test_nothing_is_generated_when_no_label_is_passed(built):
    out, *_ = built
    assert all(v is None for v in out["application_supplied"].values())
    assert "attempt" not in json.dumps(out["source_identity"]) and out["source_identity"]["application_document_version"] is None


# ------------------------------------------------------------------------------------------------ determinism, identity and read-only
def test_two_builds_are_byte_identical_and_hold_no_timestamp(d):
    a, _ = X.build(d)
    b, _ = X.build(d)
    assert X.dumps(a) == X.dumps(b) and a["output_id"] == b["output_id"]
    assert not {"processed_at", "generated_at", "timestamp", "created_at"} & X.keys_anywhere(a)


def test_output_id_is_a_content_identity(d, tmp_path):
    a, _ = X.build(d)
    assert a["output_id"].startswith("out_") and len(a["output_id"]) == 20
    t = copy.deepcopy(a)
    t["header_fields"][0]["raw_value"] = "changed"
    assert O.compute_output_id(t, RULES) != a["output_id"]
    t2 = copy.deepcopy(a)
    t2["application_supplied"]["attempt_id"] = "z"
    t2["artifacts"] = [{"kind": "k"}]
    assert O.compute_output_id(t2, RULES) == a["output_id"]


def test_a_different_pdf_gives_a_different_output_id(tmp_path):
    p1, p2 = tmp_path / "a", tmp_path / "b"
    p1.mkdir(), p2.mkdir()
    d1 = X.docs(p1)
    d2 = X.docs(p2, second_page=False)
    o1, _ = X.build(d1)
    o2, _ = X.build(d2)
    assert o1["source_identity"]["source_digest"]["value"] != o2["source_identity"]["source_digest"]["value"] and o1["output_id"] != o2["output_id"]


def test_build_output_does_not_modify_any_input(d):
    ev = F.evidence(d)
    snap = copy.deepcopy((d["reading"], d["und"], d["ext"], d["interp"], ev))
    O.build_output(d["reading"], d["und"], d["ext"], d["interp"], ev, application_supplied={"attempt_id": "a"})
    assert (d["reading"], d["und"], d["ext"], d["interp"], ev) == snap


def test_the_output_shares_no_mutable_object_with_the_inputs(d):
    ev = F.evidence(d)
    out = O.build_output(d["reading"], d["und"], d["ext"], d["interp"], ev)
    out["header_fields"][0]["evidence"]["references"][0]["as_given"]["quote"] = "mutated after the fact"
    assert d["interp"]["header_fields"]["invoice_number"]["evidence"][0]["quote"] == "INV-2024-001" and ev["records"][0]["references"][0]["as_given"]["quote"] == "INV-2024-001"


def test_the_pdf_is_never_modified(d):
    before = hashlib.sha256(Path(d["pdf"]).read_bytes()).hexdigest()
    X.build(d, pdf_path=d["pdf"])
    assert hashlib.sha256(Path(d["pdf"]).read_bytes()).hexdigest() == before


# ------------------------------------------------------------------------------------------------ caller errors
def test_a_result_of_the_wrong_stage_is_a_caller_error(d):
    ev = F.evidence(d)
    with pytest.raises(ValueError, match="reading result"):
        O.build_output(d["ext"], d["und"], d["ext"], d["interp"], ev)
    with pytest.raises(ValueError, match="evidence result"):
        O.build_output(d["reading"], d["und"], d["ext"], d["interp"], d["interp"])
    with pytest.raises(ValueError):
        O.build_output(None)


def test_a_missing_stage_result_for_a_read_document_is_a_caller_error(d):
    with pytest.raises(ValueError, match="Understanding, Extraction, Interpretation and Evidence"):
        O.build_output(d["reading"], d["und"], d["ext"], d["interp"], None)


# ------------------------------------------------------------------------------------------------ artifacts (links, not renderings)
def test_artifacts_are_listed_with_sha256_and_a_missing_one_is_flagged_inside_its_entry(d, tmp_path):
    f = tmp_path / "evidence_report.html"
    f.write_text("<html>report</html>", encoding="utf-8")
    out, _ = X.build(d, artifacts=[{"kind": "evidence_report_html", "path": f}, {"kind": "evidence_annotated_pdf", "path": tmp_path / "missing.pdf"}], artifact_base=tmp_path)
    a, b = out["artifacts"]
    assert a["file"] == "evidence_report.html" and a["exists"] and a["sha256"] == hashlib.sha256(f.read_bytes()).hexdigest() and a["belongs_to"]["source_digest"] == out["source_identity"]["source_digest"]["value"]
    assert b["exists"] is False and b["sha256"] is None and b["issue"]["code"] == "ARTIFACT_MISSING" and "issue" not in a
    plain, _ = X.build(d)
    assert plain["output_id"] == out["output_id"] and plain["artifacts"] == []                  # artifact locations never enter the content identity


# ------------------------------------------------------------------------------------------------ schema, unknown-field tolerance and --check
def test_every_output_validates_against_the_schema(built):
    out, *_ = built
    assert O.validate_schema(out) == []
    assert X.check(out, "OUT-V10")["result"] == "pass"


def test_the_schema_rejects_a_wrong_outcome_a_bad_id_and_a_non_null_human_review(built):
    out, *_ = built
    for path, value in ((("output_status", "processing_outcome"), "success"), (("output_id",), "abc"), (("output_status", "human_review"), {"x": 1}), (("schema", "version"), "out-9")):
        t = copy.deepcopy(out)
        node = t
        for k in path[:-1]:
            node = node[k]
        node[path[-1]] = value
        assert O.validate_schema(t), path


def test_a_consumer_ignoring_unknown_fields_still_reads_the_document(built):
    out, *_ = built
    t = copy.deepcopy(out)
    t["a_future_field"] = {"x": 1}
    t["header_fields"][0]["a_future_field"] = [1]
    assert O.validate_schema(t) == []
    reader = lambda doc: (doc["output_status"]["processing_outcome"], len(doc["header_fields"]))  # noqa: E731  (a stub consumer that reads only what it knows)
    assert reader(t) == reader(out)


def test_check_accepts_an_untouched_document(built):
    out, *_ = built
    assert [c["result"] for c in O.validate_output(out)] == ["pass"] * 5


@pytest.mark.parametrize("mutate,failing", [
    (lambda t: t["header_fields"][0].__setitem__("raw_value", "edited later"), "CHK-3"),
    (lambda t: t["header_fields"][0]["evidence"].__setitem__("approved", True), "CHK-2"),
    (lambda t: t["output_status"].__setitem__("processing_outcome", "success"), "CHK-1"),
    (lambda t: t["attention"].__setitem__("candidates", 3), "CHK-4"),
    (lambda t: t["output_status"].__setitem__("processing_outcome", "not_processed"), "CHK-5"),
])
def test_check_detects_a_document_changed_after_it_was_produced(built, mutate, failing):
    out, *_ = built
    t = copy.deepcopy(out)
    mutate(t)
    res = {c["check"]: c["result"] for c in O.validate_output(t)}
    assert res[failing] == "fail"


def test_check_rejects_a_file_that_is_not_an_output_object():
    assert O.validate_output([1, 2])[0]["result"] == "fail"


# ------------------------------------------------------------------------------------------------ catalogue / uncatalogued item columns
def test_an_uncatalogued_column_is_flagged_and_not_given_a_catalogue_id(d):
    ev = F.evidence(d)
    interp = copy.deepcopy(d["interp"])
    ext = copy.deepcopy(d["ext"])
    # Interpretation marks catalogued columns with original_field_name; an uncatalogued column has None
    for cell in interp["items"][0]["rows"][0]["cells"]:
        if cell["field_id"] == "col_description":
            cell["original_field_name"] = None
    ev2 = EV.build_evidence(interp, copy.deepcopy(d["reading"]), ext)
    out = O.build_output(d["reading"], d["und"], ext, interp, ev2)
    c = next(x for x in X.cands(out) if x["target"]["kind"] == "item_cell" and x["target"]["row_id"] == "p1_t1_r1" and x["target"]["column_id"] == "col_description")
    assert c["target"]["catalogued"] is False and "UNCATALOGUED_COLUMN" in [u["code"] for u in c["uncertainty"]] and c["target"]["field_id"] == "col_description"


def test_a_document_without_any_unmapped_label_lists_none(built):
    out, *_ = built
    assert out["not_covered"]["unmapped_candidates"] == [] and out["attention"]["unmapped_labels"] == 0 and "UNMAPPED_LABEL" not in X.codes(out)


def test_unmapped_labels_are_listed_with_their_reference_as_given(d):
    ext = copy.deepcopy(d["ext"])
    ref = F.ref(d["reading"], 1, "Tax 10", "10.00")
    ext["unmapped_candidates"] = [{"label_id": "lbl_requested_by", "label_quote": "REQUESTED BY", "value_raw": "Anne", "page_number": 1, "method": "block_below_label", "maps_to": None, "evidence": ref}]
    interp = I.interpret(copy.deepcopy(ext), I.load_rules())
    ev = EV.build_evidence(interp, copy.deepcopy(d["reading"]), copy.deepcopy(ext))
    out = O.build_output(d["reading"], d["und"], ext, interp, ev)
    assert out["not_covered"]["unmapped_candidates"] == ext["unmapped_candidates"] and out["attention"]["unmapped_labels"] == 1 and "UNMAPPED_LABEL" in X.codes(out)
    assert out["output_status"]["processing_outcome"] == "processed"
