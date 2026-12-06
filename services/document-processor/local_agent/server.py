"""Local HTTP server for the Local Document Agent (standard library only).

Bound to the LOOPBACK interface only. Routes (all JSON unless stated; no route accepts a file path):

    GET    /api/local/health
    GET    /api/local/catalog                       bundled synthetic samples (ids, types, digests), scenarios, configured pairs, limits
    POST   /api/local/uploads                       raw PDF body (Content-Type application/pdf, X-File-Name: label) -> staged upload id
    POST   /api/local/runs                          JSON {sources, pair_id, relationship, synthetic_attestation, strict_units} -> 202 {run_id}
    GET    /api/local/runs                          recent runs (ids and states only)
    GET    /api/local/runs/<run_id>                 {run, comparison, advisory}
    GET    /api/local/runs/<run_id>/files/<key>     one allowlisted artifact (report.json, report.md, first.source.pdf, first.evidence_report.html, ...)
    DELETE /api/local/runs/<run_id>                 delete the run folder

Browser protections: the Host header must be the loopback name, a browser Origin must be on the allowlist (the Vite dev ports), mutating requests need a non-simple content type, bodies are size
capped, every file response carries nosniff / no-store / a sandboxing CSP, and error text never contains a file path or document content.
"""
import json
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

from . import AGENT_NAME, AGENT_VERSION, settings
from . import samples as SAMPLES
from .orchestrator import AUTHORITY, LIMITATIONS, Orchestrator, RunError
from .store import RUN_ID_RE, RunStore, StoreError

LOOPBACK = ("127.0.0.1", "localhost", "[::1]")
MAX_QUEUED_RUNS = 4

MIME = {".json": "application/json; charset=utf-8", ".md": "text/markdown; charset=utf-8", ".html": "text/html; charset=utf-8", ".pdf": "application/pdf"}
ROUTE_RUN = re.compile(r"^/api/local/runs/(?P<run>[^/]+)$")
ROUTE_FILE = re.compile(r"^/api/local/runs/(?P<run>[^/]+)/files/(?P<key>[a-z_.]{1,60})$")


def pair_catalogue():
    import json as _json
    from pathlib import Path
    path = Path(settings.NLP_ROOT) / "config" / "comparison_pairs.json"
    try:
        data = _json.loads(path.read_text(encoding="utf-8-sig"))
        return [{"id": p["id"], "label": p["label"], "types": p["types"]} for p in data.get("pairs", [])]
    except (OSError, ValueError, KeyError):
        return []


class AgentState:
    """Shared by the request handlers: the orchestrator, one worker thread for runs, a bounded queue."""

    def __init__(self, orchestrator):
        self.orchestrator = orchestrator
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="local-agent-run")
        self.pending = 0
        self.lock = threading.Lock()

    def submit(self, run_id):
        with self.lock:
            if self.pending >= MAX_QUEUED_RUNS:
                raise RunError("BUSY", "too many runs are waiting; try again when the current run has finished")
            self.pending += 1

        def job():
            try:
                self.orchestrator.execute(run_id)
            finally:
                with self.lock:
                    self.pending -= 1
        self.pool.submit(job)

    def reserve(self):
        with self.lock:
            return self.pending < MAX_QUEUED_RUNS


class Handler(BaseHTTPRequestHandler):
    server_version = "GlobiqLocalAgent/1"
    protocol_version = "HTTP/1.1"
    agent = None          # AgentState, set by make_server

    # -- plumbing
    def log_message(self, fmt, *args):          # one terse line, never a body or a query string
        pass

    def _host_ok(self):
        host = (self.headers.get("Host") or "").strip().lower()
        name = host.rsplit(":", 1)[0] if not host.endswith("]") else host
        return name in LOOPBACK

    def _origin(self):
        origin = self.headers.get("Origin")
        return origin if origin in settings.ALLOWED_ORIGINS else None

    def _cors(self):
        origin = self._origin()
        return {"Access-Control-Allow-Origin": origin, "Vary": "Origin", "Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, X-File-Name", "Access-Control-Max-Age": "300"} if origin else {}

    def _send(self, status, body=b"", content_type="application/json; charset=utf-8", extra=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        for k, v in {**self._cors(), **(extra or {})}.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, status, obj):
        self._send(status, (json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))

    def _error(self, status, code, message):
        self._json(status, {"error": {"code": code, "message": message}})

    def _guard(self, mutating):
        if not self._host_ok():
            self._error(403, "HOST_REFUSED", "this server only answers on the loopback address")
            return False
        origin = self.headers.get("Origin")
        if origin is not None and origin not in settings.ALLOWED_ORIGINS:
            self._error(403, "ORIGIN_REFUSED", "this origin is not allowed")
            return False
        if mutating and origin is None and self.headers.get("Sec-Fetch-Site") not in (None, "same-origin", "none"):
            self._error(403, "ORIGIN_REFUSED", "this request is not allowed")
            return False
        return True

    def _body(self, limit):
        length = self.headers.get("Content-Length")
        if length is None or not length.isdigit():
            self._error(411, "LENGTH_REQUIRED", "Content-Length is required")
            return None
        if int(length) > limit:
            self._error(413, "BODY_TOO_LARGE", "the body exceeds the limit of %d bytes" % limit)
            return None
        data = self.rfile.read(int(length))
        return data

    def _path(self):
        return urlsplit(self.path).path

    # -- verbs
    def do_OPTIONS(self):
        if not self._guard(False):
            return
        self._send(204, b"", "text/plain")

    def do_GET(self):
        if not self._guard(False):
            return
        path = self._path()
        orch = self.agent.orchestrator
        if path == "/api/local/health":
            return self._json(200, {"status": "ok", "agent": {"name": AGENT_NAME, "version": AGENT_VERSION}, "authority": AUTHORITY, "backend_connected": False})
        if path == "/api/local/catalog":
            return self._json(200, {"agent": {"name": AGENT_NAME, "version": AGENT_VERSION}, "authority": AUTHORITY, "samples": SAMPLES.public_catalogue(orch.catalogue), "pairs": pair_catalogue(),
                                    "limits": {"max_upload_bytes": settings.MAX_UPLOAD_BYTES, "max_pages": settings.MAX_PAGES, "worker_timeout_seconds": settings.WORKER_TIMEOUT_S},
                                    "limitations": LIMITATIONS})
        if path == "/api/local/runs":
            return self._json(200, {"runs": orch.store.list_runs()})
        m = ROUTE_FILE.match(path)
        if m:
            return self._file(m.group("run"), m.group("key"))
        m = ROUTE_RUN.match(path)
        if m:
            try:
                return self._json(200, orch.run_view(m.group("run")))
            except (RunError, StoreError) as err:
                return self._error(404, err.code, err.message)
        return self._error(404, "NOT_FOUND", "no such route")

    def _file(self, run_id, key):
        orch = self.agent.orchestrator
        try:
            path = orch.file_path(run_id, key)
        except (RunError, StoreError) as err:
            return self._error(404, err.code, err.message)
        data = path.read_bytes()
        suffix = path.suffix.lower()
        frame = "frame-ancestors %s" % " ".join(settings.ALLOWED_ORIGINS)
        # HTML (the Stage 06 evidence report) is fully sandboxed: no script, no network, no navigation. A PDF is served as-is (a browser's PDF viewer does not render under a sandbox CSP);
        # it comes from a different origin than the web app, so it cannot reach the app, and `nosniff` stops it being treated as anything else.
        csp = frame if suffix == ".pdf" else "sandbox; default-src 'none'; style-src 'unsafe-inline'; img-src data:; " + frame
        headers = {"Content-Security-Policy": csp, "Content-Disposition": 'inline; filename="%s"' % key.replace('"', "")}
        if key.startswith("report.") or key.endswith((".md", ".json")):
            headers["Content-Disposition"] = 'attachment; filename="%s"' % key.replace('"', "")
        self._send(200, data, MIME.get(suffix, "application/octet-stream"), headers)

    def do_POST(self):
        if not self._guard(True):
            return
        path = self._path()
        orch = self.agent.orchestrator
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if path == "/api/local/uploads":
            if ctype not in ("application/pdf", "application/octet-stream"):
                return self._error(415, "CONTENT_TYPE_REFUSED", "send the PDF as application/pdf")
            data = self._body(settings.MAX_UPLOAD_BYTES)
            if data is None:
                return
            try:
                return self._json(201, orch.store.stage_upload(data, unquote(self.headers.get("X-File-Name") or "")))
            except StoreError as err:
                return self._error(413 if err.code == "UPLOAD_TOO_LARGE" else 400 if err.code == "EMPTY_UPLOAD" else 429, err.code, err.message)
        if path == "/api/local/runs":
            if ctype != "application/json":
                return self._error(415, "CONTENT_TYPE_REFUSED", "send JSON as application/json")
            raw = self._body(settings.MAX_JSON_BODY)
            if raw is None:
                return
            try:
                request = json.loads(raw.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                return self._error(400, "BAD_JSON", "the body is not valid JSON")
            if not self.agent.reserve():
                return self._error(429, "BUSY", "too many runs are waiting; try again when the current run has finished")
            try:
                run_id = orch.create_run(request)
                self.agent.submit(run_id)
            except RunError as err:
                return self._error(429 if err.code == "BUSY" else 400, err.code, err.message)
            return self._json(202, {"run_id": run_id, "state": "queued"})
        return self._error(404, "NOT_FOUND", "no such route")

    def do_DELETE(self):
        if not self._guard(True):
            return
        m = ROUTE_RUN.match(self._path())
        if not m or not RUN_ID_RE.match(m.group("run")):
            return self._error(404, "NOT_FOUND", "no such route")
        try:
            self.agent.orchestrator.store.delete_run(m.group("run"))
        except StoreError as err:
            return self._error(404, err.code, err.message)
        return self._json(200, {"deleted": True})


def make_server(host=settings.DEFAULT_HOST, port=settings.DEFAULT_PORT, orchestrator=None, purge=True):
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("the Local Document Agent only binds to the loopback interface")
    orchestrator = orchestrator or Orchestrator(RunStore())
    if purge:
        orchestrator.store.purge_all()                    # ephemeral: nothing from an earlier session survives
    handler = type("BoundHandler", (Handler,), {"agent": AgentState(orchestrator)})
    return ThreadingHTTPServer((host, port), handler)
