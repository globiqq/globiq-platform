"""Track B (Phase 1.1): evaluate the document-type classifier (ML primary by default; the rule baseline on request) on a small,
human-reviewed set of REAL text-based PDFs. Nothing is trained or tuned on it.

Nothing here tunes anything. The runner is deliberately strict: it refuses to produce numbers unless every file in the
manifest exists, matches its recorded SHA-256, carries a type label from the project registry (or `unknown_type`),
and names a human reviewer and review date. Read README.md in this folder for the protocol.

Run (from the project root):
    python ragab_nlp/evaluation/real_pdf_eval/run_real_pdf_eval.py --manifest ragab_nlp/evaluation/real_pdf_eval/manifest.csv
    python ragab_nlp/evaluation/real_pdf_eval/run_real_pdf_eval.py --check-only --manifest <file>     # validate only
    python ragab_nlp/evaluation/real_pdf_eval/run_real_pdf_eval.py --manifest <file> --type-method rules_baseline   # experimental baseline

A reviewed type that the classifier was never trained on (for example `packing_list`, `bill_of_lading`, `proforma_invoice`: they are NOT
mapped to the nearest trained class) counts as correct only if the answer is `unresolved`, exactly like `unknown_type`.

Manifest columns (CSV, UTF-8): file_name, sha256, true_type, reviewer, review_date, source, language, pages, notes.
PDFs are looked up in --pdf-dir (default: a `pdfs/` folder next to the manifest). PDFs are NOT part of the repository.
"""
import sys

sys.dont_write_bytecode = True

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "reading"))
sys.path.insert(0, str(ROOT / "understanding"))
import pipeline  # noqa: E402
import reading_stage  # noqa: E402

REQUIRED = ("file_name", "sha256", "true_type", "reviewer", "review_date")
UNKNOWN = "unknown_type"   # a real document whose type is not in the registry: the correct behaviour is `unresolved`


def registry_ids(config_dir=None):
    path = Path(config_dir or ROOT / "config") / "document_types.json"
    return {t["id"] for t in json.loads(path.read_text(encoding="utf-8"))["document_types"]}


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_manifest(manifest_path, pdf_dir, valid_types):
    """Returns (rows, problems). Any problem means the evaluation must not run."""
    problems = []
    with open(manifest_path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        return [], ["the manifest has no documents: nothing to evaluate (no real PDFs have been reviewed yet)"]
    seen = set()
    for n, r in enumerate(rows, start=2):
        where = f"line {n} ({r.get('file_name')!r})"
        for col in REQUIRED:
            if not (r.get(col) or "").strip():
                problems.append(f"{where}: empty required column '{col}'")
        name = (r.get("file_name") or "").strip()
        if name in seen:
            problems.append(f"{where}: duplicate file_name")
        seen.add(name)
        if (r.get("true_type") or "").strip() not in valid_types | {UNKNOWN}:
            problems.append(f"{where}: true_type {r.get('true_type')!r} is neither a registry id nor '{UNKNOWN}'")
        path = Path(pdf_dir) / name
        if not path.is_file():
            problems.append(f"{where}: file not found in {pdf_dir}")
        elif (r.get("sha256") or "").strip().lower() != sha256_file(path):
            problems.append(f"{where}: sha256 does not match the file (changed after review?)")
    return rows, problems


def known_types(cfg):
    """The types this classifier can name at all."""
    resolver = cfg["type_resolver"]
    if hasattr(resolver, "bundle"):
        return set(resolver.bundle["registry_classes"]) if "registry_classes" in resolver.bundle else set(resolver.bundle["classes"])
    return set(cfg["anchors"]["types"])


def evaluate(rows, pdf_dir, cfg):
    records = []
    known = known_types(cfg)
    for r in rows:
        path = Path(pdf_dir) / r["file_name"].strip()
        reading = reading_stage.read_document(reading_stage.local_pdf_record(path))
        truth = r["true_type"].strip()
        rec = {"file_name": r["file_name"].strip(), "true_type": truth, "reading_status": reading["status"]}
        text_pages = [p for p in reading.get("pages", []) if p["status"] == "text_readable"]
        if not text_pages:
            rec.update(answer="excluded_not_text_based", note="no text-readable page: out of scope for this evaluation (OCR path)")
        else:
            res = pipeline.understand(reading, cfg)
            tr = res["type_resolution"]
            answer = tr["detected_type"] or "unresolved"
            expected_unresolved = truth == UNKNOWN or truth not in known
            rec.update(answer=answer, top=[(c["type"], c["score"]) for c in tr["candidates"][:3]], method=tr["method"], reason=tr["reason"],
                       language_hint=res["language"]["hint"] if res.get("language") else None, pages=reading["page_count"],
                       expected_unresolved=expected_unresolved, type_not_in_trained_taxonomy=(truth != UNKNOWN and truth not in known))
            if tr.get("ml"):
                rec["ml"] = {k: tr["ml"].get(k) for k in ("model_version", "probability", "calibrated_probability", "margin", "confidence_status")}
            rec["correct"] = (answer == "unresolved") if expected_unresolved else (answer == truth)
        records.append(rec)
    return records


def summarise(records):
    scored = [r for r in records if r["answer"] != "excluded_not_text_based"]
    return {"documents_in_manifest": len(records), "excluded_not_text_based": len(records) - len(scored),
            "scored": len(scored), "correct": sum(1 for r in scored if r["correct"]),
            "wrong": sum(1 for r in scored if not r["correct"] and r["answer"] != "unresolved"),
            "unresolved_when_a_type_was_expected": sum(1 for r in scored if r["answer"] == "unresolved" and not r["expected_unresolved"]),
            "types_outside_the_trained_taxonomy": {"documents": sum(1 for r in scored if r["expected_unresolved"]),
                                                   "correctly_unresolved": sum(1 for r in scored if r["expected_unresolved"] and r["answer"] == "unresolved"),
                                                   "forced_into_a_known_class": sum(1 for r in scored if r["expected_unresolved"] and r["answer"] != "unresolved")},
            "per_true_type": {t: {"n": sum(1 for r in scored if r["true_type"] == t), "correct": sum(1 for r in scored if r["true_type"] == t and r["correct"])}
                              for t in sorted({r["true_type"] for r in scored})}}


def main():
    parser = argparse.ArgumentParser(description="Strict evaluation of the document-type classifier on human-reviewed real PDFs.")
    parser.add_argument("--type-method", default="ml", choices=("ml", "rules_baseline"))
    parser.add_argument("--models-dir", help="ML bundle folder (default: the primary bundle)")
    parser.add_argument("--manifest", default=str(HERE / "manifest.csv"))
    parser.add_argument("--pdf-dir")
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--out", default=str(ROOT / "evaluation" / "results" / "real_pdf_eval.json"))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    manifest = Path(args.manifest)
    pdf_dir = Path(args.pdf_dir) if args.pdf_dir else manifest.parent / "pdfs"
    rows, problems = load_manifest(manifest, pdf_dir, registry_ids())
    if problems:
        print("NOT RUN. The manifest does not meet the protocol:")
        for p in problems:
            print("  -", p)
        sys.exit(2)
    print(f"Manifest OK: {len(rows)} reviewed documents.")
    if args.check_only:
        return
    try:
        cfg = pipeline.load_config(type_method=args.type_method, models_dir=args.models_dir)
    except RuntimeError as err:
        sys.exit(f"ERROR: {err}")
    records = evaluate(rows, pdf_dir, cfg)
    summary = summarise(records)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps({"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                          "type_method": args.type_method, "nothing_tuned_on_this_set": True, "summary": summary, "records": records}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    for r in records:
        print(f"  {r['file_name']:<40} true={r['true_type']:<26} answer={r['answer']}")


if __name__ == "__main__":
    main()
