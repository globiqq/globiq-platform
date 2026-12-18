"""Worked report of the offline scorer over the three L-018 pairs (WP-M5-03 S2). Test-only, NOT_INDEPENDENT.

The submitted messages are the S1 test projections of the labels themselves, so the numbers are tautological.
Negatives are generated in code by one-rule mutations of the IV-01 and IV-02 projections; each base is first checked
to be accepted (positive control). Print the golden text with:  python tests/harness/extraction_scorer_worked.py
"""

from copy import deepcopy
import sys

import extraction_interface_v1 as reference
import extraction_result_v1 as contract
import extraction_scorer_v1 as scorer
import test_extraction_result as projections

GOLDEN_PATH = "tests/ai-evals/extraction-scorer-v1.worked-report.txt"
FIXTURE_IDS = ("IV-01", "IV-02", "PV-01")


def worked_cases():
    cases = []
    for fixture_id in FIXTURE_IDS:
        pair = reference.load_pair(fixture_id)
        if fixture_id == "PV-01":
            expected, message = projections.projected_packing_list()
        else:
            expected, message = projections.projected(fixture_id)
        cases.append(scorer.Case(fixture_id, expected, scorer.labels_from_expectation(pair[1]), message,
                                 reference.PINS[fixture_id].expected_sha256))
    return cases


def one_rule_mutations(message):
    """(class, mutate) pairs. Each mutation breaks exactly one rule of extraction_result/1."""
    def candidate(m, key="quantity"):
        return next(c for c in m["field_candidates"] if c["field_key"] == key)

    def failed(m, **error):
        m.pop("field_candidates")
        m.update(processing_status="FAILED", error=error or {"code": "INVALID_RESULT"})

    def set_(path, value):
        def apply(m):
            holder = m
            for step in path[:-1]:
                holder = holder[step]
            holder[path[-1]] = value
        return apply

    def swap_first_two(m):
        fields = m["field_candidates"]
        fields[0], fields[1] = fields[1], fields[0]

    def duplicate_first(m):
        m["field_candidates"][1] = deepcopy(m["field_candidates"][0])

    def unknown_key(m):
        m["field_candidates"][0]["field_key"] = "unsupported_field"

    def drop_last(m):
        m["field_candidates"].pop()

    def empty(m):
        m["field_candidates"] = []

    def missing_with_raw(m):
        candidate(m).update(value_state="MISSING", normalized_value=None, uom=None)

    def present_without_value(m):
        candidate(m)["normalized_value"] = None

    def other_digest(m):
        m["source_digest"] = "0" * 64

    return [
        ("CLOSED_STATUS_OR_CODE", set_(["processing_status"], "UNKNOWN")),
        ("CLOSED_STATUS_OR_CODE", failed),
        ("DECIMAL_FORMAT", lambda m: candidate(m).update(normalized_value=101)),
        ("DECIMAL_FORMAT", lambda m: candidate(m, "total_value").update(normalized_value="1,250")),
        ("ECHO_MISMATCH", set_(["document_version_id"], "dv-other")),
        ("ECHO_MISMATCH", set_(["attempt_id"], "att-other")),
        ("ECHO_MISMATCH", other_digest),
        ("FORBIDDEN_KEY", set_(["approved"], True)),
        ("FORBIDDEN_KEY", lambda m: candidate(m).update(confidence="0.99")),
        ("INVENTED_LOCATOR", lambda m: candidate(m)["evidence"].update(page=1)),
        ("INVENTED_LOCATOR", lambda m: candidate(m)["evidence"].update(status="AVAILABLE")),
        ("ORDER_DUPLICATE_OR_UNKNOWN_KEY", swap_first_two),
        ("ORDER_DUPLICATE_OR_UNKNOWN_KEY", duplicate_first),
        ("ORDER_DUPLICATE_OR_UNKNOWN_KEY", unknown_key),
        ("PARTIAL_PAYLOAD", drop_last),
        ("PARTIAL_PAYLOAD", empty),
        ("STATE_OR_NULL_INCONSISTENCY", lambda m: candidate(m).update(value_state="GUESSED")),
        ("STATE_OR_NULL_INCONSISTENCY", missing_with_raw),
        ("STATE_OR_NULL_INCONSISTENCY", present_without_value),
    ]


def worked_negatives():
    negatives = []
    for fixture_id in ("IV-01", "IV-02"):
        expected, base = projections.projected(fixture_id)
        contract.validate_message(expected, base)   # positive control: the unmutated message is accepted
        for negative_class, mutate in one_rule_mutations(base):
            message = deepcopy(base)
            mutate(message)
            negatives.append(scorer.Negative(negative_class, expected, message))
    expected, message = projections.projected_packing_list()
    negatives.append(scorer.Negative("FAMILY_OUTSIDE_V1", expected, message))
    return negatives


def worked_text():
    return scorer.render(scorer.score(worked_cases(), worked_negatives()))


if __name__ == "__main__":
    sys.stdout.buffer.write(worked_text().encode("ascii"))   # bytes, so the golden file is LF on every OS
