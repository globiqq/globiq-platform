"""Worker: ONE PDF through the existing seven NLP stages, in its own process.

    python -I worker.py --pdf <run folder>/first/source.pdf --out-dir <run folder>/first --max-pages 30

It is the same chain as `ragab_nlp/output/output_stage.py run_chain_pdf` (Intake -> Reading -> Understanding -> Extraction -> Interpretation -> Evidence -> Output), called stage by stage so that a
failure is attributed to the stage that raised it. No stage logic lives here: every stage function is imported from `ragab_nlp/` and called unchanged, no threshold or rule is touched, a missing ML
model is an error (never a rules fallback) and an unsuccessful run never gets a manufactured result.

Files written into --out-dir: 01_intake.json .. 06_evidence.json, 06_evidence_visual/ (the Stage 06 HTML report and annotated PDF copy), 07_output.json, 07_output_summary.md and worker_status.json.
The source PDF is only read (its SHA-256 is re-checked at the end). Document contents are never printed or logged; the only console line is the one-line status.
Exit codes: 0 the worker finished and wrote worker_status.json (whatever the processing outcome), 3 it could not even start (bad arguments / unreadable PDF).
"""
import sys

sys.dont_write_bytecode = True

import argparse
import hashlib
import json
import os
import traceback
from pathlib import Path

WORKER_VERSION = "local-agent-worker/1"
NLP_ROOT = Path(__file__).resolve().parents[1] / "ragab_nlp"
STAGES = ("intake", "reading", "understanding", "extraction", "interpretation", "evidence", "output")
FILE_FOR = {"intake": "01_intake.json", "reading": "02_reading.json", "understanding": "03_understanding.json", "extraction": "04_extraction.json",
            "interpretation": "05_interpretation.json", "evidence": "06_evidence.json", "output": "07_output.json"}


def _dump(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _scrub(text, out_dir):
    """Error text may contain a local path; keep only what helps a developer, bounded."""
    text = str(text).replace(str(out_dir), "<run>").replace(str(NLP_ROOT), "<nlp>")
    return text[:300]


def main(argv=None):
    ap = argparse.ArgumentParser(description="One PDF through the existing seven NLP stages (local, synthetic test documents only).")
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--max-pages", type=int, default=30)
    ap.add_argument("--max-bytes", type=int, default=10 * 1024 * 1024)
    args = ap.parse_args(argv)
    pdf, out_dir = Path(args.pdf).resolve(), Path(args.out_dir).resolve()
    try:
        data = pdf.read_bytes()
    except OSError as err:
        print(json.dumps({"worker": WORKER_VERSION, "started": False, "error": type(err).__name__}))
        return 3
    out_dir.mkdir(parents=True, exist_ok=True)
    digest = _sha(data)
    status = {"worker": WORKER_VERSION, "document_sha256": digest, "size_bytes": len(data), "stages": [{"stage": s, "ran": False, "native_status": "not_run", "error": None} for s in STAGES],
              "failed_stage": None, "error": None, "output_file": None, "local_limits": {"max_pages": args.max_pages, "max_bytes": args.max_bytes}}
    by = {s["stage"]: s for s in status["stages"]}

    for sub in ("intake", "reading", "understanding", "extraction", "interpretation", "evidence", "output"):
        sys.path.insert(0, str(NLP_ROOT / sub))
    current = None
    try:
        import evidence_render as RN
        import evidence_stage as EV
        import extraction_stage
        import intake_stage
        import interpretation_stage
        import output_stage as O
        import pipeline
        import reading_stage

        # ---- Stage 01 Intake (the existing file checks; the page cap is a LOCAL bound applied on top, never a change to Intake)
        current = "intake"
        base = {"stage": "intake (local validation only; NOT a dataset fetch)", "document_id": "doc_" + digest[:12], "file_name": "source.pdf", "size_bytes": len(data), "content_sha256": digest}
        try:
            meta, warnings = intake_stage.validate_pdf_bytes(data, args.max_bytes)
            if meta["page_count"] > args.max_pages:
                raise intake_stage.IntakeError("too_many_pages", "%d pages exceeds the local limit of %d pages" % (meta["page_count"], args.max_pages))
            intake = dict(base, status="accepted", failure=None, page_count=meta["page_count"], pdf_format=meta["pdf_format"], is_encrypted=meta["is_encrypted"], is_repaired=meta["is_repaired"], warnings=warnings)
        except intake_stage.IntakeError as err:
            intake = dict(base, status="rejected", failure={"code": err.code, "message": err.message})
        by["intake"].update(ran=True, native_status=intake["status"])
        _dump(out_dir / FILE_FOR["intake"], intake)

        if intake["status"] == "accepted":
            # ---- Stages 02-06 (each existing stage function, unchanged)
            current = "reading"
            reading = reading_stage.read_document(reading_stage.local_pdf_record(pdf))
            by["reading"].update(ran=True, native_status=reading.get("status"))
            _dump(out_dir / FILE_FOR["reading"], reading)

            current = "understanding"
            config = pipeline.load_config()          # RuntimeError when the ML model is missing: no rules fallback
            und = pipeline.understand(reading, config, None)
            by["understanding"].update(ran=True, native_status=und.get("status"))
            _dump(out_dir / FILE_FOR["understanding"], und)

            current = "extraction"
            ext = extraction_stage.extract(reading, und, extraction_stage.load_rules())
            by["extraction"].update(ran=True, native_status=ext.get("status"))
            _dump(out_dir / FILE_FOR["extraction"], ext)

            current = "interpretation"
            interp = interpretation_stage.interpret(ext, interpretation_stage.load_rules())
            by["interpretation"].update(ran=True, native_status=interp.get("status"))
            _dump(out_dir / FILE_FOR["interpretation"], interp)

            current = "evidence"
            ev = EV.build_evidence(interp, reading, ext, pdf_path=pdf, rules=EV.load_rules())
            by["evidence"].update(ran=True, native_status=ev.get("status"))
            _dump(out_dir / FILE_FOR["evidence"], ev)
            arts = []
            try:
                info = RN.write_report_files(ev, reading, pdf, out_dir / "06_evidence_visual")     # the existing Stage 06 report + annotated PDF copy; nothing is recreated here
                arts.append({"kind": "evidence_report_html", "path": info["html"]})
                if (info.get("annotated_pdf") or {}).get("written"):
                    arts.append({"kind": "evidence_annotated_pdf", "path": info["annotated_pdf"]["written"]})
            except Exception as err:                 # noqa: BLE001 - a report that cannot be drawn is reported, never fabricated
                by["evidence"]["error"] = {"type": type(err).__name__, "message": _scrub(err, out_dir), "scope": "report_files"}
                arts = []

            current = "output"
            out = O.build_output(reading, und, ext, interp, ev, intake=intake, pdf_path=pdf, artifacts=arts, artifact_base=out_dir)
        else:
            current = "output"
            out = O.build_output(None, intake=intake)       # Output reports the failure honestly; nothing downstream ran
        _dump(out_dir / FILE_FOR["output"], out)
        import output_summary
        (out_dir / "07_output_summary.md").write_text(output_summary.render_summary(out), encoding="utf-8")
        by["output"].update(ran=True, native_status=out["output_status"]["processing_outcome"])
        status["output_file"] = FILE_FOR["output"]
    except BaseException as err:                     # noqa: BLE001 - the worker must always leave an honest status file
        status["failed_stage"] = current
        status["error"] = {"type": type(err).__name__, "message": _scrub(err, out_dir)}
        if current in by:
            by[current].update(ran=True, native_status="error", error=status["error"])
        if os.environ.get("GLOBIQ_LOCAL_AGENT_DEBUG"):
            traceback.print_exc()
    status["source_unchanged"] = _sha(pdf.read_bytes()) == digest
    _dump(out_dir / "worker_status.json", status)
    print(json.dumps({"worker": WORKER_VERSION, "document_sha256": digest, "failed_stage": status["failed_stage"], "output_file": status["output_file"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
