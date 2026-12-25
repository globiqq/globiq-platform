import copy
import json

import pytest

from globiq_search import evalset as E


def test_drafted_dataset_passes_every_validation_check(drafted, projections):
    queries, qrels = drafted
    failed = [c for c in E.validate_dataset(queries, qrels, projections) if not c["passed"]]
    assert not failed, failed


def test_dataset_size_and_composition(drafted):
    queries, _ = drafted
    assert 140 <= len(queries) <= 175
    types = {q["query_type"] for q in queries}
    assert types >= {"exact_code", "exact_name", "keyword", "paraphrase", "typo", "arabic", "structured", "complex", "ambiguous", "no_match"}
    assert {q["language"] for q in queries} >= {"en", "ar"}
    assert {q["target_grain"] for q in queries} == {"product", "listing", "company"}


def test_unique_ids_and_stable_regeneration(drafted, projections, tables, config):
    queries, qrels = drafted
    again_q, again_r = E.draft_dataset(projections, tables["markets"], seed=config["seed"])
    assert again_q == queries and again_r == qrels
    assert E.dataset_fingerprint(queries, qrels, "x") == E.dataset_fingerprint(again_q, again_r, "x")


def test_split_is_by_family_with_no_leakage(drafted):
    queries, _ = drafted
    split_by_family = {}
    for q in queries:
        assert split_by_family.setdefault(q["family"], q["split"]) == q["split"], q["family"]
    test_share = sum(q["split"] == "test" for q in queries) / len(queries)
    assert 0.25 <= test_share <= 0.36


def test_leakage_is_detected_when_a_family_straddles_the_split(drafted, projections):
    queries, qrels = copy.deepcopy(drafted[0]), copy.deepcopy(drafted[1])
    fam = queries[0]["family"]
    group = [q for q in queries if q["family"] == fam]
    group[0]["split"], group[-1]["split"] = "dev", "test"
    if len(group) == 1:
        pytest.skip("single-query family")
    failed = [c["check"] for c in E.validate_dataset(queries, qrels, projections) if not c["passed"]]
    assert "no_family_split_overlap" in failed


def test_dangling_reference_and_bad_grade_are_detected(drafted, projections):
    queries, qrels = copy.deepcopy(drafted[0]), copy.deepcopy(drafted[1])
    qrels[0]["entity_id"] = "not-a-real-id"
    qrels[1]["grade"] = 7
    failed = {c["check"] for c in E.validate_dataset(queries, qrels, projections) if not c["passed"]}
    assert {"qrels_reference_existing_entities", "qrels_grades_in_0_3"} <= failed


def test_no_match_label_must_agree_with_judgments(drafted, projections):
    queries, qrels = copy.deepcopy(drafted[0]), copy.deepcopy(drafted[1])
    nm = next(q for q in queries if q["expected_behavior"] == "no_match")
    qrels[0] = {**qrels[0], "query_id": nm["query_id"], "grade": 3, "grain": nm["target_grain"]}
    failed = {c["check"] for c in E.validate_dataset(queries, qrels, projections) if not c["passed"]}
    assert "no_match_queries_have_no_relevant" in failed


def test_all_labels_are_provisional_and_unapproved(drafted):
    queries, qrels = drafted
    assert {r["judgment_status"] for r in qrels} == {"provisional_generated"}
    assert {q["judgment_status"] for q in queries} == {"provisional_generated"}
    assert all(r["owner_decision"] is None for r in qrels)


def test_constraints_are_consistent_with_qrels(drafted, projections):
    """Every grade>=2 listing judgment must satisfy the query's own constraints and be catalog-visible."""
    from globiq_search.constraints import row_violations
    queries, qrels = drafted
    listing = projections["listing"].set_index("entity_id")
    by_query = {q["query_id"]: q for q in queries}
    for r in qrels:
        if r["grain"] == "listing" and r["grade"] >= 2:
            row = listing.loc[r["entity_id"]]
            assert row["catalog_visible"]
            assert not row_violations(row, by_query[r["query_id"]]["constraints"], "listing"), r


def test_inactive_listings_never_carry_positive_grades(drafted, projections):
    _, qrels = drafted
    inactive = set(projections["listing"].query("status == 'inactive'")["entity_id"])
    assert not [r for r in qrels if r["entity_id"] in inactive and r["grade"] > 0]


def test_auto_constraints_resolved_and_no_unfilled_placeholders(drafted):
    queries, _ = drafted
    assert not any("AUTO" in json.dumps(q["constraints"]) or "{" in q["text"] for q in queries)


def test_concept_codes_exist_in_catalog(projections):
    from globiq_search import query_bank as qb
    codes = set(projections["product"]["entity_code"])
    for cid, (_, _, grades, hard) in qb.CONCEPTS.items():
        assert set(grades) <= codes and set(hard) <= codes, cid
        assert all(g in (1, 2, 3) for g in grades.values()), cid


def test_approval_gate(tmp_path):
    assert not E.approval_state(tmp_path)["approved"]
    with pytest.raises(E.HeldOutNotApproved):
        E.require_test_approval(tmp_path, "sha256:abc")
    (tmp_path / "approval.json").write_text(json.dumps({"approved": True, "approved_by": "owner", "dataset_fingerprint": "sha256:old"}))
    assert not E.approval_state(tmp_path, "sha256:new")["approved"]          # labels changed after approval
    assert E.approval_state(tmp_path, "sha256:old")["approved"]
    (tmp_path / "approval.json").write_text(json.dumps({"approved": True}))
    assert not E.approval_state(tmp_path)["approved"]                          # approver must be named
    (tmp_path / "approval.json").write_text("not json")
    assert not E.approval_state(tmp_path)["approved"]
