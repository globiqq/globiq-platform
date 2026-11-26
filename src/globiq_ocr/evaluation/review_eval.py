"""Evaluation of review decisions (field_validation.review) for critical values against ground truth.

For each visible critical value, the evaluation takes the text OCR produced at the value's printed position (what a
perfect extractor would pass on), asks `review` for a decision with the covering line's confidence and flags and the
page's flags, and compares with the truth:

    accepted_correct       auto-accepted and identical to the printed value
    accepted_wrong         auto-accepted but different from the printed value: the dangerous case
    needs_review_correct   sent to a person, was right (review burden)
    needs_review_wrong     sent to a person, was wrong (caught)
    rejected_correct       rejected, was right (false rejection)
    rejected_wrong         rejected, was wrong (caught)
    missing                no OCR line covers the value (visible to the consumer as a missing field, not silent)

Rates: warning recall = wrong values not accepted / wrong values; warning precision = wrong values among those not
accepted; accepted accuracy = correct among accepted; auto-accept rate = accepted / visible values.
Intervals are Wilson 95% intervals on the counts. Values on one page are not independent, so these intervals are
narrower than the truth; the document-level bootstrap in run.py is the better guide for headline numbers.
"""
from __future__ import annotations

import math

from ..field_validation import review
from .fields import base_name
from .validation_eval import SCENARIOS, VALIDATOR_TYPE, _kwargs

KEYS = ("accepted_correct", "accepted_wrong", "needs_review_correct", "needs_review_wrong", "rejected_correct",
        "rejected_wrong", "missing")


def wilson(n: int, of: int, z: float = 1.96) -> list[float] | None:
    if not of:
        return None
    p = n / of
    d = 1 + z * z / of
    c = (p + z * z / (2 * of)) / d
    h = z * math.sqrt(p * (1 - p) / of + z * z / (4 * of * of)) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def rate(n: int, of: int) -> dict:
    return {"n": n, "of": of, "rate": round(n / of, 4) if of else None, "ci95": wilson(n, of)}


def empty() -> dict:
    return {s: dict.fromkeys(KEYS, 0) for s in SCENARIOS}


def decide(name: str, got: str | None, block: dict | None, page_flags) -> dict[str, str]:
    """scenario -> decision ('accepted' | 'needs_review' | 'rejected' | 'missing') for one visible value."""
    if got is None or block is None:
        return {s: "missing" for s in SCENARIOS}
    vtype = VALIDATOR_TYPE[base_name(name)]
    return {s: review(vtype, got, confidence=block.get("confidence"), quality_flags=block.get("quality_flags") or (),
                      page_flags=page_flags or (), source_box=block.get("bbox"), **_kwargs(vtype, s)).decision
            for s in SCENARIOS}


def record(counts: dict, decisions: dict[str, str], wrong: bool) -> None:
    for s, d in decisions.items():
        counts[s]["missing" if d == "missing" else f"{d}_{'wrong' if wrong else 'correct'}"] += 1


def add(a: dict, b: dict) -> None:
    for s in b:
        for k in KEYS:
            a.setdefault(s, dict.fromkeys(KEYS, 0))[k] += b[s].get(k, 0)


def decision_rates(c: dict) -> dict:
    wrong = c["accepted_wrong"] + c["needs_review_wrong"] + c["rejected_wrong"]
    caught = c["needs_review_wrong"] + c["rejected_wrong"]
    flagged = caught + c["needs_review_correct"] + c["rejected_correct"]
    accepted = c["accepted_correct"] + c["accepted_wrong"]
    visible = accepted + flagged + c["missing"]
    return {"counts": dict(c), "visible": visible, "wrong": wrong,
            "warning_recall": rate(caught, wrong), "warning_precision": rate(caught, flagged),
            "accepted_accuracy": rate(c["accepted_correct"], accepted), "auto_accept_rate": rate(accepted, visible),
            "silent_errors": c["accepted_wrong"], "review_rate": rate(flagged, visible)}


def finish(counts: dict) -> dict:
    return {s: decision_rates(c) for s, c in counts.items()}
