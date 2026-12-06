"""End-to-end tests of the Local Document Agent with REAL execution: real seven-stage chain per PDF (subprocess), real Stage 08 engine, real Stage 09 advisory adapter, real HTTP server.

    python -m unittest discover -s local_agent/tests -p "test_workflow_e2e.py" -v        (from services/document-processor; about 3 minutes)
    set LOCAL_AGENT_SWEEP=1  -> also runs all 34 bundled scenarios and compares them with the NLP engineer's declared expectations (about 3 more minutes)

The scenario definitions live in acceptance.py (one source for the tests and for the Phase 07 evidence); this file turns every scenario into a test and adds the HTTP golden path (upload -> run -> poll -> read
-> download) and the Backend-handoff readiness checks.
"""
import hashlib
import http.client
import json
import os
import sys
import threading
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
import acceptance as ACC  # noqa: E402
from local_agent import server as SERVER  # noqa: E402
from local_agent import settings  # noqa: E402

sys.path.insert(0, str(settings.CONTRACTS_DIR))
import stage09_advisory as S09  # noqa: E402

FIXTURE_PDFS = settings.FIXTURES_DIR / "pdfs"


class ScenarioTests(unittest.TestCase):
    """One test per Phase 07 scenario; a failing assertion is named in the message."""

    @classmethod
    def setUpClass(cls):
        cls.results = {r["id"]: r for r in ACC.run_all()}

    def scenario(self, sid):
        r = self.results[sid]
        failed = [a for a in r["assertions"] if not a["passed"]]
        self.assertTrue(r["assertions"], "%s recorded no assertion" % sid)
        self.assertEqual(failed, [], "%s failed: %s" % (sid, [(a["assertion"], a["detail"]) for a in failed]))


def _make(sid):
    def test(self):
        self.scenario(sid)
    test.__doc__ = "scenario %s" % sid
    return test


for _sid in ("S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10", "S11", "S12", "S13", "S14"):
    setattr(ScenarioTests, "test_%s" % _sid.lower(), _make(_sid))


class HttpGoldenPathTests(unittest.TestCase):
    """The same golden path as a browser would drive it: upload two real PDFs, start the run, poll, read the result, download the reports and the evidence."""

    @classmethod
    def setUpClass(cls):
        cls.h = ACC.Harness()
        cls.httpd = SERVER.make_server("127.0.0.1", 0, cls.h.orch)
        cls.port = cls.httpd.server_address[1]
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.h.close()

    def req(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        conn.request(method, path, body=body, headers={"Host": "127.0.0.1:%d" % self.port, "Origin": "http://localhost:5173", **(headers or {})})
        r = conn.getresponse()
        data = r.read()
        conn.close()
        return r.status, dict((k.lower(), v) for k, v in r.getheaders()), data

    def test_upload_two_pdfs_then_run_then_read_and_download(self):
        inv = (FIXTURE_PDFS / "inv_base.pdf").read_bytes()
        pack = (FIXTURE_PDFS / "ps_short9.pdf").read_bytes()
        ups = []
        for name, data in (("my invoice.pdf", inv), ("my packing slip.pdf", pack)):
            s, _h, d = self.req("POST", "/api/local/uploads", data, {"Content-Type": "application/pdf", "X-File-Name": name})
            self.assertEqual(s, 201)
            up = json.loads(d)
            self.assertEqual(up["sha256"], hashlib.sha256(data).hexdigest())
            ups.append(up["upload_id"])
        body = json.dumps({"sources": {"first": {"kind": "upload", "id": ups[0]}, "second": {"kind": "upload", "id": ups[1]}}, "pair_id": "invoice_packing_slip",
                           "relationship": "declared_synthetic", "synthetic_attestation": True, "strict_units": False}).encode("utf-8")
        s, _h, d = self.req("POST", "/api/local/runs", body, {"Content-Type": "application/json"})
        self.assertEqual(s, 202)
        run_id = json.loads(d)["run_id"]
        view = None
        for _ in range(240):
            s, _h, d = self.req("GET", "/api/local/runs/%s" % run_id)
            self.assertEqual(s, 200)
            view = json.loads(d)
            if view["run"]["state"] in ("completed", "failed"):
                break
            time.sleep(0.5)
        run = view["run"]
        self.assertEqual(run["state"], "completed", run.get("outcome"))
        self.assertEqual(run["outcome"]["code"], "COMPARED")
        self.assertEqual(run["comparison"]["result_category"], "potential_mismatch")
        # uploads are consumed and the original bytes are exactly what was sent
        self.assertEqual(list(self.h.store.uploads.iterdir()), [])
        for role, data in (("first", inv), ("second", pack)):
            self.assertEqual(run["documents"][role]["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual((self.h.store.run_dir(run_id) / role / "source.pdf").read_bytes(), data)
            self.assertEqual(run["documents"][role]["output"]["processing_outcome"], "processed")
            self.assertEqual([x["native_status"] for x in run["documents"][role]["processing"]["stages"]],
                             ["accepted", "completed", "understood", "extracted", "interpreted", "evidenced", "processed"])
        self.assertEqual(run["documents"]["first"]["display_name"], "my invoice.pdf")
        q = [f for f in view["comparison"]["findings"] if f["finding_id"] == "IP-12:BK-R201"][0]
        self.assertEqual((q["outcome"], q["sides"]["A"]["raw_value"], q["sides"]["B"]["raw_value"]), ("MISMATCH", "10", "9"))
        self.assertEqual(view["advisory"]["advisory_contract"]["version"], "stage09-advisory/1")
        # downloads
        for key, ctype in (("report.json", "application/json"), ("report.md", "text/markdown"), ("first.source.pdf", "application/pdf"), ("second.source.pdf", "application/pdf"),
                           ("first.evidence_report.html", "text/html"), ("first.evidence_annotated.pdf", "application/pdf"), ("advisory.json", "application/json")):
            s, h, d = self.req("GET", "/api/local/runs/%s/files/%s" % (run_id, key))
            self.assertEqual(s, 200, key)
            self.assertTrue(h["content-type"].startswith(ctype), key)
            self.assertEqual(h["access-control-allow-origin"], "http://localhost:5173")
        s, h, d = self.req("GET", "/api/local/runs/%s/files/report.json" % run_id)
        report = json.loads(d)
        self.assertEqual(report["report_schema"], "local-agent-report/1")
        self.assertEqual(report["content_digest"], run["report"]["content_digest"])
        self.assertFalse(report["authority"]["backend_record"])
        text = self.req("GET", "/api/local/runs/%s/files/report.md" % run_id)[2].decode("utf-8")
        self.assertIn("LOCAL SYNTHETIC TEST RUN", text)
        self.assertIn("IP-12", text)
        # the report carries no local path
        for needle in (str(self.h.base), str(Path.home()), "AppData", ":\\\\"):
            self.assertNotIn(needle, json.dumps(report), needle)
            self.assertNotIn(needle, text, needle)
        s, _h, _d = self.req("DELETE", "/api/local/runs/%s" % run_id)
        self.assertEqual(s, 200)
        self.assertEqual(self.req("GET", "/api/local/runs/%s" % run_id)[0], 404)


class BackendHandoffReadinessTests(unittest.TestCase):
    """Track B evidence: the local result has the shape the Backend team will receive, and it cannot be stored or promoted by accident."""

    @classmethod
    def setUpClass(cls):
        cls.h = ACC.Harness()
        _run_id, cls.state, cls.rd = cls.h.sample_run("inv_base", "ps_short9", "invoice_packing_slip")
        cls.advisory = json.loads((cls.rd / "advisory.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.h.close()

    def test_the_advisory_is_valid_advice_and_binds_no_backend_version(self):
        self.assertEqual(S09.validate_source(json.loads((self.rd / "comparison.json").read_text(encoding="utf-8"))), [])
        self.assertEqual(self.advisory["authority"]["granted_authority"], "NONE")
        for d in self.advisory["documents"]:
            self.assertEqual(d["backend_binding"]["status"], "UNRESOLVED")
            self.assertIsNone(d["backend_binding"]["document_version_id"])
        self.assertFalse(self.advisory["relationship"]["independently_verified"])

    def test_the_pure_storage_validator_accepts_the_shape_but_refuses_to_store_without_backend_bindings(self):
        self.assertEqual(S09.validate_advisory(self.advisory), [])
        decision = S09.prepare_storage(self.advisory, None)
        self.assertFalse(decision.accepted)
        self.assertIsNone(decision.record)
        self.assertTrue(decision.errors)

    def test_packing_slip_stays_policy_blocked_and_is_never_a_packing_list(self):
        statuses = {d["role"]: d["family_mapping"]["status"] for d in self.advisory["documents"]}
        self.assertEqual(statuses["second"], "POLICY_BLOCKED")
        self.assertIsNone(self.advisory["documents"][1]["family_mapping"]["backend_target"])     # no Backend family is assigned to a packing slip (owner decision Q8)

    def test_no_run_artifact_contains_a_decision_or_approval_attribute(self):
        forbidden = {"approved", "verified", "certified", "compliant", "decision", "success", "disposition", "approved_by", "verified_by"}

        def keys(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    yield k.lower()
                    yield from keys(v)
            elif isinstance(obj, list):
                for v in obj:
                    yield from keys(v)
        for name in ("advisory.json", "report.json", "run.json"):
            doc = json.loads((self.rd / name).read_text(encoding="utf-8"))
            self.assertEqual(forbidden & set(keys(doc)), set(), name)

    def test_the_run_state_conforms_to_the_documented_schema(self):
        schema_path = settings.PACKAGE_DIR / "local-run.schema.json"
        self.assertTrue(schema_path.is_file())
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema is not installed")
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.validate(json.loads((self.rd / "run.json").read_text(encoding="utf-8")), schema)
        bad = json.loads((self.rd / "run.json").read_text(encoding="utf-8"))
        bad["authority"]["backend_record"] = True
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, schema)
        bad = json.loads((self.rd / "run.json").read_text(encoding="utf-8"))
        bad["request"]["relationship"] = "verified"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, schema)


@unittest.skipUnless(os.environ.get("LOCAL_AGENT_SWEEP") == "1", "set LOCAL_AGENT_SWEEP=1 to run all 34 bundled scenarios through the workflow")
class FixtureSweepTests(unittest.TestCase):
    def test_all_bundled_scenarios_behave_as_the_nlp_engineer_declared(self):
        rows = ACC.fixture_sweep()
        self.assertEqual(len(rows), 34)
        self.assertEqual([r["case_id"] for r in rows if not r["as_expected"]], [])


if __name__ == "__main__":
    unittest.main()
