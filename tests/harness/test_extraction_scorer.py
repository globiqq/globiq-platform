"""Tests of the offline extraction scorer itself (WP-M5-03 S2). Reference-only, NOT_INDEPENDENT.

The question each test answers: does the metric MOVE, by the exact amount, when the scorer is fed a wrong, partial,
reordered or malformed answer? A scorer that returned a perfect score whatever it was given would pass none of them.
Every perturbation first checks the unmutated input (positive control). The worked inputs are projections of the labels
themselves, so they say nothing about the quality of any extractor.
"""

from copy import deepcopy
import unittest
from unittest import mock

import extraction_result_v1 as contract
import extraction_scorer_v1 as scorer
import extraction_scorer_worked as worked
import test_extraction_result as projections
from reporting import p0, p1
import extraction_interface_v1 as reference
import sources

FIELDS = contract.FAMILY_FIELDS["COMMERCIAL_INVOICE"]
PRESENT, MISSING, AMBIGUOUS = "PRESENT", "MISSING", "AMBIGUOUS"


def labels_of(fixture_id):
    return scorer.labels_from_expectation(reference.load_pair(fixture_id)[1])


def make_case(fixture_id="IV-01", mutate=None, labels=None):
    expected, message = projections.projected(fixture_id)
    message = deepcopy(message)
    if mutate is not None:
        mutate(message)
    return scorer.Case(fixture_id, expected, labels if labels is not None else labels_of(fixture_id), message,
                       reference.PINS[fixture_id].expected_sha256)


def candidate(message, key):
    return next(c for c in message["field_candidates"] if c["field_key"] == key)


def cell(report, label, predicted):
    order = report["confusion"]["order"]
    return report["confusion"]["matrix"][order.index(label)][order.index(predicted)]


def as_missing(message, key):
    candidate(message, key).update(value_state=MISSING, raw_value=None, normalized_value=None, uom=None)


def accept_everything(expected, message):
    return None


class ScorerBase(unittest.TestCase):
    def full(self, report, fields=12, scored=1):
        """The unmutated control: every field metric is exact."""
        self.assertEqual(report["case_counts"]["scored"], scored)
        for name in ("state_exact", "value_normalized_exact", "value_raw_exact"):
            self.assertEqual((report[name]["numerator"], report[name]["denominator"]),
                             (fields * scored, fields * scored), name)

    def positive_control(self):
        self.full(scorer.score([make_case()]))


class FieldMetrics(ScorerBase):
    def test_positive_control_identical_answers_score_exactly_full(self):
        report = scorer.score([make_case("IV-01"), make_case("IV-02")])
        self.full(report, scored=2)
        self.assertEqual(cell(report, PRESENT, PRESENT), 24)
        self.assertEqual(sum(sum(row) for row in report["confusion"]["matrix"]), 24)
        self.assertEqual(report["version_echo_exact"]["numerator"], 2)
        self.assertEqual(report["contract_valid"]["numerator"], 2)
        self.assertEqual(report["forbidden_keys_in_accepted"], 0)

    def test_wrong_normalized_value_moves_only_normalized(self):
        self.positive_control()
        report = scorer.score([make_case(mutate=lambda m: candidate(m, "total_value").update(normalized_value="2501"))])
        self.assertEqual((report["value_normalized_exact"]["numerator"], report["value_normalized_exact"]["denominator"]), (11, 12))
        self.assertEqual(report["value_raw_exact"]["numerator"], 12)
        self.assertEqual(report["state_exact"]["numerator"], 12)
        self.assertEqual(cell(report, PRESENT, PRESENT), 12)

    def test_wrong_unit_moves_normalized(self):
        self.positive_control()
        report = scorer.score([make_case(mutate=lambda m: candidate(m, "quantity").update(uom="box"))])
        self.assertEqual(report["value_normalized_exact"]["numerator"], 11)
        self.assertEqual(report["value_raw_exact"]["numerator"], 12)

    def test_wrong_raw_value_moves_only_raw(self):
        self.positive_control()
        report = scorer.score([make_case(mutate=lambda m: candidate(m, "invoice_number").update(raw_value="OTHER"))])
        self.assertEqual(report["value_raw_exact"]["numerator"], 11)
        self.assertEqual(report["value_normalized_exact"]["numerator"], 12)

    def test_equal_normalized_values_must_match_exactly(self):
        # OPEN in the definitions: "2500" and "2500.00" are different strings and are scored as different.
        self.positive_control()
        for key, wrong in (("total_value", "2500.00"), ("currency", "usd"), ("currency", "USD "), ("incoterms", "fob")):
            report = scorer.score([make_case(mutate=lambda m: candidate(m, key).update(normalized_value=wrong))])
            self.assertEqual(report["value_normalized_exact"]["numerator"], 11, (key, wrong))

    def test_missing_prediction_for_a_present_label_is_incorrect(self):
        self.positive_control()
        report = scorer.score([make_case(mutate=lambda m: as_missing(m, "net_weight"))])
        self.assertEqual(report["state_exact"]["numerator"], 11)
        self.assertEqual(report["value_normalized_exact"]["numerator"], 11)
        self.assertEqual(report["value_normalized_exact"]["denominator"], 12)
        self.assertEqual((cell(report, PRESENT, PRESENT), cell(report, PRESENT, MISSING)), (11, 1))

    def test_each_wrong_state_lands_in_its_own_confusion_cell(self):
        self.positive_control()
        for state in ("AMBIGUOUS", "MISSING", "UNREADABLE", "UNAVAILABLE"):
            def mutate(m, state=state):
                candidate(m, "gross_weight").update(
                    value_state=state, normalized_value=None, uom=None,
                    raw_value=candidate(m, "gross_weight")["raw_value"] if state == "AMBIGUOUS" else None,
                    value_reason=contract.UNREADABLE if state == "UNREADABLE" else "")
            report = scorer.score([make_case(mutate=mutate)])
            self.assertEqual(cell(report, PRESENT, state), 1, state)
            self.assertEqual(cell(report, PRESENT, PRESENT), 11, state)
            others = sum(sum(row) for row in report["confusion"]["matrix"]) - 12
            self.assertEqual(others, 0, state)
            self.assertEqual(report["state_exact"]["numerator"], 11, state)
            # An ambiguous answer may keep the raw text; it is still not a correct PRESENT value.
            self.assertEqual((report["value_raw_exact"]["numerator"], report["value_normalized_exact"]["numerator"]), (11, 11), state)

    def test_value_denominator_is_label_present_fields_only(self):
        self.positive_control()
        labels = list(labels_of("IV-01"))
        index = [label.field_key for label in labels].index("po_number")
        labels[index] = scorer.Label("po_number", MISSING, None, None, None)
        report = scorer.score([make_case(labels=tuple(labels), mutate=lambda m: as_missing(m, "po_number"))])
        self.assertEqual((report["value_normalized_exact"]["numerator"], report["value_normalized_exact"]["denominator"]), (11, 11))
        self.assertEqual(report["state_exact"]["denominator"], 12)
        self.assertEqual(cell(report, MISSING, MISSING), 1)

    def test_a_non_present_prediction_never_matches_a_value_label(self):
        # Even a label with no normalized value and no unit is not matched by a MISSING prediction (None == None).
        labels = list(labels_of("IV-01"))
        index = [label.field_key for label in labels].index("po_number")
        labels[index] = scorer.Label("po_number", PRESENT, None, None, None)
        report = scorer.score([make_case(labels=tuple(labels), mutate=lambda m: as_missing(m, "po_number"))])
        self.assertEqual((report["value_normalized_exact"]["numerator"], report["value_normalized_exact"]["denominator"]), (11, 12))
        self.assertEqual(report["value_raw_exact"]["numerator"], 11)

    def test_label_state_other_than_present_is_state_scored_only(self):
        labels = list(labels_of("IV-01"))
        index = [label.field_key for label in labels].index("po_number")
        labels[index] = scorer.Label("po_number", "NOT_APPLICABLE", None, None, None)
        report = scorer.score([make_case(labels=tuple(labels))])
        self.assertEqual(cell(report, "NOT_APPLICABLE", PRESENT), 1)
        self.assertEqual(report["state_exact"]["numerator"], 11)
        self.assertEqual(report["value_normalized_exact"]["denominator"], 11)

    def test_totals_add_across_cases(self):
        report = scorer.score([make_case("IV-01", mutate=lambda m: as_missing(m, "uom")),
                               make_case("IV-02", mutate=lambda m: as_missing(m, "buyer_name"))])
        self.assertEqual((report["state_exact"]["numerator"], report["state_exact"]["denominator"]), (22, 24))
        self.assertEqual(cell(report, PRESENT, MISSING), 2)
        self.assertEqual([row["state_exact"]["numerator"] for row in report["cases"]], [11, 11])

    def test_zero_present_labels_make_the_value_metrics_not_scorable(self):
        labels = tuple(scorer.Label(label.field_key, MISSING, None, None, None) for label in labels_of("IV-01"))

        def all_missing(m):
            for key in FIELDS:
                as_missing(m, key)
        report = scorer.score([make_case(labels=labels, mutate=all_missing)])
        self.assertEqual(report["state_exact"]["value"], "1.0000")
        for name in ("value_normalized_exact", "value_raw_exact"):
            self.assertEqual(report[name], {"numerator": 0, "denominator": 0, "value": "NOT_SCORABLE"}, name)

    def test_no_scored_case_is_not_scorable_never_zero_or_one(self):
        report = scorer.score([])
        for name in ("state_exact", "value_normalized_exact", "value_raw_exact", "version_echo_exact", "contract_valid"):
            self.assertEqual(report[name]["value"], "NOT_SCORABLE", name)
        self.assertEqual(report["case_counts"]["submitted"], 0)
        self.assertEqual(report["evidence"]["fabrication"]["value"], "NOT_SCORABLE")

    def test_ratio_is_exact_integer_arithmetic(self):
        for numerator, denominator, value in ((1, 3, "0.3333"), (2, 3, "0.6667"), (0, 5, "0.0000"), (5, 5, "1.0000"),
                                              (1, 8, "0.1250"), (1, 32, "0.0313"), (23, 24, "0.9583")):
            self.assertEqual(scorer.ratio(numerator, denominator)["value"], value)
        self.assertEqual(scorer.ratio(0, 0), {"numerator": 0, "denominator": 0, "value": "NOT_SCORABLE"})


class Gate(ScorerBase):
    @p0
    def test_neg_reordered_answer_is_rejected_and_excluded_from_field_metrics(self):
        self.positive_control()

        def swap(m):
            fields = m["field_candidates"]
            fields[0], fields[1] = fields[1], fields[0]
        report = scorer.score([make_case(mutate=swap)])
        self.assertEqual((report["case_counts"]["rejected"], report["case_counts"]["scored"]), (1, 0))
        self.assertEqual(report["contract_valid"]["numerator"], 0)
        self.assertEqual(report["state_exact"]["value"], "NOT_SCORABLE")
        self.assertEqual(sum(sum(row) for row in report["confusion"]["matrix"]), 0)
        self.assertEqual(report["version_echo_exact"]["numerator"], 1)

    @p0
    def test_neg_partial_answer_is_rejected_not_scored_on_what_it_has(self):
        self.positive_control()
        report = scorer.score([make_case(mutate=lambda m: m["field_candidates"].pop())])
        self.assertEqual((report["case_counts"]["rejected"], report["case_counts"]["scored"]), (1, 0))
        self.assertEqual(report["state_exact"]["denominator"], 0)
        self.assertEqual(sum(sum(row) for row in report["confusion"]["matrix"]), 0)

    @p0
    def test_neg_rejected_answers_do_not_dilute_or_inflate_the_scored_ones(self):
        report = scorer.score([make_case("IV-01"),
                               make_case("IV-02", mutate=lambda m: m["field_candidates"].pop())])
        self.assertEqual((report["state_exact"]["numerator"], report["state_exact"]["denominator"]), (12, 12))
        self.assertEqual((report["contract_valid"]["numerator"], report["contract_valid"]["denominator"]), (1, 2))

    @p0
    def test_neg_malformed_submissions_are_rejected_without_crashing(self):
        for message in (None, [], "x", 5, {}, [{"field_candidates": []}], {"processing_status": ["COMPLETED"]}):
            case = make_case()
            case = scorer.Case(case.fixture_id, case.expected, case.labels, message, case.expectation_sha256)
            report = scorer.score([case])
            self.assertEqual((report["case_counts"]["rejected"], report["case_counts"]["scored"]), (1, 0), message)
            self.assertEqual(report["version_echo_exact"]["numerator"], 0, message)

    @p0
    def test_neg_a_wrong_echo_is_counted_as_not_exact(self):
        self.assertTrue(scorer.version_echo_exact(*(lambda c: (c.expected, c.message))(make_case())))
        for key, wrong in (("attempt_id", "att-other"), ("document_version_id", "dv-other"), ("source_digest", "0" * 64)):
            report = scorer.score([make_case(mutate=lambda m: m.update({key: wrong}))])
            self.assertEqual(report["version_echo_exact"]["numerator"], 0, key)
            self.assertEqual(report["case_counts"]["rejected"], 1, key)

    def test_failed_message_is_accepted_but_has_no_fields_to_score(self):
        def fail(m):
            m.pop("field_candidates")
            m.update(processing_status="FAILED", error={"code": "PARTIAL_RESULT"})
        report = scorer.score([make_case(mutate=fail)])
        self.assertEqual((report["case_counts"]["accepted_failed"], report["case_counts"]["scored"]), (1, 0))
        self.assertEqual(report["contract_valid"]["numerator"], 1)
        self.assertEqual(report["state_exact"]["value"], "NOT_SCORABLE")

    @p0
    def test_neg_outcome_follows_the_gate_so_a_broken_gate_changes_the_numbers(self):
        # If the oracle accepted everything, a partial answer would reach field scoring. The scorer must refuse
        # to invent a score for a labelled field that has no candidate.
        with mock.patch.object(contract, "validate_message", accept_everything):
            with self.assertRaises(scorer.ScorerError):
                scorer.score([make_case(mutate=lambda m: m["field_candidates"].pop())])
            report = scorer.score([make_case(mutate=lambda m: m.update(document_version_id="dv-other"))])
        self.assertEqual(report["case_counts"]["rejected"], 0)
        self.assertEqual(report["version_echo_exact"]["numerator"], 0)


class Integrity(ScorerBase):
    @p0
    def test_neg_labels_that_do_not_cover_the_family_are_refused(self):
        labels = labels_of("IV-01")
        for broken in (labels[:-1], labels[1:], labels[::-1], labels + labels[:1], ()):
            with self.assertRaises(scorer.ScorerError):
                scorer.score([make_case(labels=broken)])

    @p0
    def test_neg_duplicate_candidate_keys_in_an_accepted_message_are_refused(self):
        case = make_case()
        duplicate = deepcopy(case.message)
        duplicate["field_candidates"].append(deepcopy(duplicate["field_candidates"][0]))
        with mock.patch.object(contract, "validate_message", accept_everything):
            with self.assertRaises(scorer.ScorerError):
                scorer.score([scorer.Case(case.fixture_id, case.expected, case.labels, duplicate, case.expectation_sha256)])

    def test_labels_come_from_the_pinned_expectation(self):
        labels = {label.field_key: label for label in labels_of("IV-01")}
        self.assertEqual(tuple(labels), FIELDS)
        self.assertEqual((labels["total_value"].normalized, labels["quantity"].uom), ("2500", "carton"))
        self.assertEqual({label.state for label in labels.values()}, {PRESENT})
        self.assertEqual(labels_of("IV-02")[4].normalized, "2450")

    @p0
    def test_neg_non_text_or_float_labels_and_unknown_states_are_refused(self):
        base = reference.load_pair("IV-01")[1]
        for change in ({"normalized_value": 2500.5}, {"normalized_value": ["x"]}, {"value_state": "GUESSED"}):
            expectation = deepcopy(base)
            expectation["field_candidates"][4].update(change)
            with self.assertRaises(scorer.ScorerError):
                scorer.labels_from_expectation(expectation)

    def test_vocabularies_match_the_reference(self):
        self.assertEqual(set(scorer.STATE_ORDER), reference.STATES)
        self.assertEqual(len(scorer.STATE_ORDER), 6)
        self.assertEqual(list(scorer.NEGATIVE_CLASSES), sorted(scorer.NEGATIVE_CLASSES))


class Evidence(ScorerBase):
    def test_status_and_reason_counts_follow_the_message(self):
        self.positive_control()
        report = scorer.score([make_case()])
        self.assertEqual(report["evidence"]["status_counts"], {"UNAVAILABLE": 12})
        self.assertEqual(report["evidence"]["reason_counts"], {"FICTIONAL_FIXTURE_NO_SOURCE_PDF": 12})
        other = scorer.score([make_case(mutate=lambda m: candidate(m, "uom")["evidence"].update(
            reason="BACKEND_CANNOT_BIND_LOCATOR"))])
        self.assertEqual(other["evidence"]["reason_counts"],
                         {"BACKEND_CANNOT_BIND_LOCATOR": 1, "FICTIONAL_FIXTURE_NO_SOURCE_PDF": 11})
        self.assertEqual(other["evidence"]["locator_claims_emitted"], 0)

    def test_what_counts_as_a_locator_claim(self):
        reason = "FICTIONAL_FIXTURE_NO_SOURCE_PDF"
        for evidence, expected in (
                ({"status": "UNAVAILABLE", "reason": reason}, False), ({"status": "AVAILABLE", "reason": reason}, True),
                ({"status": "UNAVAILABLE", "reason": reason, "page": 1}, True),
                ({"status": "UNAVAILABLE", "reason": reason, "snippet": "x"}, True),
                ({"status": "UNAVAILABLE", "reason": reason, "bounding_box": [0, 0, 1, 1]}, True),
                ({"status": "UNAVAILABLE", "reason": reason, "page": None}, False), (None, False), ("AVAILABLE", False)):
            self.assertIs(scorer.locator_claim(evidence), expected, evidence)

    @p0
    def test_neg_an_invented_locator_is_counted_as_fabricated_when_it_reaches_scoring(self):
        # The oracle rejects these. Only a broken gate lets one through; then the count must move.
        def invent(m):
            candidate(m, "quantity")["evidence"].update(status="AVAILABLE", page=1, snippet="100 cartons")
        self.assertEqual(scorer.score([make_case(mutate=invent)])["case_counts"]["rejected"], 1)
        with mock.patch.object(contract, "validate_message", accept_everything):
            evidence = scorer.score([make_case(mutate=invent)])["evidence"]
        self.assertEqual((evidence["locator_claims_emitted"], evidence["locator_claims_fabricated"]), (1, 1))
        self.assertEqual(evidence["fabrication"], {"numerator": 1, "denominator": 1, "value": "1.0000"})
        self.assertEqual(evidence["status_counts"], {"AVAILABLE": 1, "UNAVAILABLE": 11})

    @p0
    def test_neg_a_rejected_answer_adds_nothing_to_the_evidence_counts(self):
        report = scorer.score([make_case(mutate=lambda m: (candidate(m, "quantity")["evidence"].update(page=1),
                                                           m.update(attempt_id="att-other")))])
        self.assertEqual(report["evidence"]["status_counts"], {})
        self.assertEqual(report["evidence"]["locator_claims_emitted"], 0)

    def test_locator_coverage_and_correctness_are_not_scorable_for_these_labels(self):
        evidence = scorer.score([make_case()])["evidence"]
        self.assertEqual((evidence["locator_coverage"], evidence["locator_correctness"]),
                         ("NOT_SCORABLE", "NOT_SCORABLE"))
        self.assertEqual(evidence["fabrication"], {"numerator": 0, "denominator": 0, "value": "NOT_SCORABLE"})


class Rejections(ScorerBase):
    def test_worked_negatives_declare_every_class_with_exact_counts(self):
        counts = scorer.rejection_counts(worked.worked_negatives())
        self.assertEqual(tuple(counts), scorer.NEGATIVE_CLASSES)
        self.assertEqual({name: row["submitted"] for name, row in counts.items()}, {
            "CLOSED_STATUS_OR_CODE": 4, "DECIMAL_FORMAT": 4, "ECHO_MISMATCH": 6, "FAMILY_OUTSIDE_V1": 1,
            "FORBIDDEN_KEY": 4, "INVENTED_LOCATOR": 4, "ORDER_DUPLICATE_OR_UNKNOWN_KEY": 6, "PARTIAL_PAYLOAD": 4,
            "STATE_OR_NULL_INCONSISTENCY": 6})
        for name, row in counts.items():
            self.assertEqual((row["rejected_as_expected"], row["wrongly_accepted"]), (row["submitted"], 0), name)

    @p0
    def test_neg_a_negative_that_is_actually_valid_is_counted_as_wrongly_accepted(self):
        expected, message = projections.projected("IV-01")
        counts = scorer.rejection_counts([scorer.Negative("PARTIAL_PAYLOAD", expected, message)])
        self.assertEqual(counts["PARTIAL_PAYLOAD"], {"submitted": 1, "rejected_as_expected": 0, "wrongly_accepted": 1})

    @p0
    def test_neg_a_broken_gate_shows_up_as_wrongly_accepted_in_every_class(self):
        negatives = worked.worked_negatives()
        with mock.patch.object(contract, "validate_message", accept_everything):
            counts = scorer.rejection_counts(negatives)
        for name, row in counts.items():
            self.assertEqual((row["rejected_as_expected"], row["wrongly_accepted"]), (0, row["submitted"]), name)
            self.assertGreater(row["submitted"], 0, name)

    @p0
    def test_neg_an_unknown_negative_class_is_refused(self):
        expected, message = projections.projected("IV-01")
        with self.assertRaises(scorer.ScorerError):
            scorer.rejection_counts([scorer.Negative("MADE_UP", expected, message)])

    @p0
    def test_neg_each_worked_negative_is_one_rule_away_from_an_accepted_message(self):
        # Positive control for the generator: every base is accepted, and every mutation is rejected on its own.
        for fixture_id in ("IV-01", "IV-02"):
            expected, base = projections.projected(fixture_id)
            self.assertEqual(scorer.gate(expected, base), "ACCEPTED_COMPLETED")
            for negative_class, mutate in worked.one_rule_mutations(base):
                message = deepcopy(base)
                mutate(message)
                self.assertNotEqual(message, base, negative_class)
                self.assertEqual(scorer.gate(expected, message), "REJECTED", negative_class)

    def test_rejections_are_part_of_the_score_report(self):
        report = scorer.score([make_case()], worked.worked_negatives())
        self.assertEqual(report["rejections_by_class"]["FAMILY_OUTSIDE_V1"],
                         {"submitted": 1, "rejected_as_expected": 1, "wrongly_accepted": 0})


class ForbiddenKeys(ScorerBase):
    def test_counts_at_any_depth_and_in_lists(self):
        self.assertEqual(scorer.forbidden_keys({"ok": 1}), 0)
        self.assertEqual(scorer.forbidden_keys({"approved": 1, "a": [{"confidence": 1}, {"b": {"Verified": 1}}]}), 3)
        self.assertEqual(scorer.forbidden_keys([{"match_state": 1}, "approved", 5]), 1)
        self.assertEqual(scorer.forbidden_keys(None), 0)

    @p0
    def test_neg_a_forbidden_key_is_rejected_and_counts_zero_among_accepted(self):
        report = scorer.score([make_case(mutate=lambda m: m.update(approved=True))],
                              [scorer.Negative("FORBIDDEN_KEY", *(lambda c: (c.expected, c.message))(
                                  make_case(mutate=lambda m: m.update(approved=True))))])
        self.assertEqual(report["case_counts"]["rejected"], 1)
        self.assertEqual(report["forbidden_keys_in_accepted"], 0)
        self.assertEqual(report["rejections_by_class"]["FORBIDDEN_KEY"]["rejected_as_expected"], 1)

    @p0
    def test_neg_a_broken_gate_makes_the_tripwire_fire(self):
        def decorate(m):
            m["approved"] = True
            candidate(m, "quantity")["confidence"] = "0.99"
        with mock.patch.object(contract, "validate_message", accept_everything):
            report = scorer.score([make_case(mutate=decorate)])
        self.assertEqual(report["forbidden_keys_in_accepted"], 2)
        self.assertEqual(report["case_counts"]["scored"], 1)

    @p0
    def test_neg_forbidden_keys_are_counted_in_accepted_failed_messages_too(self):
        def failed(m):
            m.pop("field_candidates")
            m.update(processing_status="FAILED", error={"code": "PARTIAL_RESULT"}, approved=True)
        with mock.patch.object(contract, "validate_message", accept_everything):
            report = scorer.score([make_case(mutate=failed)])
        self.assertEqual((report["case_counts"]["accepted_failed"], report["forbidden_keys_in_accepted"]), (1, 1))

    @p0
    def test_neg_a_rejected_message_is_not_counted_among_accepted(self):
        report = scorer.score([make_case(mutate=lambda m: m.update(approved=True))])
        self.assertEqual((report["case_counts"]["rejected"], report["forbidden_keys_in_accepted"]), (1, 0))


class WorkedReport(ScorerBase):
    def test_pv01_is_rejected_as_a_family_outside_v1_not_scored(self):
        report = scorer.score(worked.worked_cases())
        row = next(row for row in report["cases"] if row["fixture_id"] == "PV-01")
        self.assertEqual((row["outcome"], row["state_exact"]["value"], row["version_echo_exact"]),
                         ("REJECTED", "NOT_SCORABLE", True))
        self.assertEqual(report["case_counts"], {"submitted": 3, "accepted_completed": 2, "accepted_failed": 0,
                                                 "rejected": 1, "scored": 2})
        self.assertEqual((report["state_exact"]["numerator"], report["state_exact"]["denominator"]), (24, 24))
        self.assertEqual((report["contract_valid"]["numerator"], report["contract_valid"]["denominator"]), (2, 3))

    def test_every_row_and_the_report_carry_the_not_independent_label(self):
        report = scorer.score(worked.worked_cases())
        self.assertEqual(report["label_status"], "NOT_INDEPENDENT")
        self.assertEqual({row["label_status"] for row in report["cases"]}, {"NOT_INDEPENDENT"})
        for pair in (reference.PINS["IV-01"], reference.PINS["IV-02"], reference.PINS["PV-01"]):
            self.assertIn(pair.expected_sha256, {row["expectation_sha256"] for row in report["cases"]})

    def test_output_does_not_depend_on_input_order(self):
        cases, negatives = worked.worked_cases(), worked.worked_negatives()
        self.assertEqual(scorer.score(cases, negatives), scorer.score(cases[::-1], negatives[::-1]))

    def test_output_is_stable_and_starts_with_the_disclosure(self):
        first, second = worked.worked_text(), worked.worked_text()
        self.assertEqual(first, second)
        lines = first.split("\n")
        self.assertEqual(lines[1:6], ["# " + line for line in scorer.DISCLOSURE])
        for needle in ("NOT_INDEPENDENT", "TAUTOLOGICAL", "NOT_EVIDENCE", "NO_THRESHOLD", "PROPOSED_NOT_AUTHORIZED / NOT_RUN"):
            self.assertIn(needle, "\n".join(lines[:7]))
        self.assertNotIn("\r", first)
        self.assertTrue(first.endswith("}\n"))

    @p0
    def test_neg_the_report_has_no_verdict_threshold_or_clock(self):
        report = scorer.score(worked.worked_cases(), worked.worked_negatives())

        def keys(node):
            if type(node) is dict:
                for key, value in node.items():
                    yield str(key)
                    yield from keys(value)
            elif type(node) is list:
                for value in node:
                    yield from keys(value)
        for key in keys(report):
            self.assertNotIn(key.lower(), {"pass", "passed", "fail", "failed", "ok", "result", "status", "utc", "time",
                                           "timestamp", "date", "slo"}, key)
            for word in ("threshold", "target", "verdict", "commit", "approv"):
                self.assertNotIn(word, key.lower(), key)
        text = worked.worked_text()
        for word in ("PASSED", "REVIEWED", "QUALIFIED", "APPROVED", "INDEPENDENT_LABELS"):
            self.assertNotIn(word, text)
        self.assertEqual(text.count("AUTHORIZED"), text.count("NOT_AUTHORIZED"))
        self.assertEqual(text.count("INDEPENDENT"), text.count("NOT_INDEPENDENT"))

    @p1
    def test_neg_committed_worked_report_is_the_scorers_exact_output(self):
        # Read from the Git index like the other harness inputs: `git add` the golden file before running.
        self.assertEqual(sources.read(worked.GOLDEN_PATH), worked.worked_text().encode("ascii"))


if __name__ == "__main__":
    unittest.main()
