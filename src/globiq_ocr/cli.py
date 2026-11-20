"""Command line: `extract` one file, or `evaluate` on a labelled dataset."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .dictionary import DOC_TYPES
from .pipeline import process_file


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="globiq_ocr")
    sub = ap.add_subparsers(dest="cmd", required=True)
    ex = sub.add_parser("extract", help="read one PNG/JPEG/PDF and write JSON")
    ex.add_argument("file", type=Path)
    ex.add_argument("--type", choices=sorted(DOC_TYPES), help="document type, if known")
    ex.add_argument("-o", "--output", type=Path, help="output JSON path (default: stdout)")
    ev = sub.add_parser("evaluate", help="build / run the evaluation dataset")
    ev.add_argument("--build", type=Path, help="generate the synthetic dataset into this directory")
    ev.add_argument("--data", type=Path, help="dataset directory (generated or your own labelled files)")
    ev.add_argument("--split", choices=["dev", "test", "all"], default="dev")
    ev.add_argument("--report", type=Path, default=Path("reports"))
    ev.add_argument("--accept-conf", type=float)
    ev.add_argument("--psm", type=int)
    ev.add_argument("--limit", type=int, help="process at most N documents")
    args = ap.parse_args(argv)

    if args.cmd == "extract":
        res = process_file(args.file, doctype=args.type)
        js = res.model_dump_json(indent=2)
        if args.output:
            args.output.write_text(js, encoding="utf-8")
        else:
            sys.stdout.write(js + "\n")
        return 0 if res.status != "rejected" else 2
    from .evaluation.run import run_cli
    return run_cli(args)


if __name__ == "__main__":
    raise SystemExit(main())
