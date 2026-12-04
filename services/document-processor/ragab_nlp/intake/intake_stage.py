"""Stage 01 - Intake.

Receives ONE document from the Hugging Face dataset, validates it, and hands a
record to Reading. Intake does not read the document's text and does not
classify, extract, normalize or OCR anything.

Remote access, no full download: the dataset is queried through the public
Hugging Face datasets-server REST API (the same access method as
prepearing_for_the_project/Trying_company_data.py). One request fetches one
row's metadata; the PDF itself is then downloaded alone, through the signed
asset link in that row. Nothing else is downloaded and the `datasets` library
is not used, so it creates no Hugging Face cache.

Only local file written: the single accepted PDF, in the OS temp folder
(<temp>/ragab_nlp_intake/<document_id>.pdf). It is not deleted automatically.

Rate limiting: the datasets-server answers HTTP 429 when it is asked too often. Intake waits and
retries (bounded, exponential backoff, Retry-After honoured); if the limit persists the document is
rejected with the failure code `source_rate_limited`.

Run (from the project root):
    python ragab_nlp/intake/intake_stage.py --config invoice --offset 0
    python ragab_nlp/intake/intake_stage.py --config invoice,purchase_order --split validation --length 2 --out intake.json
"""
import argparse
import hashlib
import json
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import pymupdf
import requests

# --- dataset facts: dataset id and "pdf" column come from the existing project script
# (prepearing_for_the_project/Trying_company_data.py); splits and the metadata
# columns were verified against the live /splits and /first-rows endpoints.
BASE = "https://datasets-server.huggingface.co"
DATASET = "AyoubChLin/Company-document-dataset-v2"
SPLITS = ("train", "validation", "test")
PDF_COLUMN = "pdf"

# Plain identification columns carried forward. Every other column (document_type,
# extracted_data, file_content, rendered, boxes, words, company_*, total, ...) is
# generator ground truth/labels and is deliberately NOT carried, so that later
# stages cannot be contaminated by it. Their names are listed in the output.
KEEP_COLUMNS = ("file_name", "doc_id", "split", "pages")

DEFAULT_MAX_MB = 25  # operational default chosen here; the project documents set no size limit
CACHE_DIR = Path(tempfile.gettempdir()) / "ragab_nlp_intake"


class IntakeError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


# HTTP 429 (rate limit) handling: bounded retries, exponential backoff, Retry-After when the server sends it.
# 429 is the only status treated this way; every other status keeps its previous behaviour. 429 retries are
# separate from the transient-error retries (`tries`), so a rate-limited request is not given up early.
RATE_LIMIT_RETRIES = 6      # at most this many extra attempts after a 429
BACKOFF_BASE_S = 2.0        # waits 2, 4, 8, 16, 32, 60 s without Retry-After
BACKOFF_CAP_S = 60.0        # no single wait is longer than this, even if Retry-After asks for more


def rate_limit_wait(resp, retry_index):
    """Seconds to wait before retry number `retry_index` (0-based) after an HTTP 429.
    Retry-After (a number of seconds) is honoured when present and valid; otherwise exponential backoff.
    The HTTP-date form of Retry-After is not parsed and falls back to the backoff. Always capped."""
    value = (getattr(resp, "headers", None) or {}).get("Retry-After")
    if value is not None:
        try:
            return min(max(float(value), 0.0), BACKOFF_CAP_S)
        except (TypeError, ValueError):
            pass
    return min(BACKOFF_BASE_S * (2 ** retry_index), BACKOFF_CAP_S)


def api_get(url, params, tries=3):
    """GET json from the datasets-server. Retries transient errors (5xx, non-JSON, timeouts) `tries` times
    and HTTP 429 up to RATE_LIMIT_RETRIES times with backoff (failure code source_rate_limited if it persists)."""
    last = None
    attempt = rate_retries = 0
    while attempt < tries:
        try:
            resp = requests.get(url, params=params, timeout=60)
        except requests.RequestException as exc:
            last = f"network error: {exc}"
        else:
            if resp.status_code == 429:
                if rate_retries >= RATE_LIMIT_RETRIES:
                    raise IntakeError("source_rate_limited",
                                      f"HTTP 429 from datasets-server persisted after {rate_retries} retries: {resp.text[:120]}")
                time.sleep(rate_limit_wait(resp, rate_retries))
                rate_retries += 1
                continue  # a 429 does not use up the transient-error budget
            if resp.status_code == 404:
                raise IntakeError("dataset_config_not_found", f"HTTP 404 from datasets-server: {resp.text[:200]}")
            if 400 <= resp.status_code < 500:
                raise IntakeError("source_request_rejected", f"HTTP {resp.status_code}: {resp.text[:200]}")
            if resp.status_code == 200:
                try:
                    return resp.json()
                except ValueError:
                    last = "HTTP 200 but the body was not JSON"
            else:
                last = f"HTTP {resp.status_code}: {resp.text[:200]}"
        attempt += 1
        if attempt < tries:
            time.sleep(2)
    raise IntakeError("source_unreachable", f"datasets-server failed after {tries} tries: {last}")


def fetch_row(config, split, offset):
    data = api_get(f"{BASE}/rows", {"dataset": DATASET, "config": config, "split": split,
                                    "offset": offset, "length": 1})
    if not data.get("rows"):
        raise IntakeError("document_not_found",
                          f"no row at offset {offset} in {config}/{split} (num_rows_total={data.get('num_rows_total')})")
    return data["rows"][0]["row"], data.get("num_rows_total")


def download_pdf(src, max_bytes):
    """Stream the single PDF; refuse early if it is larger than max_bytes."""
    rate_retries = 0
    while True:
        try:
            resp = requests.get(src, stream=True, timeout=60)
        except requests.RequestException as exc:
            raise IntakeError("download_failed", f"could not download the PDF: {exc}")
        if resp.status_code == 429 and rate_retries < RATE_LIMIT_RETRIES:  # same bounded backoff as api_get
            wait = rate_limit_wait(resp, rate_retries)
            resp.close()
            time.sleep(wait)
            rate_retries += 1
            continue
        break
    with resp:
        if resp.status_code == 429:
            raise IntakeError("source_rate_limited", f"PDF link answered HTTP 429 after {rate_retries} retries")
        if resp.status_code != 200:
            raise IntakeError("download_failed", f"PDF link answered HTTP {resp.status_code}")
        declared = resp.headers.get("content-length")
        if declared and int(declared) > max_bytes:
            raise IntakeError("file_too_large", f"declared size {declared} bytes exceeds the limit of {max_bytes}")
        chunks, size = [], 0
        try:
            for chunk in resp.iter_content(65536):
                size += len(chunk)
                if size > max_bytes:
                    raise IntakeError("file_too_large", f"download exceeded the limit of {max_bytes} bytes")
                chunks.append(chunk)
        except requests.RequestException as exc:
            raise IntakeError("download_failed", f"download interrupted: {exc}")
    return b"".join(chunks)


def validate_pdf_bytes(data, max_bytes=DEFAULT_MAX_MB * 1024 * 1024):
    """File-level checks only (no text is read). Returns (metadata, warnings) or raises IntakeError."""
    if len(data) == 0:
        raise IntakeError("empty_file", "the file has 0 bytes")
    if len(data) > max_bytes:
        raise IntakeError("file_too_large", f"{len(data)} bytes exceeds the limit of {max_bytes}")
    if data[:1024].find(b"%PDF-") < 0:  # file type from its own header; the server sends generic content-types
        raise IntakeError("not_a_pdf", "no '%PDF-' header in the first 1024 bytes")
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as exc:
        raise IntakeError("corrupted_pdf", f"PDF could not be opened: {exc}")
    with doc:
        if doc.needs_pass or doc.is_encrypted:
            raise IntakeError("encrypted_pdf", "the PDF is encrypted/password protected")
        if doc.page_count < 1:
            raise IntakeError("corrupted_pdf", "the PDF opened but has no pages")
        try:
            doc.load_page(0)  # structure check only: confirms the page tree is usable
        except Exception as exc:
            raise IntakeError("corrupted_pdf", f"the first page could not be loaded: {exc}")
        warnings = []
        if getattr(doc, "is_repaired", False):
            warnings.append("PDF structure was damaged and repaired while opening")
        meta = {"page_count": doc.page_count, "pdf_format": doc.metadata.get("format"),
                "is_encrypted": False, "is_repaired": bool(getattr(doc, "is_repaired", False))}
    return meta, warnings


def make_document_id(config, split, offset):
    """Deterministic: the same dataset address always yields the same id (stable across runs)."""
    key = f"{DATASET}|{config}|{split}|{offset}"
    return "doc_" + hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]


def run_intake(config, split="train", offset=0, max_mb=DEFAULT_MAX_MB):
    max_bytes = int(max_mb * 1024 * 1024)
    document_id = make_document_id(config, split, offset)
    record = {
        "stage": "intake", "status": "rejected", "failure": None, "warnings": [],
        "document_id": document_id,
        "source": {"dataset": DATASET, "config": config, "split": split, "row_offset": offset,
                   "column": PDF_COLUMN, "file_name": None, "dataset_doc_id": None,
                   "access": "datasets-server /rows (remote; signed link not stored)"},
        "metadata": {}, "pdf_path": None, "dataset_columns_not_carried": [],
        "processed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    try:
        row, total = fetch_row(config, split, offset)
        record["source"]["file_name"] = row.get("file_name")
        record["source"]["dataset_doc_id"] = row.get("doc_id")
        record["metadata"]["dataset_num_rows_total"] = total
        record["metadata"]["dataset_declared_pages"] = row.get("pages")
        record["metadata"]["dataset_columns_carried"] = [c for c in KEEP_COLUMNS if c in row]
        record["dataset_columns_not_carried"] = [c for c in row if c not in KEEP_COLUMNS]
        if not isinstance(row.get(PDF_COLUMN), dict) or not row[PDF_COLUMN].get("src"):
            raise IntakeError("unsupported_input",
                              f"config '{config}' has no '{PDF_COLUMN}' file for this row (columns: {sorted(row)})")
        data = download_pdf(row[PDF_COLUMN]["src"], max_bytes)
        meta, warnings = validate_pdf_bytes(data, max_bytes)
        record["metadata"].update(meta)
        record["metadata"]["size_bytes"] = len(data)
        record["metadata"]["content_sha256"] = hashlib.sha256(data).hexdigest()
        record["warnings"] = warnings
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path = CACHE_DIR / f"{document_id}.pdf"
        path.write_bytes(data)
        record["pdf_path"] = str(path)
        record["status"] = "accepted"
    except IntakeError as err:
        record["failure"] = {"code": err.code, "message": err.message}
    return record


def main():
    parser = argparse.ArgumentParser(description="Stage 01 - Intake: fetch and validate PDFs from the Hugging Face dataset.")
    parser.add_argument("--config", required=True, help="dataset config(s), comma separated, e.g. invoice,purchase_order")
    parser.add_argument("--split", default="train", choices=SPLITS)
    parser.add_argument("--offset", type=int, default=0, help="row offset of the first document")
    parser.add_argument("--length", type=int, default=1, help="how many consecutive documents per config")
    parser.add_argument("--max-mb", type=float, default=DEFAULT_MAX_MB, help="reject PDFs larger than this")
    parser.add_argument("--out", help="also write the JSON result to this file")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    records = [run_intake(cfg.strip(), args.split, args.offset + i, args.max_mb)
               for cfg in args.config.split(",") for i in range(args.length)]
    text = json.dumps(records, indent=2, ensure_ascii=False)
    print(text)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    sys.exit(0 if all(r["status"] == "accepted" for r in records) else 1)


if __name__ == "__main__":
    main()
