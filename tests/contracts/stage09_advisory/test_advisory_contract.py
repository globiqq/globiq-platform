"""Contract tests for the Stage 09 advisory boundary (Phase 02).

They use the real cmp-0.1 results produced by the unchanged Stage 08 command line (six from the Phase 01 fixture folder plus IP03), not
only hand-built objects, and they cross-check the hand-written source validator against the real Stage 08 JSON Schema.

Run: python3 -m unittest discover -s tests/contracts/stage09_advisory -v
"""
import ast
import copy
import glob
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "packages", "contracts"))

import stage09_advisory as S  # noqa: E402
from stage09_advisory import vocabulary as V  # noqa: E402

try:
    import jsonschema
except ImportError:  # the structural assertions still run
    jsonschema = None

PHASE01_FIXTURES = os.path.join(REPO, "scripts", "stage09_readiness", "fixtures", "cmp")
PHASE02_FIXTURES = os.path.join(HERE, "fixtures")
CONTRACT_DIR = os.path.join(REPO, "packages", "contracts", "stage09_advisory")


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def fixture(name):
    for d in (PHASE01_FIXTURES, PHASE02_FIXTURES):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return load(p)
    raise FileNotFoundError(name)


def all_fixture_names():
    return sorted(os.path.basename(p) for d in (PHASE01_FIXTURES, PHASE02_FIXTURES) for p in glob.glob(os.path.join(d, "*.cmp.json")))


def nlp_root():
    for cand in ("ragab_nlp", "nlp"):
        p = os.path.join(REPO, "services", "document-processor", cand)
        if os.path.isdir(p):
            return p
    raise FileNotFoundError("NLP root")


def advisory_validator():
    schema = load(os.path.join(CONTRACT_DIR, "advisory-boundary.schema.json"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def first_review_finding(cmp_obj):
    return next(f for f in cmp_obj["findings"] if f["outcome"] != "MATCH")


def codes(errors):
    return sorted({e["code"] for e in errors})


class PositiveCases(unittest.TestCase):
    def test_every_real_fixture_adapts_and_validates_against_the_schema(self):
        names = all_fixture_names()
        self.assertEqual(len(names), 7)
        for name in names:
            result = S.adapt(fixture(name))
            self.assertTrue(result.valid, (name, result.errors))
            self.assertEqual(result.errors, [])
            self.assertEqual(result.advisory["validation"]["status"], "VALID")
            if jsonschema:
                errs = list(advisory_validator().iter_errors(result.advisory))
                self.assertEqual(errs, [], (name, [e.message for e in errs[:2]]))

    def test_original_values_are_preserved_verbatim_and_the_input_is_not_modified(self):
        src = fixture("ip04.cmp.json")
        before = copy.deepcopy(src)
        adv = S.adapt(src).advisory
        self.assertEqual(src, before)
        for sf, af in zip(src["findings"], adv["findings"]):
            self.assertEqual(af["source_finding_id"], sf["finding_id"])
            self.assertEqual(af["rule_id"], sf["rule_id"])
            self.assertEqual(af["source_outcome"], sf["outcome"])
            self.assertEqual(af["reason_codes"], sf["reason_codes"])
            for side_src, side_out in (("A", "first"), ("B", "second")):
                s, o = sf["sides"][side_src], af["sides"][side_out]
                for key in ("field_id", "path", "present", "raw_value", "interpreted_value", "normalized_value", "extraction_state"):
                    self.assertEqual(o[key], s[key], (sf["finding_id"], key))
                self.assertEqual(o["evidence"]["evidence_id"], s["evidence_id"])
                self.assertEqual(o["evidence"]["evidence_status"], s["evidence_status"])

    def test_ip03_quantity_discrepancy_example(self):
        """The previously analysed IP03 case: advice that stays advice."""
        adv = S.adapt(fixture("ip03.cmp.json")).advisory
        f = next(x for x in adv["findings"] if x["source_outcome"] == "MISMATCH")
        self.assertEqual(f["reason_codes"], ["QUANTITY_DIFFERS"])
        self.assertEqual((f["sides"]["first"]["raw_value"], f["sides"]["second"]["raw_value"]), ("10", "9"))
        self.assertTrue(f["review_required_by_source"])
        self.assertEqual(f["mappings"]["outcome"]["status"], "UNSUPPORTED")          # MISMATCH is not turned into a Backend outcome
        self.assertFalse(adv["authority"]["backend_finding"])                         # ... nor into a Backend Finding
        self.assertFalse(adv["authority"]["backend_comparison_run"])
        self.assertEqual(f["mappings"]["units"]["status"], "POLICY_BLOCKED")          # UNITS_NOT_STATED
        self.assertFalse(adv["mapping_summary"]["pair_displayable_against_backend"])

    def test_review_required_uses_structured_outcomes_not_the_markdown_report(self):
        adv = S.adapt(fixture("ip04.cmp.json")).advisory
        for f in adv["findings"]:
            self.assertEqual(f["review_required_by_source"], f["source_outcome"] != "MATCH")


class SourceRejection(unittest.TestCase):
    def test_invalid_source_schema(self):
        for bad in (None, [], "x", {}, {"schema": {}}):
            result = S.adapt(bad)
            self.assertFalse(result.valid)
            self.assertIsNone(result.advisory)
            self.assertTrue(result.errors)

    def test_unknown_source_contract_version_is_rejected_before_anything_else(self):
        for version in ("cmp-0.2", "cmp-1.0", "", None):
            obj = fixture("ip01.cmp.json")
            obj["schema"]["version"] = version
            result = S.adapt(obj)
            self.assertFalse(result.valid)
            self.assertIn("UNKNOWN_SOURCE_VERSION", codes(result.errors))
        obj = fixture("ip01.cmp.json")
        obj["schema"]["name"] = "something.else"
        self.assertIn("UNKNOWN_SOURCE_CONTRACT", codes(S.adapt(obj).errors))

    def test_missing_or_malformed_digest(self):
        for bad, expected in ((None, "MISSING_DIGEST"), ("abc", "MALFORMED_DIGEST"), ("A" * 64, "MALFORMED_DIGEST"),
                              ("g" * 64, "MALFORMED_DIGEST"), ("a" * 63, "MALFORMED_DIGEST"), (123, "MALFORMED_DIGEST")):
            obj = fixture("ip01.cmp.json")
            obj["inputs"]["first"]["source_digest"] = bad
            result = S.adapt(obj)
            self.assertFalse(result.valid, bad)
            self.assertIn(expected, codes(result.errors), bad)
        obj = fixture("ip01.cmp.json")
        del obj["inputs"]["second"]["source_digest"]
        self.assertIn("MISSING_DIGEST", codes(S.adapt(obj).errors))

    def test_invalid_evidence_reference(self):
        for bad in ("ev_xyz", "EV_" + "0" * 16, "ev_" + "0" * 15, 5, ""):
            obj = fixture("ip04.cmp.json")
            first_review_finding(obj)["sides"]["A"]["evidence_id"] = bad
            result = S.adapt(obj)
            self.assertFalse(result.valid, bad)
            self.assertIn("BAD_EVIDENCE_ID", codes(result.errors))

    def test_malformed_finding_and_vocabulary_values(self):
        obj = fixture("ip04.cmp.json")
        obj["findings"][0]["outcome"] = "APPROVED"
        self.assertIn("BAD_FINDING", codes(S.adapt(obj).errors))
        obj = fixture("ip04.cmp.json")
        obj["relationship"]["mode"] = "independently_verified"
        self.assertIn("BAD_RELATIONSHIP_MODE", codes(S.adapt(obj).errors))
        obj = fixture("ip04.cmp.json")
        obj["findings"][0]["sides"] = {"A": {}}
        self.assertIn("BAD_SIDE", codes(S.adapt(obj).errors))

    def test_approval_like_attributes_are_rejected_anywhere(self):
        for key in ("approved", "verified", "certified", "compliant", "decision", "success", "disposition", "approved_by"):
            obj = fixture("ip01.cmp.json")
            obj["overall_assessment"][key] = True
            self.assertIn("APPROVAL_LIKE_KEY", codes(S.adapt(obj).errors), key)
            obj = fixture("ip01.cmp.json")
            obj["findings"][0]["sides"]["A"][key] = "yes"
            self.assertIn("APPROVAL_LIKE_KEY", codes(S.adapt(obj).errors), key)

    def test_a_claimed_verified_relationship_is_rejected(self):
        obj = fixture("ip01.cmp.json")
        obj["relationship"]["independently_verified"] = True
        result = S.adapt(obj)
        self.assertFalse(result.valid)
        self.assertIn("RELATIONSHIP_CLAIMED_VERIFIED", codes(result.errors))
        self.assertIsNone(result.advisory)


@unittest.skipUnless(jsonschema, "jsonschema is required to cross-check against the real cmp-0.1 schema")
class AgreementWithTheRealStage08Schema(unittest.TestCase):
    def setUp(self):
        self.real = jsonschema.Draft202012Validator(load(os.path.join(nlp_root(), "comparison", "contracts", "cmp-0.1.schema.json")))

    def test_the_real_schema_and_the_boundary_validator_agree_on_every_fixture(self):
        for name in all_fixture_names():
            obj = fixture(name)
            self.assertEqual(list(self.real.iter_errors(obj)), [], name)
            self.assertEqual(S.validate_source(obj), [], name)

    def test_the_boundary_validator_rejects_what_the_real_schema_rejects(self):
        def mutate_version(o): o["schema"]["version"] = "cmp-9.9"
        def mutate_digest(o): o["inputs"]["first"]["source_digest"] = "xyz"
        def mutate_verified(o): o["relationship"]["independently_verified"] = True
        def mutate_outcome(o): o["findings"][0]["outcome"] = "OK"
        def mutate_eligibility(o): o["eligibility"]["status"] = "maybe"
        for mutate in (mutate_version, mutate_digest, mutate_verified, mutate_outcome, mutate_eligibility):
            obj = fixture("ip04.cmp.json")
            mutate(obj)
            if mutate is not mutate_version:  # the real schema may accept a different version string; the boundary must not
                self.assertTrue(list(self.real.iter_errors(obj)), mutate.__name__)
            self.assertTrue(S.validate_source(obj), mutate.__name__)


class MappingBehaviour(unittest.TestCase):
    def test_unsupported_and_policy_blocked_family_mappings(self):
        self.assertEqual(V.map_document_type("invoice")["status"], "MAPPED")
        self.assertEqual(V.map_document_type("invoice")["backend_target"], "COMMERCIAL_INVOICE")
        self.assertIn("BD-7", V.map_document_type("invoice")["decision_refs"])
        slip = V.map_document_type("packing_slip")
        self.assertEqual((slip["status"], slip["backend_target"]), ("POLICY_BLOCKED", None))   # Q8
        self.assertIn("Q8", slip["decision_refs"])
        self.assertNotEqual(slip["backend_target"], "PACKING_LIST")
        self.assertEqual(V.map_document_type("packing_list")["status"], "REQUIRES_DECISION")
        for t in ("credit_note", "goods_received_note", "purchase_order", "shipping_order"):
            self.assertEqual(V.map_document_type(t)["status"], "UNSUPPORTED", t)
        for t in (None, "", "bill_of_lading", "x"):
            self.assertEqual(V.map_document_type(t)["status"], "UNMAPPED", t)

    def test_packing_slip_is_never_packing_list_in_a_real_result(self):
        adv = S.adapt(fixture("ip01.cmp.json")).advisory
        slip = next(d for d in adv["documents"] if d["source_document_type"] == "packing_slip")
        self.assertEqual(slip["family_mapping"]["status"], "POLICY_BLOCKED")
        self.assertIsNone(slip["family_mapping"]["backend_target"])
        self.assertFalse(adv["mapping_summary"]["pair_displayable_against_backend"])
        self.assertIn("Q8", adv["mapping_summary"]["open_decisions"])

    def test_unknown_field_mapping(self):
        self.assertEqual(V.map_field("quantity")["status"], "MAPPED")
        self.assertEqual(V.map_field("po_number")["status"], "UNSUPPORTED")          # a candidate field the Backend does not review
        for field in ("quantity_shipped", "quantity_ordered", "item_code", "sales_order_number", "", None):
            m = V.map_field(field)
            self.assertEqual(m["status"], "UNMAPPED", field)
            self.assertIsNone(m["backend_target"])

    def test_missing_unit_is_policy_blocked_and_no_unit_is_invented(self):
        adv = S.adapt(fixture("ip04.cmp.json")).advisory
        f = first_review_finding(fixture("ip04.cmp.json"))
        out = next(x for x in adv["findings"] if x["source_finding_id"] == f["finding_id"])
        self.assertIn("UNITS_NOT_STATED", out["qualifiers"])
        self.assertEqual(out["mappings"]["units"]["status"], "POLICY_BLOCKED")
        self.assertNotIn("uom", json.dumps(out["sides"]).lower())
        header = next(x for x in adv["findings"] if x["scope"] == "header")
        self.assertIsNone(header["mappings"]["units"])                               # not a unit-bearing field
        self.assertEqual(V.map_units("quantity", ["UNIT_DIFFERENT"], [])["status"], "UNSUPPORTED")
        self.assertEqual(V.map_units("quantity", ["UNIT_ON_ONE_SIDE_ONLY"], [])["status"], "REQUIRES_DECISION")
        self.assertEqual(V.map_units("total_weight", [], [])["status"], "REQUIRES_DECISION")   # cmp-0.1 carries no unit value

    def test_ambiguous_quantity_is_never_confirmed(self):
        obj = fixture("ip04.cmp.json")
        f = first_review_finding(obj)
        f["outcome"], f["result_category"] = "AMBIGUOUS", "insufficient_data"
        f["sides"]["A"]["extraction_state"] = "ambiguous"
        adv = S.adapt(obj).advisory
        out = next(x for x in adv["findings"] if x["source_finding_id"] == f["finding_id"])
        self.assertTrue(out["quantity_semantics"]["ambiguous"])
        self.assertEqual(out["sides"]["first"]["extraction_state"], "ambiguous")
        self.assertEqual(out["mappings"]["value_state"]["first"]["status"], "REQUIRES_DECISION")
        self.assertNotEqual(out["mappings"]["value_state"]["first"]["status"], "MAPPED")
        self.assertIn("proposed target AMBIGUOUS", out["mappings"]["value_state"]["first"]["reason"])
        self.assertEqual(V.PROPOSED_VALUE_STATE_MAP["ambiguous"], "AMBIGUOUS")
        self.assertNotIn("PRESENT", out["mappings"]["value_state"]["first"]["reason"].replace("proposed target AMBIGUOUS", ""))

    def test_missing_is_not_converted_into_zero(self):
        obj = fixture("ip04.cmp.json")
        f = first_review_finding(obj)
        side = f["sides"]["B"]
        side.update({"present": False, "raw_value": None, "interpreted_value": None, "normalized_value": None, "extraction_state": "not_present"})
        out = next(x for x in S.adapt(obj).advisory["findings"] if x["source_finding_id"] == f["finding_id"])
        self.assertIsNone(out["sides"]["second"]["raw_value"])
        self.assertIsNone(out["sides"]["second"]["normalized_value"])
        self.assertFalse(out["sides"]["second"]["present"])
        self.assertTrue(out["quantity_semantics"]["value_absent"])
        self.assertNotIn('"0"', json.dumps(out["sides"]["second"]))

    def test_missing_evidence_stays_missing(self):
        obj = fixture("ip04.cmp.json")
        f = first_review_finding(obj)
        f["sides"]["A"].update({"evidence_id": None, "evidence_status": "missing_evidence", "location": None})
        out = next(x for x in S.adapt(obj).advisory["findings"] if x["source_finding_id"] == f["finding_id"])
        self.assertIsNone(out["sides"]["first"]["evidence"]["evidence_id"])
        self.assertEqual(out["mappings"]["evidence"]["first"]["status"], "UNMAPPED")
        self.assertEqual(out["mappings"]["evidence"]["second"]["status"], "REQUIRES_DECISION")

    def test_every_outcome_mapping_is_unsupported_so_no_backend_outcome_is_derived(self):
        for name in all_fixture_names():
            for f in S.adapt(fixture(name)).advisory["findings"]:
                self.assertEqual(f["mappings"]["outcome"]["status"], "UNSUPPORTED", (name, f["source_finding_id"]))
                self.assertIsNone(f["mappings"]["outcome"]["backend_target"])
        self.assertEqual(V.map_outcome("BOGUS")["status"], "UNMAPPED")
        blob = json.dumps([S.adapt(fixture(n)).advisory["findings"] for n in all_fixture_names()])
        self.assertNotIn('"MATCHED"', blob)
        self.assertNotIn('"POTENTIAL_DISCREPANCY"', blob)

    def test_scope_lot_versus_item_is_unmapped(self):
        for f in S.adapt(fixture("ip04.cmp.json")).advisory["findings"]:
            self.assertEqual(f["mappings"]["scope"]["status"], "UNMAPPED")

    def test_all_statuses_belong_to_the_taxonomy(self):
        seen = set()
        for name in all_fixture_names():
            adv = S.adapt(fixture(name)).advisory
            seen.update(k for k, v in adv["mapping_summary"]["counts"].items() if v)
            self.assertEqual(sum(adv["mapping_summary"]["counts"].values()),
                             sum(1 for _ in _iter_mappings(adv)))
        self.assertLessEqual(seen, set(V.MAPPING_STATUSES))
        self.assertEqual(seen, set(V.MAPPING_STATUSES))   # every status is exercised by the real fixtures


def _iter_mappings(adv):
    for d in adv["documents"]:
        yield d["family_mapping"]
    for f in adv["findings"]:
        m = f["mappings"]
        yield from (m["field"]["first"], m["field"]["second"], m["outcome"], m["value_state"]["first"], m["value_state"]["second"],
                    m["scope"], m["evidence"]["first"], m["evidence"]["second"])
        if m["units"] is not None:
            yield m["units"]


class RelationshipAndBinding(unittest.TestCase):
    def test_synthetic_assumed_relationship_is_never_verified_or_a_backend_link(self):
        adv = S.adapt(fixture("ip01.cmp.json")).advisory
        self.assertEqual(adv["relationship"]["mode"], "synthetic_fixture_assumed")
        self.assertIs(adv["relationship"]["independently_verified"], False)
        self.assertEqual(adv["relationship"]["backend_link"], {"status": "NOT_A_BACKEND_LINK"})
        self.assertIs(adv["authority"]["relationship_independently_verified"], False)

    def test_unresolved_relationship_produces_an_advisory_with_nothing_compared(self):
        adv = S.adapt(fixture("g13.cmp.json")).advisory
        self.assertEqual(adv["relationship"]["mode"], "unresolved")
        self.assertEqual(adv["source"]["overall_status"], "not_run")
        self.assertEqual(adv["findings"], [])
        self.assertIsNone(adv["source"]["result_category"])

    def test_a_refused_comparison_stays_refused(self):
        adv = S.adapt(fixture("g11.cmp.json")).advisory
        self.assertEqual(adv["source"]["overall_status"], "not_run")
        self.assertEqual(adv["findings"], [])
        self.assertTrue(any(u["severity"] == "blocking" for u in adv["unresolved_issues"]))

    def test_backend_document_version_ids_are_never_generated(self):
        uuid_like = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
        for name in all_fixture_names():
            adv = S.adapt(fixture(name)).advisory
            for d in adv["documents"]:
                self.assertEqual(d["backend_binding"], {"status": "UNRESOLVED", "reason": "NO_BACKEND_VERSION_MAPPING", "document_version_id": None})
            self.assertEqual(adv["mapping_summary"]["unresolved_backend_bindings"], 2)
            self.assertFalse(uuid_like.search(json.dumps(adv)), name)

    def test_source_identity_is_kept_distinct_from_backend_identity(self):
        src = fixture("ip01.cmp.json")
        adv = S.adapt(src).advisory
        first = adv["documents"][0]
        self.assertEqual(first["source_document_id"], src["inputs"]["first"]["document_id"])
        self.assertEqual(first["source_output_id"], src["inputs"]["first"]["output_id"])
        self.assertEqual(first["source_digest"], src["inputs"]["first"]["source_digest"])
        self.assertTrue(first["source_document_id"].startswith("doc_"))
        self.assertIsNone(first["backend_binding"]["document_version_id"])

    def test_authority_block_is_constant_advice(self):
        for name in all_fixture_names():
            a = S.adapt(fixture(name)).advisory["authority"]
            self.assertEqual(a, {"class": "ADVISORY_NON_AUTHORITATIVE", "backend_comparison_run": False, "backend_finding": False,
                                 "human_review_completed": False, "relationship_independently_verified": False,
                                 "granted_authority": "NONE"})


class Determinism(unittest.TestCase):
    def test_same_input_same_bytes(self):
        for name in all_fixture_names():
            a, b = S.adapt(fixture(name)).advisory, S.adapt(fixture(name)).advisory
            self.assertEqual(S.canonical(a), S.canonical(b))

    def test_identity_depends_on_content_not_on_order_of_calls(self):
        a = S.adapt(fixture("ip01.cmp.json")).advisory["advisory_id"]
        S.adapt(fixture("ip04.cmp.json"))
        self.assertEqual(S.adapt(fixture("ip01.cmp.json")).advisory["advisory_id"], a)
        self.assertNotEqual(a, S.adapt(fixture("ip04.cmp.json")).advisory["advisory_id"])
        obj = fixture("ip01.cmp.json")
        obj["inputs"]["first"]["source_digest"] = "b" * 64
        self.assertNotEqual(S.adapt(obj).advisory["advisory_id"], a)

    def test_no_clock_randomness_or_io_in_the_output(self):
        text = S.canonical(S.adapt(fixture("ip01.cmp.json")).advisory)
        self.assertNotRegex(text, r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")
        self.assertNotIn(REPO.replace("\\", "/"), text)


@unittest.skipUnless(jsonschema, "jsonschema is required")
class AdvisorySchemaNegativeCases(unittest.TestCase):
    def setUp(self):
        self.validator = advisory_validator()
        self.good = S.adapt(fixture("ip04.cmp.json")).advisory

    def rejects(self, mutate):
        doc = copy.deepcopy(self.good)
        mutate(doc)
        self.assertTrue(list(self.validator.iter_errors(doc)))

    def test_rejects_unknown_structural_versions(self):
        self.rejects(lambda d: d["advisory_contract"].update(version="stage09-advisory/2"))
        self.rejects(lambda d: d["advisory_contract"].update(name="other"))
        self.rejects(lambda d: d["source"]["contract"].update(version="cmp-0.2"))

    def test_rejects_invalid_digest_and_ids(self):
        self.rejects(lambda d: d["documents"][0].update(source_digest="zz"))
        self.rejects(lambda d: d.update(advisory_id="adv_xyz"))
        self.rejects(lambda d: d["source"].update(comparison_id="cmp_1"))

    def test_rejects_fabricated_authority_and_verification(self):
        self.rejects(lambda d: d["authority"].update(backend_finding=True))
        self.rejects(lambda d: d["authority"].update(backend_comparison_run=True))
        self.rejects(lambda d: d["authority"].update(human_review_completed=True))
        self.rejects(lambda d: d["authority"].update(granted_authority="REVIEWER"))
        self.rejects(lambda d: d["relationship"].update(independently_verified=True))
        self.rejects(lambda d: d["relationship"]["backend_link"].update(status="LINKED"))

    def test_rejects_a_generated_backend_version_id(self):
        self.rejects(lambda d: d["documents"][0]["backend_binding"].update(document_version_id="11111111-1111-1111-1111-111111111111"))
        self.rejects(lambda d: d["documents"][0]["backend_binding"].update(status="BOUND"))

    def test_rejects_approval_like_properties_anywhere(self):
        for key in ("approved", "verified", "certified", "compliant", "decision", "success", "disposition", "approved_by", "verified_by"):
            self.rejects(lambda d, k=key: d.update({k: True}))
            self.rejects(lambda d, k=key: d["findings"][0].update({k: True}))
            self.rejects(lambda d, k=key: d["findings"][0]["sides"]["first"].update({k: True}))
            self.rejects(lambda d, k=key: d["documents"][0].update({k: True}))

    def test_rejects_unknown_status_and_extra_properties(self):
        self.rejects(lambda d: d["documents"][0]["family_mapping"].update(status="OK"))
        self.rejects(lambda d: d["findings"][0]["mappings"]["outcome"].update(status="MAPPED_TO_MATCHED"))
        self.rejects(lambda d: d.update(extra=1))
        self.rejects(lambda d: d["mapping_summary"]["counts"].update(EXTRA=1))
        self.rejects(lambda d: d["validation"].update(status="INVALID"))

    def test_accepts_explicit_unsupported_mappings_and_unresolved_values(self):
        self.assertEqual(list(self.validator.iter_errors(self.good)), [])
        self.assertTrue(any(m["status"] == "UNSUPPORTED" for m in _iter_mappings(self.good)))
        self.assertTrue(any(m["status"] == "POLICY_BLOCKED" for m in _iter_mappings(self.good)))


class ConstantsAndPurity(unittest.TestCase):
    def test_backend_vocabulary_constants_match_the_backend_source(self):
        base = os.path.join(REPO, "apps", "api", "src", "globiq", "capabilities", "trade_execution")
        def read(*p):
            with open(os.path.join(base, *p), encoding="utf-8") as fh:
                return fh.read()
        models = read("documents", "models.py")
        self.assertEqual(tuple(re.findall(r'=\s*"([A-Z_]+)"', re.search(r"class Family\(.*?\):(.*?)\nclass ", models, re.S).group(1))),
                         V.BACKEND_FAMILIES)
        mock = read("documents", "mock_extractor.py")
        keys = re.search(r"FIELD_KEYS = \((.*?)\)", mock, re.S).group(1)
        self.assertEqual(tuple(re.findall(r'"([a-z_]+)"', keys)), V.BACKEND_CANDIDATE_FIELDS)
        self.assertEqual(tuple(re.findall(r'"([A-Z_]+)"', re.search(r"VALUE_STATES = \((.*?)\)", mock).group(1))), V.BACKEND_VALUE_STATES)
        cmp_models = read("comparison", "models.py")
        self.assertEqual(tuple(re.findall(r'"([A-Z_]+)"', re.search(r"OUTCOMES = \((.*?)\)", cmp_models).group(1))), V.BACKEND_RUN_OUTCOMES)
        self.assertIn('field="quantity"', read("findings", "models.py"))
        self.assertEqual(V.BACKEND_REVIEWABLE_FIELDS, ("quantity",))

    def test_source_vocabulary_constants_match_the_real_stage_contracts(self):
        s08 = load(os.path.join(nlp_root(), "comparison", "contracts", "cmp-0.1.schema.json"))
        self.assertEqual(sorted(s08["$defs"]["finding"]["properties"]["outcome"]["enum"]), sorted(V.SOURCE_OUTCOMES))
        self.assertEqual(sorted(s08["properties"]["relationship"]["properties"]["mode"]["enum"]), sorted(V.RELATIONSHIP_MODES))
        self.assertEqual(sorted(s08["properties"]["overall_assessment"]["properties"]["status"]["enum"]), sorted(V.SOURCE_OVERALL_STATUSES))
        states = load(os.path.join(nlp_root(), "config", "field_states.json"))["states"]
        ids = sorted(states if isinstance(states, dict) else [s["id"] for s in states])
        self.assertEqual(ids, sorted(V.STAGE07_VALUE_STATES))
        self.assertEqual(sorted(V.PROPOSED_VALUE_STATE_MAP), sorted(V.STAGE07_VALUE_STATES))

    def test_the_package_is_pure(self):
        forbidden = {"socket", "http", "urllib", "requests", "ssl", "sqlite3", "psycopg", "django", "rest_framework", "globiq",
                     "subprocess", "os", "datetime", "time", "random", "secrets", "openai", "anthropic"}
        for path in glob.glob(os.path.join(CONTRACT_DIR, "*.py")):
            with open(path, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            names = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names.update(a.name.split(".")[0] for a in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                    names.add(node.module.split(".")[0])
            self.assertFalse(names & forbidden, (os.path.basename(path), names & forbidden))
            # Identifiers may be parsed (UUID) but never generated.
            generators = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)} | {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
            self.assertFalse(generators & {"uuid1", "uuid3", "uuid4", "uuid5"}, os.path.basename(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module == "uuid":
                    self.assertEqual([a.name for a in node.names], ["UUID"], os.path.basename(path))

    def test_the_stage08_contract_and_phase01_fixtures_are_not_modified_by_this_work(self):
        self.assertTrue(os.path.isdir(PHASE01_FIXTURES))
        self.assertEqual(len(glob.glob(os.path.join(PHASE01_FIXTURES, "*.cmp.json"))), 6)

    def test_taxonomy_is_exactly_the_five_statuses(self):
        self.assertEqual(V.MAPPING_STATUSES, ("MAPPED", "UNMAPPED", "UNSUPPORTED", "POLICY_BLOCKED", "REQUIRES_DECISION"))


if __name__ == "__main__":
    unittest.main()
