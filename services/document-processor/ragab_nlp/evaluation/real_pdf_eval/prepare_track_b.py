"""Track B, step 1: prepare an evaluation workspace from a folder of REAL PDFs collected by a person.

For every PDF in --pdf-dir it:
  * checks the text layer with Reading (text_readable pages); a file without one is EXCLUDED (OCR path, out of scope)
  * computes its SHA-256 and EXCLUDES files already used for development: any PDF whose hash equals a PDF in the
    Intake folder of this machine (every dataset document fetched so far), in --exclude-dir folders, or listed in
    --exclude-hashes (one hash per line)
  * assigns an evaluation id TB-0001, TB-0002, ... (stable: an existing manifest keeps its ids)
  * writes manifest.csv (true_type, reviewer and review_date EMPTY: a person fills them) and one annotation skeleton per
    document in annotations/<eval_id>.json with EMPTY expectations (review_status "draft").

It never fills a type, a party, a region or a label: ground truth must come from a human reviewer who has NOT looked at
the pipeline output. It never copies or moves the PDFs and writes nothing into ragab_nlp/.

Run (from the project root):
    python ragab_nlp/evaluation/real_pdf_eval/prepare_track_b.py --pdf-dir track_b_workspace/pdfs --workspace track_b_workspace
"""
import sys

sys.dont_write_bytecode = True

import argparse
import csv
import hashlib
import json
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "reading"))
import reading_stage  # noqa: E402

INTAKE_DIR = Path(tempfile.gettempdir()) / "ragab_nlp_intake"
COLUMNS = ["eval_id", "file_name", "sha256", "true_type", "reviewer", "review_date", "source", "language", "pages", "set", "notes"]


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def known_hashes(exclude_dirs=(), hash_file=None, include_intake=True):
    hashes = {}
    dirs = ([INTAKE_DIR] if include_intake and INTAKE_DIR.is_dir() else []) + [Path(d) for d in exclude_dirs]
    for d in dirs:
        for f in Path(d).glob("*.pdf"):
            hashes[sha256_file(f)] = f"used for development: {f}"
    if hash_file:
        for line in Path(hash_file).read_text(encoding="utf-8").splitlines():
            if line.strip():
                hashes[line.strip().lower()] = f"listed in {hash_file}"
    return hashes


def text_layer(path):
    reading = reading_stage.read_document(reading_stage.local_pdf_record(path))
    statuses = [p["status"] for p in reading.get("pages", [])]
    return reading["status"], statuses


def skeleton(eval_id, name, digest):
    return {"eval_id": eval_id, "file_name": name, "sha256": digest, "set": "holdout",
            "review_status": "draft", "reviewer": "", "review_date": "",
            "document_type": {"true_type": "", "evidence": ""},
            "parties": [], "regions": [], "labels": [], "labels_complete": False,
            "ambiguity_notes": "", "source": "", "notes": "Fill from the PDF only, BEFORE looking at any pipeline output. "
                                                           "See annotation_template.json for every field."}


def prepare(pdf_dir, workspace, exclude_dirs=(), hash_file=None, include_intake=True):
    workspace = Path(workspace)
    (workspace / "annotations").mkdir(parents=True, exist_ok=True)
    manifest = workspace / "manifest.csv"
    existing = {}
    if manifest.is_file():
        with open(manifest, encoding="utf-8", newline="") as fh:
            existing = {r["file_name"]: r for r in csv.DictReader(fh)}
    used = known_hashes(exclude_dirs, hash_file, include_intake)
    next_id = 1 + max([int(r["eval_id"].split("-")[1]) for r in existing.values() if r.get("eval_id", "").startswith("TB-")] or [0])
    rows, report = [], []
    for pdf in sorted(Path(pdf_dir).glob("*.pdf")):
        digest = sha256_file(pdf)
        if digest in used:
            report.append((pdf.name, "EXCLUDED", used[digest]))
            continue
        status, pages = text_layer(pdf)
        if "text_readable" not in pages:
            report.append((pdf.name, "EXCLUDED", f"no text-readable page (Reading {status}, pages {pages}): OCR path, out of scope"))
            continue
        row = existing.get(pdf.name)
        if row and row.get("sha256") and row["sha256"] != digest:
            report.append((pdf.name, "WARNING", "the file changed since it entered the manifest: re-review it; kept with its old hash"))
            rows.append(row)
            continue
        if not row:
            row = {c: "" for c in COLUMNS}
            row.update(eval_id=f"TB-{next_id:04d}", file_name=pdf.name, sha256=digest, pages=str(len(pages)), set="holdout")
            next_id += 1
        rows.append(row)
        ann = workspace / "annotations" / f"{row['eval_id']}.json"
        if not ann.exists():
            ann.write_text(json.dumps(skeleton(row["eval_id"], pdf.name, digest), indent=1, ensure_ascii=False), encoding="utf-8")
        flag = "" if "likely_scanned" not in pages and "image_only" not in pages else " (some pages need OCR: only text pages are evaluated)"
        report.append((pdf.name, "INCLUDED", f"{row['eval_id']}, {len(pages)} page(s){flag}"))
    with open(manifest, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return rows, report


def main():
    parser = argparse.ArgumentParser(description="Track B: check, hash and register real PDFs; write a manifest and empty annotation skeletons.")
    parser.add_argument("--pdf-dir", required=True)
    parser.add_argument("--workspace", required=True, help="folder for manifest.csv and annotations/ (keep it outside ragab_nlp/)")
    parser.add_argument("--exclude-dir", action="append", default=[], help="folder of PDFs used for development (repeatable)")
    parser.add_argument("--exclude-hashes", help="text file with one SHA-256 per line of documents that must not be used")
    parser.add_argument("--no-intake-check", action="store_true", help="do not compare with the Intake folder of this machine")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rows, report = prepare(args.pdf_dir, args.workspace, args.exclude_dir, args.exclude_hashes, not args.no_intake_check)
    for name, verdict, why in report:
        print(f"{verdict:<9} {name}: {why}")
    print(f"\nmanifest: {Path(args.workspace) / 'manifest.csv'} ({len(rows)} documents)")
    print("Next: a reviewer fills true_type, reviewer, review_date in the manifest and the annotation files "
          "(review_status 'reviewed') WITHOUT looking at the pipeline output. Then run run_track_b.py.")


if __name__ == "__main__":
    main()
