"""Reference-only conformance cases for the three qualified fixture pairs."""

from copy import deepcopy
from hashlib import sha256
import unittest
from uuid import NAMESPACE_URL, uuid5

import extraction_interface_v1 as contract
from reporting import p0
import sources


def scope_for(fixture_id):
    version = contract.PINS[fixture_id].version_id
    return contract.Scope(fixture_id, uuid5(NAMESPACE_URL, f"attempt:{version}"), uuid5(NAMESPACE_URL, version))


class ExtractionInterface(unittest.TestCase):
    def setUp(self):
        self.scope = scope_for("PV-01")
        self.source, self.expectation = contract.load_pair("PV-01")
        self.result = contract.fixture_result(self.scope, self.source, self.expectation)

    def candidate(self, key="quantity"):
        return next(field for field in self.result["field_candidates"] if field["field_key"] == key)

    def rejected(self):
        with self.assertRaises(contract.InvalidInterface):
            contract.validate_result(self.scope, self.result)

    def test_all_qualified_pairs_and_profiles(self):
        for fixture_id in ("IV-01", "IV-02", "PV-01"):
            scope = scope_for(fixture_id)
            result = contract.fixture_result(scope, *contract.load_pair(fixture_id))
            self.assertEqual(tuple(field["field_key"] for field in result["field_candidates"]), contract.FIELDS)
            self.assertEqual({field["field_key"] for field in result["field_candidates"]
                              if field["value_state"] == "NOT_APPLICABLE"},
                             contract.PACKING_EXCLUSIONS if fixture_id == "PV-01" else set())
            self.assertTrue(all((field["evidence_status"], field["evidence_reason"]) ==
                                ("UNAVAILABLE", contract.NO_ORIGINAL) for field in result["field_candidates"]))

    def test_invoice_revision_and_digest_remain_distinct(self):
        first, second = scope_for("IV-01"), scope_for("IV-02")
        source, _ = contract.load_pair("IV-02")
        self.assertEqual(source["supersedes_document_version_id"], contract.PINS["IV-01"].version_id)
        self.assertEqual(source["version"], 2)
        for name in ("attempt_id", "document_version_id", "source_sha256"):
            self.assertNotEqual(first.metadata()[name], second.metadata()[name])

    def test_legal_states_and_nulls(self):
        for state in ("AMBIGUOUS", "MISSING", "UNREADABLE", "UNAVAILABLE"):
            candidate = self.candidate()
            candidate.update(value_state=state, normalized_value=None, uom=None,
                             raw_value=candidate["raw_value"] if state == "AMBIGUOUS" else None,
                             value_reason=contract.UNREADABLE if state == "UNREADABLE" else "")
            contract.validate_result(self.scope, self.result)

    @p0
    def test_neg_order_duplicate_and_invalid_field_keys(self):
        candidates = deepcopy(self.result["field_candidates"])
        for first, second in (("buyer_name", "supplier_name"), ("supplier_name", "supplier_name"),
                              ("unsupported_field", "buyer_name")):
            fields = deepcopy(candidates)
            fields[0]["field_key"], fields[1]["field_key"] = first, second
            self.result["field_candidates"] = fields
            self.rejected()

    @p0
    def test_neg_wrong_candidate_cardinality(self):
        candidates = self.result["field_candidates"]
        for fields in (candidates[:-1], [*candidates, candidates[-1]]):
            self.result["field_candidates"] = fields
            self.rejected()

    @p0
    def test_neg_unknown_and_ambiguous_value_states(self):
        self.candidate()["value_state"] = "GUESSED"
        self.rejected()
        self.candidate().update(value_state="AMBIGUOUS", uom=None)
        self.rejected()

    @p0
    def test_neg_incorrect_nulls_or_normalization_types(self):
        original = dict(self.candidate())
        for changes in ({"raw_value": None}, {"normalized_value": None}, {"normalized_value": True},
                        {"normalized_value": 1.25}, {"normalized_value": 10**12 + 1},
                        {"value_state": "MISSING"}, {"value_state": "UNAVAILABLE"},
                        {"value_state": "UNREADABLE", "raw_value": None, "normalized_value": None, "uom": None}):
            self.candidate().update(original | changes)
            self.rejected()

    @p0
    def test_neg_wrong_packing_list_applicability(self):
        excluded = self.candidate("total_value")
        for state in ("MISSING", "UNAVAILABLE"):
            excluded["value_state"] = state
            self.rejected()
        excluded["value_state"] = "NOT_APPLICABLE"
        self.candidate().update(value_state="NOT_APPLICABLE", raw_value=None, normalized_value=None, uom=None)
        self.rejected()

    @p0
    def test_neg_mismatched_scope_and_producer(self):
        invoice = scope_for("IV-01").metadata()
        for key, replacement in {
            "attempt_id": invoice["attempt_id"], "document_version_id": invoice["document_version_id"],
            "source_sha256": invoice["source_sha256"], "family": invoice["family"], "profile": invoice["profile"],
            "requested_fields": list(reversed(contract.FIELDS)), "producer": "unqualified",
            "purpose": "UNQUALIFIED", "pipeline_version": "mock-syn-v0",
        }.items():
            self.result[key] = replacement
            self.rejected()
            self.result[key] = self.scope.metadata()[key]

    @p0
    def test_neg_wrong_source_version(self):
        source, _ = contract.load_pair("IV-02")
        with self.assertRaises(contract.InvalidInterface):
            contract.fixture_result(self.scope, source, self.expectation)

    @p0
    def test_neg_extra_candidate_fields_and_fabricated_evidence(self):
        candidate = self.candidate()
        required = dict(candidate)
        candidate.pop("value_reason")
        self.rejected()
        candidate.update(required)
        for key, value in (("page", 1), ("bounding_box", [0, 0, 1, 1]), ("snippet", candidate["raw_value"]),
                           ("confidence", 1), ("evidence_ref", "foreign-source"), ("approved", True)):
            candidate[key] = value
            self.rejected()
            del candidate[key]
        candidate["evidence_status"] = "AVAILABLE"
        self.rejected()

    @p0
    def test_neg_fixture_expectation_cannot_claim_original_evidence(self):
        self.expectation["field_candidates"][0]["evidence"]["page"] = 1
        with self.assertRaises(contract.InvalidInterface):
            contract.fixture_result(self.scope, self.source, self.expectation)

    @p0
    def test_neg_extra_result_fields_cannot_certify_human_decisions(self):
        for field in ("review_approved", "comparison_certified"):
            self.result[field] = True
            self.rejected()
            self.result.pop(field)

    @p0
    def test_neg_changed_bytes_and_rights_require_requalification(self):
        for suffix, expectation in (("content", False), ("expected_extraction", True)):
            path = f"{sources.INVOICE_PL}/IV-01.{suffix}.json"
            row, = (row for row in sources.read_csv(sources.INVOICE_PL_INVENTORY) if row["path"] == path)
            raw = sources.read(path)
            changed = raw + b" "
            for data, inventory_row in (
                (changed, row), (changed, row | {"sha256": sha256(changed).hexdigest()}),
                (raw, row | {"rights_status": "NOT_QUALIFIED"}),
                (raw, row | {"permitted_operations": "OFFLINE_EVALUATION"}),
            ):
                with self.assertRaises(contract.InvalidInterface):
                    contract.qualified_blob(data, inventory_row, fixture_id="IV-01", expectation=expectation)
