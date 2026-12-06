"""Reproducible report of one local run: `report.json` (machine) and `report.md` (human).

The report is a PURE function of the files already in the run folder (the two Stage 07 outputs, the comparison result, the advisory and the run state). Its `deterministic` block holds no clock, no
run id and no file location, so the same two PDFs and the same declaration give the same `content_digest` on every run (the test suite checks this). Nothing is recomputed from the PDFs.
"""
import hashlib
import json
from pathlib import Path

REPORT_SCHEMA = "local-agent-report/1"
ROLES = ("first", "second")
PAIR_LABEL = {"first": "First document", "second": "Second document"}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _read(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _strip_locations(comparison):
    """The comparison without file locations (`inputs.*.output_file` / `artifacts`), as comparison_id itself ignores them."""
    if comparison is None:
        return None
    body = json.loads(canonical(comparison))
    for side in (body.get("inputs") or {}).values():
        if isinstance(side, dict):
            side.pop("output_file", None)
            side.pop("artifacts", None)
    return body


def build_report(run_dir, state):
    run_dir = Path(run_dir)
    comparison = _strip_locations(_read(run_dir / "comparison.json"))
    advisory = _read(run_dir / "advisory.json")
    docs = {}
    for role in ROLES:
        d = state["documents"][role]
        o = d.get("output") or {}
        docs[role] = {"sha256": d["sha256"], "size_bytes": d["size_bytes"], "document_id": o.get("document_id"), "output_id": o.get("output_id"), "processing_outcome": o.get("processing_outcome"),
                      "document_type": o.get("document_type"), "type_status": o.get("type_status"), "classifier_score": o.get("classifier_score"), "classifier_threshold": o.get("classifier_threshold"),
                      "stages": [{"stage": s["stage"], "native_status": s["native_status"]} for s in d["processing"]["stages"]], "failed_stage": d["processing"]["failed_stage"],
                      "issue_codes": [i["code"] for i in o.get("issues") or []]}
    deterministic = {"documents": docs, "relationship_declared": state["request"]["relationship"], "comparison": comparison, "advisory": advisory}
    digest = hashlib.sha256(canonical(deterministic).encode("utf-8")).hexdigest()
    report = {"report_schema": REPORT_SCHEMA, "content_digest": digest, "authority": state["authority"], "deterministic": deterministic,
              "run": {"run_id": state["run_id"], "created_at": state["created_at"], "finished_at": state["finished_at"], "agent": state["agent"], "request": state["request"], "outcome": state["outcome"],
                      "documents": {r: {"display_name": state["documents"][r]["display_name"], "source_kind": state["documents"][r]["source_kind"], "sample_id": state["documents"][r]["sample_id"]} for r in ROLES},
                      "comparison_state": state["comparison"], "advisory_state": state["advisory"]},
              "limitations": state["limitations"],
              "reproducibility": "content_digest covers the `deterministic` block only (documents, comparison result without file locations, advisory). It contains no clock, run id or path."}
    return report


def _cell(text):
    return str(text if text is not None else "-").replace("|", "\\|").replace("\n", " ")


def render_markdown(report, comparison_markdown=None):
    run, det = report["run"], report["deterministic"]
    lines = ["# Local Document Agent run report", "",
             "> **LOCAL SYNTHETIC TEST RUN - machine advice only.** Not an approval, not a Backend record, not a Human Review decision, not production evidence. "
             "The relationship between the documents is a tester's declaration and is NOT independently verified.", "",
             "- Run: `%s`   started %s   finished %s" % (run["run_id"], run["created_at"], run["finished_at"]),
             "- Outcome: **%s** - %s" % ((run["outcome"] or {}).get("code"), (run["outcome"] or {}).get("message")),
             "- Relationship: %s   pair requested: %s   strict units: %s" % (run["request"]["relationship"], run["request"]["pair_id"] or "(derived from the document types)", run["request"]["strict_units"]),
             "- Report content digest (deterministic part): `%s`" % report["content_digest"], "", "## Documents", "",
             "| role | label | SHA-256 | type | classifier score / threshold | processing outcome | failed stage |", "|---|---|---|---|---|---|---|"]
    for role in ROLES:
        d, lab = det["documents"][role], run["documents"][role]
        lines.append("| %s | %s | `%s` | %s (%s) | %s / %s | %s | %s |" % (role, _cell(lab["display_name"]), d["sha256"], _cell(d["document_type"]), _cell(d["type_status"]), _cell(d["classifier_score"]),
                                                                          _cell(d["classifier_threshold"]), _cell(d["processing_outcome"]), _cell(d["failed_stage"])))
    lines += ["", "## Processing status per stage (native statuses, unmodified)", "", "| stage | first document | second document |", "|---|---|---|"]
    order = [s["stage"] for s in det["documents"]["first"]["stages"]] or [s["stage"] for s in det["documents"]["second"]["stages"]]
    for stage in order:
        cells = []
        for role in ROLES:
            m = {s["stage"]: s["native_status"] for s in det["documents"][role]["stages"]}
            cells.append(m.get(stage, "-"))
        lines.append("| %s | %s | %s |" % (stage, cells[0], cells[1]))
    for role in ROLES:
        issues = det["documents"][role]["issue_codes"]
        if issues:
            lines.append("")
            lines.append("Issues reported by Output for the %s document: %s" % (role, ", ".join(sorted(set(issues)))))
    lines += ["", "## Comparison (Stage 08)", "", "- State: **%s**   category: %s   comparison id: `%s`" % (run["comparison_state"]["state"], run["comparison_state"]["result_category"], run["comparison_state"]["comparison_id"])]
    if run["comparison_state"]["refusal_codes"]:
        lines.append("- Refused because: %s" % ", ".join(run["comparison_state"]["refusal_codes"]))
    comp = det["comparison"]
    if comp and comp.get("findings"):
        lines += ["", "| rule | item | outcome | first (raw / normalized) | second (raw / normalized) | evidence ids | reasons |", "|---|---|---|---|---|---|---|"]
        for f in comp["findings"]:
            a, b = f["sides"]["A"], f["sides"]["B"]
            lines.append("| %s | %s | %s | %s / %s | %s / %s | %s ; %s | %s |" % (f["rule_id"], _cell(f.get("item_key")), f["outcome"], _cell(a.get("raw_value")), _cell(a.get("normalized_value")), _cell(b.get("raw_value")),
                                                                                  _cell(b.get("normalized_value")), _cell(a.get("evidence_id")), _cell(b.get("evidence_id")), _cell(", ".join(f.get("reason_codes") or []))))
    if comparison_markdown:
        lines += ["", "### The Stage 08 report, unchanged", "", comparison_markdown.rstrip(), ""]
    lines += ["", "## Stage 09 advisory", "", "- State: %s" % run["advisory_state"]["state"]]
    for e in run["advisory_state"].get("errors") or []:
        lines.append("- advisory error %s: %s" % (e.get("code"), e.get("message")))
    lines += ["", "## Limitations", ""] + ["- " + t for t in report["limitations"]] + [""]
    return "\n".join(lines)


def write_reports(run_dir, state):
    run_dir = Path(run_dir)
    report = build_report(run_dir, state)
    comparison_md = None
    try:
        comparison_md = (run_dir / "comparison_report.md").read_text(encoding="utf-8")
    except OSError:
        pass
    tmp = run_dir / "report.json.tmp"
    tmp.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(run_dir / "report.json")
    (run_dir / "report.md").write_text(render_markdown(report, comparison_md), encoding="utf-8")
    return {"content_digest": report["content_digest"]}
