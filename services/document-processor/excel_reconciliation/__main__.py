"""Command line for the Excel reconciliation engine (run from services/document-processor).

    python -m excel_reconciliation generate-synthetic --out-dir excel_reconciliation/fixtures/synthetic
    python -m excel_reconciliation inspect --file excel_reconciliation/fixtures/synthetic/SYN-A_po_outstanding_details.xlsx
    python -m excel_reconciliation reconcile --a A.xlsx --b B.xlsx --mapping mapping.json --out-dir <folder>
    python -m excel_reconciliation demo --out-dir <folder>         the synthetic golden path with the bundled tester confirmations
"""
import argparse
import json
import sys
from pathlib import Path

from . import report as REPORT
from . import synthetic as SYN
from .intake import IntakeError
from .mapping import MappingError
from .pipeline import inspect_workbook, run_reconciliation

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "synthetic"


def _write_outputs(out_dir, result, snaps):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    built = REPORT.write_all(out, result)
    for k, s in snaps.items():
        (out / ("grid_%s.json" % k)).write_text(json.dumps(s, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return built


def _print_summary(result):
    h = result["summary"]["headline"]
    print("content digest  %s" % result["content_digest"])
    print("findings        %d  (quantity %d, monetary %d, missing/duplicate %d, returns/exceptions %d, unresolved %d)" % (
        h["total_discrepancies"], h["quantity_discrepancies"], h["monetary_discrepancies"], h["missing_or_duplicate_items"], h["returns_or_exceptions"], h["unresolved_cases"]))
    print("by category     %s" % json.dumps(result["summary"]["findings_by_category"]))
    print("items           %s" % json.dumps(result["summary"]["items"]))
    ev = result["evidence_self_check"]
    print("evidence check  %d/%d references verified against an independent re-parse" % (ev["verified"], ev["checked"]))
    fs = result["financial_summary"]
    print("financial       %s %s" % (fs["state"], fs.get("currency") or fs.get("reason")))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="excel_reconciliation")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate-synthetic")
    g.add_argument("--out-dir", default=str(FIXTURES))
    i = sub.add_parser("inspect")
    i.add_argument("--file", required=True)
    r = sub.add_parser("reconcile")
    r.add_argument("--a", required=True)
    r.add_argument("--b", required=True)
    r.add_argument("--mapping", required=True)
    r.add_argument("--out-dir", required=True)
    d = sub.add_parser("demo")
    d.add_argument("--out-dir", required=True)
    args = ap.parse_args(argv)
    try:
        if args.cmd == "generate-synthetic":
            man = SYN.write_fixtures(args.out_dir)
            print("wrote %s and %s to %s" % (man["workbook_a"]["file"], man["workbook_b"]["file"], args.out_dir))
            return 0
        if args.cmd == "inspect":
            p = Path(args.file)
            print(json.dumps(inspect_workbook(p.read_bytes(), p.name), indent=2, ensure_ascii=False, default=str))
            return 0
        if args.cmd == "demo":
            a, b = FIXTURES / "SYN-A_po_outstanding_details.xlsx", FIXTURES / "SYN-B_pending_received.xlsx"
            mapping = json.loads((FIXTURES / "golden_mapping.json").read_text(encoding="utf-8"))
        else:
            a, b = Path(args.a), Path(args.b)
            mapping = json.loads(Path(args.mapping).read_text(encoding="utf-8"))
        result, snaps = run_reconciliation({"a": a.read_bytes(), "b": b.read_bytes()}, {"a": a.name, "b": b.name}, mapping)
        _write_outputs(args.out_dir, result, snaps)
        _print_summary(result)
        print("outputs written to %s" % args.out_dir)
        return 0
    except (IntakeError, MappingError) as err:
        print("REFUSED %s: %s" % (err.code, err.message), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
