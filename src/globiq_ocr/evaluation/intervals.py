"""Document-level bootstrap 95% intervals for the headline metrics.

Pages and values inside one document share layout, fonts and damage, so they are not independent samples. The
bootstrap therefore resamples whole documents (with replacement) and recomputes each ratio metric from the summed
counts. Percentile intervals, fixed seed (reproducible). They describe sampling variation within this synthetic
dataset only, not how a different population of documents would score.
"""
from __future__ import annotations

import numpy as np

from .fields import CRITICAL

HEADLINE = ("line_cer", "order_wer_normalized", "block_exact", "box_f1", "critical_exact",
            "critical_warning_recall", "critical_warning_precision", "critical_accepted_accuracy")


def _crit(page: dict) -> dict:
    out = {"correct": 0, "visible": 0, "caught": 0, "wrong": 0, "flagged": 0, "acc_ok": 0, "acc": 0}
    f = page.get("fields") or {}
    for name, c in (f.get("counts") or {}).items():
        if f["categories"][name] not in CRITICAL:
            continue
        out["correct"] += c["correct"]
        out["visible"] += c["n"] - c["not_visible"]
        d = (c.get("decision") or {}).get("convention")
        if d:  # value level: a different transcription of the same canonical value is not a wrong value
            g = lambda k: d.get(k, 0)
            out["caught"] += g("needs_review_wrong") + g("rejected_wrong")
            out["wrong"] += g("needs_review_wrong") + g("rejected_wrong") + g("accepted_wrong")
            out["flagged"] += (g("needs_review_wrong") + g("rejected_wrong") + g("needs_review_correct")
                               + g("needs_review_equivalent") + g("rejected_correct"))
            out["acc_ok"] += g("accepted_correct") + g("accepted_equivalent")
            out["acc"] += g("accepted_correct") + g("accepted_equivalent") + g("accepted_wrong")
    return out


def doc_counts(pages: list[dict]) -> dict[str, tuple[int, int]]:
    """metric -> (numerator, denominator) summed over one document's scored pages (box F1: (2TP, 2TP+FP+FN))."""
    s = {k: [0, 0] for k in HEADLINE}
    for p in pages:
        if not p.get("ref_chars"):
            continue
        s["line_cer"][0] += p["errors"]; s["line_cer"][1] += p["ref_chars"]
        w = (p.get("text") or {}).get("order_words_normalized") or {}
        s["order_wer_normalized"][0] += w.get("edits", 0); s["order_wer_normalized"][1] += w.get("ref_len", 0)
        s["block_exact"][0] += p.get("exact", 0); s["block_exact"][1] += p.get("scored_blocks", 0)
        d = p.get("detection") or {}
        tp = d.get("tp", 0)
        s["box_f1"][0] += 2 * tp; s["box_f1"][1] += d.get("pred", tp) + d.get("gt", tp)  # 2TP+FP+FN = pred+gt
        c = _crit(p)
        for k, (n, of) in {"critical_exact": ("correct", "visible"), "critical_warning_recall": ("caught", "wrong"),
                           "critical_warning_precision": ("caught", "flagged"),
                           "critical_accepted_accuracy": ("acc_ok", "acc")}.items():
            s[k][0] += c[n]; s[k][1] += c[of]
    return {k: (v[0], v[1]) for k, v in s.items()}


def bootstrap(docs: list[list[dict]], b: int = 1000, seed: int = 20261126) -> dict:
    """docs: one list of scored pages per document. Returns metric -> {estimate, ci95, documents}."""
    counts = [doc_counts(d) for d in docs]
    rng = np.random.default_rng(seed)
    out = {}
    for k in HEADLINE:
        num = np.array([c[k][0] for c in counts], float)
        den = np.array([c[k][1] for c in counts], float)
        if not len(den) or den.sum() == 0:
            out[k] = {"estimate": None, "ci95": None, "documents": len(den)}
            continue
        idx = rng.integers(0, len(den), size=(b, len(den)))
        dsum = den[idx].sum(axis=1)
        ratios = np.where(dsum > 0, num[idx].sum(axis=1) / np.maximum(dsum, 1), np.nan)
        lo, hi = np.nanpercentile(ratios, [2.5, 97.5])
        out[k] = {"estimate": round(float(num.sum() / den.sum()), 4), "ci95": [round(float(lo), 4), round(float(hi), 4)],
                  "documents": len(den)}
    return out
