"""Fast tests (no NLP run): upload and file-handling security, the HTTP server's guards, run-workspace bounds and the architectural boundary (no Backend, no database, no shell, no network client).

    python -m unittest discover -s local_agent/tests -p "test_security_and_boundaries.py" -v      (from services/document-processor)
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
from local_agent import orchestrator as ORC  # noqa: E402
from local_agent import samples as SAMPLES  # noqa: E402
from local_agent import server as SERVER  # noqa: E402
from local_agent import settings  # noqa: E402
from local_agent import store as STORE  # noqa: E402

PKG = HERE.parent


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix="la_store_"))
        self.store = STORE.RunStore(self.base)

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def test_display_name_never_keeps_a_path(self):
        for raw, expected in (("C:\\Users\\x\\secret\\invoice.pdf", "invoice.pdf"), ("../../etc/passwd", "passwd"), ("a/b/c.pdf", "c.pdf"), ("", "document.pdf"), ("   ", "document.pdf"),
                              ("..", "document.pdf"), ("<script>.pdf", "_script_.pdf")):
            self.assertEqual(STORE.display_name(raw), expected, raw)
        self.assertLessEqual(len(STORE.display_name("x" * 500 + ".pdf")), 80)

    def test_upload_is_bounded_and_consumed_once(self):
        with self.assertRaises(STORE.StoreError) as e:
            self.store.stage_upload(b"", "a.pdf")
        self.assertEqual(e.exception.code, "EMPTY_UPLOAD")
        with self.assertRaises(STORE.StoreError) as e:
            self.store.stage_upload(b"x" * (settings.MAX_UPLOAD_BYTES + 1), "a.pdf")
        self.assertEqual(e.exception.code, "UPLOAD_TOO_LARGE")
        meta = self.store.stage_upload(b"%PDF-1.4 test", "../../evil.pdf")
        self.assertRegex(meta["upload_id"], r"^up_[0-9a-f]{16}$")
        self.assertEqual(meta["display_name"], "evil.pdf")
        self.assertTrue(meta["looks_like_pdf"])
        data, label = self.store.take_upload(meta["upload_id"])
        self.assertEqual((data, label), (b"%PDF-1.4 test", "evil.pdf"))
        with self.assertRaises(STORE.StoreError):
            self.store.take_upload(meta["upload_id"])           # the staged file is gone: nothing lingers on disk
        self.assertEqual(list(self.store.uploads.iterdir()), [])

    def test_upload_ids_cannot_name_a_path(self):
        for bad in ("../../x", "up_../x", "up_0123456789abcdeg", "", None, 5, "up_0123456789abcdef.pdf", "UP_0123456789ABCDEF"):
            with self.assertRaises(STORE.StoreError):
                self.store.take_upload(bad)

    def test_run_ids_cannot_name_a_path(self):
        for bad in ("../..", "run_..", "run_0123456789abcdeg", "", None, "run_0123456789abcdef/../x", "run_0123456789abcdef"):
            with self.assertRaises(STORE.StoreError):
                self.store.run_dir(bad)
        self.assertFalse((self.base / "run_0123456789abcdef").exists())

    def test_staged_uploads_are_capped(self):
        for _ in range(settings.MAX_STAGED_UPLOADS):
            self.store.stage_upload(b"%PDF- a", "a.pdf")
        with self.assertRaises(STORE.StoreError) as e:
            self.store.stage_upload(b"%PDF- a", "a.pdf")
        self.assertEqual(e.exception.code, "TOO_MANY_UPLOADS")

    def test_workspace_is_bounded_and_ephemeral(self):
        ids = [self.store.new_run()[0] for _ in range(settings.MAX_RUNS_KEPT + 3)]
        self.store.purge_expired()
        remaining = [p.name for p in self.store.runs.iterdir()]
        self.assertLessEqual(len(remaining), settings.MAX_RUNS_KEPT)
        old = self.store.runs / remaining[0]
        self.store.purge_expired(now=time.time() + settings.RUN_TTL_S + 60)
        self.assertFalse(old.exists())
        self.store.new_run()
        self.store.purge_all()
        self.assertEqual(list(self.store.runs.iterdir()), [])
        self.assertTrue(ids)

    def test_default_workspace_is_outside_the_repository(self):
        base = settings.workspace_base().resolve()
        self.assertNotIn(settings.REPO_ROOT.resolve(), [base, *base.parents])


class SampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = SAMPLES.load_catalogue()

    def test_catalogue_offers_only_declared_synthetic_documents_by_id(self):
        self.assertGreaterEqual(len(self.cat["documents"]), 30)
        self.assertTrue(all(d["synthetic"] is True for d in self.cat["documents"].values()))
        public = json.dumps(SAMPLES.public_catalogue(self.cat))
        self.assertNotIn("pdfs/", public)
        self.assertNotIn(":\\", public)
        self.assertIn("inv_base", public)

    def test_unknown_and_traversal_ids_are_refused(self):
        for bad in ("../inv_base", "inv_base.pdf", "inv_base/../x", "C:\\x", "", None, 7, "nope", "inv base"):
            with self.assertRaises(SAMPLES.SampleError):
                SAMPLES.read_sample(self.cat, bad)

    def test_a_sample_is_verified_against_its_manifest_digest(self):
        data, rec = SAMPLES.read_sample(self.cat, "inv_base")
        self.assertEqual(rec["sha256"], __import__("hashlib").sha256(data).hexdigest())

    def test_a_manifest_naming_a_file_outside_the_pdf_folder_is_refused(self):
        tmp = Path(tempfile.mkdtemp(prefix="la_fx_"))
        try:
            (tmp / "manifests").mkdir()
            (tmp / "pdfs").mkdir()
            (tmp / "secret.txt").write_bytes(b"x")
            man = {"synthetic": True, "case_id": "X", "documents": [{"role": "first", "doc_id": "evil", "file": "../secret.txt", "sha256": "0" * 64}, {"role": "second", "doc_id": "evil2", "file": "pdfs/../../secret.txt", "sha256": "0" * 64}]}
            (tmp / "manifests" / "X.json").write_text(json.dumps(man), encoding="utf-8")
            cat = SAMPLES.load_catalogue(tmp)
            for doc_id in ("evil", "evil2"):
                with self.assertRaises(SAMPLES.SampleError) as e:
                    SAMPLES.read_sample(cat, doc_id, tmp)
                self.assertEqual(e.exception.code, "SAMPLE_PATH_REFUSED")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_a_manifest_that_is_not_declared_synthetic_offers_nothing(self):
        tmp = Path(tempfile.mkdtemp(prefix="la_fx_"))
        try:
            (tmp / "manifests").mkdir()
            man = {"synthetic": False, "case_id": "X", "documents": [{"role": "first", "doc_id": "real_one", "file": "pdfs/a.pdf", "sha256": "0" * 64}]}
            (tmp / "manifests" / "X.json").write_text(json.dumps(man), encoding="utf-8")
            self.assertEqual(SAMPLES.load_catalogue(tmp)["documents"], {})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class RequestValidationTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix="la_req_"))
        self.orch = ORC.Orchestrator(STORE.RunStore(self.base))

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def refuse(self, request, code):
        with self.assertRaises(ORC.RunError) as e:
            self.orch.create_run(request)
        self.assertEqual(e.exception.code, code, request)
        self.assertEqual(list(self.orch.store.runs.iterdir()), [], "a refused request must not leave a run folder")

    def sources(self):
        return {"first": {"kind": "sample", "id": "inv_base"}, "second": {"kind": "sample", "id": "ps_base"}}

    def test_bad_requests_create_nothing(self):
        self.refuse(None, "BAD_REQUEST")
        self.refuse([], "BAD_REQUEST")
        self.refuse({"sources": {"first": {"kind": "sample", "id": "inv_base"}}}, "BAD_REQUEST")
        self.refuse({"sources": {"first": {"kind": "file", "id": "x"}, "second": {"kind": "sample", "id": "ps_base"}}}, "BAD_SOURCE")
        self.refuse({"sources": {"first": {"kind": "sample", "id": "../../etc/passwd"}, "second": {"kind": "sample", "id": "ps_base"}}}, "SAMPLE_UNKNOWN")
        self.refuse({"sources": {"first": {"kind": "upload", "id": "../x"}, "second": {"kind": "sample", "id": "ps_base"}}}, "UPLOAD_UNKNOWN")
        self.refuse({"sources": self.sources(), "pair_id": "x; rm -rf /"}, "BAD_PAIR_ID")
        self.refuse({"sources": self.sources(), "pair_id": "../../x"}, "BAD_PAIR_ID")
        self.refuse({"sources": self.sources(), "relationship": "verified"}, "BAD_RELATIONSHIP")
        self.refuse({"sources": self.sources(), "relationship": "declared_synthetic"}, "ATTESTATION_REQUIRED")
        self.refuse({"sources": self.sources(), "relationship": "declared_synthetic", "synthetic_attestation": "yes"}, "ATTESTATION_REQUIRED")
        self.refuse({"sources": self.sources(), "strict_units": "yes"}, "BAD_REQUEST")

    def test_there_is_no_way_to_declare_a_verified_relationship(self):
        self.refuse({"sources": self.sources(), "relationship": "independently_verified", "synthetic_attestation": True}, "BAD_RELATIONSHIP")

    def test_a_valid_request_creates_a_private_queued_run_without_processing(self):
        run_id = self.orch.create_run({"sources": self.sources(), "relationship": "declared_synthetic", "synthetic_attestation": True})
        state = self.orch.store.read_state(self.orch.store.run_dir(run_id))
        self.assertEqual(state["state"], "queued")
        self.assertEqual(state["authority"]["class"], "LOCAL_TEST_RUN_NON_AUTHORITATIVE")
        self.assertFalse(state["authority"]["backend_record"])
        self.assertFalse(state["authority"]["relationship_independently_verified"])
        self.assertEqual(state["authority"]["granted_authority"], "NONE")
        self.assertEqual(state["documents"]["first"]["processing"]["state"], "queued")
        self.assertTrue((self.orch.store.run_dir(run_id) / "first" / "source.pdf").is_file())

    def test_the_declaration_is_deterministic_and_bound_to_the_digests(self):
        run_id = self.orch.create_run({"sources": self.sources(), "relationship": "declared_synthetic", "synthetic_attestation": True})
        state = self.orch.store.read_state(self.orch.store.run_dir(run_id))
        d1, d2 = self.orch._declaration(state), self.orch._declaration(state)
        self.assertEqual(d1, d2)
        self.assertTrue(d1["synthetic"])
        self.assertEqual(d1["relationship"]["mode"], "synthetic_fixture_assumed")
        self.assertEqual(sorted(x["sha256"] for x in d1["documents"]), sorted(state["documents"][r]["sha256"] for r in ("first", "second")))
        self.assertNotIn(run_id, json.dumps(d1))


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Path(tempfile.mkdtemp(prefix="la_srv_"))
        cls.orch = ORC.Orchestrator(STORE.RunStore(cls.base))
        cls.httpd = SERVER.make_server("127.0.0.1", 0, cls.orch)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        shutil.rmtree(cls.base, ignore_errors=True)

    def req(self, method, path, body=None, headers=None, host=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=20)
        h = {"Host": host or "127.0.0.1:%d" % self.port}
        h.update(headers or {})
        conn.request(method, path, body=body, headers=h)
        r = conn.getresponse()
        data = r.read()
        conn.close()
        return r.status, dict((k.lower(), v) for k, v in r.getheaders()), data

    def jreq(self, method, path, obj=None, headers=None):
        body = None if obj is None else json.dumps(obj).encode("utf-8")
        h = {"Content-Type": "application/json"} if obj is not None else {}
        h.update(headers or {})
        status, hdr, data = self.req(method, path, body, h)
        return status, hdr, (json.loads(data) if data else None)

    def test_the_server_binds_to_loopback_only(self):
        for host in ("0.0.0.0", "::", "192.168.1.5", "example.com", ""):
            with self.assertRaises(ValueError):
                SERVER.make_server(host, 0, self.orch)
        self.assertEqual(self.httpd.server_address[0], "127.0.0.1")

    def test_health_and_catalog_say_what_this_is(self):
        s, h, d = self.jreq("GET", "/api/local/health")
        self.assertEqual(s, 200)
        self.assertFalse(d["backend_connected"])
        self.assertEqual(d["authority"]["class"], "LOCAL_TEST_RUN_NON_AUTHORITATIVE")
        s, h, d = self.jreq("GET", "/api/local/catalog")
        self.assertEqual(s, 200)
        self.assertTrue(any(x["id"] == "inv_base" for x in d["samples"]["documents"]))
        self.assertTrue(any(p["id"] == "invoice_packing_slip" for p in d["pairs"]))
        self.assertNotIn(":\\", json.dumps(d))
        self.assertEqual(h["cache-control"], "no-store")
        self.assertEqual(h["x-content-type-options"], "nosniff")

    def test_a_foreign_host_header_is_refused(self):
        for host in ("evil.example", "evil.example:80", "127.0.0.1.evil.example", "10.0.0.5:8765"):
            s, _h, d = self.req("GET", "/api/local/health", host=host)
            self.assertEqual(s, 403, host)

    def test_a_foreign_origin_is_refused_and_an_allowed_one_gets_cors(self):
        s, _h, _d = self.req("GET", "/api/local/health", headers={"Origin": "https://evil.example"})
        self.assertEqual(s, 403)
        s, h, _d = self.req("GET", "/api/local/health", headers={"Origin": "http://localhost:5173"})
        self.assertEqual(s, 200)
        self.assertEqual(h["access-control-allow-origin"], "http://localhost:5173")
        s, h, _d = self.req("GET", "/api/local/health")
        self.assertNotIn("access-control-allow-origin", h)
        s, h, _d = self.req("OPTIONS", "/api/local/runs", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"})
        self.assertEqual(s, 204)
        self.assertIn("POST", h["access-control-allow-methods"])
        s, _h, _d = self.req("OPTIONS", "/api/local/runs", headers={"Origin": "https://evil.example"})
        self.assertEqual(s, 403)

    def test_uploads_need_a_pdf_content_type_and_a_bounded_body(self):
        s, _h, d = self.req("POST", "/api/local/uploads", b"hello", {"Content-Type": "text/html"})
        self.assertEqual(s, 415)
        s, _h, d = self.req("POST", "/api/local/uploads", b"", {"Content-Type": "application/pdf"})
        self.assertEqual(s, 400)
        self.assertEqual(json.loads(d)["error"]["code"], "EMPTY_UPLOAD")
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=20)
        conn.putrequest("POST", "/api/local/uploads")
        conn.putheader("Content-Type", "application/pdf")
        conn.putheader("Content-Length", str(settings.MAX_UPLOAD_BYTES + 1))
        conn.endheaders()
        r = conn.getresponse()
        self.assertEqual(r.status, 413)
        conn.close()
        s, _h, d = self.req("POST", "/api/local/uploads", b"%PDF-1.4 x", {"Content-Type": "application/pdf", "X-File-Name": "..%2F..%2Fsecret.pdf"})
        self.assertEqual(s, 201)
        meta = json.loads(d)
        self.assertEqual(meta["display_name"], "secret.pdf")
        self.assertNotIn("/", meta["display_name"])

    def test_a_cross_site_browser_post_without_an_origin_is_refused(self):
        s, _h, d = self.req("POST", "/api/local/runs", b"{}", {"Content-Type": "application/json", "Sec-Fetch-Site": "cross-site"})
        self.assertEqual(s, 403)

    def test_run_creation_refuses_bad_input_with_stable_codes(self):
        s, _h, d = self.jreq("POST", "/api/local/runs", {"sources": {"first": {"kind": "sample", "id": "../../etc/passwd"}, "second": {"kind": "sample", "id": "ps_base"}}})
        self.assertEqual(s, 400)
        self.assertEqual(d["error"]["code"], "SAMPLE_UNKNOWN")
        self.assertNotIn("passwd", d["error"]["message"])
        s, _h, _d = self.req("POST", "/api/local/runs", b"{not json", {"Content-Type": "application/json"})
        self.assertEqual(s, 400)
        s, _h, _d = self.req("POST", "/api/local/runs", b"{}", {"Content-Type": "text/plain"})
        self.assertEqual(s, 415)
        s, _h, _d = self.req("POST", "/api/local/runs", b"x" * (settings.MAX_JSON_BODY + 1), {"Content-Type": "application/json"})
        self.assertEqual(s, 413)

    def test_unknown_routes_runs_and_file_keys_are_404_without_a_path_in_the_message(self):
        for path in ("/", "/api/local", "/api/local/nope", "/api/local/runs/run_0123456789abcdef", "/api/local/runs/..%2F..%2Fetc", "/api/local/runs/run_0123456789abcdef/files/../../x",
                     "/api/local/runs/run_0123456789abcdef/files/report.json", "/etc/passwd", "/api/local/runs/%2e%2e/files/report.json"):
            s, _h, d = self.req("GET", path)
            self.assertEqual(s, 404, path)
            self.assertNotIn(str(self.base), d.decode("utf-8", "replace"), path)

    def test_the_file_allowlist_is_fixed(self):
        run_id = self.orch.create_run({"sources": {"first": {"kind": "sample", "id": "inv_base"}, "second": {"kind": "sample", "id": "ps_base"}}})
        rd = self.orch.store.run_dir(run_id)
        (rd / "first" / "evil.txt").write_text("secret", encoding="utf-8")
        (rd / "run.json.tmp").write_text("secret", encoding="utf-8")
        for key in ("first.evil.txt", "evil.txt", "run.json", "run.json.tmp", "first.source.pdf.bak", "..", "first.worker_status.json", "declaration.json"):
            s, _h, _d = self.req("GET", "/api/local/runs/%s/files/%s" % (run_id, key))
            self.assertEqual(s, 404, key)
        s, h, d = self.req("GET", "/api/local/runs/%s/files/first.source.pdf" % run_id)
        self.assertEqual(s, 200)
        self.assertEqual(h["content-type"], "application/pdf")
        self.assertEqual(h["x-content-type-options"], "nosniff")
        self.assertIn("frame-ancestors", h["content-security-policy"])
        self.assertTrue(d.startswith(b"%PDF-"))
        s, _h, _d = self.req("DELETE", "/api/local/runs/%s" % run_id)
        self.assertEqual(s, 200)
        self.assertFalse(rd.exists())

    def test_html_evidence_is_fully_sandboxed_and_markdown_is_a_download(self):
        run_id = self.orch.create_run({"sources": {"first": {"kind": "sample", "id": "inv_base"}, "second": {"kind": "sample", "id": "ps_base"}}})
        rd = self.orch.store.run_dir(run_id)
        (rd / "first" / "06_evidence_visual").mkdir()
        (rd / "first" / "06_evidence_visual" / "evidence_report.html").write_text("<script>alert(1)</script><p>x</p>", encoding="utf-8")
        (rd / "report.md").write_text("# r", encoding="utf-8")
        s, h, _d = self.req("GET", "/api/local/runs/%s/files/first.evidence_report.html" % run_id)
        self.assertEqual(s, 200)
        csp = h["content-security-policy"]
        self.assertTrue(csp.startswith("sandbox;"))
        self.assertIn("default-src 'none'", csp)
        self.assertNotIn("script-src", csp)
        s, h, _d = self.req("GET", "/api/local/runs/%s/files/report.md" % run_id)
        self.assertIn("attachment", h["content-disposition"])
        self.assertTrue(h["content-type"].startswith("text/markdown"))

    def test_only_one_run_executes_at_a_time_and_the_queue_is_bounded(self):
        agent = self.httpd.RequestHandlerClass.agent
        self.assertEqual(agent.pool._max_workers, 1)
        with agent.lock:
            agent.pending = SERVER.MAX_QUEUED_RUNS
        try:
            s, _h, d = self.jreq("POST", "/api/local/runs", {"sources": {"first": {"kind": "sample", "id": "inv_base"}, "second": {"kind": "sample", "id": "ps_base"}}})
            self.assertEqual(s, 429)
            self.assertEqual(d["error"]["code"], "BUSY")
        finally:
            with agent.lock:
                agent.pending = 0


class ArchitecturalBoundaryTests(unittest.TestCase):
    """The local agent is orchestration only: it must not reach the Backend, a database, a shell or the network."""

    FILES = sorted(p for p in PKG.glob("*.py"))
    FORBIDDEN_IMPORTS = {"django", "rest_framework", "psycopg", "psycopg2", "sqlalchemy", "sqlite3", "requests", "urllib.request", "httpx", "aiohttp", "socket", "ftplib", "smtplib", "paramiko", "globiq", "pickle", "shelve"}

    def imports(self, path):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                names.add(node.module)
        return names

    def test_no_backend_database_or_network_client_is_imported(self):
        self.assertGreaterEqual(len(self.FILES), 8)
        for path in self.FILES:
            for name in self.imports(path):
                root = name.split(".")[0]
                self.assertNotIn(name, self.FORBIDDEN_IMPORTS, "%s imports %s" % (path.name, name))
                self.assertNotIn(root, self.FORBIDDEN_IMPORTS - {"urllib.request"}, "%s imports %s" % (path.name, name))

    def test_no_shell_and_no_dynamic_code(self):
        for path in self.FILES:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.keyword) and node.arg == "shell":
                    self.assertIsInstance(node.value, ast.Constant, path.name)
                    self.assertFalse(node.value.value, "%s uses shell=True" % path.name)
                if isinstance(node, ast.Call):
                    fn = ast.unparse(node.func)
                    self.assertNotIn(fn, ("eval", "exec", "os.system", "os.popen", "compile", "pickle.loads"), "%s calls %s" % (path.name, fn))

    def test_every_subprocess_is_an_argument_list_with_a_timeout(self):
        calls = 0
        for path in self.FILES:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and ast.unparse(node.func) == "subprocess.run":
                    calls += 1
                    self.assertIsInstance(node.args[0], (ast.Name, ast.List), path.name)
                    self.assertIn("timeout", {k.arg for k in node.keywords}, "%s: subprocess.run without a timeout" % path.name)
        self.assertGreaterEqual(calls, 3)

    @staticmethod
    def code_text(path):
        """Identifiers and string literals of the CODE, without docstrings (which are allowed to say what the code does NOT do)."""
        tree = ast.parse(path.read_text(encoding="utf-8"))
        doc_nodes = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
                doc_nodes.add(id(node.body[0].value))
        parts = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                parts.append(node.id)
            elif isinstance(node, ast.Attribute):
                parts.append(node.attr)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in doc_nodes:
                parts.append(node.value)
        return "\n".join(parts)

    def test_the_agent_writes_nothing_to_the_backend_tables_or_apis(self):
        text = "\n".join(self.code_text(p) for p in self.FILES)
        for needle in ("trade_execution", "psycopg", "INSERT INTO", "CREATE TABLE", "migrations", "BACKEND_URL", "Authorization", "django"):
            self.assertNotIn(needle, text, needle)

    def test_the_worker_imports_only_existing_stages(self):
        worker = (PKG / "worker.py").read_text(encoding="utf-8")
        for stage_module in ("intake_stage", "reading_stage", "pipeline", "extraction_stage", "interpretation_stage", "evidence_stage", "output_stage"):
            self.assertIn("import " + stage_module, worker)
        self.assertNotIn("threshold", self.code_text(PKG / "worker.py").lower())

    def test_the_nlp_workspace_is_untouched_by_the_agent(self):
        text = "\n".join(self.code_text(p) for p in self.FILES)
        for needle in ("0.26", "min_probability", "type_method", "rules_baseline", "decision_rule"):
            self.assertNotIn(needle, text, needle)


if __name__ == "__main__":
    unittest.main()
