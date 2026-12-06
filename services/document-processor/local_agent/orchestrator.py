"""The workflow: two PDFs -> seven existing NLP stages each -> the existing Stage 08 comparison -> the existing Stage 09 advisory adapter -> a reproducible report.

Orchestration only. Every NLP stage and the comparison engine run unchanged in controlled subprocesses (argument lists, no shell, a timeout, a private working folder). The relationship is
never inferred from document contents: it is an explicit tester declaration (a trusted TEST assumption bound to the two SHA-256 digests) or it is unresolved and the engine refuses.
Nothing here talks to the Backend, and no Backend module is imported.
"""
import hashlib
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

from . import AGENT_NAME, AGENT_VERSION, RUN_SCHEMA, settings
from . import report as REPORT
from . import samples as SAMPLES
from .store import ROLES, RunStore, StoreError, display_name

sys.path.insert(0, str(settings.CONTRACTS_DIR))
import stage09_advisory as S09  # noqa: E402  (the existing pure advisory contract; standard library only)

PAIR_RE = __import__("re").compile(r"^[a-z0-9_]{1,64}$")
STAGE_ORDER = ("intake", "reading", "understanding", "extraction", "interpretation", "evidence", "output")
CREATION_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)

AUTHORITY = {"class": "LOCAL_TEST_RUN_NON_AUTHORITATIVE", "backend_record": False, "synthetic_internal_only": True, "relationship_independently_verified": False,
             "human_review_completed": False, "granted_authority": "NONE"}
LIMITATIONS = [
    "Local, synthetic, internal test only. This is not production approval, regulatory compliance or authorization to process real customer documents.",
    "The relationship between the two documents is a tester's declaration (a test assumption) or unresolved. It is never independently verified by this tool.",
    "A comparison result is machine advice. It is not an approval, not a Backend ComparisonRun or Finding, not a Human Review decision and not a statement that the documents are correct.",
    "The document-type classifier score is uncalibrated. Below its threshold the document type stays unresolved and nothing is compared.",
    "Evidence locations are block-level: a box marks the text block that contains a value, not the value itself. Where no box exists, source highlighting is unavailable.",
    "Quantities are compared as numbers; a missing unit of measure is flagged, never assumed. No unit conversion is performed.",
    "Nothing is stored in the Backend. The run folder is temporary and is deleted automatically.",
]


class RunError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())


def _sha(data):
    return hashlib.sha256(data).hexdigest()


class Orchestrator:
    def __init__(self, store=None, catalogue=None, python=None, worker_script=None, compare_script=None):
        self.store = store or RunStore()
        self.catalogue = catalogue if catalogue is not None else SAMPLES.load_catalogue()
        self.python = python or sys.executable
        # Overridable only so the test suite can inject a failing worker or a malformed comparison; the server and the CLI always use the real ones.
        self.worker_script = Path(worker_script or settings.PACKAGE_DIR / "worker.py")
        self.compare_script = Path(compare_script or settings.NLP_ROOT / "comparison" / "run_comparison.py")
        self._lock = threading.Lock()

    # ------------------------------------------------------------------ request validation and run creation
    def create_run(self, request):
        """Validate the request, copy both PDFs into a new private run folder and return the run id. Nothing is processed yet."""
        if not isinstance(request, dict):
            raise RunError("BAD_REQUEST", "the request must be a JSON object")
        sources = request.get("sources")
        if not isinstance(sources, dict) or any(role not in sources for role in ROLES):
            raise RunError("BAD_REQUEST", "sources.first and sources.second are required")
        pair_id = request.get("pair_id")
        if pair_id not in (None, "") and (not isinstance(pair_id, str) or not PAIR_RE.match(pair_id)):
            raise RunError("BAD_PAIR_ID", "pair_id must be a configured pair id such as invoice_packing_slip")
        relationship = request.get("relationship", "unresolved")
        if relationship not in ("declared_synthetic", "unresolved"):
            raise RunError("BAD_RELATIONSHIP", "relationship must be 'declared_synthetic' or 'unresolved'")
        if relationship == "declared_synthetic" and request.get("synthetic_attestation") is not True:
            raise RunError("ATTESTATION_REQUIRED", "a declared relationship requires the tester to confirm that both files are synthetic test documents")
        strict_units = request.get("strict_units", False)
        if not isinstance(strict_units, bool):
            raise RunError("BAD_REQUEST", "strict_units must be true or false")

        loaded = {}
        for role in ROLES:
            src = sources[role]
            if not isinstance(src, dict) or src.get("kind") not in ("sample", "upload"):
                raise RunError("BAD_SOURCE", "each source must be {kind: 'sample'|'upload', id: ...}")
            try:
                if src["kind"] == "sample":
                    data, rec = SAMPLES.read_sample(self.catalogue, src.get("id"))
                    loaded[role] = (data, {"kind": "sample", "id": rec["doc_id"], "display_name": rec["doc_id"] + ".pdf", "intended_document_type": rec["intended_document_type"]})
                else:
                    data, label = self.store.take_upload(src.get("id"))
                    loaded[role] = (data, {"kind": "upload", "id": None, "display_name": display_name(label), "intended_document_type": None})
            except (SAMPLES.SampleError, StoreError) as err:
                raise RunError(err.code, "%s document: %s" % (role, err.message))

        run_id, run_dir = self.store.new_run()
        docs = {}
        for role in ROLES:
            data, meta = loaded[role]
            (run_dir / role / "source.pdf").write_bytes(data)
            docs[role] = {"role": role, "display_name": meta["display_name"], "source_kind": meta["kind"], "sample_id": meta["id"], "synthetic_declared_by": "bundled fixture manifest" if meta["kind"] == "sample" else "tester attestation",
                          "sha256": _sha(data), "size_bytes": len(data), "processing": {"state": "queued", "failed_stage": None, "error": None, "stages": []}, "output": None}
        state = {"schema": RUN_SCHEMA, "agent": {"name": AGENT_NAME, "version": AGENT_VERSION}, "run_id": run_id, "state": "queued", "created_at": _now(), "finished_at": None,
                 "authority": dict(AUTHORITY),
                 "request": {"pair_id": pair_id or None, "relationship": relationship, "synthetic_attestation": request.get("synthetic_attestation") is True, "strict_units": strict_units},
                 "documents": docs, "comparison": {"state": "not_run", "exit_code": None, "result_category": None, "comparison_id": None, "refusal_codes": [], "detail": None},
                 "advisory": {"state": "not_built", "advisory_valid": None, "errors": []}, "outcome": None, "report": {"state": "not_built", "content_digest": None},
                 "files": {}, "limitations": list(LIMITATIONS)}
        self.store.write_json(run_dir / "run.json", state)
        return run_id

    # ------------------------------------------------------------------ execution
    def execute(self, run_id):
        """Run the whole workflow for a created run. Never raises: a failure is recorded in run.json."""
        run_dir = self.store.run_dir(run_id)
        state = self.store.read_state(run_dir)
        try:
            state["state"] = "running"
            self._save(run_dir, state)
            for role in ROLES:
                self._process_document(run_dir, state, role)
            self._compare(run_dir, state)
            self._finish(run_dir, state)
        except BaseException as err:             # noqa: BLE001 - the run state must always end honestly
            state["state"] = "failed"
            state["outcome"] = {"code": "INTERNAL_ERROR", "message": "the local workflow stopped unexpectedly (%s)" % type(err).__name__}
            state["finished_at"] = _now()
            self._save(run_dir, state)
        return self.store.read_state(run_dir)

    def _save(self, run_dir, state):
        state["files"] = self._available_files(run_dir)
        self.store.write_json(run_dir / "run.json", state)

    # -- one document through the seven stages
    def _process_document(self, run_dir, state, role):
        doc = state["documents"][role]
        out_dir = run_dir / role
        doc["processing"]["state"] = "running"
        self._save(run_dir, state)
        cmd = [self.python, "-I", str(self.worker_script), "--pdf", str(out_dir / "source.pdf"), "--out-dir", str(out_dir),
               "--max-pages", str(settings.MAX_PAGES), "--max-bytes", str(settings.MAX_UPLOAD_BYTES)]
        crashed = None
        try:
            subprocess.run(cmd, cwd=str(out_dir), capture_output=True, timeout=settings.WORKER_TIMEOUT_S, shell=False, creationflags=CREATION_FLAGS, check=False)
        except subprocess.TimeoutExpired:
            crashed = {"type": "Timeout", "message": "the document did not finish within %d seconds and was stopped" % settings.WORKER_TIMEOUT_S}
        except OSError as err:
            crashed = {"type": type(err).__name__, "message": "the worker process could not be started"}
        status = self.store.read_json(out_dir / "worker_status.json")
        stages = []
        if status:
            stages = [{"stage": s["stage"], "ran": s["ran"], "native_status": s["native_status"], "error": s.get("error")} for s in status["stages"]]
            doc["processing"].update(failed_stage=status.get("failed_stage"), error=status.get("error"), stages=stages)
        else:
            stages = [{"stage": s, "ran": False, "native_status": "not_run", "error": None} for s in STAGE_ORDER]
            doc["processing"].update(failed_stage=None, error=crashed or {"type": "WorkerCrashed", "message": "the worker left no status file"}, stages=stages)
        if status is None:
            doc["processing"]["failed_stage"] = "unknown"           # no status file: the stage that failed cannot be known
        output = self.store.read_json(out_dir / "07_output.json")
        # A document whose worker stopped must not look processed: only a complete Output file counts, and only when the worker reported no failure.
        if output is not None and (status or {}).get("failed_stage") is None and crashed is None and (status or {}).get("source_unchanged") is True:
            doc["output"] = self._output_view(output)
            doc["processing"]["state"] = "finished"
        else:
            doc["output"] = None
            doc["processing"]["state"] = "failed"
        self._save(run_dir, state)

    @staticmethod
    def _output_view(out):
        """A compact, READ-ONLY selection of fields from the Stage 07 Output (nothing recomputed)."""
        cl, st, at = out.get("classification") or {}, out.get("output_status") or {}, out.get("attention") or {}
        score = cl.get("score") or {}
        return {"output_id": out.get("output_id"), "document_id": (out.get("document") or {}).get("document_id"), "page_count": (out.get("document") or {}).get("page_count"),
                "source_digest": ((out.get("source_identity") or {}).get("source_digest") or {}).get("value"), "processing_outcome": st.get("processing_outcome"), "reason": st.get("reason"),
                "stage_statuses": st.get("stage_statuses"), "document_type": cl.get("document_type"), "type_status": cl.get("type_status"), "classifier_method": cl.get("method"),
                "classifier_score": score.get("value"), "classifier_threshold": score.get("threshold"), "classifier_calibrated": score.get("calibrated"),
                "candidates": at.get("candidates"), "by_extraction_state": at.get("by_extraction_state"), "by_evidence_status": at.get("by_evidence_status"),
                "needs_attention": at.get("needs_attention") or [], "issues": [{"code": e.get("code"), "severity": e.get("severity"), "stage": e.get("stage"), "detail": e.get("detail")} for e in out.get("errors") or []],
                "artifacts": [{"kind": a.get("kind"), "exists": a.get("exists")} for a in out.get("artifacts") or []]}

    # -- Stage 08 comparison and the Stage 09 advisory
    def _declaration(self, state):
        """The tester's relationship declaration, in the existing fixture-manifest form, bound to the two SHA-256 digests. Deterministic: no clock, no run id."""
        a, b = (state["documents"][r]["sha256"] for r in ROLES)
        req = state["request"]
        return {"manifest_version": "1.0", "fixture_id": "local-agent-declaration/1", "case_id": "local_%s_%s" % (a[:12], b[:12]), "synthetic": True, "pair_id": req["pair_id"],
                "relationship": {"mode": "synthetic_fixture_assumed",
                                 "statement": "The tester declares, through the Local Document Agent, that these two SYNTHETIC test documents form one test transaction (a test assumption). "
                                              "It is NOT independently verified and NOT proof that their contents agree; the engine still compares the extracted values."},
                "documents": [{"role": "first", "sha256": a}, {"role": "second", "sha256": b}]}

    def _compare(self, run_dir, state):
        cmp_state = state["comparison"]
        usable = [r for r in ROLES if (state["documents"][r]["output"] is not None)]
        if len(usable) < 2:
            cmp_state.update(state="not_run", detail="a document did not finish processing, so there is nothing to compare (no result was manufactured)")
            return
        cmd = [self.python, "-I", str(self.compare_script), "--a", "first/07_output.json", "--b", "second/07_output.json",
               "--out-json", "comparison.json", "--out-report", "comparison_report.md"]
        if state["request"]["pair_id"]:
            cmd += ["--pair", state["request"]["pair_id"]]
        if state["request"]["strict_units"]:
            cmd.append("--strict-units")
        if state["request"]["relationship"] == "declared_synthetic":
            self.store.write_json(run_dir / "declaration.json", self._declaration(state))
            cmd += ["--fixture-manifest", "declaration.json"]
        try:
            proc = subprocess.run(cmd, cwd=str(run_dir), capture_output=True, timeout=settings.COMPARE_TIMEOUT_S, shell=False, creationflags=CREATION_FLAGS, check=False)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            cmp_state.update(state="error", exit_code=None, detail="the comparison did not finish in time")
            return
        except OSError:
            cmp_state.update(state="error", exit_code=None, detail="the comparison process could not be started")
            return
        result = self.store.read_json(run_dir / "comparison.json")
        cmp_state["exit_code"] = code
        if result is None or code not in (0, 1):
            cmp_state.update(state="error", detail="the comparison engine reported a program error or produced no readable result")
            (run_dir / "comparison.json").unlink(missing_ok=True)       # an unreadable or unvalidated result file is never kept or served
            return
        # Independent validation with the engine's own checker: a malformed or inconsistent result is never shown as a comparison.
        try:
            check = subprocess.run([self.python, "-I", str(self.compare_script), "--check", "comparison.json"], cwd=str(run_dir), capture_output=True, timeout=settings.COMPARE_TIMEOUT_S,
                                   shell=False, creationflags=CREATION_FLAGS, check=False)
        except (subprocess.TimeoutExpired, OSError):
            check = None
        if check is None or check.returncode != 0 or not isinstance(result.get("overall_assessment"), dict) or not isinstance(result.get("findings"), list):
            cmp_state.update(state="error", result_category=None, comparison_id=None, detail="the comparison result failed the engine's own validation, so it is not used")
            (run_dir / "comparison.json").unlink(missing_ok=True)
            return
        oa = result.get("overall_assessment") or {}
        cmp_state.update(state="compared" if oa.get("status") == "compared" else "refused", result_category=oa.get("result_category"), comparison_id=result.get("comparison_id"),
                         refusal_codes=[r.get("code") for r in (result.get("eligibility") or {}).get("reasons") or []], detail=oa.get("statement"))
        adapted = S09.adapt(result)                        # the existing pure adapter: advice only; invalid input yields errors and no document
        if adapted.valid:
            self.store.write_json(run_dir / "advisory.json", adapted.advisory)
            state["advisory"].update(state="built", advisory_valid=True, errors=[])
        else:
            state["advisory"].update(state="not_built", advisory_valid=False, errors=[{"code": e.get("code"), "message": e.get("message")} for e in adapted.errors][:20])

    def _finish(self, run_dir, state):
        cmp_state = state["comparison"]
        if cmp_state["state"] == "compared":
            state["outcome"] = {"code": "COMPARED", "message": "both documents were processed and the comparison ran; category %s (machine advice, not an approval)" % cmp_state["result_category"]}
        elif cmp_state["state"] == "refused":
            state["outcome"] = {"code": "COMPARISON_REFUSED", "message": "the comparison engine refused: %s" % ", ".join(cmp_state["refusal_codes"] or ["see the findings"])}
        elif cmp_state["state"] == "error":
            state["outcome"] = {"code": "COMPARISON_ERROR", "message": cmp_state["detail"]}
        else:
            state["outcome"] = {"code": "DOCUMENT_PROCESSING_FAILED", "message": cmp_state["detail"]}
        state["state"] = "completed"
        state["finished_at"] = _now()
        self._save(run_dir, state)
        try:
            built = REPORT.write_reports(run_dir, state)
            state["report"] = {"state": "built", "content_digest": built["content_digest"]}
        except Exception as err:                 # noqa: BLE001 - a report failure is reported, never hidden
            state["report"] = {"state": "error", "content_digest": None, "detail": type(err).__name__}
        self._save(run_dir, state)

    # ------------------------------------------------------------------ files that may be served (a fixed allowlist; never a path from the request)
    FILE_KEYS = {
        "report.json": "report.json", "report.md": "report.md", "comparison.json": "comparison.json", "comparison_report.md": "comparison_report.md", "advisory.json": "advisory.json",
        "first.source.pdf": "first/source.pdf", "second.source.pdf": "second/source.pdf",
        "first.output.json": "first/07_output.json", "second.output.json": "second/07_output.json",
        "first.output_summary.md": "first/07_output_summary.md", "second.output_summary.md": "second/07_output_summary.md",
        "first.evidence_report.html": "first/06_evidence_visual/evidence_report.html", "second.evidence_report.html": "second/06_evidence_visual/evidence_report.html",
        "first.evidence_annotated.pdf": "first/06_evidence_visual/source_evidence_annotated.pdf", "second.evidence_annotated.pdf": "second/06_evidence_visual/source_evidence_annotated.pdf",
    }

    def _available_files(self, run_dir):
        return {key: (Path(run_dir) / rel).is_file() for key, rel in self.FILE_KEYS.items()}

    def file_path(self, run_id, key):
        if key not in self.FILE_KEYS:
            raise RunError("FILE_UNKNOWN", "no such file")
        path = self.store.run_dir(run_id) / self.FILE_KEYS[key]
        if not path.is_file():
            raise RunError("FILE_UNAVAILABLE", "this file does not exist for this run")
        return path

    def run_view(self, run_id):
        """What the web interface reads: the run state plus the comparison and advisory documents (null when absent)."""
        run_dir = self.store.run_dir(run_id)
        state = self.store.read_state(run_dir)
        if state is None:
            raise RunError("RUN_UNKNOWN", "no such run")
        state["files"] = self._available_files(run_dir)         # always the current truth: a file deleted after the run is shown as unavailable
        return {"run": state, "comparison": self.store.read_json(run_dir / "comparison.json"), "advisory": self.store.read_json(run_dir / "advisory.json")}
