import pytest

from globiq_search import evalset as E
from globiq_search.benchmark import (Retriever, RunConfig, evaluate_run, no_match_report, run_split, score_held_out,
                                     summarize, tune_on_dev)
from globiq_search.textnorm import NORMALIZATIONS


@pytest.fixture(scope="module")
def retriever(projections):
    return Retriever(projections, NORMALIZATIONS)


def by_text(queries, text, grain=None):
    return next(q for q in queries if q["text"] == text and (grain is None or q["target_grain"] == grain))


def test_exact_code_query_returns_the_product_first(retriever, projections, drafted):
    queries, _ = drafted
    q = by_text(queries, "392330", "product")
    ids = [i for i, _ in retriever.search(q, RunConfig("exact"))]
    product = projections["product"].set_index("entity_code").loc["392330", "entity_id"]
    assert ids == [product]


def test_listing_code_resolves_through_product_and_never_returns_inactive(retriever, projections, drafted):
    queries, _ = drafted
    q = by_text(queries, "392330", "listing")
    ids = [i for i, _ in retriever.search(q, RunConfig("exact"))]
    listing = projections["listing"].set_index("entity_id")
    assert ids and all(listing.loc[i, "catalog_visible"] for i in ids)
    inactive = set(listing.index[listing["status"] == "inactive"])
    for method in ("bm25", "word_tfidf", "char_tfidf", "overlap", "exact_then_bm25"):
        for qq in queries:
            if qq["target_grain"] == "listing":
                assert not inactive & {i for i, _ in retriever.search(qq, RunConfig(method, "C"))}


def test_dropped_leading_zero_is_a_documented_exact_miss(retriever, drafted):
    queries, _ = drafted
    assert retriever.search(by_text(queries, "20230"), RunConfig("exact")) == []


def test_empty_query_returns_no_results_for_every_method(retriever):
    q = {"query_id": "QX", "text": "", "target_grain": "product", "constraints": {}}
    for method in ("exact", "overlap", "word_tfidf", "bm25", "char_tfidf", "exact_then_bm25"):
        assert retriever.search(q, RunConfig(method, "B")) == []


def test_unfiltered_run_can_violate_constraints_filtered_run_cannot(retriever, projections, drafted):
    queries, _ = drafted
    q = by_text(queries, "tuna from Sweden")
    assert retriever.search(q, RunConfig("bm25", "B", apply_filters=True)) == []
    assert retriever.search(q, RunConfig("bm25", "B", apply_filters=False)) != []


def test_results_are_deterministic_across_fresh_indices(projections, drafted):
    queries, _ = drafted
    cfg = RunConfig("bm25", "C")
    a = run_split(Retriever(projections, NORMALIZATIONS), queries[:40], cfg)
    b = run_split(Retriever(projections, NORMALIZATIONS), queries[:40], cfg)
    assert a == b


def test_no_duplicate_ids_in_any_ranking(retriever, drafted):
    queries, _ = drafted
    run = run_split(retriever, queries[:60], RunConfig("char_tfidf", "C"))
    for ranking in run.values():
        ids = [i for i, _ in ranking]
        assert len(ids) == len(set(ids))


def test_metric_pipeline_on_a_perfect_ranking_is_one(retriever, drafted):
    """Oracle run built from the qrels themselves must score 1.0: validates evaluate_run wiring."""
    queries, qrels = drafted
    grades = {}
    for r in qrels:
        grades.setdefault(r["query_id"], {})[r["entity_id"]] = r["grade"]
    subset = [q for q in queries if q["expected_behavior"] == "results" and q["target_grain"] == "product"][:20]
    run = {q["query_id"]: [(i, float(g)) for i, g in sorted(grades[q["query_id"]].items(), key=lambda kv: (-kv[1], kv[0])) if g > 0]
           for q in subset}
    pq = evaluate_run(run, subset, qrels, retriever, RunConfig("bm25"))
    summary = summarize(pq).iloc[0]
    assert summary["ndcg@10"] == pytest.approx(1.0) and summary["mrr"] == pytest.approx(1.0)


def test_held_out_scoring_is_blocked_without_owner_approval(retriever, drafted, tmp_path):
    queries, qrels = drafted
    test_q = [q for q in queries if q["split"] == "test"]
    with pytest.raises(E.HeldOutNotApproved):
        score_held_out(retriever, test_q, qrels, RunConfig("bm25"), tmp_path, "sha256:x")


def test_tuning_refuses_test_queries(retriever, drafted):
    queries, qrels = drafted
    with pytest.raises(AssertionError):
        tune_on_dev(retriever, [q for q in queries if q["split"] == "test"][:3], qrels, [RunConfig("bm25")])


def test_no_match_report_counts(retriever, drafted):
    queries, qrels = drafted
    dev = [q for q in queries if q["split"] == "dev"]
    cfg = RunConfig("bm25", "B")
    report = no_match_report(evaluate_run(run_split(retriever, dev, cfg), dev, qrels, retriever, cfg))
    assert report["n_no_match"] >= 5 and 0.0 <= report["no_match_false_positive_rate"] <= 1.0
