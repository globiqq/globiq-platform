"""Stage 07 Output - the human-readable summary is a pure view of the JSON: every number, id and marker in it comes from the JSON and nothing else.

Run (from the project root):
    python -m pytest ragab_nlp/tests/output/test_output_summary.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import re
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import output_fixtures as X  # noqa: E402

S, O = X.S, X.O


@pytest.fixture()
def out(tmp_path):
    d = X.docs(tmp_path)
    return X.build(d)[0]


def test_summary_is_a_pure_function_of_the_json(out):
    snap = copy.deepcopy(out)
    a, b = S.render_summary(out), S.render_summary(copy.deepcopy(out))
    assert a == b and out == snap


def test_every_number_in_the_summary_equals_the_json(out):
    t = S.render_summary(out)
    a = out["attention"]
    assert f"candidates delivered: {a['candidates']} (header {a['header_candidates']}, item cells {a['item_cells']} in {a['item_rows']} row(s))" in t
    assert f"by evidence status: {a['by_evidence_status']}" in t and f"by interpretation status: {a['by_interpretation_status']}" in t
    assert f"candidates needing attention: {len(a['needs_attention'])}" in t and f"unmapped labels: {a['unmapped_labels']}" in t
    assert f"`{out['output_id']}`" in t and f"`{out['source_identity']['source_digest']['value']}`" in t
    assert f"**Processing outcome: `{out['output_status']['processing_outcome']}`**" in t


def test_every_candidate_appears_once_with_its_evidence_id(out):
    t = S.render_summary(out)
    for c in X.cands(out):
        assert t.count(f"`{c['evidence_id']}`") >= 1
    rows = [ln for ln in t.splitlines() if re.search(r"`ev_[0-9a-f]{16}` \|$", ln)]
    assert len(rows) == a_count(out)


def a_count(out):
    return out["attention"]["candidates"]


def test_question_mark_marks_exactly_the_unconfirmed_values(out):
    t = S.render_summary(out)
    marked = {m.group(1) for ln in t.splitlines() for m in [re.search(r"`(ev_[0-9a-f]{16})` \|$", ln)] if m and re.search(r"\| [^|]* \?\s*\|", ln)}
    expected = {c["evidence_id"] for c in X.cands(out) if c["extraction_state"] == "ambiguous" or c["value_status"]["interpretation_status"] in ("ambiguous", "invalid", "unsupported")
                or (isinstance(c["interpreted"].get("currency"), dict) and c["interpreted"]["currency"].get("status") == "ambiguous")}
    assert marked == expected and marked                                  # the fixture has an ambiguous currency and an ambiguous wrapped cell


def test_summary_never_claims_approval_or_correctness(out):
    t = S.render_summary(out).lower()
    assert "not approval" in t and "not human-reviewed" in t or "not a human review" in t
    for bad in ("approved by", "verified correct", "is correct", "has been matched", "a finding", "comparison result", "ready for comparison"):
        assert bad not in t


def test_missing_and_not_present_are_shown_as_dash_never_zero(out):
    t = S.render_summary(out)
    row = next(ln for ln in t.splitlines() if ln.startswith("| incoterms"))
    cells = [c.strip() for c in row.split("|")[1:-1]]
    assert cells[1] == "" and cells[2] == "-" and cells[3] == "not_present" and cells[4] == "not_required" and cells[5] == "-"


def test_refused_document_summary_shows_zero_candidates(tmp_path):
    d = X.docs(tmp_path)
    ext = {"stage": "extraction", "version": "0.1", "status": "type_unresolved", "reason": "document type unresolved", "document_id": d["reading"]["document_id"], "source": d["reading"]["source"],
           "config_version": "0.4.1", "document_identity": {"document_type": None, "type_source": None, "type_status": "unresolved", "type_conflict": None, "declared_type": None}, "header_fields": {}, "items": [],
           "candidates": [], "unmapped_candidates": [], "coverage": {}, "notes": [], "summary": {}}
    interp = X.I.interpret(copy.deepcopy(ext), X.I.load_rules())
    ev = X.EV.build_evidence(interp, d["reading"], ext)
    o = O.build_output(d["reading"], X.understanding_stub(d["reading"], detected=False, probability=0.2), ext, interp, ev)
    t = S.render_summary(o)
    assert "`not_processed`" in t and "candidates delivered: 0" in t and "none delivered" in t and "UNCALIBRATED score 0.2" in t


def test_rejected_intake_summary_renders_without_a_reading_result():
    intake = {"stage": "intake", "status": "rejected", "failure": {"code": "not_a_pdf", "message": "m"}, "document_id": "doc_abcdef012345", "file_name": "x.pdf", "size_bytes": 3, "content_sha256": "ab" * 32}
    t = S.render_summary(O.build_output(None, intake=intake))
    assert "`failed`" in t and "INTAKE_REJECTED" in t and "not run" in t


def test_pipes_and_newlines_in_values_do_not_break_the_table(out):
    t = copy.deepcopy(out)
    t["header_fields"][0]["raw_value"] = "a|b\nc"
    row = next(ln for ln in S.render_summary(t).splitlines() if "a\\|b / c" in ln)
    assert row.count("|") - row.count("\\|") == 8
