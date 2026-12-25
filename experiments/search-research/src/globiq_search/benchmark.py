"""Run lexical retrievers over query sets and score them against provisional qrels.

Scope rules (identical for every compared run)
* product grain: all products; listing grain: catalog-visible listings only (active + out_of_stock; inactive
  never indexed); company grain: all companies.
* explicit structured constraints are applied as a pre-ranking candidate mask when ``apply_filters`` is true.
  Constraints that are unsupported for the grain are never applied and are reported separately.
* the held-out ``test`` split can only be scored after owner approval (see ``evalset.require_test_approval``).
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from . import metrics as M
from .constraints import candidate_scope, split_constraints, violation_rate
from .evalset import require_test_approval
from .lexical import ExactFirst, ExactMatcher, IndexSpec, build_index, time_queries
from .textnorm import N1, NormConfig

METRIC_KEYS = ["p@5", "p@10", "r@5", "r@10", "mrr", "ndcg@5", "ndcg@10"]


def corpus_for(projection: pd.DataFrame, grain: str) -> pd.DataFrame:
    if grain == "listing":
        projection = projection[projection["catalog_visible"]]
    return projection.sort_values("entity_id").reset_index(drop=True)


def qrels_index(qrels: list[dict]) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = defaultdict(dict)
    for r in qrels:
        out[r["query_id"]][r["entity_id"]] = r["grade"]
    return out


@dataclass(frozen=True)
class RunConfig:
    """One fully specified retrieval configuration (hashable for caching and reporting)."""
    method: str                                   # exact | overlap | word_tfidf | bm25 | char_tfidf | exact_then_<m>
    representation: str = "B"
    norm: str = "N1_basic"
    spell: bool = False
    weights: tuple = ()                           # ((field, weight), ...)
    params: tuple = ()                            # ((name, value), ...) e.g. (("k1", 1.2), ("b", 0.75))
    apply_filters: bool = True

    def label(self) -> str:
        w = ",".join(f"{k}={v:g}" for k, v in self.weights)
        p = ",".join(f"{k}={v}" for k, v in self.params)
        return (f"{self.method}|rep={self.representation}|{self.norm}|spell={int(self.spell)}"
                f"|w[{w}]|p[{p}]|filters={int(self.apply_filters)}")

    def key(self) -> str:
        return hashlib.sha1(self.label().encode()).hexdigest()[:10]

    def as_dict(self) -> dict:
        return {"method": self.method, "representation": self.representation, "norm": self.norm, "spell": self.spell,
                "weights": dict(self.weights), "params": dict(self.params), "apply_filters": self.apply_filters}


class Retriever:
    """Lazily builds and caches one index per (grain, configuration)."""

    def __init__(self, projections: dict[str, pd.DataFrame], norms: dict[str, NormConfig]):
        self.corpora = {g: corpus_for(p, g) for g, p in projections.items()}
        self.norms = norms
        self._cache: dict[tuple, object] = {}
        self.build_seconds: dict[tuple, float] = {}

    def index(self, grain: str, cfg: RunConfig):
        key = (grain, cfg.method, cfg.representation, cfg.norm, cfg.spell, cfg.weights, cfg.params)
        if key not in self._cache:
            df = self.corpora[grain]
            if cfg.method == "exact":
                idx = ExactMatcher(df, grain, self.norms[cfg.norm])
            else:
                base = cfg.method.removeprefix("exact_then_")
                spec = IndexSpec(cfg.representation, dict(cfg.weights) or None, self.norms[cfg.norm], cfg.spell)
                idx = build_index(base, df, spec, **dict(cfg.params))
                if cfg.method.startswith("exact_then_"):
                    idx = ExactFirst(ExactMatcher(df, grain, self.norms[cfg.norm]), idx)
            self._cache[key] = idx
            self.build_seconds[key] = idx.build_seconds
        return self._cache[key]

    def search(self, query: dict, cfg: RunConfig, k: int = 100) -> list[tuple[str, float]]:
        grain = query["target_grain"]
        df = self.corpora[grain]
        mask = candidate_scope(df, grain, query.get("constraints"), apply_filters=cfg.apply_filters).to_numpy()
        return self.index(grain, cfg).search(query["text"], k=k, mask=mask)


def run_split(retriever: Retriever, queries: list[dict], cfg: RunConfig, *, k: int = 100) -> dict[str, list[tuple[str, float]]]:
    return {q["query_id"]: retriever.search(q, cfg, k=k) for q in queries}


def evaluate_run(run: dict, queries: list[dict], qrels: list[dict], retriever: Retriever, cfg: RunConfig,
                 *, ks=(5, 10), threshold: int = 2) -> pd.DataFrame:
    grades_by_q = qrels_index(qrels)
    rows = []
    for q in queries:
        qid, grain = q["query_id"], q["target_grain"]
        df = retriever.corpora[grain]
        scope = candidate_scope(df, grain, q.get("constraints"), apply_filters=cfg.apply_filters)
        scope_ids = set(df.loc[scope, "entity_id"])
        # recall denominators are always taken against the *full catalog-visible* scope with constraints applied
        # (violators carry grade 0), so filtered and unfiltered runs are scored on identical truth.
        truth_ids = set(df["entity_id"])
        ranked = [i for i, _ in run[qid]]
        result = M.evaluate_ranking(ranked, grades_by_q.get(qid, {}), scope_ids=truth_ids, ks=tuple(ks), threshold=threshold,
                                    exhaustive=True)
        bad, seen = violation_rate(df, ranked, q.get("constraints"), grain, 10)
        distinct = None
        if grain == "listing" and ranked:
            index = df.set_index("entity_id")
            distinct = len({index.loc[i, "product_id"] for i in ranked[:10]})
        rows.append({"query_id": qid, "query_type": q["query_type"], "language": q["language"], "grain": grain,
                     "expected_behavior": q["expected_behavior"], "family": q["family"], "split": q["split"],
                     "has_unsupported": bool(q["unsupported_constraints"]), "has_constraints": bool(split_constraints(q["constraints"], grain)[0]),
                     "top_score": run[qid][0][1] if run[qid] else 0.0, "violations@10": bad, "evaluated@10": seen,
                     "distinct_products@10": distinct, "scope_size": int(scope.sum()),
                     "returned_any": bool(ranked), "run": cfg.key(), **result})
    return pd.DataFrame(rows)


def eligible(per_query: pd.DataFrame) -> pd.DataFrame:
    """Queries that enter the headline averages: expected results and at least one relevant in scope."""
    return per_query[(per_query["expected_behavior"] == "results") & per_query["has_relevant"]]


def summarize(per_query: pd.DataFrame, by: list[str] | None = None, keys=METRIC_KEYS) -> pd.DataFrame:
    sub = eligible(per_query)
    if by:
        out = sub.groupby(by)[keys].mean()
        out["n"] = sub.groupby(by).size()
        return out.reset_index()
    out = sub[keys].mean().to_frame().T
    out["n"] = len(sub)
    return out


def no_match_report(per_query: pd.DataFrame) -> dict:
    nm = per_query[per_query["expected_behavior"] == "no_match"]
    cl = per_query[per_query["expected_behavior"] == "clarification"]
    return {"n_no_match": int(len(nm)), "no_match_returned_something": int(nm["returned_any"].sum()),
            "no_match_false_positive_rate": float(nm["returned_any"].mean()) if len(nm) else None,
            "n_clarification": int(len(cl)), "clarification_returned_something": int(cl["returned_any"].sum())}


def tune_on_dev(retriever: Retriever, dev_queries: list[dict], dev_qrels: list[dict], candidates: list[RunConfig],
                *, metric: str = "ndcg@10") -> pd.DataFrame:
    """Score every candidate on development queries only and return a ranked table (best first, ties by label)."""
    assert all(q["split"] == "dev" for q in dev_queries), "tuning is restricted to the development split"
    rows = []
    for cfg in candidates:
        run = run_split(retriever, dev_queries, cfg)
        pq = evaluate_run(run, dev_queries, dev_qrels, retriever, cfg)
        s = summarize(pq).iloc[0].to_dict()
        rows.append({"config": cfg.label(), "key": cfg.key(), **{k: s[k] for k in METRIC_KEYS}, "n": int(s["n"])})
    return pd.DataFrame(rows).sort_values([metric, "config"], ascending=[False, True]).reset_index(drop=True)


def score_held_out(retriever: Retriever, test_queries: list[dict], test_qrels: list[dict], cfg: RunConfig,
                   evaluation_dir: Path, expected_fingerprint: str | None) -> pd.DataFrame:
    """Guarded entry point for the final held-out evaluation. Raises HeldOutNotApproved without owner approval."""
    require_test_approval(evaluation_dir, expected_fingerprint)
    run = run_split(retriever, test_queries, cfg)
    return evaluate_run(run, test_queries, test_qrels, retriever, cfg)


def run_to_records(run: dict, queries: list[dict], cfg: RunConfig, corpora: dict[str, pd.DataFrame], top: int = 10) -> list[dict]:
    out = []
    for q in queries:
        df = corpora[q["target_grain"]].set_index("entity_id")
        for rank, (ident, score) in enumerate(run[q["query_id"]][:top], start=1):
            out.append({"query_id": q["query_id"], "run": cfg.key(), "rank": rank, "entity_id": ident,
                        "entity_code": df.loc[ident, "entity_code"], "score": round(float(score), 6)})
    return out
