"""Reference-only conformance cases for the PROPOSED extraction_result/1 message (WP-M5-03 S1).

NOT_INDEPENDENT: every positive example is a projection of a hand-authored L-018 expectation (IV-01, IV-02,
PV-01) into the proposed shape. The projection is test code, not an AI output. No GQ-02 claim is made for any
other use. The contract is PROPOSED and NOT FROZEN until the AI owner agrees in writing.
"""

from copy import deepcopy
import json
import unittest
from unittest import mock
from uuid import NAMESPACE_URL, uuid5

import jsonschema

import extraction_interface_v1 as reference
import extraction_result_v1 as contract
from reporting import p0
import sources

SCHEMA_PATH = "packages/contracts/extraction_result/extraction-result.schema.json"
REASON = "FICTIONAL_FIXTURE_NO_SOURCE_PDF"
_OWN = object()  # distinguishes "the test message" from an explicit None payload


def expected_for(fixture_id):
    pin = reference.PINS[fixture_id]
    scope = reference.Scope(fixture_id, uuid5(NAMESPACE_URL, f"attempt:{pin.version_id}"),
                            uuid5(NAMESPACE_URL, pin.version_id))
    meta = scope.metadata()
    return scope, contract.Expected(meta["attempt_id"], meta["document_version_id"], meta["source_sha256"],
                                    meta["family"], meta["profile"], meta["pipeline_version"])


def projected(fixture_id):
    """NOT_INDEPENDENT: reshape the hand-authored reference result into extraction_result/1."""
    scope, expected = expected_for(fixture_id)
    old = reference.fixture_result(scope, *reference.load_pair(fixture_id))
    candidates = []
    for field in old["field_candidates"]:
        value = field["normalized_value"]
        candidates.append({
            "field_key": field["field_key"], "value_state": field["value_state"], "raw_value": field["raw_value"],
            "normalized_value": None if value is None else str(value), "uom": field["uom"],
            "value_reason": field["value_reason"], "evidence": {"status": "UNAVAILABLE", "reason": REASON},
        })
    return expected, {**expected.echo(), "processing_status": "COMPLETED", "field_candidates": candidates}


def projected_packing_list():
    """NOT_INDEPENDENT: the PV-01 expectation projected, to show a family absent from v1 is rejected."""
    scope, expected = expected_for("PV-01")
    old = reference.fixture_result(scope, *reference.load_pair("PV-01"))
    candidates = [{
        "field_key": f["field_key"], "value_state": f["value_state"], "raw_value": f["raw_value"],
        "normalized_value": None if f["normalized_value"] is None else str(f["normalized_value"]),
        "uom": f["uom"], "value_reason": f["value_reason"],
        "evidence": {"status": "UNAVAILABLE", "reason": REASON},
    } for f in old["field_candidates"]]
    return expected, {**expected.echo(), "processing_status": "COMPLETED", "field_candidates": candidates}


def failed(expected, code="PARTIAL_RESULT"):
    return {**expected.echo(), "processing_status": "FAILED", "error": {"code": code}}


class ExtractionResult(unittest.TestCase):
    def setUp(self):
        self.expected, self.message = projected("IV-01")
        self.schema = json.loads(sources.read(SCHEMA_PATH))
        self.validator = jsonschema.Draft202012Validator(self.schema)

    def candidate(self, key="quantity"):
        return next(c for c in self.message["field_candidates"] if c["field_key"] == key)

    def rejected(self, message=_OWN):
        with self.assertRaises(contract.InvalidResult):
            contract.validate_message(self.expected, self.message if message is _OWN else message)

    def schema_rejects(self, message=_OWN):
        self.assertFalse(self.validator.is_valid(self.message if message is _OWN else message))

    def test_positive_control_all_qualified_pairs_and_schema(self):
        jsonschema.Draft202012Validator.check_schema(self.schema)
        for fixture_id in ("IV-01", "IV-02"):
            expected, message = projected(fixture_id)
            contract.validate_message(expected, message)
            self.assertTrue(self.validator.is_valid(message))
            self.assertEqual(message["contract_version"], "extraction_result/1")

    def test_positive_control_explicit_error_for_each_code(self):
        for code in contract.ERROR_CODES:
            contract.validate_message(self.expected, failed(self.expected, code))
            self.assertTrue(self.validator.is_valid(failed(self.expected, code)))

    def test_legal_states_keep_distinct_reasons(self):
        for state in ("AMBIGUOUS", "MISSING", "UNREADABLE", "UNAVAILABLE"):
            candidate = self.candidate()
            candidate.update(value_state=state, normalized_value=None, uom=None,
                             raw_value=candidate["raw_value"] if state == "AMBIGUOUS" else None,
                             value_reason=contract.UNREADABLE if state == "UNREADABLE" else "")
            contract.validate_message(self.expected, self.message)

    def test_schema_property_names_carry_no_decision_vocabulary(self):
        def names(node):
            if isinstance(node, dict):
                for key, value in node.items():
                    if key == "properties":
                        yield from value
                    yield from names(value)
            elif isinstance(node, list):
                for value in node:
                    yield from names(value)
        found = set(names(self.schema))
        self.assertTrue({"attempt_id", "field_candidates", "error"} <= found)
        self.assertEqual({name for name in found if contract.FORBIDDEN_KEY.search(name)}, set())

    @p0
    def test_neg_no_approval_match_verification_or_confidence_keys(self):
        for key in ("approved", "matched", "verified", "confidence", "review_approved", "score"):
            for holder in (self.message, self.candidate(), self.candidate()["evidence"]):
                holder[key] = True if key != "confidence" else 0.99
                self.rejected()
                self.schema_rejects()
                del holder[key]
        contract.validate_message(self.expected, self.message)

    @p0
    def test_neg_no_invented_locator(self):
        evidence = self.candidate()["evidence"]
        for changes in ({"page": 1}, {"snippet": "x"}, {"bounding_box": [0, 0, 1, 1]}, {"status": "AVAILABLE"},
                        {"reason": "BECAUSE_I_SAY_SO"}, {"reason": None}):
            original = dict(evidence)
            evidence.update(changes)
            self.rejected()
            self.schema_rejects()
            evidence.clear()
            evidence.update(original)
        del self.candidate()["evidence"]
        self.rejected()

    @p0
    def test_neg_version_echo_mismatch(self):
        _, other = projected("IV-02")
        for key in ("attempt_id", "document_version_id", "source_digest", "family_profile_revision",
                    "pipeline_version", "document_type", "contract_version"):
            replacement = other[key] if other[key] != self.message[key] else "x-other"
            original = self.message[key]
            self.message[key] = replacement
            self.rejected()
            self.message[key] = original
        contract.validate_message(self.expected, self.message)

    @p0
    def test_neg_missing_or_malformed_echo(self):
        for key in contract.ECHO_KEYS:
            original = self.message.pop(key)
            self.rejected()
            self.schema_rejects()
            self.message[key] = original
        self.message["source_digest"] = self.message["source_digest"].upper()
        self.expected = contract.Expected(**{**self.expected.__dict__, "source_digest": self.message["source_digest"]})
        self.rejected()

    @p0
    def test_neg_partial_payload_is_rejected(self):
        full = self.message["field_candidates"]
        for fields in (full[:-1], full[:1], [], full + full[:1]):
            self.message["field_candidates"] = deepcopy(fields)
            self.rejected()
            self.schema_rejects()

    @p0
    def test_neg_partial_cannot_ride_inside_an_error(self):
        message = failed(self.expected)
        message["field_candidates"] = deepcopy(self.message["field_candidates"][:3])
        self.rejected(message)
        self.schema_rejects(message)
        message = failed(self.expected)
        message["error"]["delivered_fields"] = ["supplier_name"]
        self.rejected(message)
        self.schema_rejects(message)

    @p0
    def test_neg_result_cannot_carry_an_error_and_error_must_exist(self):
        self.message["error"] = {"code": "PARTIAL_RESULT"}
        self.rejected()
        self.schema_rejects()
        message = failed(self.expected)
        del message["error"]
        self.rejected(message)
        self.schema_rejects(message)

    @p0
    def test_neg_status_and_error_code_are_closed(self):
        for status in ("UNKNOWN", "PARTIAL", "partial", None, 1, ["COMPLETED"]):
            self.message["processing_status"] = status
            self.rejected()
            self.schema_rejects()
        for code in ("INVALID_RESULT", "SOURCE_UNAVAILABLE", "partial_result", "", None):
            message = failed(self.expected, code)
            self.rejected(message)
            self.schema_rejects(message)

    @p0
    def test_neg_decimals_are_strings_not_numbers(self):
        original = dict(self.candidate())
        for value in (101, 1.25, True, "1,250", "1e3", " 1", "-", "01", "1." , "1.2345678", "9" * 19):
            self.candidate().update(original | {"normalized_value": value})
            self.rejected()
        self.candidate().update(original | {"normalized_value": 101})
        self.schema_rejects()

    @p0
    def test_neg_inconsistent_nulls_and_states(self):
        target = self.candidate()
        original = dict(target)
        for changes in ({"raw_value": None}, {"normalized_value": None}, {"value_state": "MISSING"},
                        {"value_state": "GUESSED"}, {"value_state": "UNAVAILABLE"},
                        {"value_state": "UNREADABLE", "raw_value": None, "normalized_value": None, "uom": None},
                        {"value_state": "GUESSED", "raw_value": None, "normalized_value": None, "uom": None},
                        {"value_reason": "FREE_TEXT"}):
            target.update(original | changes)
            self.rejected()
            target.clear()
            target.update(original)

    @p0
    def test_neg_order_duplicate_and_unknown_field_keys(self):
        fields = self.message["field_candidates"]
        for first, second in (("buyer_name", "supplier_name"), ("supplier_name", "supplier_name"),
                              ("unsupported_field", "buyer_name")):
            changed = deepcopy(fields)
            changed[0]["field_key"], changed[1]["field_key"] = first, second
            self.message["field_candidates"] = changed
            self.rejected()
        self.message["field_candidates"] = fields
        self.schema_rejects(self.message | {"field_candidates": [{**fields[0], "field_key": "other"}] + fields[1:]})

    @p0
    def test_neg_family_not_specified_in_v1_is_rejected_not_defaulted(self):
        expected, message = projected_packing_list()
        with self.assertRaises(contract.InvalidResult):
            contract.validate_message(expected, message)
        self.assertFalse(self.validator.is_valid(message))
        self.message["document_type"] = "PACKING_LIST"
        self.rejected()
        self.schema_rejects()

    @p0
    def test_neg_count_and_keys_are_keyed_by_document_type(self):
        self.assertEqual(set(contract.FAMILY_FIELDS), {"COMMERCIAL_INVOICE"})
        self.assertEqual(len(self.schema["allOf"]), len(contract.FAMILY_FIELDS))
        branch = self.schema["allOf"][0]
        self.assertEqual(branch["if"]["properties"]["document_type"], {"const": "COMMERCIAL_INVOICE"})
        positions = branch["then"]["properties"]["field_candidates"]["prefixItems"]
        self.assertEqual(tuple(p["properties"]["field_key"]["const"] for p in positions),
                         contract.FAMILY_FIELDS["COMMERCIAL_INVOICE"])

    def test_a_synthetic_second_family_has_its_own_count_keys_and_not_applicable_set(self):
        """Shows the oracle is keyed, not global. The family X exists only inside this test and is NOT a real family."""
        fields = contract.FIELDS[:3]
        with mock.patch.dict(contract.FAMILY_FIELDS, {"X": fields}), \
                mock.patch.dict(contract.NOT_APPLICABLE_FIELDS, {"X": frozenset({"buyer_name"})}):
            expected = contract.Expected(**{**self.expected.__dict__, "document_type": "X"})
            message = {**expected.echo(), "processing_status": "COMPLETED",
                       "field_candidates": deepcopy(self.message["field_candidates"][:3])}
            message["field_candidates"][1].update(value_state="NOT_APPLICABLE", raw_value=None,
                                                  normalized_value=None, uom=None)
            contract.validate_message(expected, message)
            for wrong in (self.message["field_candidates"], message["field_candidates"][:2]):
                with self.assertRaises(contract.InvalidResult):
                    contract.validate_message(expected, {**message, "field_candidates": deepcopy(wrong)})

    @p0
    def test_neg_not_applicable_is_not_legal_for_an_invoice(self):
        self.candidate("total_value").update(value_state="NOT_APPLICABLE", raw_value=None,
                                             normalized_value=None, uom=None)
        self.rejected()
        self.schema_rejects()

    @p0
    def test_neg_decision_key_scan_rejects_even_if_the_key_sets_were_relaxed(self):
        # Each layer is checked on its own: relax the closed key sets so only the stem scan can reject.
        for key in ("approved", "matched", "verified", "confidence"):
            with mock.patch.object(contract, "ECHO_KEYS", (*contract.ECHO_KEYS, key)):
                self.message[key] = True
                self.rejected()
                del self.message[key]
            with mock.patch.object(contract, "CANDIDATE_KEYS", contract.CANDIDATE_KEYS | {key}):
                self.candidate()[key] = True
                self.rejected()
                del self.candidate()[key]
        contract.validate_message(self.expected, self.message)

    @p0
    def test_neg_unknown_status_is_rejected_with_either_body(self):
        error_body = failed(self.expected)
        error_body["processing_status"] = "UNKNOWN"
        self.rejected(error_body)
        self.schema_rejects(error_body)
        self.message["processing_status"] = "UNKNOWN"
        self.rejected()
        self.schema_rejects()

    @p0
    def test_neg_producer_identity_is_not_a_body_field(self):
        for key in ("producer", "producer_id", "grant", "organization_id", "tenant_id"):
            self.message[key] = "globiq.local.mock-syn-v1"
            self.rejected()
            self.schema_rejects()
            del self.message[key]

    @p0
    def test_neg_non_object_and_wrong_container_types(self):
        for message in (None, [], "COMPLETED", 1):
            self.rejected(message)
        self.message["field_candidates"] = {"supplier_name": {}}
        self.rejected()
        self.message["field_candidates"] = self.message["field_candidates"] and []
        self.rejected()
