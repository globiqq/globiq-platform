"""Renders the Phase 07 end-to-end test matrix (Markdown) from acceptance_results.json, so the document can never disagree with the recorded run.

    python local_agent/tests/render_matrix.py <evidence folder> <output .md>
"""
import json
import sys
from pathlib import Path


def cell(text):
    return str(text if text is not None else "-").replace("|", "\\|").replace("\n", " ")


def render(doc):
    sc, sweep = doc["scenarios"], doc.get("fixture_sweep")
    lines = ["# Phase 07 - end-to-end test matrix (generated)", "",
             "Generated from `evidence/acceptance_results.json` by `services/document-processor/local_agent/tests/render_matrix.py`. Every scenario runs the REAL local workflow: the real seven-stage chain per PDF in a subprocess, "
             "the real Stage 08 engine and the real Stage 09 advisory adapter. Two exceptions are stated in the Limitations column: stub scripts replace the comparison engine in S12 and the worker in two S14 cases, to prove how the "
             "orchestrator handles a bad engine or a crashing worker.", "",
             "| ID | Scenario | Required scenario | Assertions | Result |", "|---|---|---|---|---|"]
    for r in sc:
        ok = sum(a["passed"] for a in r["assertions"])
        lines.append("| %s | %s | %s | %d / %d | %s |" % (r["id"], cell(r["title"]), cell(r["requirement"]), ok, len(r["assertions"]), "PASS" if r["passed"] else "**FAIL**"))
    lines += ["", "S15 (UI loading, empty and error states) is covered by the frontend tests, see `FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md` and `FINAL_VALIDATION_REPORT.md`.", ""]
    for r in sc:
        lines += ["## %s - %s" % (r["id"], r["title"]), "", "- **Expected (written before the run):** %s" % r["expected"], "- **Result:** %s" % ("PASS" if r["passed"] else "FAIL")]
        if r["inputs"]:
            lines += ["- **Inputs** (label, role, document, SHA-256):"]
            for i in r["inputs"]:
                lines.append("  - %s, %s, `%s`, `%s`" % (i["label"], i["role"], i["document"], i["sha256"]))
        act = r["actual"]
        lines.append("- **Actual:** run `%s`, outcome `%s`, comparison `%s`, category `%s`, refusal codes %s, advisory `%s`" % (act.get("run_state"), act.get("outcome"), act.get("comparison_state"), act.get("result_category"), act.get("refusal_codes"), act.get("advisory")))
        for k, v in act.items():
            if k.startswith("after_tamper") or k == "second_run_category" or k in ("not JSON", "valid JSON, wrong structure", "exit code 2", "exit 0 but no file"):
                lines.append("  - %s: %s" % (k, v))
        lines += ["- **Assertions:**"]
        for a in r["assertions"]:
            lines.append("  - [%s] %s%s" % ("x" if a["passed"] else " ", a["assertion"], "" if a["passed"] or not a["detail"] else " (%s)" % a["detail"]))
        if r["evidence"]:
            lines.append("- **Evidence files:** " + ", ".join("[`%s`](%s)" % (e, e) for e in r["evidence"]))
        if r["limitations"]:
            lines.append("- **Limitations:** " + " ".join(r["limitations"]))
        lines.append("")
    if sweep is not None:
        ok = sum(x["as_expected"] for x in sweep)
        lines += ["## Fixture sweep - all bundled synthetic scenarios through the local workflow", "",
                  "Each case was run through the real local workflow and compared with the expectation the NLP engineer wrote in the case manifest BEFORE running the engine. **%d of %d behaved as declared.**" % (ok, len(sweep)), "",
                  "| case | pair | expected category | actual category | comparison | refusal codes | as expected |", "|---|---|---|---|---|---|---|"]
        for x in sweep:
            lines.append("| %s | %s | %s | %s | %s | %s | %s |" % (x["case_id"], cell(x["pair_id"]), cell(x["expected_category"]), cell(x["actual_category"]), x["comparison_state"], cell(", ".join(x["refusal_codes"])), "yes" if x["as_expected"] else "**NO**"))
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    ev = Path(sys.argv[1])
    doc = json.loads((ev / "acceptance_results.json").read_text(encoding="utf-8"))
    Path(sys.argv[2]).write_text(render(doc), encoding="utf-8")
    print("wrote", sys.argv[2])
