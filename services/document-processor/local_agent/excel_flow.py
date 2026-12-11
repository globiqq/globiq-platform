"""Excel Trade Reconciliation inside the Local Document Agent: two workbooks -> inspection (proposals) -> the user's confirmed mapping -> reconciliation -> evidence.

Orchestration only: the deterministic engine in `excel_reconciliation/` runs in a separate process (`excel_worker.py`, argument list, no shell, timeout).
Storage is the same kind of private, temporary, bounded workspace as the PDF path, in its own folders and with its own id prefixes:

    <workspace>/xl_uploads/xup_<16 hex>.xlsx      staged workbooks (bounded count)
    <workspace>/xl_runs/xrun_<16 hex>/...         one folder per run (bounded count and age; deleted at start-up)

Every evidence response re-hashes the stored workbooks and the stored grid snapshots against the digests recorded when the run finished; any change makes the
evidence UNAVAILABLE (never shown). Nothing is sent to the Backend; nothing is approved, settled or closed.
"""
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from . import AGENT_NAME, AGENT_VERSION, settings
from .store import display_name

XL_RUN_SCHEMA = "local-agent-xl-run/1"
XL_RUN_ID_RE = re.compile(r"^xrun_[0-9a-f]{16}$")
XL_UPLOAD_ID_RE = re.compile(r"^xup_[0-9a-f]{16}$")
FINDING_ID_RE = re.compile(r"^XF-\d{4,6}$")
DOCS = ("a", "b")
CREATION_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)
ZIP_MAGIC = b"PK\x03\x04"

XL_AUTHORITY = {"class": "LOCAL_TEST_RUN_NON_AUTHORITATIVE", "backend_record": False, "synthetic_internal_only": True, "human_review_completed": False,
                "granted_authority": "NONE", "approval_available": False, "settlement_available": False}
XL_LIMITATIONS = [
    "Local, synthetic or test workbooks only. Not production approval, not an accounting or settlement result, and not authorization to process real customer documents.",
    "Column meanings, worksheet, event kinds, currency, unit of measure and company identity are the tester's confirmations or remain unresolved. The tool does not verify them.",
    "Formulas and macros are never executed. Stored formula results are used as recorded and re-checked only for a few recognised same-row shapes.",
    "Returns are reported with their recorded reasons and never netted. A recorded reason is not a verified cause; a possible explanation is not proof.",
    "Financial totals appear only when both workbooks have the same declared currency, and they are observed differences in recorded amounts, not a settlement.",
    "Approve, reject, close and settle actions are unavailable: no approved Backend service exists for them. Acknowledging a finding is a local, visual marker only.",
    "Nothing is stored in the Backend. Workbooks and results are kept in a temporary folder and deleted automatically.",
]
FILE_KEYS = {"reconciliation.json": ("reconciliation.json", "application/json; charset=utf-8"), "report.md": ("report.md", "text/markdown; charset=utf-8"),
             "findings.csv": ("findings.csv", "text/csv; charset=utf-8")}


class XlError(Exception):
    def __init__(self, code, message, status=400):
        super().__init__(message)
        self.code, self.message, self.status = code, message, status


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _sha_file(path):
    try:
        return _sha(Path(path).read_bytes())
    except OSError:
        return None


def _write_json(path, obj):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _read_json(path, limit=settings.MAX_OUTPUT_READ):
    p = Path(path)
    if not p.is_file() or p.stat().st_size > limit:
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------------------------------------------------------- samples
def sample_catalogue():
    man = _read_json(settings.EXCEL_FIXTURES_DIR / "manifest.json") or {}
    out = []
    for key in ("workbook_a", "workbook_b"):
        w = man.get(key)
        if w and w.get("file") and w.get("sha256"):
            out.append({"id": w["file"].rsplit(".", 1)[0], "file": w["file"], "sha256": w["sha256"], "role_hint": "a" if key == "workbook_a" else "b", "synthetic": True,
                        "description": "Synthetic workbook (%s layout), %s data rows" % ("PO outstanding / delivery schedule" if key == "workbook_a" else "PO received / pending", w.get("data_rows"))})
    return out


def read_sample(sample_id):
    for s in sample_catalogue():
        if s["id"] == sample_id:
            data = (settings.EXCEL_FIXTURES_DIR / s["file"]).read_bytes()
            if _sha(data) != s["sha256"]:
                raise XlError("SAMPLE_DIGEST_MISMATCH", "the bundled sample does not match its recorded digest")
            return data, s
    raise XlError("SAMPLE_UNKNOWN", "no such bundled sample")


def golden_mapping():
    m = _read_json(settings.EXCEL_FIXTURES_DIR / "golden_mapping.json")
    return {k: m[k] for k in DOCS} if m else None


# ---------------------------------------------------------------------------------------------------------------- store
class XlStore:
    def __init__(self, base=None):
        self.base = Path(base or settings.workspace_base())
        self.uploads = self.base / "xl_uploads"
        self.runs = self.base / "xl_runs"
        for d in (self.uploads, self.runs):
            d.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _remove(path):
        try:
            shutil.rmtree(path) if Path(path).is_dir() else Path(path).unlink()
        except OSError:
            pass

    def purge_all(self):
        for root in (self.uploads, self.runs):
            for child in list(root.iterdir()):
                self._remove(child)

    def purge_expired(self, now=None):
        now = now or time.time()
        for root in (self.uploads, self.runs):
            for child in list(root.iterdir()):
                try:
                    if now - child.stat().st_mtime > settings.RUN_TTL_S:
                        self._remove(child)
                except OSError:
                    continue
        runs = sorted((p for p in self.runs.iterdir() if p.is_dir()), key=lambda p: p.stat().st_mtime)
        for old in runs[: max(0, len(runs) - settings.MAX_RUNS_KEPT)]:
            self._remove(old)

    def stage_upload(self, data, original_name):
        if not data:
            raise XlError("EMPTY_UPLOAD", "the file has 0 bytes")
        if len(data) > settings.MAX_XLSX_BYTES:
            raise XlError("UPLOAD_TOO_LARGE", "the workbook exceeds the local limit of %d MB" % (settings.MAX_XLSX_BYTES // (1024 * 1024)), 413)
        self.purge_expired()
        if sum(1 for p in self.uploads.iterdir() if p.suffix == ".xlsx") >= settings.MAX_STAGED_XLSX:
            raise XlError("TOO_MANY_UPLOADS", "too many staged workbooks; start a run or wait for them to expire", 429)
        upload_id = "xup_" + secrets.token_hex(8)
        (self.uploads / (upload_id + ".xlsx")).write_bytes(data)
        label = display_name(original_name) if original_name else "workbook.xlsx"
        (self.uploads / (upload_id + ".name")).write_text(label, encoding="utf-8")
        return {"upload_id": upload_id, "sha256": _sha(data), "size_bytes": len(data), "display_name": label, "looks_like_xlsx": data[:4] == ZIP_MAGIC,
                "note": "Preliminary only. The workbook intake checks decide whether this is an acceptable .xlsx when the run starts."}

    def take_upload(self, upload_id):
        if not isinstance(upload_id, str) or not XL_UPLOAD_ID_RE.match(upload_id):
            raise XlError("UPLOAD_UNKNOWN", "no such staged workbook")
        f, n = self.uploads / (upload_id + ".xlsx"), self.uploads / (upload_id + ".name")
        try:
            data = f.read_bytes()
            label = n.read_text(encoding="utf-8") if n.exists() else "workbook.xlsx"
        except OSError:
            raise XlError("UPLOAD_UNKNOWN", "no such staged workbook")
        self._remove(f)
        self._remove(n)
        return data, label

    def new_run(self):
        self.purge_expired()
        run_id = "xrun_" + secrets.token_hex(8)
        d = self.runs / run_id
        for k in DOCS:
            (d / k).mkdir(parents=True)
        return run_id, d

    def run_dir(self, run_id):
        if not isinstance(run_id, str) or not XL_RUN_ID_RE.match(run_id):
            raise XlError("RUN_UNKNOWN", "no such run", 404)
        d = self.runs / run_id
        if not d.is_dir():
            raise XlError("RUN_UNKNOWN", "no such run", 404)
        return d

    def delete_run(self, run_id):
        self._remove(self.run_dir(run_id))

    def list_runs(self):
        out = []
        for p in sorted(self.runs.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
            st = _read_json(p / "run.json")
            if st:
                out.append({"run_id": st["run_id"], "state": st["state"], "created_at": st["created_at"], "documents": [st["documents"][k]["display_name"] for k in DOCS]})
        return out


# ---------------------------------------------------------------------------------------------------------------- orchestrator
class XlOrchestrator:
    def __init__(self, store=None, python=None, worker_script=None):
        self.store = store or XlStore()
        self.python = python or sys.executable
        self.worker_script = Path(worker_script or settings.PACKAGE_DIR / "excel_worker.py")
        self._slots = threading.BoundedSemaphore(settings.XL_MAX_CONCURRENT_WORKERS)
        self._run_locks = {}
        self._locks_lock = threading.Lock()

    def _lock_for(self, run_id):
        with self._locks_lock:
            return self._run_locks.setdefault(run_id, threading.Lock())

    def _worker(self, run_dir, mode):
        if not self._slots.acquire(timeout=5):
            raise XlError("BUSY", "the local agent is busy with other workbooks; try again shortly", 429)
        try:
            (run_dir / "worker_status.json").unlink(missing_ok=True)
            subprocess.run([self.python, "-I", str(self.worker_script), "--mode", mode, "--run-dir", str(run_dir)], cwd=str(run_dir), capture_output=True,
                           timeout=settings.XL_WORKER_TIMEOUT_S, shell=False, creationflags=CREATION_FLAGS, check=False)
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": {"code": "TIMEOUT", "message": "the workbooks did not finish within %d seconds and were stopped" % settings.XL_WORKER_TIMEOUT_S}}
        except OSError:
            return {"ok": False, "error": {"code": "WORKER_NOT_STARTED", "message": "the Excel worker process could not be started"}}
        finally:
            self._slots.release()
        return _read_json(run_dir / "worker_status.json") or {"ok": False, "error": {"code": "WORKER_CRASHED", "message": "the Excel worker left no status"}}

    # -- create + inspect
    def create_run(self, request):
        if not isinstance(request, dict):
            raise XlError("BAD_REQUEST", "the request must be a JSON object")
        if request.get("synthetic_attestation") is not True:
            raise XlError("ATTESTATION_REQUIRED", "confirm that both workbooks are synthetic or test documents (real customer documents are not allowed in this local tool)")
        sources = request.get("sources")
        if not isinstance(sources, dict) or any(k not in sources for k in DOCS):
            raise XlError("BAD_REQUEST", "sources.a and sources.b are required")
        loaded = {}
        for k in DOCS:
            src = sources[k]
            if not isinstance(src, dict) or src.get("kind") not in ("sample", "upload"):
                raise XlError("BAD_SOURCE", "each source must be {kind: 'sample'|'upload', id: ...}")
            if src["kind"] == "sample":
                data, rec = read_sample(src.get("id"))
                loaded[k] = (data, {"kind": "sample", "id": rec["id"], "display_name": rec["file"]})
            else:
                data, label = self.store.take_upload(src.get("id"))
                loaded[k] = (data, {"kind": "upload", "id": None, "display_name": label})
        run_id, run_dir = self.store.new_run()
        docs = {}
        for k in DOCS:
            data, meta = loaded[k]
            (run_dir / k / "source.xlsx").write_bytes(data)
            docs[k] = {"key": k, "label": "Document %s" % k.upper(), "display_name": meta["display_name"], "source_kind": meta["kind"], "sample_id": meta["id"],
                       "sha256": _sha(data), "size_bytes": len(data), "inspection": {"state": "pending", "error": None}}
        state = {"schema": XL_RUN_SCHEMA, "kind": "excel_reconciliation", "agent": {"name": AGENT_NAME, "version": AGENT_VERSION}, "run_id": run_id, "state": "inspecting",
                 "created_at": _now(), "updated_at": _now(), "authority": dict(XL_AUTHORITY), "request": {"synthetic_attestation": True}, "documents": docs,
                 "mapping": {"state": "pending", "error": None}, "result": {"state": "not_run", "content_digest": None, "headline": None, "evidence_self_check": None, "error": None},
                 "integrity": None, "files": {}, "limitations": list(XL_LIMITATIONS)}
        _write_json(run_dir / "run.json", state)
        status = self._worker(run_dir, "inspect")
        for k in DOCS:
            d = (status.get("documents") or {}).get(k)
            state["documents"][k]["inspection"] = {"state": "ok" if d and d["ok"] else "refused", "error": (d or {}).get("error") or (None if d and d["ok"] else status.get("error"))}
        state["state"] = "awaiting_mapping" if status.get("ok") else "inspection_failed"
        state["updated_at"] = _now()
        self._save(run_dir, state)
        return run_id, state

    # -- reconcile with the user's confirmed mapping
    def reconcile(self, run_id, request):
        run_dir = self.store.run_dir(run_id)
        with self._lock_for(run_id):
            state = _read_json(run_dir / "run.json")
            if state is None:
                raise XlError("RUN_UNKNOWN", "no such run", 404)
            if state["state"] not in ("awaiting_mapping", "completed", "mapping_refused"):
                raise XlError("RUN_NOT_READY", "this run cannot be reconciled in its current state (%s)" % state["state"], 409)
            if not isinstance(request, dict) or not isinstance(request.get("documents"), dict):
                raise XlError("BAD_REQUEST", "documents.a and documents.b (the confirmed mappings) are required")
            docs = request["documents"]
            if any(not isinstance(docs.get(k), dict) for k in DOCS):
                raise XlError("BAD_REQUEST", "documents.a and documents.b (the confirmed mappings) are required")
            for k in DOCS:
                if _sha_file(run_dir / k / "source.xlsx") != state["documents"][k]["sha256"]:
                    raise XlError("SOURCE_CHANGED", "a stored workbook no longer matches the digest recorded when it was received", 409)
            _write_json(run_dir / "mapping_request.json", {k: docs[k] for k in DOCS})
            for name in ("reconciliation.json", "report.md", "findings.csv", "grid_a.json", "grid_b.json"):
                (run_dir / name).unlink(missing_ok=True)
            state["state"] = "reconciling"
            self._save(run_dir, state)
            status = self._worker(run_dir, "reconcile")
            if not status.get("ok"):
                err = status.get("error") or {"code": "WORKER_ERROR", "message": "the reconciliation did not complete"}
                mapping_problem = err["code"] not in ("TIMEOUT", "WORKER_NOT_STARTED", "WORKER_CRASHED", "WORKER_ERROR")
                state["state"] = "mapping_refused" if mapping_problem else "failed"
                state["mapping"] = {"state": "refused" if mapping_problem else "pending", "error": err}
                state["result"] = {"state": "error", "content_digest": None, "headline": None, "evidence_self_check": None, "error": err}
                self._save(run_dir, state)
                raise XlError(err["code"], err["message"], 400 if mapping_problem else 500)
            result = _read_json(run_dir / "reconciliation.json")
            if result is None:
                state["state"] = "failed"
                state["result"] = {"state": "error", "content_digest": None, "headline": None, "evidence_self_check": None,
                                   "error": {"code": "NO_RESULT", "message": "the reconciliation produced no readable result"}}
                self._save(run_dir, state)
                raise XlError("NO_RESULT", "the reconciliation produced no readable result", 500)
            state["mapping"] = {"state": "confirmed", "error": None, "confirmed_at": _now()}
            state["result"] = {"state": "built", "content_digest": result["content_digest"], "headline": result["summary"]["headline"], "evidence_self_check": {
                k: result["evidence_self_check"][k] for k in ("checked", "verified")}, "engine_version": result["engine"]["version"], "error": None}
            state["integrity"] = {"source_a": state["documents"]["a"]["sha256"], "source_b": state["documents"]["b"]["sha256"],
                                  "grid_a": _sha_file(run_dir / "grid_a.json"), "grid_b": _sha_file(run_dir / "grid_b.json"), "result": _sha_file(run_dir / "reconciliation.json")}
            state["state"] = "completed"
            self._save(run_dir, state)
            return state

    def _save(self, run_dir, state):
        state["updated_at"] = _now()
        state["files"] = {k: (run_dir / rel).is_file() for k, (rel, _) in FILE_KEYS.items()}
        _write_json(run_dir / "run.json", state)

    # -- reads
    def run_view(self, run_id):
        run_dir = self.store.run_dir(run_id)
        state = _read_json(run_dir / "run.json")
        if state is None:
            raise XlError("RUN_UNKNOWN", "no such run", 404)
        state["files"] = {k: (run_dir / rel).is_file() for k, (rel, _) in FILE_KEYS.items()}
        inspection = _read_json(run_dir / "inspection.json")
        result = self._verified_result(run_dir, state) if state["state"] == "completed" else None
        if result is not None:
            # A projection for the viewer; the complete result (all comparisons, all dated events, matched items) is the digest-verified reconciliation.json export.
            timeline = result.get("events_timeline", [])
            result = {k: v for k, v in result.items() if k not in ("comparisons", "events_timeline", "matched_items")}
            result["events_timeline"] = [t for t in timeline if t["kind"] == "RETURN"]
            result["events_timeline_counts"] = {k: sum(1 for t in timeline if t["kind"] == k) for k in ("RECEIPT", "SCHEDULE", "RETURN", "UNRESOLVED")}
            result["view_projection"] = "comparisons, matched items and non-return dated events are omitted here; see the comparisons route and reconciliation.json"
        return {"run": state, "inspection": inspection, "result": result, "golden_mapping_available": golden_mapping() is not None}

    def _verified_result(self, run_dir, state):
        integ = state.get("integrity") or {}
        if _sha_file(run_dir / "reconciliation.json") != integ.get("result"):
            return None
        return _read_json(run_dir / "reconciliation.json")

    def _integrity(self, run_dir, state):
        """-> (ok, problems). Re-hashes the stored workbooks and grid snapshots against the digests recorded at completion."""
        integ = state.get("integrity") or {}
        problems = []
        for k in DOCS:
            if _sha_file(run_dir / k / "source.xlsx") != integ.get("source_%s" % k):
                problems.append({"doc": k, "code": "SOURCE_DIGEST_MISMATCH"})
            if _sha_file(run_dir / ("grid_%s.json" % k)) != integ.get("grid_%s" % k):
                problems.append({"doc": k, "code": "GRID_DIGEST_MISMATCH"})
        if _sha_file(run_dir / "reconciliation.json") != integ.get("result"):
            problems.append({"doc": None, "code": "RESULT_DIGEST_MISMATCH"})
        return not problems, problems

    def comparisons(self, run_id, status=None, offset=0, limit=200, item=None):
        run_dir = self.store.run_dir(run_id)
        state = _read_json(run_dir / "run.json")
        if not state or state["state"] != "completed":
            raise XlError("RESULT_UNAVAILABLE", "this run has no result", 409)
        result = self._verified_result(run_dir, state)
        if result is None:
            raise XlError("EVIDENCE_INTEGRITY_FAILED", "the stored result no longer matches its recorded digest", 409)
        rows = result["comparisons"]
        if status:
            rows = [c for c in rows if c["status"] == status]
        if item:
            rows = [c for c in rows if c["item_key"] == item]
        limit = max(1, min(int(limit), 500))
        offset = max(0, int(offset))
        return {"total": len(rows), "offset": offset, "limit": limit, "comparisons": rows[offset:offset + limit]}

    def evidence(self, run_id, finding_id):
        """Bounded source windows for one finding, from the stored snapshots, after the integrity checks; each reference marked verified or not."""
        if not isinstance(finding_id, str) or not FINDING_ID_RE.match(finding_id):
            raise XlError("FINDING_UNKNOWN", "no such finding", 404)
        sys.path.insert(0, str(settings.PROCESSOR_DIR))
        from excel_reconciliation import evidence as EV            # pure module: no workbook parsing in the server process
        run_dir = self.store.run_dir(run_id)
        state = _read_json(run_dir / "run.json")
        if not state or state["state"] != "completed":
            raise XlError("RESULT_UNAVAILABLE", "this run has no result", 409)
        ok, problems = self._integrity(run_dir, state)
        if not ok:
            return {"finding_id": finding_id, "integrity": {"ok": False, "problems": problems}, "documents": {k: {"status": "UNAVAILABLE", "reason": "the stored source or its snapshot no longer matches the recorded digest"} for k in DOCS}}
        result = _read_json(run_dir / "reconciliation.json")
        finding = next((f for f in result["findings"] if f["finding_id"] == finding_id), None)
        if finding is None:
            raise XlError("FINDING_UNKNOWN", "no such finding", 404)
        docs = {}
        for k in DOCS:
            snap = _read_json(run_dir / ("grid_%s.json" % k))
            refs = []
            for group in ("primary", "supporting"):
                refs += [(group, r) for r in finding["evidence"].get(group, []) if r.get("doc") == k]
            for e in finding.get("explanations", []):
                refs += [("explanation", r) for r in (e.get("cells") or []) if r.get("doc") == k]
            item_rows = ((finding.get("item") or {}).get("rows") or {}).get(k) or []
            if not refs and not item_rows:
                docs[k] = {"status": "NO_LOCATION", "reason": "this finding has no source cell in %s" % ("Document " + k.upper()), "sheet": snap["sheet"] if snap else None}
                continue
            checked = []
            for group, r in refs:
                good, why = EV.check_ref_against_snapshot(r, snap)
                checked.append({"group": group, "cell": r["cell"], "row": r["row"], "col": r["col"], "sheet": r["sheet"], "raw": r["raw"], "verified": good, "reason": why})
            rows = [c["row"] for c in checked if c["verified"]] + list(item_rows)
            cols = [c["col"] for c in checked if c["verified"]]
            win = EV.window(snap, rows, cols)
            docs[k] = {"status": "VERIFIED" if all(c["verified"] for c in checked) else ("PARTIAL" if any(c["verified"] for c in checked) else "UNAVAILABLE"),
                       "display_name": state["documents"][k]["display_name"], "sha256": state["documents"][k]["sha256"], "refs": checked, "window": win,
                       "focus_rows": sorted(set(rows))}
        return {"finding_id": finding_id, "integrity": {"ok": True, "problems": []}, "documents": docs}

    def grid(self, run_id, doc, top):
        if doc not in DOCS:
            raise XlError("DOC_UNKNOWN", "doc must be a or b", 404)
        sys.path.insert(0, str(settings.PROCESSOR_DIR))
        from excel_reconciliation import evidence as EV
        run_dir = self.store.run_dir(run_id)
        state = _read_json(run_dir / "run.json")
        if not state or state["state"] != "completed":
            raise XlError("RESULT_UNAVAILABLE", "this run has no result", 409)
        ok, problems = self._integrity(run_dir, state)
        if not ok:
            raise XlError("EVIDENCE_INTEGRITY_FAILED", "the stored source or its snapshot no longer matches the recorded digest", 409)
        snap = _read_json(run_dir / ("grid_%s.json" % doc))
        top = max(snap["header_row"] + 1, min(int(top), snap["max_row"]))
        return {"doc": doc, "window": EV.window(snap, list(range(top, min(snap["max_row"], top + 24) + 1)), pad=0)}

    def file_path(self, run_id, key):
        if key not in FILE_KEYS:
            raise XlError("FILE_UNKNOWN", "no such file", 404)
        run_dir = self.store.run_dir(run_id)
        state = _read_json(run_dir / "run.json")
        if not state or state["state"] != "completed":
            raise XlError("FILE_UNAVAILABLE", "this file does not exist for this run", 404)
        if key == "reconciliation.json" and self._verified_result(run_dir, state) is None:
            raise XlError("EVIDENCE_INTEGRITY_FAILED", "the stored result no longer matches its recorded digest", 409)
        path = run_dir / FILE_KEYS[key][0]
        if not path.is_file():
            raise XlError("FILE_UNAVAILABLE", "this file does not exist for this run", 404)
        return path, FILE_KEYS[key][1]
