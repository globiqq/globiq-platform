"""Tests of the pure pre-persistence validation (Stage 09 Phase 04). No database, no I/O.

The database-level behavior of the (draft) store is proved separately on PostgreSQL; these cases prove that nothing malformed,
inconsistent, authoritative or unbound is ever prepared for storage, using the real Stage 08 results.

Run: python3 -m unittest discover -s tests/contracts/stage09_advisory -v
"""
import ast
import copy
import glob
import hashlib
import json
import os
import sys
import unittest
from uuid import UUID, uuid4

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "packages", "contracts"))

import stage09_advisory as S  # noqa: E402
from stage09_advisory import storage as ST  # noqa: E402

try:
    import jsonschema
except ImportError:
    jsonschema = None

PHASE01 = os.path.join(REPO, "scripts", "stage09_readiness", "fixtures", "cmp")
PACKAGE = os.path.join(REPO, "packages", "contracts", "stage09_advisory")


def cmp_files():
    return sorted(glob.glob(os.path.join(PHASE01, "*.cmp.json")) + glob.glob(os.path.join(HERE, "fixtures", "*.cmp.json")))


def advisory(path):
    with open(path, encoding="utf-8") as fh:
        return S.adapt(json.load(fh)).advisory


def bindings_for(adv, **overrides):
    d = adv["documents"]
    base = {
        "organization_id": str(uuid4()), "case_id": str(uuid4()),
        "first": {"document_id": str(uuid4()), "version_id": str(uuid4()), "digest": d[0]["source_digest"]},
        "second": {"document_id": str(uuid4()), "version_id": str(uuid4()), "digest": d[1]["source_digest"]},
    }
    base.update(overrides)
    return base


def codes(decision):
    return sorted({e["code"] for e in decision.errors})


STORABLE = [p for p in cmp_files() if advisory(p)["documents"][0]["source_digest"] and advisory(p)["documents"][1]["source_digest"]]


class Acceptance(unittest.TestCase):
    def test_every_real_result_with_exact_bindings_is_prepared_for_storage(self):
        self.assertGreaterEqual(len(STORABLE), 7)
        for path in STORABLE:
            adv = advisory(path)
            decision = ST.prepare_storage(adv, bindings_for(adv))
            self.assertTrue(decision.accepted, (os.path.basename(path), decision.errors))
            self.assertEqual(decision.errors, [])
            r = decision.record
            self.assertEqual(r["payload"], adv)
            self.assertEqual(r["authority_class"], "ADVISORY_NON_AUTHORITATIVE")
            self.assertIs(r["relationship_independently_verified"], False)
            self.assertEqual((r["first_digest"], r["second_digest"]), (adv["documents"][0]["source_digest"], adv["documents"][1]["source_digest"]))
            self.assertEqual(r["advisory_id"], adv["advisory_id"])
            self.assertEqual(r["source_comparison_id"], adv["source"]["comparison_id"])
            self.assertEqual(r["payload_digest"], hashlib.sha256(S.canonical(adv).encode("utf-8")).hexdigest())

    def test_the_prepared_record_has_exactly_the_stored_columns_and_no_actor_or_audit_field(self):
        adv = advisory(STORABLE[0])
        record = ST.prepare_storage(adv, bindings_for(adv)).record
        self.assertEqual(set(record), {
            "organization_id", "case_id", "first_document_id", "first_version_id", "first_digest", "second_document_id", "second_version_id",
            "second_digest", "advisory_id", "advisory_contract_version", "source_contract_version", "source_comparison_id", "relationship_mode",
            "relationship_independently_verified", "authority_class", "payload", "payload_digest"})

    def test_it_is_deterministic_and_never_modifies_its_inputs(self):
        adv = advisory(STORABLE[0])
        b = bindings_for(adv)
        before = (copy.deepcopy(adv), copy.deepcopy(b))
        first, second = ST.prepare_storage(adv, b), ST.prepare_storage(adv, b)
        self.assertEqual(S.canonical(first.record), S.canonical(second.record))
        self.assertEqual((adv, b), before)

    def test_uuid_objects_and_canonical_strings_are_both_accepted_and_normalized(self):
        adv = advisory(STORABLE[0])
        b = bindings_for(adv)
        as_objects = {"organization_id": UUID(b["organization_id"]), "case_id": UUID(b["case_id"]),
                      "first": {**b["first"], "document_id": UUID(b["first"]["document_id"]), "version_id": UUID(b["first"]["version_id"])},
                      "second": b["second"]}
        self.assertEqual(ST.prepare_storage(adv, as_objects).record["first_version_id"], b["first"]["version_id"])

    def test_the_payload_digest_changes_with_any_content_change(self):
        adv = advisory(STORABLE[0])
        other = copy.deepcopy(adv)
        other["findings"][0]["rule_id"] = "X"
        self.assertNotEqual(ST.payload_digest(adv), ST.payload_digest(other))


class AdvisoryRejection(unittest.TestCase):
    def setUp(self):
        self.adv = advisory(STORABLE[0])

    def rejects(self, mutate, *expected):
        adv = copy.deepcopy(self.adv)
        mutate(adv)
        decision = ST.prepare_storage(adv, bindings_for(self.adv))
        self.assertFalse(decision.accepted)
        self.assertIsNone(decision.record)
        for code in expected:
            self.assertIn(code, codes(decision))

    def test_unknown_contract_or_source_versions(self):
        self.rejects(lambda a: a["advisory_contract"].update(version="stage09-advisory/2"), "ADVISORY_UNKNOWN_VERSION")
        self.rejects(lambda a: a["advisory_contract"].update(name="x"), "ADVISORY_UNKNOWN_VERSION")
        self.rejects(lambda a: a["source"]["contract"].update(version="cmp-0.2"), "ADVISORY_UNKNOWN_SOURCE_VERSION")

    def test_anything_that_would_make_advice_authoritative(self):
        for key in ("backend_comparison_run", "backend_finding", "human_review_completed", "relationship_independently_verified"):
            self.rejects(lambda a, k=key: a["authority"].update({k: True}), "ADVISORY_NOT_NON_AUTHORITATIVE")
        self.rejects(lambda a: a["authority"].update(granted_authority="REVIEWER"), "ADVISORY_NOT_NON_AUTHORITATIVE")
        self.rejects(lambda a: a["authority"].update(**{"class": "AUTHORITATIVE"}), "ADVISORY_NOT_NON_AUTHORITATIVE")
        self.rejects(lambda a: a["relationship"].update(independently_verified=True), "ADVISORY_RELATIONSHIP")
        self.rejects(lambda a: a["relationship"].update(mode="independently_verified"), "ADVISORY_RELATIONSHIP")
        self.rejects(lambda a: a["relationship"].update(backend_link={"status": "LINKED"}), "ADVISORY_RELATIONSHIP")

    def test_approval_like_attributes_anywhere(self):
        for key in ("approved", "verified", "certified", "compliant", "decision", "success", "disposition", "approved_by", "verified_by"):
            self.rejects(lambda a, k=key: a.update({k: True}), "ADVISORY_APPROVAL_LIKE_KEY")
            self.rejects(lambda a, k=key: a["findings"][0]["sides"]["first"].update({k: True}), "ADVISORY_APPROVAL_LIKE_KEY")

    def test_invalid_evidence_digest_id_or_mapping(self):
        self.rejects(lambda a: a["findings"][0]["sides"]["first"]["evidence"].update(evidence_id="ev_zzz"), "ADVISORY_BAD_EVIDENCE_ID")
        self.rejects(lambda a: a["documents"][0].update(source_digest="abc"), "ADVISORY_BAD_DIGEST")
        self.rejects(lambda a: a["documents"][1].update(source_digest=None), "ADVISORY_BAD_DIGEST")
        self.rejects(lambda a: a.update(advisory_id="adv_1"), "ADVISORY_BAD_ID")
        self.rejects(lambda a: a["source"].update(comparison_id="cmp_1"), "ADVISORY_BAD_COMPARISON_ID")
        self.rejects(lambda a: a["documents"][0]["family_mapping"].update(status="OK"), "ADVISORY_BAD_MAPPING")
        self.rejects(lambda a: a["findings"][0]["mappings"]["outcome"].update(status="MAPPED_TO_MATCHED"), "ADVISORY_BAD_MAPPING")

    def test_a_payload_that_claims_a_backend_version_binding(self):
        self.rejects(lambda a: a["documents"][0].update(backend_binding={"status": "BOUND", "reason": "x", "document_version_id": str(uuid4())}),
                     "ADVISORY_CLAIMS_BINDING")

    def test_unvalidated_or_malformed_documents(self):
        self.rejects(lambda a: a["validation"].update(status="INVALID"), "ADVISORY_NOT_VALIDATED")
        self.rejects(lambda a: a["validation"].update(errors=[{"code": "x"}]), "ADVISORY_NOT_VALIDATED")
        self.rejects(lambda a: a.update(documents=a["documents"][:1]), "ADVISORY_DOCUMENTS")
        self.rejects(lambda a: a["documents"].reverse(), "ADVISORY_DOCUMENTS")
        for bad in (None, [], "x", 7, {}):
            decision = ST.prepare_storage(bad, bindings_for(self.adv))
            self.assertFalse(decision.accepted, bad)


class BindingRejection(unittest.TestCase):
    def setUp(self):
        self.adv = advisory(STORABLE[0])

    def refuses(self, bindings, *expected):
        decision = ST.prepare_storage(self.adv, bindings)
        self.assertFalse(decision.accepted)
        self.assertIsNone(decision.record)
        for code in expected:
            self.assertIn(code, codes(decision))

    def test_missing_or_extra_bindings(self):
        for bad in (None, {}, [], "x", {"organization_id": str(uuid4())}):
            self.refuses(bad, "BINDING_MISSING")
        b = bindings_for(self.adv)
        extra = dict(b, role="REVIEWER")
        self.refuses(extra, "BINDING_MISSING")
        for key in ("organization_id", "case_id", "first", "second"):
            partial = {k: v for k, v in b.items() if k != key}
            self.refuses(partial, "BINDING_MISSING")
        self.refuses(dict(b, first={"document_id": b["first"]["document_id"], "version_id": b["first"]["version_id"]}), "BINDING_MISSING")
        self.refuses(dict(b, first=dict(b["first"], extra="x")), "BINDING_MISSING")

    def test_unqualified_identifiers_are_never_accepted_or_repaired(self):
        b = bindings_for(self.adv)
        nil = "00000000-0000-0000-0000-000000000000"
        for bad in (None, "", "not-a-uuid", nil, 5, str(uuid4()).upper(), str(uuid4()) + " ", "../x", {"a": 1}):
            self.refuses(dict(b, organization_id=bad), "BINDING_UNQUALIFIED")
            self.refuses(dict(b, case_id=bad), "BINDING_UNQUALIFIED")
            self.refuses(dict(b, first=dict(b["first"], version_id=bad)), "BINDING_UNQUALIFIED")
            self.refuses(dict(b, second=dict(b["second"], document_id=bad)), "BINDING_UNQUALIFIED")

    def test_a_nil_uuid_object_is_not_an_identifier_either(self):
        b = bindings_for(self.adv)
        nil = UUID(int=0)
        for changed in (dict(b, organization_id=nil), dict(b, case_id=nil), dict(b, first=dict(b["first"], version_id=nil)),
                        dict(b, second=dict(b["second"], document_id=nil))):
            self.refuses(changed, "BINDING_UNQUALIFIED")

    def test_a_version_digest_that_differs_from_the_advisory_is_refused(self):
        b = bindings_for(self.adv)
        self.refuses(dict(b, first=dict(b["first"], digest="0" * 64)), "BINDING_DIGEST_MISMATCH")
        self.refuses(dict(b, second=dict(b["second"], digest="f" * 64)), "BINDING_DIGEST_MISMATCH")
        swapped = dict(b, first=dict(b["first"], digest=b["second"]["digest"]), second=dict(b["second"], digest=b["first"]["digest"]))
        self.refuses(swapped, "BINDING_DIGEST_MISMATCH")                                  # the roles cannot be swapped
        for bad in (None, "", "abc", "A" * 64, 5):
            self.refuses(dict(b, first=dict(b["first"], digest=bad)), "BINDING_UNQUALIFIED")

    def test_the_two_sides_must_be_two_different_versions_of_two_different_documents(self):
        b = bindings_for(self.adv)
        self.refuses(dict(b, second=dict(b["second"], version_id=b["first"]["version_id"])), "BINDING_DUPLICATE_VERSION")
        self.refuses(dict(b, second=dict(b["second"], document_id=b["first"]["document_id"])), "BINDING_DUPLICATE_DOCUMENT")


class Resubmission(unittest.TestCase):
    def test_replay_conflict_and_unknown(self):
        adv = advisory(STORABLE[0])
        record = ST.prepare_storage(adv, bindings_for(adv)).record
        self.assertEqual(ST.classify_resubmission(record["payload_digest"], record), "REPLAY")
        other = copy.deepcopy(adv)
        other["findings"] = other["findings"][:1]
        self.assertEqual(ST.classify_resubmission(ST.payload_digest(other), record), "CONFLICT")
        for bad in (None, "", "abc", 7):
            self.assertEqual(ST.classify_resubmission(bad, record), "UNKNOWN")


@unittest.skipUnless(jsonschema, "jsonschema is required")
class AgreementWithTheSchema(unittest.TestCase):
    def test_what_storage_accepts_always_satisfies_the_json_schema_and_the_reverse_holds_for_every_mutation(self):
        with open(os.path.join(PACKAGE, "advisory-boundary.schema.json"), encoding="utf-8") as fh:
            validator = jsonschema.Draft202012Validator(json.load(fh))
        mutations = [
            lambda a: None,
            lambda a: a["authority"].update(backend_finding=True),
            lambda a: a["relationship"].update(independently_verified=True),
            lambda a: a["advisory_contract"].update(version="stage09-advisory/2"),
            lambda a: a["documents"][0].update(source_digest="abc"),
            lambda a: a.update(approved=True),
            lambda a: a["findings"][0]["sides"]["first"]["evidence"].update(evidence_id="ev_x"),
            lambda a: a["documents"][0]["backend_binding"].update(status="BOUND"),
            lambda a: a["validation"].update(status="INVALID"),
            lambda a: a["documents"][0]["family_mapping"].update(status="OK"),
        ]
        for path in STORABLE:
            for index, mutate in enumerate(mutations):
                adv = advisory(path)
                original = copy.deepcopy(adv)
                try:
                    mutate(adv)
                except (IndexError, KeyError):
                    continue                                   # this result has no such part (for example, a refused comparison has no findings)
                if index and adv == original:
                    continue
                schema_ok = not list(validator.iter_errors(adv))
                storage_ok = not ST.validate_advisory(adv)
                if storage_ok:
                    self.assertTrue(schema_ok, (os.path.basename(path), index))     # storage never accepts what the schema rejects
                if index == 0:
                    self.assertTrue(schema_ok and storage_ok, os.path.basename(path))
                else:
                    self.assertFalse(storage_ok, (os.path.basename(path), index))   # and every mutation here is refused


class Purity(unittest.TestCase):
    def test_the_module_does_no_io_and_calls_nothing(self):
        with open(os.path.join(PACKAGE, "storage.py"), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                imported.add(node.module.split(".")[0])
        self.assertEqual(imported & {"os", "socket", "subprocess", "sqlite3", "psycopg", "django", "globiq", "datetime", "time", "random", "secrets"}, set())
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        self.assertFalse(names & {"open", "eval", "exec", "print", "uuid4"})


if __name__ == "__main__":
    unittest.main()
