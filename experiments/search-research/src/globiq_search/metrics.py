"""Ranking metrics with explicit, documented edge-case handling.

Conventions
-----------
* ``grades``: mapping entity_id -> graded judgment 0..3. Entities absent from ``grades`` are
  - irrelevant (grade 0) when ``exhaustive=True`` (every in-scope entity was reviewed), or
  - *unjudged* when ``exhaustive=False``. Unjudged items count as non-relevant in P/R/MRR/nDCG (the
    conservative convention) and their share is reported as ``unjudged@k`` so it can be audited.
* Binary metrics (P, R, MRR) treat grade >= ``threshold`` (default 2 = "relevant") as relevant.
* nDCG uses exponential gain 2**grade - 1 and a log2(rank + 1) discount; the ideal ranking is built only from
  *in-scope* judged entities (so out-of-scope items cannot depress the score).
* Precision@k divides by k even when fewer than k results are returned (a system returning nothing is not
  rewarded for brevity). Recall@k and nDCG@k are undefined (``None``) when the query has no relevant in-scope
  entity; those queries are reported separately, never averaged in as zeros.
"""
from __future__ import annotations

import math
from typing import Iterable


def _relevant(grade: int, threshold: int) -> bool:
    return grade >= threshold


def precision_at_k(ranked: list[str], grades: dict[str, int], k: int, threshold: int = 2) -> float:
    if k <= 0:
        raise ValueError("k must be positive")
    return sum(_relevant(grades.get(i, 0), threshold) for i in ranked[:k]) / k


def recall_at_k(ranked: list[str], grades: dict[str, int], k: int, n_relevant: int, threshold: int = 2) -> float | None:
    if n_relevant <= 0:
        return None
    return sum(_relevant(grades.get(i, 0), threshold) for i in ranked[:k]) / n_relevant


def reciprocal_rank(ranked: list[str], grades: dict[str, int], threshold: int = 2, cutoff: int | None = 10) -> float:
    for rank, ident in enumerate(ranked[:cutoff] if cutoff else ranked, start=1):
        if _relevant(grades.get(ident, 0), threshold):
            return 1.0 / rank
    return 0.0


def dcg(gains: Iterable[int]) -> float:
    return sum((2 ** g - 1) / math.log2(rank + 1) for rank, g in enumerate(gains, start=1))


def ndcg_at_k(ranked: list[str], grades: dict[str, int], k: int, ideal_grades: list[int] | None = None) -> float | None:
    ideal = sorted((g for g in (ideal_grades if ideal_grades is not None else grades.values()) if g > 0), reverse=True)[:k]
    if not ideal:
        return None
    denominator = dcg(ideal)
    return dcg(grades.get(i, 0) for i in ranked[:k]) / denominator


def unjudged_at_k(ranked: list[str], judged: set[str] | None, k: int) -> float:
    """Share of the top-k that was never judged (0.0 when the query was judged exhaustively)."""
    top = ranked[:k]
    if judged is None or not top:
        return 0.0
    return sum(i not in judged for i in top) / len(top)


def evaluate_ranking(ranked: list[str], grades: dict[str, int], *, scope_ids: set[str] | None = None,
                     ks: tuple[int, ...] = (5, 10), threshold: int = 2, exhaustive: bool = True) -> dict:
    """All metrics for one query. ``scope_ids`` is the candidate scope used by the run (None = unrestricted)."""
    in_scope = {i: g for i, g in grades.items() if scope_ids is None or i in scope_ids}
    n_relevant = sum(_relevant(g, threshold) for g in in_scope.values())
    judged = None if exhaustive else set(grades)
    result = {"n_returned": len(ranked), "n_relevant_in_scope": n_relevant, "has_relevant": n_relevant > 0,
              "mrr": reciprocal_rank(ranked, grades, threshold)}
    for k in ks:
        result[f"p@{k}"] = precision_at_k(ranked, grades, k, threshold)
        result[f"r@{k}"] = recall_at_k(ranked, grades, k, n_relevant, threshold)
        result[f"ndcg@{k}"] = ndcg_at_k(ranked, grades, k, list(in_scope.values()))
        result[f"unjudged@{k}"] = unjudged_at_k(ranked, judged, k)
    return result


def macro_average(per_query: list[dict], keys: Iterable[str]) -> dict:
    """Mean over queries for which the metric is defined (None values are skipped, count reported)."""
    out = {}
    for key in keys:
        values = [row[key] for row in per_query if row.get(key) is not None]
        out[key] = sum(values) / len(values) if values else None
        out[f"n[{key}]"] = len(values)
    return out
