"""The run workspace: a private, temporary, bounded folder tree. It is NOT a persistence layer and NOT a Backend record.

    <workspace>/uploads/up_<16 hex>.pdf      staged uploads (bounded count)
    <workspace>/runs/run_<16 hex>/...        one folder per run (bounded count and age)

Names are generated here (random hex); a name or a path from the web interface is never joined to a path. Everything is deleted at start-up and after RUN_TTL_S, so no document stays on disk after
a session. Writes are atomic (temp file + replace) for the run state.
"""
import hashlib
import json
import os
import re
import secrets
import shutil
import time
from pathlib import Path

from . import settings

RUN_ID_RE = re.compile(r"^run_[0-9a-f]{16}$")
UPLOAD_ID_RE = re.compile(r"^up_[0-9a-f]{16}$")
ROLES = ("first", "second")


class StoreError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


def display_name(raw):
    """A label for the screen only: the last path segment, printable characters, at most 80. It is never used as a file name or a path."""
    name = str(raw or "").replace("\\", "/").split("/")[-1]
    name = re.sub(r"[^\w .()\-]+", "_", name, flags=re.UNICODE).strip(" .")
    return (name or "document.pdf")[:80]


class RunStore:
    def __init__(self, base=None):
        self.base = Path(base or settings.workspace_base())
        self.uploads = self.base / "uploads"
        self.runs = self.base / "runs"
        for d in (self.uploads, self.runs):
            d.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------ lifecycle
    def purge_all(self):
        for root in (self.uploads, self.runs):
            for child in list(root.iterdir()):
                self._remove(child)

    def purge_expired(self, now=None, keep_ids=()):
        now = now or time.time()
        for root in (self.uploads, self.runs):
            for child in list(root.iterdir()):
                if child.name in keep_ids:
                    continue
                try:
                    age = now - child.stat().st_mtime
                except OSError:
                    continue
                if age > settings.RUN_TTL_S:
                    self._remove(child)
        runs = sorted((p for p in self.runs.iterdir() if p.is_dir() and p.name not in keep_ids), key=lambda p: p.stat().st_mtime)
        for old in runs[: max(0, len(runs) - settings.MAX_RUNS_KEPT)]:
            self._remove(old)

    @staticmethod
    def _remove(path):
        try:
            shutil.rmtree(path) if path.is_dir() else path.unlink()
        except OSError:
            pass

    # ------------------------------------------------------------------ uploads
    def stage_upload(self, data, original_name):
        if not data:
            raise StoreError("EMPTY_UPLOAD", "the file has 0 bytes")
        if len(data) > settings.MAX_UPLOAD_BYTES:
            raise StoreError("UPLOAD_TOO_LARGE", "the file exceeds the local limit of %d MB" % (settings.MAX_UPLOAD_BYTES // (1024 * 1024)))
        self.purge_expired()
        if sum(1 for p in self.uploads.iterdir() if p.suffix == ".pdf") >= settings.MAX_STAGED_UPLOADS:
            raise StoreError("TOO_MANY_UPLOADS", "too many staged files; start a run or wait for them to expire")
        upload_id = "up_" + secrets.token_hex(8)
        (self.uploads / (upload_id + ".pdf")).write_bytes(data)
        (self.uploads / (upload_id + ".name")).write_text(display_name(original_name), encoding="utf-8")
        return {"upload_id": upload_id, "sha256": hashlib.sha256(data).hexdigest(), "size_bytes": len(data), "display_name": display_name(original_name),
                "looks_like_pdf": data[:1024].find(b"%PDF-") >= 0,
                "note": "Preliminary only. The existing Intake rules decide whether this is a valid PDF when the run starts."}

    def take_upload(self, upload_id):
        """-> (bytes, display name). The staged file is consumed (deleted) so a document never lingers on disk."""
        if not isinstance(upload_id, str) or not UPLOAD_ID_RE.match(upload_id):
            raise StoreError("UPLOAD_UNKNOWN", "no such staged upload")
        pdf, name = self.uploads / (upload_id + ".pdf"), self.uploads / (upload_id + ".name")
        try:
            data = pdf.read_bytes()
            label = name.read_text(encoding="utf-8") if name.exists() else "document.pdf"
        except OSError:
            raise StoreError("UPLOAD_UNKNOWN", "no such staged upload")
        self._remove(pdf)
        self._remove(name)
        return data, label

    # ------------------------------------------------------------------ runs
    def new_run(self):
        self.purge_expired()
        run_id = "run_" + secrets.token_hex(8)
        run_dir = self.runs / run_id
        for role in ROLES:
            (run_dir / role).mkdir(parents=True)
        return run_id, run_dir

    def run_dir(self, run_id):
        if not isinstance(run_id, str) or not RUN_ID_RE.match(run_id):
            raise StoreError("RUN_UNKNOWN", "no such run")
        path = self.runs / run_id
        if not path.is_dir():
            raise StoreError("RUN_UNKNOWN", "no such run")
        return path

    def list_runs(self):
        out = []
        for p in sorted(self.runs.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
            state = self.read_state(p)
            if state:
                out.append({"run_id": state["run_id"], "state": state["state"], "created_at": state["created_at"], "outcome": (state.get("outcome") or {}).get("code")})
        return out

    def delete_run(self, run_id):
        self._remove(self.run_dir(run_id))

    @staticmethod
    def write_json(path, obj):
        tmp = Path(str(path) + ".tmp")
        tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(tmp, path)

    @staticmethod
    def read_state(run_dir):
        try:
            return json.loads((Path(run_dir) / "run.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    @staticmethod
    def read_json(path, limit=settings.MAX_OUTPUT_READ):
        p = Path(path)
        if not p.is_file() or p.stat().st_size > limit:
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
