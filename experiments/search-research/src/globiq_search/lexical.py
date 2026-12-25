"""Non-neural lexical retrieval baselines over the same projections.

Methods (all fielded: the score is a weighted sum of per-field scores, so a representation is just a set of
fields and a field boost is just a weight):
* ``OverlapBaseline``  - count of distinct matching query tokens (the "simple baseline", no idf)
* ``WordTfidf``        - sublinear-tf, l2-normalised word TF-IDF, cosine similarity
* ``BM25``             - Okapi BM25 (k1, b) with the +1 idf variant that stays non-negative
* ``CharTfidf``        - character n-gram TF-IDF (char_wb), cosine similarity (typo tolerant)
* ``ExactMatcher``     - exact product-code / display-code / normalised-name lookup (no scoring model)

Every ranker returns ``[(entity_id, score), ...]`` sorted by (-score, entity_id). Zero-score entities are never
returned, so an empty list is the "no lexical evidence" outcome. Ties are broken by canonical id: deterministic.
Rankers accept an optional boolean ``mask`` (candidate scope) applied *before* ranking.
"""
from __future__ import annotations

import math
import re
import time
from dataclasses import dataclass, field
from typing import Callable, Sequence

import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer

from .projections import REPRESENTATIONS
from .textnorm import N1, NormConfig, VocabSpeller, extract_code_candidates, normalize_text, tokenize

Ranking = list  # [(entity_id, score)]


def _sorted_ranking(ids: np.ndarray, scores: np.ndarray, k: int | None) -> Ranking:
    keep = np.flatnonzero(scores > 0)
    if keep.size == 0:
        return []
    # lexsort: last key is primary; primary = -score, secondary = entity id (deterministic tie-break)
    order = np.lexsort((ids[keep], -scores[keep]))
    keep = keep[order]
    if k is not None:
        keep = keep[:k]
    return [(str(ids[i]), float(scores[i])) for i in keep]


@dataclass
class IndexSpec:
    """Which fields, at which weights, and how text is normalised."""
    representation: str = "B"
    field_weights: dict[str, float] | None = None
    norm: NormConfig = N1
    spell_correct: bool = False

    def fields(self) -> list[str]:
        return REPRESENTATIONS[self.representation]

    def weight(self, field_name: str) -> float:
        return (self.field_weights or {}).get(field_name, 1.0)


class _FieldedIndex:
    """Shared plumbing: per-field token lists, a global vocabulary, optional spell correction."""
    name = "base"

    def __init__(self, projection: pd.DataFrame, spec: IndexSpec):
        self.spec = spec
        self.ids = projection["entity_id"].to_numpy(dtype=object)
        self.n_docs = len(self.ids)
        self.fields = spec.fields()
        self.field_tokens = {f: [tokenize(t, spec.norm) for t in projection[f].fillna("")] for f in self.fields}
        df: dict[str, int] = {}
        for f in self.fields:
            for toks in self.field_tokens[f]:
                for token in set(toks):
                    df[token] = df.get(token, 0) + 1
        self.vocab_df = df
        self.speller = VocabSpeller(df) if spec.spell_correct else None
        self.build_seconds = 0.0

    def query_tokens(self, query: str) -> list[str]:
        tokens = tokenize(query, self.spec.norm)
        return self.speller.correct_tokens(tokens) if self.speller else tokens

    def search(self, query: str, k: int | None = 10, mask: np.ndarray | None = None) -> Ranking:
        scores = self.score(query)
        if mask is not None:
            scores = np.where(mask, scores, 0.0)
        return _sorted_ranking(self.ids, scores, k)

    def score(self, query: str) -> np.ndarray:  # pragma: no cover - abstract
        raise NotImplementedError


class OverlapBaseline(_FieldedIndex):
    name = "overlap"

    def __init__(self, projection, spec):
        t0 = time.perf_counter()
        super().__init__(projection, spec)
        self.sets = {f: [set(t) for t in self.field_tokens[f]] for f in self.fields}
        self.build_seconds = time.perf_counter() - t0

    def score(self, query):
        q = set(self.query_tokens(query))
        out = np.zeros(self.n_docs)
        if not q:
            return out
        for f in self.fields:
            w = self.spec.weight(f)
            out += w * np.array([len(q & s) for s in self.sets[f]], dtype=float)
        return out


class BM25(_FieldedIndex):
    """Okapi BM25 summed over fields (field-weighted). idf = ln(1 + (N - df + .5)/(df + .5)) >= 0."""
    name = "bm25"

    def __init__(self, projection, spec, k1: float = 1.2, b: float = 0.75):
        t0 = time.perf_counter()
        super().__init__(projection, spec)
        self.k1, self.b = k1, b
        self.tf: dict[str, dict[str, np.ndarray]] = {}
        self.dl: dict[str, np.ndarray] = {}
        for f in self.fields:
            term_docs: dict[str, dict[int, int]] = {}
            lengths = np.zeros(self.n_docs)
            for d, toks in enumerate(self.field_tokens[f]):
                lengths[d] = len(toks)
                for token in toks:
                    term_docs.setdefault(token, {}).setdefault(d, 0)
                    term_docs[token][d] += 1
            self.dl[f] = lengths
            self.tf[f] = term_docs
        self.field_df = {f: {t: len(d) for t, d in self.tf[f].items()} for f in self.fields}
        self.build_seconds = time.perf_counter() - t0

    def score(self, query):
        out = np.zeros(self.n_docs)
        tokens = sorted(set(self.query_tokens(query)))
        for f in self.fields:
            w = self.spec.weight(f)
            if w == 0:
                continue
            avgdl = self.dl[f].mean() or 1.0
            norm = self.k1 * (1 - self.b + self.b * self.dl[f] / avgdl)
            for token in tokens:
                postings = self.tf[f].get(token)
                if not postings:
                    continue
                df = self.field_df[f][token]
                idf = math.log(1 + (self.n_docs - df + 0.5) / (df + 0.5))
                docs = np.fromiter(postings.keys(), dtype=int, count=len(postings))
                tfs = np.fromiter(postings.values(), dtype=float, count=len(postings))
                out[docs] += w * idf * tfs * (self.k1 + 1) / (tfs + norm[docs])
        return out


class _SklearnTfidf(_FieldedIndex):
    analyzer_kwargs: dict = {}

    def __init__(self, projection, spec, **vectorizer_kwargs):
        t0 = time.perf_counter()
        super().__init__(projection, spec)
        self.vectorizers, self.matrices = {}, {}
        for f in self.fields:
            texts = projection[f].fillna("").map(lambda t: normalize_text(t, spec.norm)).tolist()
            vec = TfidfVectorizer(sublinear_tf=True, norm="l2", **{**self.analyzer_kwargs, **vectorizer_kwargs})
            try:
                self.matrices[f] = vec.fit_transform(texts)
            except ValueError:                      # empty vocabulary for a field (e.g. every value blank)
                vec, self.matrices[f] = None, sp.csr_matrix((self.n_docs, 1))
            self.vectorizers[f] = vec
        self.build_seconds = time.perf_counter() - t0

    def prepare_query(self, query: str) -> str:
        return " ".join(self.query_tokens(query))

    def score(self, query):
        out = np.zeros(self.n_docs)
        q = self.prepare_query(query)
        if not q:
            return out
        for f in self.fields:
            vec = self.vectorizers[f]
            if vec is None:
                continue
            qv = vec.transform([q])
            if qv.nnz == 0:
                continue
            out += self.spec.weight(f) * np.asarray((self.matrices[f] @ qv.T).todense()).ravel()
        return out


class WordTfidf(_SklearnTfidf):
    name = "word_tfidf"

    def __init__(self, projection, spec, ngram_range=(1, 1)):
        super().__init__(projection, spec, analyzer="word", token_pattern=r"\S+", ngram_range=ngram_range, lowercase=False)


class CharTfidf(_SklearnTfidf):
    name = "char_tfidf"

    def __init__(self, projection, spec, ngram_range=(3, 5)):
        super().__init__(projection, spec, analyzer="char_wb", ngram_range=ngram_range, lowercase=False)


# ----------------------------------------------------------------------------- exact matching
class ExactMatcher:
    """Exact lookups, no learned scoring.

    Score tiers (higher is better): 3 = exact 6-digit product code, 2.5 = exact display code (LST-/CMP-),
    2 = exact normalised name/heading equality, 1 = 4-digit heading prefix of a product code.
    ``entity_code`` for products is the 6-digit source code; for listings it is the LST- display code, so listing
    results for a product code query are resolved through ``product_code``; for companies through ``portfolio_codes``.
    """
    name = "exact"

    def __init__(self, projection: pd.DataFrame, grain: str, norm: NormConfig = N1):
        t0 = time.perf_counter()
        self.grain, self.norm = grain, norm
        self.ids = projection["entity_id"].to_numpy(dtype=object)
        self.display = projection["entity_code"].astype(str).str.upper().to_numpy()
        self.name_norm = projection["name"].fillna("").map(lambda t: normalize_text(t, norm)).to_numpy()
        heading = projection["heading"] if "heading" in projection else projection["name"]
        self.heading_norm = heading.fillna("").map(lambda t: normalize_text(t, norm)).to_numpy()
        if grain == "product":
            self.codes = projection["entity_code"].astype(str).to_numpy()
            self.code_sets = [{c} for c in self.codes]
        elif grain == "listing":
            self.code_sets = [{c} for c in projection["product_code"].astype(str)]
        else:
            self.code_sets = [set(c) for c in projection["portfolio_codes"]]
        self.build_seconds = time.perf_counter() - t0

    def score(self, query: str) -> np.ndarray:
        out = np.zeros(len(self.ids))
        if not query or not query.strip():
            return out
        codes = extract_code_candidates(query)
        full = [c for c in codes if len(c) == 6]
        heads = [c for c in codes if len(c) == 4]
        for i, cset in enumerate(self.code_sets):
            if any(c in cset for c in full):
                out[i] = max(out[i], 3.0)
            elif any(code.startswith(h) for h in heads for code in cset):
                out[i] = max(out[i], 1.0)
        for token in re.findall(r"[A-Za-z]{3}-\d{6}", query.upper()):
            out[self.display == token] = np.maximum(out[self.display == token], 2.5)
        qn = normalize_text(query, self.norm)
        if qn:
            out = np.maximum(out, np.where((self.name_norm == qn) | (self.heading_norm == qn), 2.0, 0.0))
        return out

    def search(self, query: str, k: int | None = 10, mask: np.ndarray | None = None) -> Ranking:
        scores = self.score(query)
        if mask is not None:
            scores = np.where(mask, scores, 0.0)
        return _sorted_ranking(self.ids, scores, k)


class ExactFirst:
    """Composite: exact code/name hits first (in exact-score order), then the fallback ranker for the remainder.

    This mirrors how a pragmatic lexical stack is used (identifier lookup before free-text search) while keeping
    both components individually reportable. Duplicates are removed; ties stay deterministic by canonical id.
    """
    name = "exact_first"

    def __init__(self, exact: ExactMatcher, fallback):
        self.exact, self.fallback = exact, fallback
        self.build_seconds = exact.build_seconds + fallback.build_seconds

    def search(self, query: str, k: int | None = 10, mask: np.ndarray | None = None) -> Ranking:
        hits = self.exact.search(query, k=None, mask=mask)
        seen = {i for i, _ in hits}
        rest = [(i, s) for i, s in self.fallback.search(query, k=None, mask=mask) if i not in seen]
        merged = [(i, 1e6 + s) for i, s in hits] + rest
        return merged if k is None else merged[:k]


# ----------------------------------------------------------------------------- factory + timing
METHODS = ("overlap", "word_tfidf", "bm25", "char_tfidf")


def build_index(method: str, projection: pd.DataFrame, spec: IndexSpec, **params):
    if method == "overlap":
        return OverlapBaseline(projection, spec)
    if method == "word_tfidf":
        return WordTfidf(projection, spec, **params)
    if method == "bm25":
        return BM25(projection, spec, **params)
    if method == "char_tfidf":
        return CharTfidf(projection, spec, **params)
    raise ValueError(f"unknown method {method!r}")


def time_queries(search: Callable[[str], object], queries: Sequence[str], repeats: int = 5) -> dict:
    """Latency in milliseconds: first pass = cold, remaining passes = warm. Returns p50/p95 over warm runs."""
    cold = []
    for q in queries:
        t0 = time.perf_counter(); search(q); cold.append((time.perf_counter() - t0) * 1000)
    warm = []
    for _ in range(max(repeats - 1, 1)):
        for q in queries:
            t0 = time.perf_counter(); search(q); warm.append((time.perf_counter() - t0) * 1000)
    arr = np.array(warm)
    return {"n_queries": len(queries), "repeats": repeats, "cold_first_pass_mean_ms": float(np.mean(cold)),
            "warm_p50_ms": float(np.percentile(arr, 50)), "warm_p95_ms": float(np.percentile(arr, 95)),
            "warm_mean_ms": float(arr.mean())}
