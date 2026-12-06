"""Command line.

  run       answer every request in an outgoing/ folder into an incoming/ folder (handoff 0.1 transport)
  ocr       answer one request.json
  evaluate  build / run the OCR evaluation and write the reports
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import Thresholds
from .handoff import process_request, run_folder


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="globiq_ocr")
    sub = ap.add_subparsers(dest="cmd", required=True)
    rn = sub.add_parser("run", help="answer all requests in OUTGOING into INCOMING")
    rn.add_argument("--outgoing", type=Path, required=True)
    rn.add_argument("--incoming", type=Path, required=True)
    rn.add_argument("--document", help="only this document_id")
    rn.add_argument("--trace", action="store_true", help="also write ocr_trace.json: the OCR pass of every block (no text)")
    oc = sub.add_parser("ocr", help="answer one request.json")
    oc.add_argument("--request", type=Path, required=True)
    oc.add_argument("--images-root", type=Path, required=True, help="folder the request's image_file paths start from")
    oc.add_argument("-o", "--output", type=Path, help="response.json path (default: stdout)")
    ev = sub.add_parser("evaluate", help="OCR evaluation against ground truth")
    ev.add_argument("--build", type=Path, help="generate the synthetic dataset into this folder")
    ev.add_argument("--seeds", help="with --build --split holdout: comma-separated seeds (default 11,12,13)")
    ev.add_argument("--data", type=Path, help="dataset folder")
    ev.add_argument("--split", choices=["dev", "validation", "test", "holdout", "all"], default="dev",
                    help="validation = dev (layout families 1-3, used for tuning); test = held out")
    ev.add_argument("--source", choices=["synthetic", "real"], default="synthetic",
                    help="manifest 'source' to evaluate; synthetic and real documents are never mixed")
    ev.add_argument("--format", choices=["table", "json"], default="table",
                    help="terminal output: report tables (default) or the previous one-line JSON summary")
    ev.add_argument("--no-charts", action="store_true", help="do not draw charts (they need matplotlib)")
    ev.add_argument("--report", type=Path, default=Path("reports"))
    ev.add_argument("--accept-conf", type=float)
    ev.add_argument("--limit", type=int)
    ev.add_argument("--rescore", action="store_true", help="score the saved responses again without re-running OCR")
    ev.add_argument("--psm", type=int, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        results = run_folder(args.outgoing, args.incoming, args.document, trace=args.trace)
        for doc, status in results.items():
            print(f"{doc}: {status}")
        return 0 if results and all(v == "VALID" for v in results.values()) else 1
    if args.cmd == "ocr":
        request = json.loads(args.request.read_text(encoding="utf-8"))
        try:
            response = process_request(request, args.images_root)
        except ValueError as e:
            print(f"REJECTED: {e}", file=sys.stderr)
            return 2
        js = json.dumps(response, indent=1, ensure_ascii=False)
        if args.output:
            args.output.write_text(js, encoding="utf-8")
        else:
            sys.stdout.write(js + "\n")
        return 0
    from .evaluation.run import run_cli
    return run_cli(args)


if __name__ == "__main__":
    raise SystemExit(main())
