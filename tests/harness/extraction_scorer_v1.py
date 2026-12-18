"""Offline reference scorer for the PROPOSED extraction_result/1 message (WP-M5-03 S2).

Test-only. It MEASURES AND REPORTS. It does not gate, and it defines no threshold, target or acceptance level.
Metric definitions: tests/ai-evals/extraction-scorer-v1.md (written before this code).

Deterministic: no randomness, network, file write, clock, commit SHA or environment value. Every ordering is fixed.
All labels are NOT_INDEPENDENT (hand-authored L-018 expectations); no GQ-02 claim. Over the worked inputs the metrics are
tautological, because the submitted messages are projections of the labels themselves.
"""

from collections import Counter
from dataclasses import dataclass
import json

import extraction_result_v1 as contract

SCORER_VERSION = "extraction_scorer/1"
NOT_SCORABLE = "NOT_SCORABLE"
STATE_ORDER = ("PRESENT", "AMBIGUOUS", "MISSING", "NOT_APPLICABLE", "UNREADABLE", "UNAVAILABLE")
NEGATIVE_CLASSES = (
    "CLOSED_STATUS_OR_CODE", "DECIMAL_FORMAT", "ECHO_MISMATCH", "FAMILY_OUTSIDE_V1", "FORBIDDEN_KEY",
    "INVENTED_LOCATOR", "ORDER_DUPLICATE_OR_UNKNOWN_KEY", "PARTIAL_PAYLOAD", "STATE_OR_NULL_INCONSISTENCY",
)
OUTCOMES = ("ACCEPTED_COMPLETED", "ACCEPTED_FAILED", "REJECTED")
ECHO_IDENTITY = ("attempt_id", "document_version_id", "source_digest")
DISCLOSURE = (
    "NOT_INDEPENDENT: labels are hand-authored L-018 expectations (IV-01, IV-02, PV-01). No GQ-02 claim.",
    "TAUTOLOGICAL: the worked messages are test-code projections of those same labels, so every field score over an "
    "accepted message is perfect by construction.",
    "NOT_EVIDENCE: no number here is evidence of the extraction quality of any producer.",
    "NO_THRESHOLD: this report measures and reports. It defines no threshold, target or acceptance level.",
    "STATUS: offline extraction protocol PROPOSED_NOT_AUTHORIZED / NOT_RUN; contract extraction_result/1 is PROPOSED.",
)


class ScorerError(ValueError):
    """The scorer's own inputs are unusable. Raised instead of guessing a score."""


@dataclass(frozen=True)
class Label:
    field_key: str
    state: str
    raw: str | None
    normalized: str | None
    uom: str | None


@dataclass(frozen=True)
class Case:
    """One submission: the Backend's own record, the labels for it, and the candidate message (any value)."""

    fixture_id: str
    expected: contract.Expected
    labels: tuple
    message: object
    expectation_sha256: str


@dataclass(frozen=True)
class Negative:
    """A predeclared negative input. The class is declared by the case, never inferred from an error text."""

    negative_class: str
    expected: contract.Expected
    message: object


def labels_from_expectation(expectation):
    """Labels from a pinned L-018 expectation. An integer normalized value is its decimal string; floats are refused."""
    labels = []
    for field in expectation["field_candidates"]:
        value = field["normalized_value"]
        if type(value) is int:
            value = str(value)
        elif value is not None and type(value) is not str:
            raise ScorerError("A label's normalized value must be a string, an integer or null")
        if field["value_state"] not in STATE_ORDER:
            raise ScorerError("Unknown label state")
        labels.append(Label(field["field_key"], field["value_state"], field["raw_value"], value, field["uom"]))
    return tuple(labels)


def ratio(numerator, denominator):
    """Exact fraction with a 4-decimal value by integer arithmetic (round half up). A zero denominator is NOT_SCORABLE."""
    if denominator == 0:
        return {"numerator": numerator, "denominator": 0, "value": NOT_SCORABLE}
    scaled = (2 * numerator * 10000 + denominator) // (2 * denominator)
    return {"numerator": numerator, "denominator": denominator, "value": f"{scaled // 10000}.{scaled % 10000:04d}"}


def gate(expected, message):
    """The case gate: the S1 oracle decides. A rejected message is never scored."""
    try:
        contract.validate_message(expected, message)
    except contract.InvalidResult:
        return "REJECTED"
    return "ACCEPTED_FAILED" if message["processing_status"] == "FAILED" else "ACCEPTED_COMPLETED"


def version_echo_exact(expected, message):
    echo = expected.echo()
    return type(message) is dict and all(message.get(key) == echo[key] for key in ECHO_IDENTITY)


def forbidden_keys(message):
    return sum(1 for key in contract._walk_keys(message) if type(key) is str and contract.FORBIDDEN_KEY.search(key))


def locator_claim(evidence):
    """An emitted locator claim: AVAILABLE status, or any location key with a value besides status and reason."""
    if type(evidence) is not dict:
        return False
    return evidence.get("status") == "AVAILABLE" or any(
        value is not None for key, value in evidence.items() if key not in ("status", "reason"))


def score_fields(expected, labels, message):
    """Per-field counts for ONE accepted COMPLETED message. Predictions are matched to labels by field_key."""
    if tuple(label.field_key for label in labels) != contract.FAMILY_FIELDS.get(expected.document_type):
        raise ScorerError("The labels do not cover exactly the family's fields")
    by_key = {}
    for candidate in message["field_candidates"]:
        if candidate["field_key"] in by_key:
            raise ScorerError("Duplicate field key in an accepted message")
        by_key[candidate["field_key"]] = candidate
    confusion = Counter()
    state_exact = value_denominator = normalized_exact = raw_exact = 0
    evidence_status, evidence_reason = Counter(), Counter()
    claims = 0
    for label in labels:
        candidate = by_key.get(label.field_key)
        if candidate is None:
            raise ScorerError("An accepted message has no candidate for a labelled field")
        predicted = candidate["value_state"]
        confusion[(label.state, predicted)] += 1
        state_exact += predicted == label.state
        if label.state == "PRESENT":
            value_denominator += 1
            present = predicted == "PRESENT"
            normalized_exact += present and candidate["normalized_value"] == label.normalized and candidate["uom"] == label.uom
            raw_exact += present and candidate["raw_value"] == label.raw
        evidence = candidate["evidence"]
        evidence_status[evidence.get("status")] += 1
        evidence_reason[evidence.get("reason")] += 1
        claims += locator_claim(evidence)
    return {"fields": len(labels), "state_exact": state_exact, "value_denominator": value_denominator,
            "normalized_exact": normalized_exact, "raw_exact": raw_exact, "confusion": confusion,
            "evidence_status": evidence_status, "evidence_reason": evidence_reason, "claims": claims}


def rejection_counts(negatives):
    """Per declared class: submitted, rejected as expected, wrongly accepted. Every class is listed, zeros included."""
    counts = {name: {"submitted": 0, "rejected_as_expected": 0, "wrongly_accepted": 0} for name in NEGATIVE_CLASSES}
    for negative in negatives:
        if negative.negative_class not in counts:
            raise ScorerError("Unknown negative class")
        row = counts[negative.negative_class]
        row["submitted"] += 1
        row["rejected_as_expected" if gate(negative.expected, negative.message) == "REJECTED" else "wrongly_accepted"] += 1
    return counts


def score(cases, negatives=()):
    """The report dict. Same inputs give the same dict."""
    cases = sorted(cases, key=lambda case: case.fixture_id)
    outcomes = Counter()
    echo_exact = 0
    case_rows = []
    totals = Counter()
    confusion = Counter()
    evidence_status, evidence_reason = Counter(), Counter()
    forbidden_in_accepted = 0
    for case in cases:
        outcome = gate(case.expected, case.message)
        outcomes[outcome] += 1
        echo = version_echo_exact(case.expected, case.message)
        echo_exact += echo
        row = {"fixture_id": case.fixture_id, "expectation_sha256": case.expectation_sha256, "outcome": outcome,
               "version_echo_exact": echo, "label_status": "NOT_INDEPENDENT"}
        if outcome != "REJECTED":
            forbidden_in_accepted += forbidden_keys(case.message)
        if outcome == "ACCEPTED_COMPLETED":
            part = score_fields(case.expected, case.labels, case.message)
            for name in ("fields", "state_exact", "value_denominator", "normalized_exact", "raw_exact", "claims"):
                totals[name] += part[name]
            confusion.update(part["confusion"])
            evidence_status.update(part["evidence_status"])
            evidence_reason.update(part["evidence_reason"])
            row["state_exact"] = ratio(part["state_exact"], part["fields"])
        else:
            row["state_exact"] = ratio(0, 0)
        case_rows.append(row)
    return {
        "scorer_version": SCORER_VERSION, "label_status": "NOT_INDEPENDENT", "disclosure": list(DISCLOSURE),
        "cases": case_rows,
        "case_counts": {"submitted": len(cases), "accepted_completed": outcomes["ACCEPTED_COMPLETED"],
                        "accepted_failed": outcomes["ACCEPTED_FAILED"], "rejected": outcomes["REJECTED"],
                        "scored": outcomes["ACCEPTED_COMPLETED"]},
        "version_echo_exact": ratio(echo_exact, len(cases)),
        "contract_valid": ratio(outcomes["ACCEPTED_COMPLETED"] + outcomes["ACCEPTED_FAILED"], len(cases)),
        "state_exact": ratio(totals["state_exact"], totals["fields"]),
        "value_normalized_exact": ratio(totals["normalized_exact"], totals["value_denominator"]),
        "value_raw_exact": ratio(totals["raw_exact"], totals["value_denominator"]),
        "confusion": {"order": list(STATE_ORDER),   # rows: label state, columns: predicted state
                      "matrix": [[confusion[(label, predicted)] for predicted in STATE_ORDER] for label in STATE_ORDER]},
        "evidence": {
            "status_counts": dict(sorted(evidence_status.items(), key=lambda item: str(item[0]))),
            "reason_counts": dict(sorted(evidence_reason.items(), key=lambda item: str(item[0]))),
            "locator_claims_emitted": totals["claims"],
            "locator_claims_fabricated": totals["claims"],  # every L-018 fixture has no original source
            "fabrication": ratio(totals["claims"], totals["claims"]),
            "locator_coverage": NOT_SCORABLE, "locator_correctness": NOT_SCORABLE,
        },
        "rejections_by_class": rejection_counts(negatives),
        "forbidden_keys_in_accepted": forbidden_in_accepted,
    }


def render(report):
    """Deterministic text: the disclosure first, then the report as sorted JSON. LF only."""
    header = ["# extraction scorer report (" + report["scorer_version"] + ")", *("# " + line for line in DISCLOSURE), ""]
    return "\n".join(header) + json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
