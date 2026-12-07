"""The bundled SYNTHETIC test documents, selectable BY ID only.

The catalogue is read from the fixture manifests of the existing comparison fixtures (`ragab_nlp/evaluation/comparison_fixtures/manifests/*.json`). A sample is addressed by its id (for example
`inv_base`), never by a path: the web interface cannot name a file. Every read re-hashes the file and compares it with the SHA-256 recorded in the manifest, so a tampered fixture is refused.
"""
import hashlib
import json
import re
from pathlib import Path

from . import settings

ID_RE = re.compile(r"^[A-Za-z0-9_]{1,64}$")


class SampleError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


def _safe_pdf_path(fixtures_dir, relative):
    """The manifest path must stay inside <fixtures>/pdfs and name a .pdf; anything else is refused."""
    pdf_dir = (Path(fixtures_dir) / "pdfs").resolve()
    candidate = (Path(fixtures_dir) / relative).resolve()
    if candidate.suffix.lower() != ".pdf" or pdf_dir not in candidate.parents:
        raise SampleError("SAMPLE_PATH_REFUSED", "the manifest names a file outside the fixture PDF folder")
    return candidate


def load_catalogue(fixtures_dir=None):
    """-> {"documents": {doc_id: {...}}, "scenarios": [{case_id, pair_id, intent, first, second, tags}]}. Reads manifests only (no PDF is opened)."""
    fixtures_dir = Path(fixtures_dir or settings.FIXTURES_DIR)
    documents, scenarios = {}, []
    for path in sorted((fixtures_dir / "manifests").glob("*.json")):
        if path.name == "FIXTURE_INDEX.json":
            continue
        try:
            manifest = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            continue
        if manifest.get("synthetic") is not True:
            continue                                             # only documents declared synthetic are ever offered
        roles = {}
        for d in manifest.get("documents", []):
            doc_id = d.get("doc_id")
            if not isinstance(doc_id, str) or not ID_RE.match(doc_id) or not d.get("file") or not d.get("sha256"):
                continue
            documents.setdefault(doc_id, {"doc_id": doc_id, "file": d["file"], "sha256": d["sha256"], "bytes": d.get("bytes"),
                                          "intended_document_type": d.get("intended_document_type"), "synthetic": True})
            roles[d.get("role")] = doc_id
        if "first" in roles and "second" in roles:
            scenarios.append({"case_id": manifest.get("case_id"), "pair_id": manifest.get("pair_id"), "intent": manifest.get("intent"),
                              "first": roles["first"], "second": roles["second"], "tags": manifest.get("tags", [])})
    return {"documents": documents, "scenarios": scenarios}


def public_catalogue(catalogue):
    """What the web interface may see: ids, labels, digests and types. No file path."""
    docs = [{"id": d["doc_id"], "intended_document_type": d["intended_document_type"], "sha256": d["sha256"], "size_bytes": d["bytes"]} for d in catalogue["documents"].values()]
    return {"documents": sorted(docs, key=lambda x: x["id"]), "scenarios": catalogue["scenarios"]}


def read_sample(catalogue, doc_id, fixtures_dir=None):
    """-> (bytes, record). Raises SampleError for an unknown id, an unreadable file or a digest that differs from the manifest."""
    if not isinstance(doc_id, str) or not ID_RE.match(doc_id) or doc_id not in catalogue["documents"]:
        raise SampleError("SAMPLE_UNKNOWN", "no such sample document")
    record = catalogue["documents"][doc_id]
    path = _safe_pdf_path(fixtures_dir or settings.FIXTURES_DIR, record["file"])
    try:
        data = path.read_bytes()
    except OSError:
        raise SampleError("SAMPLE_UNREADABLE", "the sample file could not be read")
    if len(data) > settings.MAX_UPLOAD_BYTES:
        raise SampleError("SAMPLE_TOO_LARGE", "the sample file exceeds the local size limit")
    if hashlib.sha256(data).hexdigest() != record["sha256"]:
        raise SampleError("SAMPLE_DIGEST_MISMATCH", "the sample file does not match the SHA-256 recorded in its manifest (it was changed); it is not used")
    return data, record
