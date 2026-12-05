"""Document Comparison 0.1 - command line.

Compares TWO finished Stage 07 Output files (07_output.json) under a DECLARED relationship and writes a JSON result plus a human-readable report. Nothing is sent anywhere; no PDF is opened;
no earlier stage is run. A comparison result is NOT an approval and NOT a compliance certification.

Relationship (exactly one; there is no `verified` option):
  --fixture-manifest <file.json>          trusted TEST-FIXTURE assumption for explicitly created synthetic documents (bound to the documents' SHA-256)
  --audit-manifest <file.json> --audit-set S01 --experimental
                                          an UNVERIFIED dataset candidate from the readiness audit, exercised in explicitly labelled experimental mode
  (none)                                  the relationship is unresolved: the engine refuses an authoritative comparison and says why

Run (from the project root, i.e. the folder that holds `comparison/`):
    python comparison/run_comparison.py --a <07_output.json> --b <07_output.json> --fixture-manifest <manifest.json> --out-json result.json --out-report report.md
    python comparison/run_comparison.py --a ... --b ... --audit-manifest "<audit>/manifests/SELECTED_SAMPLE_MANIFEST.json" --audit-set S01 --experimental --out-json r.json --out-report r.md
Options: --pair <pair_id> (default: derived from the two document types, only the five configured pairs) · --strict-units (no unit on either side -> NOT_COMPARABLE) · --check <result.json> (validate a result file)
Exit codes: 0 compared (whatever the category) · 1 refused / not run · 2 program error or an invalid result file.
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from comparison.engine import compare as CE  # noqa: E402
from comparison.pairing import pair_policy as PP  # noqa: E402
from comparison.reporting import report as RP  # noqa: E402
from comparison.validation import result_check as RC  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description="Document Comparison 0.1 (deterministic, rule-based; not an approval).")
    ap.add_argument("--a", help="first Stage 07 Output file (07_output.json)")
    ap.add_argument("--b", help="second Stage 07 Output file")
    ap.add_argument("--pair", help="configured pair id (default: derived from the document types)")
    ap.add_argument("--fixture-manifest", help="synthetic fixture manifest declaring the relationship (trusted test-fixture assumption)")
    ap.add_argument("--audit-manifest", help="readiness-audit SELECTED_SAMPLE_MANIFEST.json (read-only)")
    ap.add_argument("--audit-set", help="set id in the audit manifest, e.g. S01")
    ap.add_argument("--experimental", action="store_true", help="allow an UNVERIFIED dataset candidate pair to be compared (labelled experimental)")
    ap.add_argument("--strict-units", action="store_true", help="a quantity with no unit on either side is NOT_COMPARABLE")
    ap.add_argument("--out-json", help="write the machine-readable result here")
    ap.add_argument("--out-report", help="write the human-readable report (Markdown) here")
    ap.add_argument("--check", help="validate a finished comparison result file and exit")
    args = ap.parse_args(argv)
    try:
        if args.check:
            doc = json.loads(Path(args.check).read_text(encoding="utf-8-sig"))
            checks = RC.validate_result(doc)
            for c in checks:
                print("%-8s %-12s %s" % (c["check"], c["result"], c["detail"]))
            bad = [c for c in checks if c["result"] == "fail"]
            print("CHECK RESULT: %s (%d passed, %d failed, %d unavailable)" % ("FAIL" if bad else "PASS", sum(c["result"] == "pass" for c in checks), len(bad), sum(c["result"] == "unavailable" for c in checks)))
            return 2 if bad else 0
        if not (args.a and args.b):
            ap.error("--a and --b are required (or use --check)")
        if args.fixture_manifest and args.audit_manifest:
            ap.error("give ONE relationship: --fixture-manifest or --audit-manifest")
        if args.fixture_manifest:
            claim = PP.claim_from_fixture_manifest(args.fixture_manifest)
        elif args.audit_manifest:
            if not args.audit_set:
                ap.error("--audit-manifest needs --audit-set")
            claim = PP.claim_from_audit(args.audit_manifest, args.audit_set)
        else:
            claim = PP.claim_unresolved()
        result = CE.compare_files(args.a, args.b, claim=claim, pair_id=args.pair, experimental=args.experimental, strict_units=args.strict_units)
        problems = [c for c in RC.validate_result(result) if c["result"] == "fail"]
        if problems:
            print("INTERNAL ERROR: the engine produced an invalid result:", problems, file=sys.stderr)
            return 2
        if args.out_json:
            Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out_json).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        report = RP.render_markdown(result)
        if args.out_report:
            Path(args.out_report).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out_report).write_text(report, encoding="utf-8")
        else:
            sys.stdout.buffer.write(report.encode("utf-8", "replace"))
        oa = result["overall_assessment"]
        print("\nCOMPARISON %s | status=%s | category=%s | relationship=%s | id=%s" % ("REFUSED" if oa["status"] != "compared" else "DONE", oa["status"], oa["result_category"], result["relationship"]["mode"] if result.get("relationship") else None, result["comparison_id"]))
        return 0 if oa["status"] == "compared" else 1
    except (OSError, ValueError, KeyError) as err:
        print("PROGRAM ERROR: %s: %s" % (type(err).__name__, err), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
