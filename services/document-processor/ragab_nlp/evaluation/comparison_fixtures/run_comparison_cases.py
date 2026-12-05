"""Run every comparison case (synthetic fixtures + experimental dataset candidates) and compare the engine's REAL result with the intended result of the case.

Inputs : evaluation/comparison_fixtures/manifests/<case>.json (synthetic fixtures; the 07_output.json files come from run_fixture_pipeline.py) and dataset_candidate_cases.json (the audit package,
         read only, experimental mode).
Outputs: evaluation/results/comparison/results/<case id>.json and .md, plus cases_summary.json and cases_summary.md. Existing files of a case are overwritten only with --force; nothing outside
         evaluation/results/comparison/ is written.

Run (from the project root):
    python evaluation/comparison_fixtures/run_comparison_cases.py
    python evaluation/comparison_fixtures/run_comparison_cases.py G01_grn_po_matched IP04_invoice_packing_partial_shipment
    python evaluation/comparison_fixtures/run_comparison_cases.py --stage-outputs <your stage folder> --out <your folder>
esults   # your own run
Exit code 0 only when every case that ran met its intended result; a case whose inputs are missing is reported as SKIPPED (never as passed).
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from comparison.engine import compare as CE  # noqa: E402
from comparison.pairing import pair_policy as PP  # noqa: E402
from comparison.reporting import report as RP  # noqa: E402
from comparison.validation import result_check as RC  # noqa: E402

STAGE_OUT = ROOT / "evaluation" / "results" / "comparison" / "stage_outputs"
RESULTS = ROOT / "evaluation" / "results" / "comparison" / "results"
AUDIT_MANIFEST_REL = "manifests/SELECTED_SAMPLE_MANIFEST.json"


def judge(expected, result):
    """-> list of human-readable differences between the intended and the real result (empty = met)."""
    if expected is None:
        return []
    diffs = []
    elig = result["eligibility"]["status"]
    if expected.get("eligibility") and elig != expected["eligibility"]:
        diffs.append("eligibility %s, intended %s (%s)" % (elig, expected["eligibility"], "; ".join(r["code"] for r in result["eligibility"]["reasons"]) or "no reasons"))
    codes = {r["code"] for r in result["eligibility"]["reasons"]}
    for c in expected.get("refusal_codes", []):
        if c not in codes:
            diffs.append("refusal code %s expected, got %s" % (c, sorted(codes) or "none"))
    cat = result["overall_assessment"]["result_category"]
    if "category" in expected and expected["category"] != cat:
        diffs.append("category %s, intended %s" % (cat, expected["category"]))
    if expected.get("not_category") and cat == expected["not_category"]:
        diffs.append("category must not be %s" % cat)
    got = {f["finding_id"]: f["outcome"] for f in result["findings"]}
    for fid, want in (expected.get("finding_outcomes") or {}).items():
        if got.get(fid) != want:
            diffs.append("finding %s: %s, intended %s" % (fid, got.get(fid, "absent"), want))
    return diffs


def run_one(cid, a, b, claim, pair_id, experimental, expected, out_dir, force):
    for p in (a, b):
        if not Path(p).exists():
            return {"case_id": cid, "status": "SKIPPED", "detail": "input missing: %s" % p}
    result = CE.compare_files(a, b, claim=claim, pair_id=pair_id, experimental=experimental)
    problems = [c for c in RC.validate_result(result) if c["result"] == "fail"]
    out_dir.mkdir(parents=True, exist_ok=True)
    jp, mp = out_dir / (cid + ".json"), out_dir / (cid + ".md")
    if (jp.exists() or mp.exists()) and not force:
        # identical re-run is fine; a different result is reported, never silently replaced
        if jp.exists() and json.loads(jp.read_text(encoding="utf-8")) != result:
            return {"case_id": cid, "status": "CONFLICT", "detail": "a different result already exists at %s (use --force to replace it)" % jp.name}
    jp.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    mp.write_text(RP.render_markdown(result), encoding="utf-8")
    diffs = judge(expected, result)
    oa = result["overall_assessment"]
    status = "INVALID_RESULT" if problems else ("UNJUDGED" if expected is None else ("MET" if not diffs else "NOT_MET"))
    return {"case_id": cid, "status": status, "eligibility": result["eligibility"]["status"], "category": oa["result_category"], "relationship": result["relationship"]["mode"],
            "counts": {k: v for k, v in oa["outcome_counts"].items() if v}, "differences": diffs, "invalid": problems, "comparison_id": result["comparison_id"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="*")
    ap.add_argument("--force", action="store_true", help="replace an existing, different result file")
    ap.add_argument("--stage-outputs", help="folder with <doc id>/07_output.json (default: evaluation/results/comparison/stage_outputs)")
    ap.add_argument("--out", help="folder for the results and the summary (default: evaluation/results/comparison/results)")
    args = ap.parse_args()
    stage_out = Path(args.stage_outputs) if args.stage_outputs else STAGE_OUT
    results_dir = Path(args.out) if args.out else RESULTS
    rows = []
    for mf in sorted((HERE / "manifests").glob("*.json")):
        if mf.name == "FIXTURE_INDEX.json":
            continue
        m = json.loads(mf.read_text(encoding="utf-8-sig"))
        if args.cases and m["case_id"] not in args.cases:
            continue
        docs = [d["doc_id"] for d in m["documents"]]
        claim = PP.claim_from_fixture_manifest(mf) if m["relationship"]["mode"] == "synthetic_fixture_assumed" else PP.claim_unresolved(m["relationship"].get("statement"))
        rows.append(dict(run_one(m["case_id"], stage_out / docs[0] / "07_output.json", stage_out / docs[1] / "07_output.json", claim, m["pair_id"], False, m["expected"], results_dir, args.force), kind="synthetic fixture"))
    ds = json.loads((HERE / "dataset_candidate_cases.json").read_text(encoding="utf-8-sig"))
    audit_root = ROOT.parent / ds["audit_root_relative_to_project_parent"]
    for c in ds["cases"]:
        if args.cases and c["case_id"] not in args.cases:
            continue
        mp = audit_root / AUDIT_MANIFEST_REL
        if not mp.exists():
            rows.append({"case_id": c["case_id"], "status": "SKIPPED", "detail": "audit package not found at %s" % audit_root, "kind": "dataset candidate (experimental)"})
            continue
        claim = PP.claim_from_audit(mp, c["audit_set"])
        rows.append(dict(run_one(c["case_id"], audit_root / c["a"], audit_root / c["b"], claim, c["pair_id"], True, c["expected"], results_dir, args.force), kind="dataset candidate (experimental)"))
    width = max((len(r["case_id"]) for r in rows), default=10)
    for r in rows:
        print("%-*s  %-14s %-9s %-30s %s" % (width, r["case_id"], r["status"], r.get("eligibility", "-"), r.get("category"), "; ".join(r.get("differences", [])) or r.get("detail", "")))
    tally = {}
    for r in rows:
        tally[r["status"]] = tally.get(r["status"], 0) + 1
    print("\nTALLY:", tally)
    (results_dir.parent / "cases_summary.json").write_text(json.dumps({"tally": tally, "cases": rows}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md = ["# Comparison cases - actual results versus intended results", "", "Written by `run_comparison_cases.py`. `MET` means the engine's real result equals the case's INTENDED result; it says nothing about real-world accuracy. `UNJUDGED` = no expectation was declared.", "",
          "| Case | Kind | Status | Eligibility | Category | Differences from the intended result |", "|---|---|---|---|---|---|"]
    md += ["| %s | %s | %s | %s | %s | %s |" % (r["case_id"], r["kind"], r["status"], r.get("eligibility", "-"), r.get("category"), "; ".join(r.get("differences", [])) or r.get("detail", "")) for r in rows]
    md += ["", "Tally: " + ", ".join("%s %d" % kv for kv in sorted(tally.items())), ""]
    (results_dir.parent / "cases_summary.md").write_text("\n".join(md), encoding="utf-8")
    bad = [r for r in rows if r["status"] in ("NOT_MET", "INVALID_RESULT", "CONFLICT")]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
