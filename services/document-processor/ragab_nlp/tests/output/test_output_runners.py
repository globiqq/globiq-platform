"""Stage 07 Output - the two manual-test runners themselves are tested: they must run, exit 0 and write their reports (they are what the owner runs by hand).

Run (from the project root):
    python -m pytest ragab_nlp/tests/output/test_output_runners.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "evaluation" / "manual_review"
DEMO = RUN / "demo_pdfs"
PY = sys.executable


def run(*args):
    p = subprocess.run([PY, *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT.parent))
    return p.returncode, p.stdout, p.stderr


@pytest.mark.parametrize("pdf,outcome", [("demo_B_purchase_order.pdf", "processed"), ("demo_D_safe_refusal.pdf", "not_processed")])
def test_seven_stage_walkthrough_passes_and_leaves_the_checklist_unticked(tmp_path, pdf, outcome):
    code, out, err = run(RUN / "run_seven_stage_walkthrough.py", "--pdf", DEMO / pdf, "--out", tmp_path / "w")
    assert code == 0, (out[-1500:], err[-800:])
    assert "SEVEN-STAGE RESULT" in out and "AUTOMATIC CHECKS: PASS" in out and "MANUAL VERIFICATION: NOT recorded" in out and "Implemented - Pending Manual MVP Acceptance" in out
    rep = json.loads((tmp_path / "w" / "seven_stage_report.json").read_text(encoding="utf-8"))
    assert [s["n"] for s in rep["stages"]] == [1, 2, 3, 4, 5, 6, 7] and all(s["result"] == "PASS" for s in rep["stages"])
    assert rep["processing_outcome"] == outcome and rep["manual_verification"].startswith("NOT recorded")
    md = (tmp_path / "w" / "seven_stage_report.md").read_text(encoding="utf-8")
    assert "- [ ]" in md and "- [x]" not in md.lower() and "Signed / dated by the project owner (not by the assistant)" in md
    assert (tmp_path / "w" / "07_output.json").is_file() and (tmp_path / "w" / "07_output_summary.md").is_file()


def test_seven_stage_walkthrough_reports_a_missing_pdf_as_exit_2(tmp_path):
    code, _, err = run(RUN / "run_seven_stage_walkthrough.py", "--pdf", tmp_path / "nope.pdf")
    assert code == 2 and "PDF not found" in err


def test_output_demo_runner_passes_every_scenario():
    code, out, err = run(RUN / "run_output_demo.py")
    assert code == 0, (out[-2500:], err[-800:])
    assert "scenarios PASS" in out and "FAIL" not in "\n".join(ln for ln in out.splitlines() if ln.strip().startswith(("PASS", "FAIL")) and ln.strip().startswith("FAIL"))
    first = [ln for ln in out.splitlines() if "STAGE 07 OUTPUT DEMO" in ln][0]
    n, m = first.split(":")[1].split("scenarios")[0].strip().split("/")
    assert n == m and int(n) >= 29


def test_output_demo_runner_lists_and_selects_one_scenario():
    code, out, _ = run(RUN / "run_output_demo.py", "--list")
    assert code == 0 and "OUT-T10" in out and "OUT-T29" in out
    code, out, _ = run(RUN / "run_output_demo.py", "--only", "OUT-T05")
    assert code == 0 and "OUT-T05" in out and "1/1 scenarios PASS" in out
    code, _, err = run(RUN / "run_output_demo.py", "--only", "OUT-T99")
    assert code == 2 and "no scenario matches" in err
