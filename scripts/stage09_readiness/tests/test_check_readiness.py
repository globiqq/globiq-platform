"""Self-tests for the Stage 09 readiness validation tool.

Most tests build a throwaway repository layout in a temporary directory, so they do not depend on the real repository's state;
a few run the tool against the real repository (read-only) to prove the properties that matter there.

Run: python3 -m unittest discover -s scripts/stage09_readiness/tests -v
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_DIR = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(TOOL_DIR, "..", ".."))
sys.path.insert(0, TOOL_DIR)

import check_readiness as cr  # noqa: E402

FIXTURES = os.path.join(TOOL_DIR, "fixtures", "cmp")
GATES_REL = cr.GATES


def write(root, rel, text):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def load_fixture(name):
    with open(os.path.join(FIXTURES, name), encoding="utf-8") as fh:
        return json.load(fh)


def by_id(report):
    return {c["id"]: c for c in report["checks"]}


class TempRepo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="s09_")
        self.addCleanup(shutil.rmtree, self.tmp, True)


class MissingComponents(TempRepo):
    """2. Missing schemas are reported without crashing."""

    def test_empty_repository_reports_gaps_and_does_not_crash(self):
        report = cr.build_report(self.tmp, [], [], head="a" * 40)
        self.assertEqual(cr.validate_report(report), [])
        checks = by_id(report)
        self.assertEqual(checks["DISC-01"]["status"], "GAP")
        self.assertEqual(checks["DISC-02"]["status"], "GAP")
        self.assertEqual(checks["DISC-03"]["status"], "GAP")
        self.assertEqual(checks["DISC-04"]["status"], "GAP")
        self.assertFalse(report["summary"]["all_checks_pass"])
        self.assertIsNone(report["baseline"]["nlp_root"])

    def test_corrupt_schema_is_reported_not_raised(self):
        write(self.tmp, "services/document-processor/nlp/output/out-0.1.schema.json", "{not json")
        report = cr.build_report(self.tmp, [], [], head=None)
        c = by_id(report)["DISC-01"]
        self.assertEqual(c["status"], "GAP")
        self.assertTrue(any("invalid JSON" in f for f in c["findings"]))

    def test_nlp_root_is_discovered_under_either_folder_name(self):
        for name in ("ragab_nlp", "nlp"):
            root = tempfile.mkdtemp(prefix="s09_")
            self.addCleanup(shutil.rmtree, root, True)
            write(root, "services/document-processor/%s/output/out-0.1.schema.json" % name, "{}")
            report = cr.build_report(root, [], [], head=None)
            self.assertEqual(report["baseline"]["nlp_root"], "services/document-processor/" + name)


class HttpSurface(TempRepo):
    """DISC-05 reports the actual routes: no review route is a GAP; a review route is never assumed to be safe or complete."""

    def urls(self, *paths):
        lines = ["from django.urls import path", "urlpatterns = ["] + ['    path("%s", None),' % p for p in paths] + ["]", ""]
        body = chr(10).join(lines)
        write(self.tmp, cr.BACKEND_SRC + "/globiq/capabilities/trade_execution/x/urls.py", body)

    def test_no_review_route_is_a_gap(self):
        self.urls("trade-cases", "document-uploads/<uuid:upload_id>/commit")
        c = by_id(cr.build_report(self.tmp, [], [], head=None))["DISC-05"]
        self.assertEqual(c["status"], "GAP")
        self.assertTrue(any("no HTTP route exists" in f for f in c["findings"]))

    def test_a_review_route_is_reported_but_not_judged(self):
        self.urls("trade-cases", "comparison-runs/<uuid:run_id>/revisions/<int:revision>/detail")
        c = by_id(cr.build_report(self.tmp, [], [], head=None))["DISC-05"]
        self.assertEqual(c["status"], "NOT_VERIFIED")
        self.assertNotEqual(c["status"], "PASS")
        self.assertTrue(any("comparison-runs" in f for f in c["findings"]))
        self.assertTrue(any("does not assess its authorization" in f for f in c["findings"]))


class PolicyGates(TempRepo):
    """4. Unapproved policy decisions remain blocked."""

    TABLE = ("| Gate Task | Operations | Gate Status | Authority |\n| --- | --- | --- | --- |\n"
             "| `WP-G-01` Finding disposition policy | `O29;O30` | `%s` | Founder |\n"
             "| `WP-G-04` Production comparison rule publisher authority | `x` | `BLOCKED_POLICY` | Founder |\n"
             "| `WP-G-03` Real-customer data | `x` | `BLOCKED_REAL_DATA` | Founder |\n"
             "| `WP-G-07` Reviewer confidentiality | `x` | `BLOCKED_REAL_PILOT` | Founder |\n")

    def test_blocked_gates_stay_blocked(self):
        write(self.tmp, GATES_REL, self.TABLE % "BLOCKED_POLICY")
        checks = by_id(cr.build_report(self.tmp, [], [], head=None))
        for cid in ("GATE-01", "GATE-02", "GATE-04"):
            self.assertEqual(checks[cid]["status"], "BLOCKED_POLICY", cid)
        self.assertEqual(checks["GATE-03"]["status"], "BLOCKED_POLICY")

    def test_a_changed_gate_is_never_read_as_permission(self):
        write(self.tmp, GATES_REL, self.TABLE % "APPROVED")
        c = by_id(cr.build_report(self.tmp, [], [], head=None))["GATE-01"]
        self.assertEqual(c["status"], "NOT_VERIFIED")
        self.assertNotEqual(c["status"], "PASS")

    def test_a_ledger_row_naming_the_gate_is_flagged_for_manual_review(self):
        write(self.tmp, GATES_REL, self.TABLE % "BLOCKED_POLICY")
        write(self.tmp, cr.LEDGER, "| L-999 | date | WP-G-01 something | **FOUNDER_VERIFIED** | x |\n")
        c = by_id(cr.build_report(self.tmp, [], [], head=None))["GATE-01"]
        self.assertEqual(c["status"], "NOT_VERIFIED")

    def test_real_data_and_confidentiality_gates_are_checked_against_the_ledger_too(self):
        write(self.tmp, GATES_REL, self.TABLE % "BLOCKED_POLICY")
        self.assertEqual(by_id(cr.build_report(self.tmp, [], [], head=None))["GATE-04"]["status"], "BLOCKED_POLICY")
        write(self.tmp, cr.LEDGER, "| L-998 | date | WP-G-07 reviewer boundary | **FOUNDER_VERIFIED** | x |\n")
        self.assertEqual(by_id(cr.build_report(self.tmp, [], [], head=None))["GATE-04"]["status"], "NOT_VERIFIED")

    def test_missing_gate_table_is_not_a_pass(self):
        c = by_id(cr.build_report(self.tmp, [], [], head=None))["GATE-01"]
        self.assertEqual(c["status"], "NOT_VERIFIED")


class DocumentTypeMapping(unittest.TestCase):
    """3. Unsupported document mappings are detected; nothing is mapped on the tool's own authority."""

    def test_undecided_and_declined_types_are_not_mapped(self):
        self.assertEqual(cr.map_document_type("packing_slip", {"packing_slip": ("DECLINED", None)}),
                         {"state": "DECLINED", "backend_family": None})
        self.assertEqual(cr.map_document_type("credit_note", {})["state"], "NO_RECORDED_DECISION")
        self.assertIsNone(cr.map_document_type("credit_note", {})["backend_family"])

    def test_packing_slip_is_detected_in_a_real_result(self):
        ctx = cr.Context(cr.Repo(REPO), [], [])
        ctx.registry = {}
        ctx.type_decisions = {"invoice": ("MAPPED", "COMMERCIAL_INVOICE"), "packing_slip": ("DECLINED", None)}
        row = cr.inspect_cmp(load_fixture("ip01.cmp.json"), ctx)
        self.assertEqual(row["type_mapping"], {"invoice": "MAPPED", "packing_slip": "DECLINED"})
        self.assertIn("DOCUMENT_TYPE_DECLINED:packing_slip", row["issues"])

    def test_the_real_repository_has_no_fully_mapped_pair(self):
        checks = by_id(cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head=None))
        self.assertEqual(checks["CMP-01"]["status"], "BLOCKED_POLICY")
        self.assertTrue(any("0 of 5" in f for f in checks["CMP-01"]["findings"]))


class VersionsRelationshipsEvidence(unittest.TestCase):
    def setUp(self):
        self.ctx = cr.Context(cr.Repo(REPO), [], [])
        self.ctx.registry = {}
        self.ctx.type_decisions = {}

    def test_unknown_document_versions_are_not_valid(self):
        """5."""
        digest = "a" * 64
        self.assertEqual(cr.resolve_document_version(digest, {}), "UNKNOWN")
        self.assertEqual(cr.resolve_document_version("short", {}), "UNKNOWN_MALFORMED_DIGEST")
        self.assertEqual(cr.resolve_document_version(None, {}), "UNKNOWN_MALFORMED_DIGEST")
        known = cr.resolve_document_version(digest, {digest: "dv-syn-x"})
        self.assertEqual(known, "KNOWN_FIXTURE_DIGEST_NO_BACKEND_VERSION_ID")
        for state in ("UNKNOWN", "UNKNOWN_MALFORMED_DIGEST", known):
            self.assertNotIn("VALID", state.replace("MALFORMED", ""))
            self.assertFalse(state.startswith("VALID"))

    def test_every_bundled_input_is_unresolved_against_the_backend(self):
        report = cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head=None)
        for row in report["cmp_result_inspection"]:
            self.assertTrue(set(row["version_resolution"].values()) <= {"UNKNOWN", "UNKNOWN_MALFORMED_DIGEST"}, row["file"])
        self.assertEqual(by_id(report)["CMP-07"]["status"], "BLOCKED_CONTRACT")

    def test_synthetic_relationships_are_never_verified(self):
        """6."""
        report = cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head=None)
        self.assertEqual(by_id(report)["CMP-08"]["status"], "PASS")
        for row in report["cmp_result_inspection"]:
            self.assertIs(row["independently_verified"], False)
        tampered = load_fixture("ip01.cmp.json")
        tampered["relationship"]["independently_verified"] = True
        row = cr.inspect_cmp(tampered, self.ctx)
        self.assertFalse(row["schema_ok"])
        self.assertTrue(any("independently_verified" in e for e in row["schema_errors"]))

    def test_a_verified_relationship_fails_the_relationship_check(self):
        tmp = tempfile.mkdtemp(prefix="s09_")
        self.addCleanup(shutil.rmtree, tmp, True)
        tampered = load_fixture("ip01.cmp.json")
        tampered["relationship"]["independently_verified"] = True
        path = os.path.join(tmp, "x.cmp.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(tampered, fh)
        report = cr.build_report(REPO, [path], [], head=None)
        self.assertEqual(by_id(report)["CMP-08"]["status"], "GAP")

    def test_missing_evidence_is_reported_and_never_fabricated(self):
        """7."""
        obj = load_fixture("ip04.cmp.json")
        victim = next(f for f in obj["findings"] if f["outcome"] != "MATCH")
        victim["sides"]["A"]["evidence_id"] = None
        before = copy.deepcopy(obj)
        row = cr.inspect_cmp(obj, self.ctx)
        self.assertEqual(row["sides_present_without_evidence_id"], 1)
        self.assertIn("PRESENT_VALUE_WITHOUT_EVIDENCE_ID", row["issues"])
        self.assertEqual(obj, before, "the inspected object must not be modified")
        self.assertIsNone(victim["sides"]["A"]["evidence_id"])

    def test_forbidden_decision_keys_are_rejected(self):
        obj = load_fixture("ip01.cmp.json")
        obj["overall_assessment"]["approved"] = True
        errors = cr.validate_cmp_minimal(obj)
        self.assertTrue(any("forbidden decision keys" in e for e in errors))

    def test_refused_results_say_nothing_was_compared(self):
        row = cr.inspect_cmp(load_fixture("g11.cmp.json"), self.ctx)
        self.assertEqual(row["overall_status"], "not_run")
        self.assertIn("NOTHING_COMPARED_NOTHING_TO_SEND", row["issues"])


class ReportProperties(unittest.TestCase):
    def test_report_is_deterministic(self):
        """8."""
        paths = cr.discover_cmp_paths([], None)
        a = cr.dumps(cr.build_report(REPO, paths, [], head="b" * 40))
        b = cr.dumps(cr.build_report(REPO, paths, [], head="b" * 40))
        self.assertEqual(a, b)
        self.assertEqual(cr.render_markdown(json.loads(a)), cr.render_markdown(json.loads(b)))

    def test_cli_output_is_byte_identical_across_runs(self):
        tmp = tempfile.mkdtemp(prefix="s09_")
        self.addCleanup(shutil.rmtree, tmp, True)
        outs = []
        for i in range(2):
            j, m = os.path.join(tmp, "r%d.json" % i), os.path.join(tmp, "r%d.md" % i)
            subprocess.run([sys.executable, "-B", os.path.join(TOOL_DIR, "check_readiness.py"), "--root", REPO, "--git-commit", "c" * 40,
                            "--json-out", j, "--md-out", m], check=True, capture_output=True)
            with open(j, "rb") as a, open(m, "rb") as b:
                outs.append((a.read(), b.read()))
        self.assertEqual(outs[0], outs[1])

    def test_report_validates_against_its_schema(self):
        """9."""
        report = cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head="d" * 40)
        self.assertEqual(cr.validate_report(report), [])
        try:
            import jsonschema
        except ImportError:  # the structural validator above already ran
            return
        with open(os.path.join(TOOL_DIR, "readiness_report.schema.json"), encoding="utf-8") as fh:
            schema = json.load(fh)
        jsonschema.validate(json.loads(cr.dumps(report)), schema)

    def test_the_validator_rejects_a_dishonest_report(self):
        report = cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head=None)
        bad = copy.deepcopy(report)
        bad["summary"]["all_checks_pass"] = True
        self.assertTrue(cr.validate_report(bad))
        bad = copy.deepcopy(report)
        bad["checks"][0]["status"] = "APPROVED"
        self.assertTrue(cr.validate_report(bad))
        bad = copy.deepcopy(report)
        bad["checks"][0]["evidence_paths"] = ["C:/Users/x/file"]
        self.assertTrue(cr.validate_report(bad))

    def test_not_everything_passes_and_known_incompatibilities_stay_visible(self):
        report = cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head=None)
        checks = by_id(report)
        self.assertFalse(report["summary"]["all_checks_pass"])
        for cid in ("CMP-01", "CMP-02", "CMP-05", "CMP-07", "GATE-01", "DISC-05"):
            self.assertNotEqual(checks[cid]["status"], "PASS", cid)
        for c in report["checks"]:
            if c["status"] != "PASS":
                self.assertTrue(c["findings"], c["id"])

    def test_report_has_no_absolute_paths_or_timestamps(self):
        text = cr.dumps(cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head=None))
        self.assertNotIn(REPO.replace("\\", "/"), text.replace("\\\\", "/"))
        self.assertNotRegex(text, r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")


class Integrity(unittest.TestCase):
    def test_tool_makes_no_changes_to_protected_sources(self):
        """10. Hash every protected tree before and after a full CLI run into a scratch directory."""
        repo = cr.Repo(REPO)
        nlp = None
        for cand in cr.NLP_CANDIDATES:
            if os.path.isdir(os.path.join(REPO, *cand.split("/"))):
                nlp = cand
        protected = list(cr.PROTECTED_DIRS) + ([nlp] if nlp else []) + ["docs/05-contracts", "docs/10-backend-implementation"]
        before = repo.tree_fingerprint(protected)
        tmp = tempfile.mkdtemp(prefix="s09_")
        self.addCleanup(shutil.rmtree, tmp, True)
        subprocess.run([sys.executable, "-B", os.path.join(TOOL_DIR, "check_readiness.py"), "--root", REPO,
                        "--json-out", os.path.join(tmp, "r.json"), "--md-out", os.path.join(tmp, "r.md")], check=True, capture_output=True)
        after = repo.tree_fingerprint(protected)
        self.assertEqual(before, after)
        self.assertEqual(sorted(os.listdir(tmp)), ["r.json", "r.md"])

    def test_the_run_reports_its_own_integrity(self):
        report = cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head=None)
        checks = by_id(report)
        self.assertEqual(checks["INT-01"]["status"], "PASS")
        self.assertEqual(checks["INT-03"]["status"], "PASS")
        self.assertTrue(report["integrity"]["protected_files_before_after_identical"])

    def test_the_tool_imports_no_network_database_or_ai_library(self):
        import ast
        with open(os.path.join(TOOL_DIR, "check_readiness.py"), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module.split(".")[0])
        self.assertFalse(names & set(cr.FORBIDDEN_IMPORTS), names & set(cr.FORBIDDEN_IMPORTS))

    def test_processed_is_not_approved(self):
        c = by_id(cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head=None))["INT-02"]
        self.assertEqual(c["status"], "PASS")
        self.assertTrue(any("processed_is_not_approved: True" in f for f in c["findings"]))


class ExpectedContracts(unittest.TestCase):
    def test_the_real_repository_contracts_are_identified(self):
        """1."""
        checks = by_id(cr.build_report(REPO, cr.discover_cmp_paths([], None), [], head=None))
        for cid in ("DISC-01", "DISC-02", "DISC-03", "DISC-04"):
            self.assertEqual(checks[cid]["status"], "PASS", cid)
        self.assertTrue(any("out-0.1" in f for f in checks["DISC-01"]["findings"]))
        self.assertTrue(any("cmp-0.1" in f for f in checks["DISC-02"]["findings"]))
        # The HTTP surface changes as the Backend evolves (Phase 03 added read routes); the tool must report whichever is true.
        self.assertIn(checks["DISC-05"]["status"], ("GAP", "NOT_VERIFIED"))
        self.assertTrue(any("routes found" in f for f in checks["DISC-05"]["findings"]))

    def test_bundled_fixtures_are_unmodified_cmp_results(self):
        listed = sorted(n for n in os.listdir(FIXTURES) if n.endswith(".cmp.json"))
        self.assertEqual(listed, ["ci01.cmp.json", "g01.cmp.json", "g11.cmp.json", "g13.cmp.json", "ip01.cmp.json", "ip04.cmp.json"])
        for name in listed:
            self.assertEqual(cr.validate_cmp_minimal(load_fixture(name)), [], name)


if __name__ == "__main__":
    unittest.main()
