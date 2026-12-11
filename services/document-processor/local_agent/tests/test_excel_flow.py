"""Excel Trade Reconciliation through the REAL local server: upload boundary, inspection, confirmed mapping, reconciliation, evidence integrity, exports, deletion.

    python -m unittest discover -s local_agent/tests -p "test_excel_flow.py" -v        (from services/document-processor; about 30 seconds)

The golden path uploads the two genuine synthetic .xlsx files as bytes (not by sample id), exactly as the web app does.
"""
import ast
import http.client
import json
import shutil
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from local_agent import excel_flow as XL  # noqa: E402
from local_agent import orchestrator as ORC  # noqa: E402
from local_agent import server as SERVER  # noqa: E402
from local_agent import settings  # noqa: E402
from local_agent import store as STORE  # noqa: E402

FIX = settings.EXCEL_FIXTURES_DIR
A_BYTES = (FIX / "SYN-A_po_outstanding_details.xlsx").read_bytes()
B_BYTES = (FIX / "SYN-B_pending_received.xlsx").read_bytes()
GOLDEN = {k: v for k, v in json.loads((FIX / "golden_mapping.json").read_text(encoding="utf-8")).items() if k in ("a", "b")}
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class ExcelServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Path(tempfile.mkdtemp(prefix="la_xl_"))
        cls.orch = ORC.Orchestrator(STORE.RunStore(cls.base))
        cls.httpd = SERVER.make_server("127.0.0.1", 0, cls.orch)
        cls.xl = cls.httpd.RequestHandlerClass.agent.xl
        cls.port = cls.httpd.server_address[1]
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()
        cls.golden_run = cls._golden()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        shutil.rmtree(cls.base, ignore_errors=True)

    @classmethod
    def req(cls, method, path, body=None, headers=None, host=None):
        conn = http.client.HTTPConnection("127.0.0.1", cls.port, timeout=120)
        h = {"Host": host or "127.0.0.1:%d" % cls.port}
        h.update(headers or {})
        conn.request(method, path, body=body, headers=h)
        r = conn.getresponse()
        data = r.read()
        conn.close()
        return r.status, {k.lower(): v for k, v in r.getheaders()}, data

    @classmethod
    def jreq(cls, method, path, obj=None, headers=None):
        body = None if obj is None else json.dumps(obj).encode("utf-8")
        h = {"Content-Type": "application/json"} if obj is not None else {}
        h.update(headers or {})
        s, hdr, data = cls.req(method, path, body, h)
        try:
            return s, hdr, json.loads(data) if data else None
        except ValueError:
            return s, hdr, data

    @classmethod
    def _up(cls, data, name, ctype):
        s, h, d = cls.req("POST", "/api/local/xl/uploads", data, {"Content-Type": ctype, "X-File-Name": name})
        return s, json.loads(d)

    @classmethod
    def _golden(self):
        s, up_a = self._up(A_BYTES, "SYN-A_po_outstanding_details.xlsx", XLSX)
        assert s == 201, up_a
        s, up_b = self._up(B_BYTES, "SYN-B_pending_received.xlsx", XLSX)
        assert s == 201, up_b
        s, _, created = self.jreq("POST", "/api/local/xl/runs", {"sources": {"a": {"kind": "upload", "id": up_a["upload_id"]}, "b": {"kind": "upload", "id": up_b["upload_id"]}},
                                                                 "synthetic_attestation": True})
        assert s == 201, created
        s, _, done = self.jreq("POST", "/api/local/xl/runs/%s/reconcile" % created["run_id"], {"documents": GOLDEN})
        assert s == 200, done
        return created["run_id"]

    # ---------------------------------------------------------------------------------------------- golden path
    def test_golden_path_upload_parse_map_reconcile_render_export(self):
        rid = self.golden_run
        s, _, view = self.jreq("GET", "/api/local/xl/runs/" + rid)
        self.assertEqual(s, 200)
        run, result = view["run"], view["result"]
        self.assertEqual(run["state"], "completed")
        self.assertEqual(run["schema"], "local-agent-xl-run/1")
        self.assertEqual(run["authority"]["class"], "LOCAL_TEST_RUN_NON_AUTHORITATIVE")
        self.assertFalse(run["authority"]["approval_available"])
        self.assertEqual(run["documents"]["a"]["display_name"], "SYN-A_po_outstanding_details.xlsx")
        self.assertEqual(run["documents"]["a"]["source_kind"], "upload")
        self.assertGreaterEqual(result["documents"]["a"]["rows"]["data_rows"], 300)
        self.assertGreaterEqual(result["documents"]["b"]["rows"]["data_rows"], 300)
        self.assertNotIn("comparisons", result)                          # the audit list is served separately
        self.assertEqual(result["evidence_self_check"]["verified"], result["evidence_self_check"]["checked"])
        self.assertGreater(result["summary"]["headline"]["total_discrepancies"], 50)
        # same engine, same bytes, same mapping -> same digest as a direct engine run
        sys.path.insert(0, str(settings.PROCESSOR_DIR))
        from excel_reconciliation.pipeline import run_reconciliation
        direct, _ = run_reconciliation({"a": A_BYTES, "b": B_BYTES}, {"a": "SYN-A_po_outstanding_details.xlsx", "b": "SYN-B_pending_received.xlsx"}, GOLDEN)
        self.assertEqual(direct["content_digest"], result["content_digest"])
        # evidence for one quantity finding: both sides verified, highlights at the item rows
        f = next(x for x in result["findings"] if x["rule_id"] == "XR-QTY-PO")
        s, _, ev = self.jreq("GET", "/api/local/xl/runs/%s/evidence/%s" % (rid, f["finding_id"]))
        self.assertEqual(s, 200)
        self.assertTrue(ev["integrity"]["ok"])
        for k in ("a", "b"):
            doc = ev["documents"][k]
            self.assertEqual(doc["status"], "VERIFIED")
            prim = [r for r in doc["refs"] if r["group"] == "primary"]
            self.assertEqual(len(prim), 1)
            self.assertIn(prim[0]["row"], doc["window"]["rows"])
            self.assertEqual(doc["window"]["cells"][prim[0]["cell"]]["v"], prim[0]["raw"])
            self.assertEqual(doc["window"]["rows"][0], result["documents"][k]["header_row"])
        # exports
        for key, ctype in (("reconciliation.json", "application/json"), ("report.md", "text/markdown"), ("findings.csv", "text/csv")):
            s, h, data = self.req("GET", "/api/local/xl/runs/%s/files/%s" % (rid, key))
            self.assertEqual(s, 200, key)
            self.assertTrue(h["content-type"].startswith(ctype))
            self.assertIn("attachment", h["content-disposition"])
            self.assertEqual(h["x-content-type-options"], "nosniff")
            self.assertIn("sandbox", h["content-security-policy"])
        s, _, data = self.req("GET", "/api/local/xl/runs/%s/files/report.md" % rid)
        self.assertIn(b"Discrepancy summary", data)
        # matched comparisons only on demand
        s, _, comps = self.jreq("GET", "/api/local/xl/runs/%s/comparisons?status=MATCH&limit=5" % rid)
        self.assertEqual(s, 200)
        self.assertGreater(comps["total"], 1000)
        self.assertTrue(all(c["status"] == "MATCH" and c["finding"] is None for c in comps["comparisons"]))

    def test_samples_by_id_and_inspection_proposals(self):
        s, _, cat = self.jreq("GET", "/api/local/xl/catalog")
        self.assertEqual(s, 200)
        self.assertEqual(len(cat["samples"]), 2)
        self.assertTrue(all(x["synthetic"] for x in cat["samples"]))
        self.assertIn("ITEM_CODE", [r["id"] for r in cat["vocabulary"]["roles"]])
        s, _, created = self.jreq("POST", "/api/local/xl/runs", {"sources": {"a": {"kind": "sample", "id": cat["samples"][0]["id"]}, "b": {"kind": "sample", "id": cat["samples"][1]["id"]}},
                                                                 "synthetic_attestation": True})
        self.assertEqual((s, created["state"]), (201, "awaiting_mapping"))
        s, _, view = self.jreq("GET", "/api/local/xl/runs/" + created["run_id"])
        self.assertIsNone(view["result"])
        self.assertEqual(view["inspection"]["b"]["sheet_choice"]["status"], "TIE_USER_MUST_CHOOSE")
        self.assertFalse(view["inspection"]["a"]["filename_used_for_inference"])
        s, _, _ = self.jreq("GET", "/api/local/xl/runs/%s/evidence/XF-0001" % created["run_id"])
        self.assertEqual(s, 409)                                         # no result yet: no evidence

    # ---------------------------------------------------------------------------------------------- refusals and boundaries
    def test_upload_boundary(self):
        self.assertEqual(self._up(A_BYTES, "a.xlsx", "text/plain")[0], 415)
        s, _, _ = self.req("POST", "/api/local/xl/uploads", A_BYTES, {"Content-Type": XLSX, "Content-Length": str(settings.MAX_XLSX_BYTES + 1)})
        self.assertIn(s, (413, 400))
        s, _, d = self.req("POST", "/api/local/xl/uploads", b"", {"Content-Type": XLSX})
        self.assertEqual(s, 400)
        s, h, d = self.req("POST", "/api/local/xl/uploads", A_BYTES, {"Content-Type": XLSX}, host="evil.example:8765")
        self.assertEqual(s, 403)
        s, h, d = self.req("POST", "/api/local/xl/uploads", A_BYTES, {"Content-Type": XLSX, "Origin": "https://evil.example"})
        self.assertEqual(s, 403)
        s, body = self._up(A_BYTES, "..\\..\\Windows\\evil.xlsx", XLSX)
        self.assertEqual((s, body["display_name"]), (201, "evil.xlsx"))
        self.xl.store.take_upload(body["upload_id"])                     # consume so the cap is not reached by this test

    def test_attestation_and_source_validation(self):
        s, _, d = self.jreq("POST", "/api/local/xl/runs", {"sources": {"a": {"kind": "sample", "id": "x"}, "b": {"kind": "sample", "id": "y"}}})
        self.assertEqual((s, d["error"]["code"]), (400, "ATTESTATION_REQUIRED"))
        for bad in ({"kind": "upload", "id": "../../etc/passwd"}, {"kind": "upload", "id": "xup_0123456789abcdeg"}, {"kind": "path", "id": "C:\\x.xlsx"}, {"kind": "sample", "id": "../SYN-A"}):
            s, _, d = self.jreq("POST", "/api/local/xl/runs", {"sources": {"a": bad, "b": bad}, "synthetic_attestation": True})
            self.assertIn(s, (400, 404), bad)
        for bad in ("../x", "xrun_..", "run_0123456789abcdef", "xrun_0123456789ABCDEF"):
            s, _, _ = self.jreq("GET", "/api/local/xl/runs/" + bad)
            self.assertEqual(s, 404, bad)
        s, _, _ = self.jreq("GET", "/api/local/xl/runs/%s/evidence/../../x" % self.golden_run)
        self.assertEqual(s, 404)
        s, _, _ = self.jreq("GET", "/api/local/xl/runs/%s/files/source.xlsx" % self.golden_run)
        self.assertEqual(s, 404)
        s, _, _ = self.jreq("GET", "/api/local/xl/runs/%s/grid/c?top=1" % self.golden_run)
        self.assertEqual(s, 404)

    def test_invalid_and_malicious_workbooks_are_refused_at_inspection(self):
        sys.path.insert(0, str(settings.PROCESSOR_DIR))
        from excel_reconciliation.xlsx_writer import Sheet, build_xlsx
        sh = Sheet("S")
        sh.set(1, 1, "Item Code")
        macro = build_xlsx([sh], extra_members={"xl/vbaProject.bin": b"\0" * 32})
        _, up_a = self._up(b"%PDF-1.4 not a workbook", "fake.xlsx", XLSX)
        _, up_b = self._up(macro, "macro.xlsx", XLSX)
        s, _, created = self.jreq("POST", "/api/local/xl/runs", {"sources": {"a": {"kind": "upload", "id": up_a["upload_id"]}, "b": {"kind": "upload", "id": up_b["upload_id"]}},
                                                                 "synthetic_attestation": True})
        self.assertEqual((s, created["state"]), (201, "inspection_failed"))
        s, _, view = self.jreq("GET", "/api/local/xl/runs/" + created["run_id"])
        self.assertEqual(view["run"]["documents"]["a"]["inspection"]["error"]["code"], "NOT_XLSX")
        self.assertEqual(view["run"]["documents"]["b"]["inspection"]["error"]["code"], "MACROS_PRESENT")
        s, _, d = self.jreq("POST", "/api/local/xl/runs/%s/reconcile" % created["run_id"], {"documents": GOLDEN})
        self.assertEqual((s, d["error"]["code"]), (409, "RUN_NOT_READY"))

    def test_mapping_refusal_then_correction(self):
        s, _, created = self.jreq("POST", "/api/local/xl/runs", {"sources": {"a": {"kind": "sample", "id": "SYN-A_po_outstanding_details"}, "b": {"kind": "sample", "id": "SYN-B_pending_received"}},
                                                                 "synthetic_attestation": True})
        rid = created["run_id"]
        broken = json.loads(json.dumps(GOLDEN))
        broken["a"]["columns"]["D"] = {"role": "IGNORE"}
        s, _, d = self.jreq("POST", "/api/local/xl/runs/%s/reconcile" % rid, {"documents": broken})
        self.assertEqual((s, d["error"]["code"]), (400, "ITEM_CODE_REQUIRED"))
        self.assertIn("Document A", d["error"]["message"])
        s, _, view = self.jreq("GET", "/api/local/xl/runs/" + rid)
        self.assertEqual(view["run"]["state"], "mapping_refused")
        unconfirmed = json.loads(json.dumps(GOLDEN))
        unconfirmed["b"]["mapping_confirmed"] = False
        s, _, d = self.jreq("POST", "/api/local/xl/runs/%s/reconcile" % rid, {"documents": unconfirmed})
        self.assertEqual(d["error"]["code"], "MAPPING_NOT_CONFIRMED")
        s, _, d = self.jreq("POST", "/api/local/xl/runs/%s/reconcile" % rid, {"documents": GOLDEN})
        self.assertEqual((s, d["state"]), (200, "completed"))
        self.jreq("DELETE", "/api/local/xl/runs/" + rid)

    def test_tampered_source_or_snapshot_makes_evidence_unavailable(self):
        s, _, created = self.jreq("POST", "/api/local/xl/runs", {"sources": {"a": {"kind": "sample", "id": "SYN-A_po_outstanding_details"}, "b": {"kind": "sample", "id": "SYN-B_pending_received"}},
                                                                 "synthetic_attestation": True})
        rid = created["run_id"]
        self.jreq("POST", "/api/local/xl/runs/%s/reconcile" % rid, {"documents": GOLDEN})
        run_dir = self.xl.store.run_dir(rid)
        s, _, ok = self.jreq("GET", "/api/local/xl/runs/%s/evidence/XF-0024" % rid)
        self.assertTrue(ok["integrity"]["ok"])
        grid = run_dir / "grid_a.json"
        original = grid.read_bytes()
        grid.write_bytes(original.replace(b'"E', b'"E', 1) + b" ")              # any byte change
        s, _, ev = self.jreq("GET", "/api/local/xl/runs/%s/evidence/XF-0024" % rid)
        self.assertEqual(s, 200)
        self.assertFalse(ev["integrity"]["ok"])
        self.assertEqual({p["code"] for p in ev["integrity"]["problems"]}, {"GRID_DIGEST_MISMATCH"})
        self.assertTrue(all(d["status"] == "UNAVAILABLE" and "window" not in d for d in ev["documents"].values()))
        grid.write_bytes(original)
        src = run_dir / "b" / "source.xlsx"
        raw = bytearray(src.read_bytes())
        raw[100] ^= 0xFF                                                     # flip one byte
        src.write_bytes(bytes(raw))
        s, _, ev = self.jreq("GET", "/api/local/xl/runs/%s/evidence/XF-0024" % rid)
        self.assertIn("SOURCE_DIGEST_MISMATCH", {p["code"] for p in ev["integrity"]["problems"]})
        s, _, d = self.jreq("GET", "/api/local/xl/runs/%s/grid/a?top=10" % rid)
        self.assertEqual((s, d["error"]["code"]), (409, "EVIDENCE_INTEGRITY_FAILED"))
        (run_dir / "reconciliation.json").write_text("{}", encoding="utf-8")
        s, _, view = self.jreq("GET", "/api/local/xl/runs/" + rid)
        self.assertIsNone(view["result"])                                 # a changed result is never shown
        s, _, _ = self.jreq("GET", "/api/local/xl/runs/%s/files/reconciliation.json" % rid)
        self.assertEqual(s, 409)

    def test_delete_and_cleanup(self):
        s, _, created = self.jreq("POST", "/api/local/xl/runs", {"sources": {"a": {"kind": "sample", "id": "SYN-A_po_outstanding_details"}, "b": {"kind": "sample", "id": "SYN-B_pending_received"}},
                                                                 "synthetic_attestation": True})
        rid = created["run_id"]
        run_dir = self.xl.store.run_dir(rid)
        self.assertTrue((run_dir / "a" / "source.xlsx").is_file())
        s, _, d = self.jreq("DELETE", "/api/local/xl/runs/" + rid)
        self.assertEqual((s, d["deleted"]), (200, True))
        self.assertFalse(run_dir.exists())
        s, _, _ = self.jreq("GET", "/api/local/xl/runs/" + rid)
        self.assertEqual(s, 404)
        # staged uploads are consumed when a run is created
        self.assertEqual([p for p in self.xl.store.uploads.iterdir() if p.suffix == ".xlsx"], [])

    def test_expiry_and_startup_purge(self):
        store = XL.XlStore(Path(tempfile.mkdtemp(prefix="la_xl_ttl_")))
        rid, d = store.new_run()
        old = time.time() - settings.RUN_TTL_S - 60
        import os
        os.utime(d, (old, old))
        store.purge_expired()
        self.assertFalse(d.exists())
        store.stage_upload(A_BYTES, "a.xlsx")
        store.purge_all()
        self.assertEqual(list(store.uploads.iterdir()), [])
        shutil.rmtree(store.base, ignore_errors=True)

    def test_health_announces_both_workflows_and_pdf_routes_are_unchanged(self):
        s, _, d = self.jreq("GET", "/api/local/health")
        self.assertEqual(d["capabilities"], ["pdf_document_comparison", "excel_trade_reconciliation"])
        self.assertFalse(d["backend_connected"])
        s, _, d = self.jreq("GET", "/api/local/catalog")
        self.assertEqual(s, 200)
        self.assertIn("scenarios", d["samples"])
        s, _, d = self.jreq("GET", "/api/local/runs")
        self.assertEqual(s, 200)
        self.assertTrue(all(r["run_id"].startswith("run_") for r in d["runs"]))   # Excel runs never appear in the PDF run list


class EngineBoundaryTests(unittest.TestCase):
    """The Excel engine is deterministic and local: no network, no LLM / model library, no dynamic code, no subprocess."""
    PKG = settings.EXCEL_PACKAGE_DIR
    FORBIDDEN = {"requests", "urllib", "httpx", "aiohttp", "socket", "ftplib", "smtplib", "subprocess", "pickle", "shelve", "django", "psycopg", "psycopg2", "sqlite3",
                 "openai", "anthropic", "transformers", "torch", "sentence_transformers", "langchain", "sklearn", "numpy"}

    def test_imports_and_calls(self):
        files = sorted(self.PKG.glob("*.py"))
        self.assertGreaterEqual(len(files), 10)
        for path in files:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                    names = [node.module]
                for n in names:
                    self.assertNotIn(n.split(".")[0], self.FORBIDDEN, "%s imports %s" % (path.name, n))
                if isinstance(node, ast.Call):
                    self.assertNotIn(ast.unparse(node.func), ("eval", "exec", "compile", "os.system", "os.popen", "__import__"), path.name)


if __name__ == "__main__":
    unittest.main()
