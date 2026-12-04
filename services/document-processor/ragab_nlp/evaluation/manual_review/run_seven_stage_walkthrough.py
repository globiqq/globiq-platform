"""SEVEN-STAGE WALKTHROUGH: ONE PDF through Intake -> Reading -> Understanding (ML) -> Extraction -> Interpretation -> Evidence -> Output, with a combined report.

For a graduation-discussion demonstration and for manual verification. The SAME PDF is used for all seven stages (default: demo_pdfs/demo_B_purchase_order.pdf, a copy of a SYNTHETIC dataset
document). Stages 1-6 are the existing six-stage walkthrough functions, reused UNCHANGED (run_six_stage_walkthrough.py is imported, not edited); Stage 7 is new. Every stage prints what it
produced, writes its own file, evaluates REAL checks on that output (nothing is hard-coded to pass) and runs at least one NEGATIVE scenario live. The original PDF and the six earlier
stage files are never modified by Stage 7 (the runner proves it with hashes). Stage 7 only lists the Stage 06 HTML report and annotated PDF; it renders nothing itself.

Run (from the project root):
    python ragab_nlp/evaluation/manual_review/run_seven_stage_walkthrough.py
    python ragab_nlp/evaluation/manual_review/run_seven_stage_walkthrough.py --pdf ragab_nlp/evaluation/manual_review/demo_pdfs/demo_D_safe_refusal.pdf     # safe ML refusal path
    python ragab_nlp/evaluation/manual_review/run_seven_stage_walkthrough.py --stage 7                                                                        # show only stage 7 (all are still run and written)
Output: evaluation/results/seven_stage_walkthrough/<pdf name>/ (01_... to 06_... files, 07_output.json, 07_output_summary.md, seven_stage_report.html / .md / .json).
The exit code is 0 only if every automatic check passes. The manual-verification checklist in the report is deliberately left UNTICKED: it is for you to complete.
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import hashlib
import html
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "output"))
import output_stage as O  # noqa: E402
import output_summary as OS  # noqa: E402
import run_six_stage_walkthrough as SIX  # noqa: E402

SIX.TITLES[7] = "Output"
EV, I = SIX.EV, SIX.I
OUT_BASE = ROOT / "evaluation" / "results" / "seven_stage_walkthrough"
RULES = O.load_rules()
rel, sha, dump = SIX.rel, SIX.sha, SIX.dump
STAGE_FILES = ("01_intake.json", "02_reading.json", "03_understanding.json", "04_extraction.json", "05_interpretation.json", "06_evidence.json")


def cands(out):
    return O._all_candidates(out["header_fields"], out["item_tables"])


def keys_anywhere(obj):
    found = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            found.add(k)
            found |= keys_anywhere(v)
    elif isinstance(obj, list):
        for v in obj:
            found |= keys_anywhere(v)
    return found


def stage7(r, pdf):
    s = SIX.Stage(7)
    s.what = ("Assembles ONE canonical JSON document (out-0.1, internal provisional) from the six earlier results - read-only, nothing recomputed or changed - plus a readable summary generated from that JSON and "
              "links to the existing Stage 06 report files. It runs its own cross-stage checks. Processing outcome only: NOT approval, NOT a comparison, NO human review.")
    s.command = f"python ragab_nlp\\output\\output_stage.py --pdf {rel(pdf)} --report-dir <folder> --out <folder>\\07_output.json --summary-out <folder>\\07_output_summary.md --summary"
    out_dir = r["out"]
    before = {f: sha(out_dir / f) for f in STAGE_FILES}
    pdf_before = sha(pdf)
    intake = json.loads((out_dir / "01_intake.json").read_text(encoding="utf-8"))
    arts = [{"kind": "evidence_report_html", "path": out_dir / "06_evidence_visual" / "evidence_report.html"}]
    annotated = out_dir / "06_evidence_visual" / f"{pdf.stem}_evidence_annotated.pdf"
    if annotated.is_file():
        arts.append({"kind": "evidence_annotated_pdf", "path": annotated})
    arts = [a for a in arts if Path(a["path"]).is_file()]
    out = O.build_output(r["reading"], r["und"], r["ext"], r["interp"], r["ev"], intake=intake, pdf_path=pdf, artifacts=arts, artifact_base=out_dir)
    text = OS.render_summary(out)
    dump(out_dir / "07_output.json", out)
    (out_dir / "07_output_summary.md").write_text(text, encoding="utf-8")
    s.files += [("Output JSON (the canonical result)", out_dir / "07_output.json"), ("Output summary (generated from the JSON)", out_dir / "07_output_summary.md")]
    for a in out["artifacts"]:
        s.files.append((f"Stage 06 artifact, LINKED not re-rendered ({a['kind']})", out_dir / a["file"]))
    st, cl, att = out["output_status"], out["classification"], out["attention"]
    s.lines += [f"outcome       : {st['processing_outcome']}   ({st['reason'][:100]})", f"source binding: {st['source_binding']}   human_review: {st['human_review']}",
                f"document      : {out['document']['document_id']}   type {cl['document_type']}   status {cl['type_status']}   model {cl['model_version']}   uncalibrated score {(cl['score'] or {}).get('value')}",
                f"digest        : {out['source_identity']['source_digest']['value']}", f"output_id     : {out['output_id']}   (a content identity; application_supplied {out['application_supplied']})",
                f"native stages : {st['stage_statuses']}",
                f"candidates    : {att['candidates']} (header {att['header_candidates']}, item cells {att['item_cells']} in {att['item_rows']} rows)   evidence {att['by_evidence_status']}   needing attention {len(att['needs_attention'])}"]
    if cands(out):
        s.lines.append("candidates (evidence id  field / cell  raw -> interpreted  value status  evidence status  where):")
        for c in cands(out):
            label = c["target"]["path"].replace("header/", "").replace("item/", "")
            s.lines.append(f"   {c['evidence_id']}  {SIX.short(label, 36):<38}{(repr(SIX.short(c['raw_value'], 20)) if c['raw_value'] is not None else '(none)'):<24}-> {SIX.short(OS.shown(c), 18):<20}{c['value_status']['interpretation_status']:<15}{c['evidence']['evidence_status']:<28}{OS.where(c)}")
    for e in out["errors"]:
        s.lines.append(f"issue [{e['severity']}] {e['code']}: {SIX.short(e['detail'], 90)}")
    s.lines.append("processed = processing finished; it never means approved, commercially correct or human-reviewed.")
    evidenced = r["ev"]["status"] == "evidenced"
    # ---- real checks, written independently of the assembler
    s.ck("the Output document validates against out-0.1.schema.json", O.validate_schema(out) == [], str(O.validate_schema(out))[:90])
    s.ck("no OUT-V1..V10 consistency check failed", not [c for c in out["consistency_checks"] if c["result"] == "fail"], str({c["check"]: c["result"] for c in out["consistency_checks"] if c["result"] != "pass"}))
    s.ck("processing outcome fits the earlier stages (evidenced -> processed; refusal -> not_processed)", st["processing_outcome"] == ("processed" if evidenced else "not_processed"), st["processing_outcome"])
    s.ck("the six native stage statuses are copied unchanged",
         list(st["stage_statuses"].values()) == ["accepted", r["reading"]["status"], r["und"]["status"], r["ext"]["status"], r["interp"]["status"], r["ev"]["status"]], str(list(st["stage_statuses"].values())))
    s.ck("document id and SHA-256 equal Stage 1, Stage 2 and Stage 6", out["document"]["document_id"] == intake["document_id"] == r["reading"]["document_id"] == r["ev"]["document_id"]
         and out["source_identity"]["source_digest"]["value"] == intake["content_sha256"] == r["reading"]["intake_content_sha256"] == r["ev"]["source_identity"]["source_digest"]["value"] == r["sha"])
    s.ck("application_document_version is null and the three application slots are null (nothing generated)", out["source_identity"]["application_document_version"] is None and all(v is None for v in out["application_supplied"].values()))
    s.ck("classification equals Stage 3 (type, model, threshold, uncalibrated score)", cl["method"] == r["und"]["type_resolution"]["method"] and cl["model_version"] == r["und"]["type_resolution"]["ml"]["model_version"]
         and cl["score"]["value"] == r["und"]["type_resolution"]["ml"]["probability"] and cl["score"]["calibrated"] is False and cl["document_type"] == r["und"]["type_resolution"].get("detected_type"))
    s.ck("no key means approval, match, finding, comparison, eligibility or success; human_review is null", O.forbidden_key_paths(out, RULES) == [] and not keys_anywhere(out) & set(RULES["forbidden_keys"]) and st["human_review"] is None)
    again = O.build_output(r["reading"], r["und"], r["ext"], r["interp"], r["ev"], intake=intake, pdf_path=pdf, artifacts=arts, artifact_base=out_dir)
    s.ck("deterministic: a second assembly is identical, and no timestamp key exists", json.dumps(again, sort_keys=True) == json.dumps(out, sort_keys=True) and not {"processed_at", "generated_at", "timestamp"} & keys_anywhere(out))
    s.ck("07_output.json on disk is the same document; the summary file equals the view generated from it",
         json.loads((out_dir / "07_output.json").read_text(encoding="utf-8")) == out and (out_dir / "07_output_summary.md").read_text(encoding="utf-8") == OS.render_summary(out))
    s.ck("every count in the summary equals the JSON", f"candidates delivered: {att['candidates']} (header {att['header_candidates']}, item cells {att['item_cells']} in {att['item_rows']} row(s))" in text and f"`{out['output_id']}`" in text)
    if evidenced:
        recs = r["ev"]["records"]
        by_id = {c["evidence_id"]: c for c in cands(out)}
        s.ck("every Evidence record appears once, with Evidence's id and status", [c["evidence_id"] for c in cands(out)] == [q["evidence_id"] for q in recs] and all(by_id[q["evidence_id"]]["evidence"]["evidence_status"] == q["evidence_status"] for q in recs),
             f"{len(by_id)}/{len(recs)}")
        s.ck("evidence status counts equal Stage 6's summary", att["by_evidence_status"] == r["ev"]["summary"]["evidence_status"], str(att["by_evidence_status"]))
        s.ck("every raw value and extraction state equals Stage 4/6", all((by_id[q["evidence_id"]]["raw_value"], by_id[q["evidence_id"]]["extraction_state"]) == (q["candidate"]["raw_value"], q["candidate"]["extraction_state"]) for q in recs))
        s.ck("every interpreted value, type, unit and status equals Stage 5/6", all((by_id[q["evidence_id"]]["interpreted"]["value"], by_id[q["evidence_id"]]["interpreted"]["type"], by_id[q["evidence_id"]]["interpreted"]["unit"],
                                                                                 by_id[q["evidence_id"]]["interpreted"]["status"]) == (q["candidate"]["interpreted_value"], q["candidate"]["interpreted_type"], q["candidate"]["unit"], q["candidate"]["interpretation_status"]) for q in recs))
        s.ck("every evidence id resolves with the document's own digest (Stage 6 resolve())", all(EV.resolve(r["ev"], q["evidence_id"], expected_source_digest=r["sha"], expected_document_id=out["document"]["document_id"])["status"] == "resolved" for q in recs))
        s.ck("every candidate keeps its references, checks and provenance exactly as Stage 6 gave them", all(
            [(x["reference_id"], x["reference_status"], x["as_given"], x["checks"]) for x in by_id[q["evidence_id"]]["evidence"]["references"]] == [(x["reference_id"], x["reference_status"], x["as_given"], x["checks"]) for x in q["references"]]
            and by_id[q["evidence_id"]]["provenance"] == q["provenance"] for q in recs))
        s.ck("ambiguous values stay ambiguous (no interpreted value, flagged for attention)", all(c["interpreted"]["value"] is None and c["evidence_id"] in {n["evidence_id"] for n in att["needs_attention"]} for c in cands(out) if c["value_status"]["interpretation_status"] == "ambiguous"))
        s.ck("missing values are not zero (not_present: raw and interpreted null)", all(c["raw_value"] is None and c["interpreted"]["value"] is None for c in cands(out) if c["extraction_state"] == "not_present"))
        s.ck("the Stage 06 artifacts are listed, exist and their SHA-256 equals the file's", bool(out["artifacts"]) and all(a["exists"] and sha(out_dir / a["file"]) == a["sha256"] for a in out["artifacts"]), str([a["kind"] for a in out["artifacts"]]))
        s.ck("every candidate states block-level precision at most", all(c["evidence"]["location_precision"] in ("block", "none") for c in cands(out)))
    else:
        s.ck("a refused document has zero candidates, zero Evidence records and no unmapped list", att["candidates"] == 0 and r["ev"]["records"] == [] and out["header_fields"] == [] and out["item_tables"] == [] and out["not_covered"]["unmapped_candidates"] == [])
        s.ck("the refusal is reported (TYPE_UNRESOLVED) and the uncalibrated guess is shown as a guess", "TYPE_UNRESOLVED" in [e["code"] for e in out["errors"]] and cl["document_type"] is None and cl["score"]["value"] < cl["score"]["threshold"])
    s.ck("the original PDF is byte-identical after Output", sha(pdf) == pdf_before == r["sha"])
    s.ck("the six earlier stage files are byte-identical after Output wrote its files", {f: sha(out_dir / f) for f in STAGE_FILES} == before)
    s.ck("Output wrote no PDF and no HTML of its own", sorted(p.name for p in out_dir.glob("07_*")) == ["07_output.json", "07_output_summary.md"])
    # ---- negative scenarios (live)
    other = SIX.DEFAULT_PDF if pdf.name != SIX.DEFAULT_PDF.name else HERE / "demo_pdfs" / "demo_A1_invoice.pdf"
    mm = O.build_output(copy.deepcopy(r["reading"]), copy.deepcopy(r["und"]), copy.deepcopy(r["ext"]), copy.deepcopy(r["interp"]), copy.deepcopy(r["ev"]), intake=intake, pdf_path=other)
    s.neg(f"NEGATIVE a different PDF offered ({other.name}): rejected_inputs, SOURCE_DIGEST_MISMATCH, candidates withheld, both digests shown",
          mm["output_status"]["processing_outcome"] == "rejected_inputs" and "SOURCE_DIGEST_MISMATCH" in [e["code"] for e in mm["errors"]] and mm["attention"]["candidates"] == 0
          and mm["source_identity"]["source_digest"]["value"] == r["sha"] and mm["source_identity"]["output_file_check"]["computed_sha256"] == sha(other), mm["output_status"]["processing_outcome"])
    edited = copy.deepcopy(out)
    if edited["header_fields"]:
        edited["header_fields"][0]["raw_value"] = "edited after the fact"
    else:
        edited["output_status"]["processing_outcome"] = "processed"
    chk = {c["check"]: c["result"] for c in O.validate_output(edited, RULES)}
    s.neg("NEGATIVE an Output edited after it was produced fails the independent check (content identity, or outcome vs candidates)", "fail" in chk.values(), str(chk))
    inj = copy.deepcopy(out)
    inj["output_status"]["approved"] = True
    s.neg("NEGATIVE an injected 'approved' key is found by the vocabulary scan", O.forbidden_key_paths(inj, RULES) != [], str(O.forbidden_key_paths(inj, RULES)))
    d = SIX.refusal_chain()
    refused = O.build_output(copy.deepcopy(d["reading"]), copy.deepcopy(d["und"]), copy.deepcopy(d["ext"]), copy.deepcopy(d["interp"]), copy.deepcopy(d["ev"]), pdf_path=SIX.REFUSAL_PDF)
    s.neg("NEGATIVE the unresolved demo D: not_processed, zero candidates, no rules fallback", refused["output_status"]["processing_outcome"] == "not_processed" and refused["attention"]["candidates"] == 0 and refused["classification"]["method"] == "ml_tfidf_logreg",
          f"{refused['output_status']['processing_outcome']}")
    tmp = Path(tempfile.mkdtemp(prefix="seven_stage_")) / "fake.pdf"
    tmp.write_text("this is not a pdf", encoding="utf-8")
    fake = O.run_chain_pdf(tmp)["output"]
    s.neg("NEGATIVE a text file named fake.pdf: failed at Intake (INTAKE_REJECTED), nothing downstream", fake["output_status"]["processing_outcome"] == "failed" and "INTAKE_REJECTED" in [e["code"] for e in fake["errors"]] and fake["attention"]["candidates"] == 0, fake["output_status"]["processing_outcome"])
    ev_other = SIX.run_chain(HERE / "demo_pdfs" / "demo_A1_invoice.pdf", Path(tempfile.mkdtemp(prefix="seven_stage_")))
    if pdf.name != "demo_A1_invoice.pdf" and evidenced:
        mixed = O.build_output(copy.deepcopy(r["reading"]), copy.deepcopy(r["und"]), copy.deepcopy(r["ext"]), copy.deepcopy(ev_other["interp"]), copy.deepcopy(r["ev"]))
        s.neg("NEGATIVE stage results of two documents mixed: rejected_inputs, nothing delivered", mixed["output_status"]["processing_outcome"] == "rejected_inputs" and mixed["attention"]["candidates"] == 0 and "INPUTS_DIFFERENT_DOCUMENTS" in [e["code"] for e in mixed["errors"]])
    ext_bad = copy.deepcopy(r["ev"])
    if ext_bad["records"]:
        ext_bad["records"][0]["candidate"]["raw_value"] = "TAMPERED"
        broken = O.build_output(r["reading"], r["und"], r["ext"], r["interp"], ext_bad)
        s.neg("NEGATIVE a value that differs between Evidence and Extraction: OUT-V3 fails, outcome failed, candidates withheld", broken["output_status"]["processing_outcome"] == "failed"
              and [c for c in broken["consistency_checks"] if c["check"] == "OUT-V3"][0]["result"] == "fail" and broken["attention"]["candidates"] == 0)
    s.inspect = ["Open 07_output_summary.md first: outcome, document, classification (the score is UNCALIBRATED), Attention list, then every candidate with raw value, interpreted value, value status and evidence status. '?' marks anything not confirmed.",
                 "Open 07_output.json: find 'output_status' (outcome, source binding, native stage statuses, human_review null), then one candidate under header_fields and compare it with the same field in 04_extraction.json, 05_interpretation.json and 06_evidence.json: raw_value, interpreted.value and evidence_id are the same.",
                 "Find the ambiguous currency (demo B): interpreted.status 'ambiguous', evidence_status 'location_verified' - two different things, kept apart.",
                 "Open the linked 06_evidence_visual/evidence_report.html and the annotated PDF: Output only LISTS them (artifacts, with SHA-256); it drew nothing itself.",
                 "Search 07_output.json for the words approved, match, finding, comparison, success: none appears as a key. 'processed' is not 'approved'."]
    r["output"], r["output_text"] = out, text
    return s


def stage7_rejected(r):
    """Intake rejected the file: the walkthrough stops after Stage 1, but Output still reports the failure honestly."""
    s = SIX.Stage(7)
    s.what = "Reports the outcome of a file that Intake rejected: failed, nothing read, no candidate."
    s.command = "python ragab_nlp\\output\\output_stage.py --pdf <file> --summary"
    intake = {"stage": "intake (local validation only)", "status": "rejected", "failure": {"code": r["intake_error"][0], "message": r["intake_error"][1]}, "document_id": "doc_" + r["sha"][:12], "file_name": r["pdf"].name,
              "size_bytes": len(r["data"]), "content_sha256": r["sha"]}
    out = O.build_output(None, intake=intake)
    dump(r["out"] / "07_output.json", out)
    (r["out"] / "07_output_summary.md").write_text(OS.render_summary(out), encoding="utf-8")
    s.files += [("Output JSON", r["out"] / "07_output.json"), ("Output summary", r["out"] / "07_output_summary.md")]
    s.lines.append(f"outcome {out['output_status']['processing_outcome']}: {out['output_status']['reason']}")
    s.ck("outcome is failed with INTAKE_REJECTED and zero candidates", out["output_status"]["processing_outcome"] == "failed" and "INTAKE_REJECTED" in [e["code"] for e in out["errors"]] and out["attention"]["candidates"] == 0)
    s.ck("schema valid, no check failed", O.validate_schema(out) == [] and not [c for c in out["consistency_checks"] if c["result"] == "fail"])
    r["output"], r["output_text"] = out, OS.render_summary(out)
    return s


def write_reports(stages, r, started):
    out = r["out"]
    total = sum(len(s.checks) + len(s.negatives) for s in stages)
    ok_n = sum(c[1] for s in stages for c in s.checks + s.negatives)
    overall = all(s.passed() for s in stages)
    data = {"generated_at": started, "pdf": rel(r["pdf"]), "sha256": r["sha"], "overall_automatic_checks": "PASS" if overall else "FAIL", "checks_passed": ok_n, "checks_total": total,
            "manual_verification": "NOT recorded - for the project owner to complete", "model": SIX.MODEL, "threshold": SIX.THRESHOLD, "output_id": r["output"]["output_id"], "processing_outcome": r["output"]["output_status"]["processing_outcome"],
            "stages": [{"n": s.n, "title": s.title, "what": s.what, "command": s.command, "result": "PASS" if s.passed() else "FAIL", "output": s.lines, "checks": [list(c) for c in s.checks],
                        "negative_scenarios": [list(c) for c in s.negatives], "files": [[a, rel(b)] for a, b in s.files], "inspect": s.inspect} for s in stages]}
    dump(out / "seven_stage_report.json", data)
    items = [f"Stage {s.n} {s.title}: I ran the command, opened the files, and the result matches what the report describes." for s in stages] + [
        "The same PDF was used throughout and its SHA-256 is identical in stages 1, 2, 6 and 7.", "In 07_output_summary.md I found the ambiguous value(s) marked '?' and they are NOT shown as confirmed.",
        "For one field I compared raw value, interpreted value and evidence id between 04, 05, 06 and 07: they are the same.", "I understand 'processed' is not 'approved' and location_verified is location support only.",
        "I understand Output makes no comparison, no finding and no approval, and is not the Backend contract."]
    md = [f"# Seven-stage walkthrough report - {rel(r['pdf'])}", "", f"Generated {started} (this report only). Same PDF for all seven stages. SHA-256 `{r['sha']}`. Synthetic data; no accuracy claim.", "",
          f"**Automatic checks: {'PASS' if overall else 'FAIL'} ({ok_n}/{total})**. **Manual verification: NOT recorded** - tick the checklist below yourself after running and inspecting.",
          f"**Stage 07 status: Implemented - Pending Manual MVP Acceptance.** Stage 06 remains pending the owner's manual acceptance.", "",
          "| Stage | Automatic result | Checks | Negative scenarios |", "|---|---|---|---|"]
    md += [f"| {s.n} {s.title} | {'PASS' if s.passed() else 'FAIL'} | {sum(c[1] for c in s.checks)}/{len(s.checks)} | {sum(c[1] for c in s.negatives)}/{len(s.negatives)} |" for s in stages]
    for s in stages:
        md += ["", f"## Stage {s.n} - {s.title}  [{'PASS' if s.passed() else 'FAIL'}]", "", f"**What it does:** {s.what}", "", f"**Run this stage alone:** `{s.command}`", "", "```"] + s.lines + ["```", "", "Checks:", ""]
        md += [f"- {'PASS' if ok else 'FAIL'} - {n}" + (f" ({d})" if d else "") for n, ok, d in s.checks] + ["", "Negative scenarios:", ""] + [f"- {'PASS' if ok else 'FAIL'} - {n}" + (f" ({d})" if d else "") for n, ok, d in s.negatives]
        md += ["", "Files:", ""] + [f"- {a}: `{rel(b)}`" for a, b in s.files] + ["", "What to inspect:", ""] + [f"- {x}" for x in s.inspect]
    md += ["", "## Manual verification checklist (deliberately UNTICKED)", ""] + [f"- [ ] {i}" for i in items] + ["", "Signed / dated by the project owner (not by the assistant): ______________________"]
    (out / "seven_stage_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    esc = html.escape
    body = [f"<h1>Seven-stage walkthrough - {esc(rel(r['pdf']))}</h1><p>Generated {esc(started)} (this report only). Same PDF for all seven stages. SHA-256 <code>{r['sha']}</code>. Synthetic data; no accuracy claim.</p>",
            f"<p class=\"{'ok' if overall else 'bad'}\"><b>Automatic checks: {'PASS' if overall else 'FAIL'} ({ok_n}/{total})</b> &nbsp; <b>Manual verification: NOT recorded</b> - tick the checklist at the end yourself. <b>Stage 07: Implemented - Pending Manual MVP Acceptance.</b></p>",
            "<table><tr><th>Stage</th><th>Result</th><th>Checks</th><th>Negative scenarios</th></tr>" + "".join(
                f"<tr><td><a href='#s{s.n}'>{s.n} {esc(s.title)}</a></td><td class=\"{'ok' if s.passed() else 'bad'}\">{'PASS' if s.passed() else 'FAIL'}</td><td>{sum(c[1] for c in s.checks)}/{len(s.checks)}</td><td>{sum(c[1] for c in s.negatives)}/{len(s.negatives)}</td></tr>" for s in stages) + "</table>"]
    for s in stages:
        files = "".join(f"<li>{esc(a)}: <a href='{esc(str(Path(b).resolve().relative_to(out.resolve())).replace(chr(92), '/'))}'>{esc(Path(b).name)}</a></li>" for a, b in s.files)
        chk = "".join(f"<tr><td class=\"{'ok' if ok else 'bad'}\">{'PASS' if ok else 'FAIL'}</td><td>{esc(n)}</td><td>{esc(d)}</td></tr>" for n, ok, d in s.checks)
        neg = "".join(f"<tr><td class=\"{'ok' if ok else 'bad'}\">{'PASS' if ok else 'FAIL'}</td><td>{esc(n)}</td><td>{esc(d)}</td></tr>" for n, ok, d in s.negatives)
        body.append(f"<h2 id='s{s.n}'>Stage {s.n} - {esc(s.title)} <span class=\"{'ok' if s.passed() else 'bad'}\">[{'PASS' if s.passed() else 'FAIL'}]</span></h2><p><b>What it does:</b> {esc(s.what)}</p><p><b>Run alone:</b> <code>{esc(s.command)}</code></p>"
                    f"<pre>{esc(chr(10).join(s.lines))}</pre><h4>Checks</h4><table>{chk}</table><h4>Negative scenarios</h4><table>{neg}</table><h4>Files</h4><ul>{files}</ul><h4>What to inspect</h4><ul>{''.join(f'<li>{esc(x)}</li>' for x in s.inspect)}</ul>")
    body.append("<h2>Manual verification checklist (deliberately unticked)</h2>" + "".join(f"<p><input type='checkbox'> {esc(i)}</p>" for i in items) + "<p>Signed / dated by the project owner (not by the assistant): ______________________</p>")
    css = "body{font-family:Segoe UI,Arial,sans-serif;margin:20px;max-width:1150px;color:#222}table{border-collapse:collapse;font-size:13px;margin:6px 0}td,th{border:1px solid #bbb;padding:3px 7px;vertical-align:top}pre{background:#f4f4f4;padding:8px;overflow:auto;font-size:12px}.ok{color:#0b7a33;font-weight:bold}.bad{color:#c0392b;font-weight:bold}code{background:#eee;padding:1px 4px}"
    (out / "seven_stage_report.html").write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>Seven-stage walkthrough</title><style>{css}</style></head><body>{''.join(body)}</body></html>", encoding="utf-8")
    return overall, ok_n, total


def main():
    ap = argparse.ArgumentParser(description="Seven-stage walkthrough: one PDF, all stages, one combined report.")
    ap.add_argument("--pdf", default=str(SIX.DEFAULT_PDF), help="the PDF to walk through (default demo_B_purchase_order.pdf)")
    ap.add_argument("--out", help="output folder (default evaluation/results/seven_stage_walkthrough/<pdf name>)")
    ap.add_argument("--stage", type=int, choices=range(1, 8), help="print only this stage (all seven are still run and written)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    pdf = Path(args.pdf)
    if not pdf.is_file():
        print(f"ERROR: PDF not found: {pdf}", file=sys.stderr)
        sys.exit(2)
    out = Path(args.out) if args.out else OUT_BASE / pdf.stem
    out.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        r = SIX.run_chain(pdf, out)
    except RuntimeError as err:
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(2)
    if r["intake_error"]:
        stages = [SIX.stage1(r), stage7_rejected(r)]
        for s in stages:
            SIX.print_stage(s)
        print(f"\nThe walkthrough stops after Intake: it rejected the file ({r['intake_error'][0]}). Output reports it as failed; stages 2-6 are not run.")
        sys.exit(1)
    stages = [SIX.stage1(r), SIX.stage2(r), SIX.stage3(r), SIX.stage4(r), SIX.stage5(r), SIX.stage6(r)]
    stages.append(stage7(r, pdf))
    for s in stages:
        if args.stage in (None, s.n):
            SIX.print_stage(s)
    overall, ok_n, total = write_reports(stages, r, started)
    print("\n" + "=" * 118)
    print(f"SEVEN-STAGE RESULT for {rel(pdf)}  (SHA-256 {r['sha'][:16]}...)")
    for s in stages:
        print(f"  Stage {s.n} {s.title:<42}{'PASS' if s.passed() else 'FAIL'}   checks {sum(c[1] for c in s.checks)}/{len(s.checks)}   negative scenarios {sum(c[1] for c in s.negatives)}/{len(s.negatives)}")
    print(f"  AUTOMATIC CHECKS: {'PASS' if overall else 'FAIL'} ({ok_n}/{total})   model {SIX.MODEL}, threshold {SIX.THRESHOLD}   Output: {r['output']['output_status']['processing_outcome']}   {r['output']['output_id']}")
    print("  MANUAL VERIFICATION: NOT recorded. These are the assistant's automatic checks on synthetic data; the checklist in the report is yours to tick.")
    print("  Stage 07 status: Implemented - Pending Manual MVP Acceptance (Stage 06 is also still pending the owner's manual acceptance).")
    print(f"  combined report : {out / 'seven_stage_report.html'}\n                    {out / 'seven_stage_report.md'}\n  all files       : {out}")
    sys.exit(0 if overall else 1)


if __name__ == "__main__":
    main()
