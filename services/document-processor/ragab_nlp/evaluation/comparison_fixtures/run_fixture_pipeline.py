"""Run the EXISTING, unchanged seven-stage walkthrough once per synthetic fixture PDF, each into its own NEW folder.

It only calls  evaluation/manual_review/run_seven_stage_walkthrough.py --pdf <pdf> --out <folder>  and records the real exit code, wall time and console output. No stage, rule, model or threshold
is touched; a document the classifier refuses stays refused. Existing result folders are never overwritten (delete one yourself to re-run it).

Run (from the project root):
    python evaluation/comparison_fixtures/run_fixture_pipeline.py                    # every fixture PDF (4 in parallel)
    python evaluation/comparison_fixtures/run_fixture_pipeline.py grn_base po_base   # only these document ids
    python evaluation/comparison_fixtures/run_fixture_pipeline.py --out <your folder> # your own run, nothing of the shipped results is touched
Output: evaluation/results/comparison/stage_outputs/<doc id>/  (01_...07_output.json, run_log.txt, run_result.json)
Environment: set GQ_TMP to a folder on a drive with free space (default: the system temp folder).
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import os
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNNER = ROOT / "evaluation" / "manual_review" / "run_seven_stage_walkthrough.py"
OUT = ROOT / "evaluation" / "results" / "comparison" / "stage_outputs"


def run_one(pdf, env, base):
    out = base / pdf.stem
    if out.exists() and any(out.iterdir()):
        return {"doc": pdf.stem, "skipped": "result folder already exists (never overwritten)"}
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    p = subprocess.run([sys.executable, str(RUNNER), "--pdf", str(pdf), "--out", str(out)], cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    rec = {"doc": pdf.stem, "exit_code": p.returncode, "seconds": round(time.time() - t0, 1)}
    (out / "run_log.txt").write_text("$ %s --pdf %s --out <this folder>\nexit code: %s\n\n--- stdout ---\n%s\n--- stderr ---\n%s\n" % (RUNNER.name, pdf.name, p.returncode, p.stdout, p.stderr), encoding="utf-8")
    (out / "run_result.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    return rec


def main():
    ap = argparse.ArgumentParser(description="Run the unchanged seven-stage walkthrough on the synthetic fixture PDFs.")
    ap.add_argument("docs", nargs="*", help="fixture document ids (default: all)")
    ap.add_argument("--out", help="output folder (default: evaluation/results/comparison/stage_outputs). Use your own folder for your own runs.")
    args = ap.parse_args()
    only = set(args.docs)
    base = Path(args.out) if args.out else OUT
    tmp = Path(os.environ.get("GQ_TMP") or tempfile.gettempdir())
    tmp.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", TEMP=str(tmp), TMP=str(tmp))
    pdfs = [p for p in sorted((HERE / "pdfs").glob("*.pdf")) if not only or p.stem in only]
    with ThreadPoolExecutor(max_workers=4) as ex:
        recs = list(ex.map(lambda p: run_one(p, env, base), pdfs))
    for r in recs:
        print(r, flush=True)
    base.mkdir(parents=True, exist_ok=True)
    summary = base / "pipeline_summary_last_invocation.json"
    summary.write_text(json.dumps(recs, indent=1), encoding="utf-8")
    bad = [r for r in recs if r.get("exit_code") not in (0, None)]
    print("\n%d document(s) run, %d skipped, %d with a non-zero runner exit code (a refused document legitimately exits non-zero)." % (sum("exit_code" in r for r in recs), sum("skipped" in r for r in recs), len(bad)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
