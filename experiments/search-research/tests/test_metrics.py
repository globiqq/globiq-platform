import math

import pytest

from globiq_search import metrics as M


def test_precision_recall_hand_computed():
    grades = {"a": 3, "b": 0, "c": 2, "d": 1, "e": 0}
    ranked = ["b", "a", "d", "c", "e"]
    assert M.precision_at_k(ranked, grades, 2) == pytest.approx(0.5)           # only 'a' relevant in top 2
    assert M.precision_at_k(ranked, grades, 5) == pytest.approx(2 / 5)         # a and c (threshold 2)
    assert M.precision_at_k(ranked, grades, 5, threshold=1) == pytest.approx(3 / 5)
    assert M.recall_at_k(ranked, grades, 2, n_relevant=2) == pytest.approx(0.5)
    assert M.recall_at_k(ranked, grades, 5, n_relevant=2) == pytest.approx(1.0)


def test_precision_divides_by_k_even_when_few_results():
    assert M.precision_at_k(["a"], {"a": 3}, 5) == pytest.approx(0.2)
    assert M.precision_at_k([], {"a": 3}, 5) == 0.0


def test_recall_undefined_without_relevant():
    assert M.recall_at_k(["a"], {"a": 0}, 5, n_relevant=0) is None


def test_reciprocal_rank():
    grades = {"x": 2, "y": 3}
    assert M.reciprocal_rank(["q", "r", "x"], grades) == pytest.approx(1 / 3)
    assert M.reciprocal_rank(["y", "x"], grades) == 1.0
    assert M.reciprocal_rank(["q", "r"], grades) == 0.0
    assert M.reciprocal_rank(["q"] * 10 + ["x"], grades, cutoff=10) == 0.0     # beyond the cutoff


def test_ndcg_hand_computed():
    grades = {"a": 3, "b": 2, "c": 1}
    ranked = ["b", "a", "z", "c"]
    dcg = (2**2 - 1) / math.log2(2) + (2**3 - 1) / math.log2(3) + 0 + (2**1 - 1) / math.log2(5)
    ideal = (2**3 - 1) / math.log2(2) + (2**2 - 1) / math.log2(3) + (2**1 - 1) / math.log2(4)
    assert M.ndcg_at_k(ranked, grades, 4) == pytest.approx(dcg / ideal)
    assert M.ndcg_at_k(["a", "b", "c"], grades, 3) == pytest.approx(1.0)
    assert M.ndcg_at_k(["a"], {"a": 0}, 5) is None


def test_ideal_dcg_ignores_out_of_scope_items():
    result = M.evaluate_ranking(["a"], {"a": 3, "gone": 3}, scope_ids={"a"}, ks=(5,))
    assert result["n_relevant_in_scope"] == 1 and result["r@5"] == 1.0 and result["ndcg@5"] == pytest.approx(1.0)


def test_unjudged_is_reported_and_counts_as_nonrelevant():
    result = M.evaluate_ranking(["u1", "a", "u2"], {"a": 3}, ks=(3,), exhaustive=False)
    assert result["unjudged@3"] == pytest.approx(2 / 3)
    assert result["p@3"] == pytest.approx(1 / 3)
    exhaustive = M.evaluate_ranking(["u1", "a", "u2"], {"a": 3}, ks=(3,), exhaustive=True)
    assert exhaustive["unjudged@3"] == 0.0


def test_macro_average_skips_undefined_and_reports_counts():
    rows = [{"r@5": 1.0}, {"r@5": None}, {"r@5": 0.0}]
    out = M.macro_average(rows, ["r@5"])
    assert out["r@5"] == 0.5 and out["n[r@5]"] == 2


def test_invalid_k_rejected():
    with pytest.raises(ValueError):
        M.precision_at_k(["a"], {"a": 3}, 0)
