"""Evaluation of review decisions (field_validation.review) for critical values against ground truth.

For each visible critical value, the evaluation takes the text OCR produced at the value's printed position (what a
perfect extractor would pass on), asks `review` for a decision with the covering line's confidence and flags and the
page's flags, and compares with the truth:

    accepted_correct       auto-accepted and identical to the printed value
    accepted_wrong         auto-accepted but different from the printed value: the dangerous case
    accepted_equivalent    auto-accepted; transcription differs from the print but the extracted (canonical) value is the
                           printed value ('8911 46 92' for '8911.46.92'): no wrong value reaches the consumer
    needs_review_correct   sent to a person, was right (review burden)
    needs_review_wrong     sent to a person, was wrong (caught)
    rejected_correct       rejected, was right (false rejection)
    rejected_wrong         rejected, was wrong (caught)
    missing                no OCR line covers the value (visible to the consumer as a missing field, not silent)

`*_equivalent` exists for every decision with an extracted value. Two views are reported: value level (equivalent
counts as right: what the consumer receives) and transcription level (equivalent counts as wrong).
Rates: warning recall = wrong values not accepted / wrong values; warning precision = wrong values among those not
accepted; accepted accuracy = correct among accepted; auto-accept rate = accepted / visible values.
Intervals are Wilson 95% intervals on the counts. Values on one page are not independent, so these intervals are
narrower than the truth; the document-level bootstrap in run.py is the better guide for headline numbers.
"""
from __future__ import annotations

import math

from ..field_validation import review, validate
from .fields import base_name
from .validation_eval import SCENARIOS, VALIDATOR_TYPE, _kwargs

USE_CONTEXT = True     # v0.9: pass the other values of the same field on the page as column context
USE_CONSISTENCY = True # v0.9: pass cross-field arithmetic reasons (quantity x unit price = amount, sum = total)
RECORD_INPUTS = False  # keep each value's review inputs in the page scores (analysis only; off in normal runs)
# What the NLP side knows from the column header: these fields are physical measures in this unit. Quantity is
# deliberately absent (pieces, cartons, ...: integers are normal there).
FIELD_UNIT = {"cbm": "m3", "gross_weight": "kg", "net_weight": "kg"}

KEYS = ("accepted_correct", "accepted_equivalent", "accepted_wrong", "needs_review_correct", "needs_review_equivalent",
        "needs_review_wrong", "rejected_correct", "rejected_wrong", "missing")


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


def page_consistency(values: dict[str, str | None], scenario: str, all_names=()) -> dict[str, tuple]:
    """Cross-field reasons per field name for one page, from the values as OCR read them (consistency.py):
    quantity#k x unit_price#k = amount#k, and the amounts add up to total_value when the page holds every line and
    every line amount was read (`all_names`: every field of the page, including hidden and missing ones)."""
    from ..field_validation.consistency import line_item_checks, total_check
    hints = SCENARIOS[scenario]
    kw = {"decimal_separator": hints.get("decimal_separator"), "money_decimals": hints.get("money_decimals")}
    idx = sorted({int(n.split("#")[1]) for n in values if n.split("#")[0] == "amount" and "#" in n})
    out: dict[str, tuple] = {}
    items = [{f: values.get(f"{f}#{k}") for f in ("quantity", "unit_price", "amount")} for k in idx]
    for k, res in zip(idx, line_item_checks(items, **kw)):
        for f, reasons in res.items():
            if reasons and f"{f}#{k}" in values:
                out[f"{f}#{k}"] = reasons
    every = sorted({int(n.split("#")[1]) for n in (all_names or values) if n.split("#")[0] == "amount" and "#" in n})
    if "total_value" in values and idx and idx == every and idx == list(range(len(idx))):
        t = total_check([values[f"amount#{k}"] for k in idx], values["total_value"], **kw)
        if t:
            out["total_value"] = t
    return out


def decide(name: str, got: str | None, block: dict | None, page_flags, ref: str | None = None,
           column=(), consistency: dict | None = None) -> dict[str, str]:
    return decide_full(name, got, block, page_flags, ref, column, consistency)[0]


def decide_full(name: str, got: str | None, block: dict | None, page_flags, ref: str | None = None,
                column=(), consistency: dict | None = None) -> tuple[dict[str, str], dict[str, tuple]]:
    """scenario -> decision ('accepted' | 'needs_review' | 'rejected' | 'missing') for one visible value; with `ref`
    (the printed value), a decision whose extracted value equals the printed value's canonical value but whose text
    differs gets the suffix '+equivalent'."""
    if got is None or block is None:
        return {s: "missing" for s in SCENARIOS}, {s: () for s in SCENARIOS}
    vtype = VALIDATOR_TYPE[base_name(name)]
    out, why = {}, {}
    for s in SCENARIOS:
        kw = _kwargs(vtype, s)
        ctx = None
        if vtype in ("amount", "measure"):
            ctx = {"column_values": list(column), "unit": FIELD_UNIT.get(base_name(name)),
                   "consistency_reasons": list((consistency or {}).get(s, ()))}
        r = review(vtype, got, confidence=block.get("confidence"), quality_flags=block.get("quality_flags") or (),
                   page_flags=page_flags or (), source_box=block.get("bbox"), context=ctx, **kw)
        equivalent = (ref is not None and got != ref and r.extracted_value is not None
                      and validate(vtype, ref, **kw).value == r.extracted_value)
        out[s] = r.decision + ("+equivalent" if equivalent else "")
        why[s] = () if r.decision == "accepted" else r.reasons
    return out, why


def record_reasons(acc: dict, decisions: dict[str, str], why: dict[str, tuple], wrong: bool) -> None:
    """Per scenario and reason: how many wrong / correct values it sent to review, and how many it alone sent.
    A different transcription of the same value counts as correct. 'correction_not_auto_accepted' always comes with
    the correction's own reason and is not counted separately."""
    for s, reasons in why.items():
        rs = [r for r in reasons if r != "correction_not_auto_accepted"]
        tag = "wrong" if wrong and not decisions[s].endswith("+equivalent") else "correct"
        for r in rs:
            c = acc.setdefault(s, {}).setdefault(r, {"wrong": 0, "correct": 0, "only_wrong": 0, "only_correct": 0})
            c[tag] += 1
            if len(rs) == 1:
                c[f"only_{tag}"] += 1


def add_reasons(a: dict, b: dict) -> None:
    for s, rs in b.items():
        for r, c in rs.items():
            t = a.setdefault(s, {}).setdefault(r, dict.fromkeys(c, 0))
            for k, v in c.items():
                t[k] = t.get(k, 0) + v


def record(counts: dict, decisions: dict[str, str], wrong: bool) -> None:
    for s, d in decisions.items():
        if d == "missing":
            counts[s]["missing"] += 1
        elif d.endswith("+equivalent") and wrong:
            counts[s][f"{d.split('+')[0]}_equivalent"] += 1
        else:
            counts[s][f"{d.split('+')[0]}_{'wrong' if wrong else 'correct'}"] += 1


def add(a: dict, b: dict) -> None:
    for s in b:
        for k in KEYS:
            a.setdefault(s, dict.fromkeys(KEYS, 0))[k] += b[s].get(k, 0)


def decision_rates(counts: dict) -> dict:
    c = {k: counts.get(k, 0) for k in KEYS}
    wrong = c["accepted_wrong"] + c["needs_review_wrong"] + c["rejected_wrong"]          # wrong values
    caught = c["needs_review_wrong"] + c["rejected_wrong"]
    equiv = c["accepted_equivalent"] + c["needs_review_equivalent"]
    flagged = caught + c["needs_review_correct"] + c["needs_review_equivalent"] + c["rejected_correct"]
    accepted = c["accepted_correct"] + c["accepted_equivalent"] + c["accepted_wrong"]
    visible = accepted + flagged + c["missing"]
    return {"counts": c, "visible": visible, "wrong": wrong, "wrong_transcriptions": wrong + equiv,
            "warning_recall": rate(caught, wrong), "warning_precision": rate(caught, flagged),
            "warning_recall_transcription": rate(caught + c["needs_review_equivalent"], wrong + equiv),
            "accepted_accuracy": rate(c["accepted_correct"] + c["accepted_equivalent"], accepted),
            "accepted_exact": rate(c["accepted_correct"], accepted), "auto_accept_rate": rate(accepted, visible),
            "silent_errors": c["accepted_wrong"], "review_rate": rate(flagged, visible)}


def finish(counts: dict) -> dict:
    return {s: decision_rates(c) for s, c in counts.items()}
