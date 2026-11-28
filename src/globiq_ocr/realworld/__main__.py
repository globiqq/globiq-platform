"""Command line for real-document evaluation.

    python -m globiq_ocr.realworld init DATASET --name NAME --version V
    python -m globiq_ocr.realworld add DATASET FILE --doc-type T --split dev|heldout --language en [--quality a,b] [--dpi 300]
    python -m globiq_ocr.realworld validate DATASET
    python -m globiq_ocr.realworld evaluate DATASET --split dev|heldout|all --run-id ID [--reuse-predictions RUN]
    python -m globiq_ocr.realworld compare A/evaluation.json B/evaluation.json [--labels v0.9 new] [-o OUT.md]
    python -m globiq_ocr.realworld selfcheck eval/ocr DEST --split dev [--seeds 1,2]   (SYNTHETIC tooling check)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import dataset as ds
from .ground_truth import validate_gt


def _validate(root: Path) -> int:
    m = ds.load_dataset(root)
    bad = 0
    for doc in m["documents"]:
        p = root / "ground_truth" / f"{doc['doc_id']}.json"
        if not p.exists():
            print(f"{doc['doc_id']}: no ground-truth file")
            bad += 1
            continue
        rep = validate_gt(json.loads(p.read_text(encoding="utf-8")), doc)
        state = "verified" if rep.verified else ("invalid" if rep.errors else "draft (not evaluated)")
        print(f"{doc['doc_id']} [{doc['split']}, {doc['doc_type']}]: {state}")
        for e in rep.errors:
            print(f"  ERROR   {e}")
        for w in rep.warnings:
            print(f"  warning {w}")
        bad += bool(rep.errors)
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m globiq_ocr.realworld")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("root", type=Path); p.add_argument("--name", required=True)
    p.add_argument("--version", required=True)
    p = sub.add_parser("add"); p.add_argument("root", type=Path); p.add_argument("file", type=Path)
    p.add_argument("--doc-type", required=True); p.add_argument("--split", required=True, choices=ds.SPLITS)
    p.add_argument("--language", required=True); p.add_argument("--quality", default="")
    p.add_argument("--dpi", type=int, default=300); p.add_argument("--max-side", type=int)
    p.add_argument("--doc-id"); p.add_argument("--note", default="")
    p = sub.add_parser("validate"); p.add_argument("root", type=Path)
    p = sub.add_parser("evaluate"); p.add_argument("root", type=Path)
    p.add_argument("--split", required=True, choices=ds.SPLITS + ("all",)); p.add_argument("--run-id", required=True)
    p.add_argument("--reuse-predictions")
    p.add_argument("--language-hint", action="store_true",
                   help="send the annotated document language to OCR (production requests carry none)")
    p = sub.add_parser("selfcheck", help="check the evaluator on SYNTHETIC documents (not real-world evidence)")
    p.add_argument("src", type=Path); p.add_argument("root", type=Path)
    p.add_argument("--split", default="dev"); p.add_argument("--seeds")
    p = sub.add_parser("compare"); p.add_argument("a", type=Path); p.add_argument("b", type=Path)
    p.add_argument("--labels", nargs=2, default=["baseline", "new"]); p.add_argument("-o", "--output", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "init":
        ds.init_dataset(a.root, a.name, a.version)
        print(f"dataset {a.name} {a.version} created in {a.root}")
    elif a.cmd == "add":
        doc = ds.add_document(a.root, a.file, doc_type=a.doc_type, split=a.split, language=a.language,
                              quality=[q for q in a.quality.split(",") if q], doc_id=a.doc_id, dpi=a.dpi,
                              max_side=a.max_side, note=a.note)
        print(f"added {doc['doc_id']} ({len(doc['pages'])} page(s)); annotate ground_truth/{doc['doc_id']}.json")
    elif a.cmd == "validate":
        return _validate(a.root)
    elif a.cmd == "evaluate":
        from .evaluate import evaluate
        out = evaluate(a.root, a.split, a.run_id, reuse_predictions=a.reuse_predictions,
                       language_hint=a.language_hint)
        s = out["summary"]
        print(f"run {a.run_id}: {s['documents']['scored']} documents scored, {len(s['documents']['skipped'])} skipped; "
              f"report: {a.root / 'runs' / a.run_id / 'results' / 'evaluation.md'}")
    elif a.cmd == "selfcheck":
        from .synthetic_check import run_selfcheck
        seeds = {int(x) for x in a.seeds.split(",")} if a.seeds else None
        out = run_selfcheck(a.src, a.root, split=a.split, select=(lambda m: m["seed"] in seeds) if seeds else None)
        x = out["agreement"]
        print(f"SYNTHETIC tooling check ({out['label']}): same reading {x['same_reading']}/{x['compared']}, "
              f"same decision {x['same_decision']}/{x['compared']}; see {a.root / 'selfcheck.md'}")
    elif a.cmd == "compare":
        from .compare import compare
        md = compare(json.loads(a.a.read_text(encoding="utf-8")), json.loads(a.b.read_text(encoding="utf-8")), *a.labels)
        if a.output:
            a.output.write_text(md, encoding="utf-8")
        else:
            print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
