"""Failure/refusal results, output determinism, JSON-schema validation, report accuracy and the command line (requirements 9-12).

Run (from the folder that contains ragab_nlp/):  python -m pytest ragab_nlp/tests/comparison -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import json
import re
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparison_support as S  # noqa: E402

from comparison import run_comparison as CLI  # noqa: E402
from comparison.engine import compare as CE  # noqa: E402
from comparison.pairing import pair_policy as PP  # noqa: E402
from comparison.models import vocabulary as V  # noqa: E402
from comparison.reporting import report as RP  # noqa: E402
from comparison.validation import result_check as RC  # noqa: E402

PAIRS = [("grn_base", "po_base"), ("grn_partial", "po_base"), ("grn_missing_cell", "po_base"), ("inv_base", "ps_base"), ("inv_base", "ps_partial"), ("inv_base", "so_base"),
         ("ps_base", "so_base"), ("cn_full", "inv_base"), ("REFUSED_DEMO_D", "po_base"), ("po_base", "inv_base")]


def results():
    return [S.compare(S.golden(a), S.golden(b)) for a, b in PAIRS]


def fails(result):
    return [c for c in RC.validate_result(result) if c["result"] == "fail"]


# ------------------------------------------------------------------------------------------------------------- 11. JSON schema + invariants
@pytest.mark.parametrize("i", range(len(PAIRS)))
def test_every_result_validates_against_the_schema_and_the_invariants(i):
    r = results()[i]
    checks = RC.validate_result(r)
    assert [c["result"] for c in checks] == ["pass"] * 4, checks


def tamper(r, fn):
    r = copy.deepcopy(r)
    fn(r)
    r["comparison_id"] = RC.compute_comparison_id(r)  # a consistent id, so only the intended invariant is hit
    return r


def test_the_result_checker_rejects_over_claiming():
    base = S.compare(S.golden("grn_base"), S.golden("po_base"))
    assert not fails(base)
    # 1 a verified relationship
    bad = tamper(base, lambda r: r["relationship"].__setitem__("independently_verified", True))
    assert any(c["check"] == "RES-1" for c in fails(bad))
    # 2 an approval key anywhere
    bad = tamper(base, lambda r: r["overall_assessment"].__setitem__("approved", True))
    assert any(c["check"] == "RES-2" for c in fails(bad))
    # 3 stale identity
    bad = copy.deepcopy(base)
    bad["limitations"].append("changed")
    assert any(c["check"] == "RES-3" for c in fails(bad))
    # 4 matched although a finding needs review
    bad = tamper(base, lambda r: r["findings"][0].update(outcome="REQUIRES_REVIEW"))
    assert any(c["check"] == "RES-4" for c in fails(bad))
    # 5 invented evidence on an absent value
    absent = next(f for f in base["findings"] if not f["sides"]["A"]["present"])
    bad = tamper(base, lambda r: next(f for f in r["findings"] if f["finding_id"] == absent["finding_id"])["sides"]["A"].update(evidence_id="ev_" + "0" * 16))
    assert any(c["check"] == "RES-4" and "invented" in c["detail"] for c in fails(bad))
    # 6 a present value without evidence
    bad = tamper(base, lambda r: r["findings"][0]["sides"]["A"].update(evidence_id=None))
    assert fails(bad)
    # 7 matched with a document that was not fully processed
    bad = tamper(base, lambda r: r["processing_quality"]["A"].update(processing_outcome="partial"))
    assert any(c["check"] == "RES-4" for c in fails(bad))
    # 8 a refused comparison that still carries findings
    refused = S.compare(S.golden("REFUSED_DEMO_D"), S.golden("po_base"))
    bad = tamper(refused, lambda r: r.update(findings=base["findings"][:1]))
    assert fails(bad)
    # 9 unknown relationship mode
    bad = tamper(base, lambda r: r["relationship"].__setitem__("mode", "verified"))
    assert fails(bad)


def test_a_non_object_result_fails_cleanly():
    assert RC.validate_result([])[0]["result"] == "fail"


# ------------------------------------------------------------------------------------------------------------- 9. failure and refusal results
def test_refusals_have_no_findings_no_category_and_say_why():
    for a, b, code in (("REFUSED_DEMO_D", "po_base", "DOCUMENT_NOT_PROCESSED"), ("po_base", "inv_base", "PAIR_NOT_CONFIGURED")):
        r = S.compare(S.golden(a), S.golden(b))
        assert r["eligibility"]["status"] == V.REFUSED and r["findings"] == []
        assert r["overall_assessment"]["status"] == V.S_NOT_RUN and r["overall_assessment"]["result_category"] is None
        assert code in [x["code"] for x in r["eligibility"]["reasons"]]
        assert [u["code"] for u in r["unresolved_issues"]] == [x["code"] for x in r["eligibility"]["reasons"]]
        assert not fails(r)


def test_a_refused_comparison_still_reports_the_document_processing_quality():
    r = S.compare(S.golden("REFUSED_DEMO_D"), S.golden("po_base"))
    q = r["processing_quality"]["first"]
    assert q["processing_outcome"] == "not_processed" and q["classification_status"] == "unresolved" and q["classifier_threshold"] == 0.26


def test_failed_and_rejected_outputs_are_refused_like_refusals():
    for outcome in ("failed", "rejected_inputs"):
        g = S.clone("REFUSED_DEMO_D")
        g["output_status"]["processing_outcome"] = outcome
        S.refresh(g)
        r = S.compare(g, S.golden("po_base"))
        assert r["eligibility"]["status"] == V.REFUSED and "DOCUMENT_NOT_PROCESSED" in [x["code"] for x in r["eligibility"]["reasons"]]


def test_a_partial_document_is_compared_but_can_never_be_matched():
    g = S.clone("grn_base")
    g["output_status"]["processing_outcome"] = "partial"
    S.refresh(g)
    r = S.compare(g, S.golden("po_base"))
    assert r["eligibility"]["status"] == V.ELIGIBLE and r["overall_assessment"]["result_category"] == V.C_INSUFFICIENT
    assert any("processing outcome is partial" in b for b in r["overall_assessment"]["blocking_reasons"])


# ------------------------------------------------------------------------------------------------------------- 10. determinism
def test_the_result_is_byte_identical_on_every_run():
    for a, b in PAIRS[:6]:
        j1 = json.dumps(S.compare(S.golden(a), S.golden(b)), sort_keys=False)
        j2 = json.dumps(S.compare(S.golden(a), S.golden(b)), sort_keys=False)
        assert j1 == j2


def test_the_report_is_deterministic_and_has_no_timestamp():
    r = S.compare(S.golden("grn_partial"), S.golden("po_base"))
    t1, t2 = RP.render_markdown(r), RP.render_markdown(copy.deepcopy(r))
    assert t1 == t2 and not re.search(r"\b20\d\d-\d\d-\d\d[ T]\d\d:\d\d", t1)


def test_the_comparison_id_is_a_content_identity():
    a = S.compare(S.golden("grn_base"), S.golden("po_base"))
    b = S.compare(S.golden("grn_partial"), S.golden("po_base"))
    assert a["comparison_id"] != b["comparison_id"] and a["comparison_id"] == S.compare(S.golden("grn_base"), S.golden("po_base"))["comparison_id"]


# ------------------------------------------------------------------------------------------------------------- 12. report accuracy
def test_report_states_the_three_axes_and_never_claims_approval_or_verification():
    for r in results():
        text = RP.render_markdown(r)
        low = text.lower()
        assert "not an approval" in low and "relationship provenance" in low
        assert not re.search(r"\bapproved\b|\bcertified\b|\bcompliant\b", low)
        assert "independently verified: **no**" in low or r["relationship"]["mode"] == V.REL_UNRESOLVED
        assert "verified: **yes" not in low


def test_report_counts_and_sections_agree_with_the_result():
    r = S.compare(S.golden("grn_partial"), S.golden("po_base"))
    text = RP.render_markdown(r)
    for f in r["findings"]:
        assert f["rule_id"] in text
    sections = {m.group(1): m.group(2) for m in re.finditer(r"## \d+\. ([^\n]+)\n(.*?)(?=\n## |\Z)", text, re.S)}
    review = sections["What needs human review"]
    assert "GP-13" in review and "RECEIVED_LESS_THAN_ORDERED" in review and "468" in review and "550" in review
    assert "| GP-13 | TI-M101 |" not in sections["What matched"] and "| GP-13 | TI-M102 |" in sections["What matched"]
    assert "POTENTIAL MISMATCH" in sections["Overall (field-outcome axis)"]
    for key in ("first", "second"):
        assert r["inputs"][key]["source_digest"] in text and r["inputs"][key]["output_id"] in text
    for f in r["findings"]:
        for tag in ("A", "B"):
            if f["sides"][tag]["present"]:
                assert f["sides"][tag]["evidence_id"] in text


def test_report_of_a_refusal_says_not_run_and_gives_the_reason():
    text = RP.render_markdown(S.compare(S.golden("REFUSED_DEMO_D"), S.golden("po_base")))
    assert "NOT RUN" in text and "DOCUMENT_NOT_PROCESSED" in text and "0.2501" in text and "0.26" in text and "*none*" in text


def test_report_marks_assumed_and_experimental_relationships():
    assert "ASSUMED - synthetic test fixture" in RP.render_markdown(S.compare(S.golden("grn_base"), S.golden("po_base")))
    exp = RP.render_markdown(S.compare(S.golden("grn_base"), S.golden("po_base"), rel_mode=V.REL_DATASET, experimental=True))
    assert "EXPERIMENTAL - unverified dataset candidate" in exp


def test_matched_report_still_lists_what_was_not_compared():
    text = RP.render_markdown(S.compare(S.golden("grn_base"), S.golden("po_base")))
    assert "MATCHED WITHIN CHECKED SCOPE" in text and "GP-03" in text and "UNITS_NOT_STATED" in text


# ------------------------------------------------------------------------------------------------------------- command line
def write(tmp, name, doc):
    p = tmp / name
    p.write_text(json.dumps(doc), encoding="utf-8")
    return str(p)


def manifest(tmp, *docs, pair=None):
    m = {"fixture_id": "cli-test", "case_id": "cli", "synthetic": True, "pair_id": pair, "relationship": {"statement": "test"}, "documents": [{"sha256": d["source_identity"]["source_digest"]["value"]} for d in docs]}
    p = tmp / "manifest.json"
    p.write_text(json.dumps(m), encoding="utf-8")
    return str(p)


def test_cli_compares_two_files_and_writes_both_artifacts(tmp_path, capsys):
    g, p = S.golden("grn_base"), S.golden("po_base")
    rc = CLI.main(["--a", write(tmp_path, "a.json", g), "--b", write(tmp_path, "b.json", p), "--fixture-manifest", manifest(tmp_path, g, p, pair="grn_po"),
                   "--out-json", str(tmp_path / "r.json"), "--out-report", str(tmp_path / "r.md")])
    assert rc == 0
    res = json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))
    assert res["overall_assessment"]["result_category"] == V.C_MATCHED and (tmp_path / "r.md").read_text(encoding="utf-8").startswith("# Document comparison report")
    assert CLI.main(["--check", str(tmp_path / "r.json")]) == 0
    assert "CHECK RESULT: PASS" in capsys.readouterr().out


def test_cli_without_a_relationship_refuses_with_exit_code_1(tmp_path):
    g, p = S.golden("grn_base"), S.golden("po_base")
    rc = CLI.main(["--a", write(tmp_path, "a.json", g), "--b", write(tmp_path, "b.json", p), "--out-json", str(tmp_path / "r.json"), "--out-report", str(tmp_path / "r.md")])
    assert rc == 1 and json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))["eligibility"]["status"] == "refused"


def test_cli_dataset_candidate_needs_experimental(tmp_path):
    g, p = S.golden("grn_base"), S.golden("po_base")
    audit = {"sets": [{"set": "S1", "pair": "grn_po", "dataset_pair_status": "CATEGORY_2_x", "documents": [{"sha256_original_bytes": g["source_identity"]["source_digest"]["value"]}, {"sha256_original_bytes": p["source_identity"]["source_digest"]["value"]}]}]}
    ap = tmp_path / "audit.json"
    ap.write_text(json.dumps(audit), encoding="utf-8")
    base = ["--a", write(tmp_path, "a.json", g), "--b", write(tmp_path, "b.json", p), "--audit-manifest", str(ap), "--audit-set", "S1", "--out-json", str(tmp_path / "r.json"), "--out-report", str(tmp_path / "r.md")]
    assert CLI.main(base) == 1
    assert "EXPERIMENTAL_MODE_REQUIRED" in (tmp_path / "r.json").read_text(encoding="utf-8")
    assert CLI.main(base + ["--experimental"]) == 0


def test_cli_check_fails_on_a_tampered_result_and_argument_errors_exit_2(tmp_path, capsys):
    res = S.compare(S.golden("grn_base"), S.golden("po_base"))
    res["relationship"]["independently_verified"] = True
    (tmp_path / "bad.json").write_text(json.dumps(res), encoding="utf-8")
    assert CLI.main(["--check", str(tmp_path / "bad.json")]) == 2
    with pytest.raises(SystemExit) as e:
        CLI.main(["--a", "x"])
    assert e.value.code == 2
    assert CLI.main(["--a", str(tmp_path / "missing.json"), "--b", str(tmp_path / "missing2.json")]) == 1  # unreadable inputs are a refusal, not a crash


def test_cli_strict_units_turns_a_unitless_match_into_not_comparable(tmp_path):
    g, p = S.golden("grn_base"), S.golden("po_base")
    rc = CLI.main(["--a", write(tmp_path, "a.json", g), "--b", write(tmp_path, "b.json", p), "--fixture-manifest", manifest(tmp_path, g, p), "--strict-units", "--out-json", str(tmp_path / "r.json"), "--out-report", str(tmp_path / "r.md")])
    res = json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))
    assert rc == 0 and res["overall_assessment"]["result_category"] == V.C_NOT_COMPARABLE and res["engine"]["options"]["strict_units"] is True


def test_the_comparison_id_does_not_depend_on_where_the_input_files_are(tmp_path):
    from comparison.engine import compare as CE
    from comparison.pairing import pair_policy as PP
    g, p = S.golden("grn_base"), S.golden("po_base")
    claim = S.claim(g, p, pair_id="grn_po")
    ids = set()
    for sub in ("one", "two"):
        d = tmp_path / sub
        d.mkdir()
        a, b = write(d, "a.json", g), write(d, "b.json", p)
        r = CE.compare_files(a, b, claim=claim, pair_id="grn_po")
        assert r["inputs"]["first"]["output_file"] == a  # the location IS reported ...
        ids.add(r["comparison_id"])
        assert not fails(r)
    assert len(ids) == 1  # ... but it is not part of the identity


def test_files_saved_by_windows_powershell_with_a_byte_order_mark_are_read(tmp_path, capsys):
    res = S.compare(S.golden("grn_base"), S.golden("po_base"))
    bom = tmp_path / "bom.json"
    bom.write_text(json.dumps(res), encoding="utf-8-sig")  # what `Set-Content -Encoding UTF8` writes in Windows PowerShell 5.1
    assert CLI.main(["--check", str(bom)]) == 0
    g = tmp_path / "g.json"
    g.write_text(json.dumps(S.golden("grn_base")), encoding="utf-8-sig")
    p = tmp_path / "p.json"
    p.write_text(json.dumps(S.golden("po_base")), encoding="utf-8-sig")
    r = CE.compare_files(g, p, claim=PP.claim_unresolved())
    assert not any("cannot read" in x["detail"] for x in r["eligibility"]["reasons"]) and r["inputs"]["first"]["usable"]

