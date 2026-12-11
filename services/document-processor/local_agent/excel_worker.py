"""Excel worker: runs the deterministic Excel reconciliation engine on the two workbooks of ONE run folder, in its own process.

    python -I excel_worker.py --mode inspect   --run-dir <run folder>
    python -I excel_worker.py --mode reconcile --run-dir <run folder>

The run folder is created by the orchestrator (generated name); this script reads only a/source.xlsx, b/source.xlsx, run.json and mapping_request.json inside it,
and writes inspection.json, or reconciliation.json + report.md + findings.csv + grid_a.json + grid_b.json, and worker_status.json. It never executes a formula or a macro and
never opens a network connection. Error messages never contain document content or a path.
"""
import argparse
import json
import os
import sys
from pathlib import Path

PROCESSOR_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROCESSOR_DIR))

from excel_reconciliation import report as REPORT  # noqa: E402
from excel_reconciliation.intake import IntakeError  # noqa: E402
from excel_reconciliation.mapping import MappingError  # noqa: E402
from excel_reconciliation.pipeline import inspect_workbook, run_reconciliation, vocabulary  # noqa: E402


def _write(path, obj):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("inspect", "reconcile"), required=True)
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args(argv)
    run_dir = Path(args.run_dir)
    state = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    names = {k: state["documents"][k]["display_name"] for k in ("a", "b")}
    status = {"mode": args.mode, "ok": False, "error": None, "documents": {}}
    try:
        blobs = {k: (run_dir / k / "source.xlsx").read_bytes() for k in ("a", "b")}
        if args.mode == "inspect":
            out = {"vocabulary": vocabulary()}
            for k in ("a", "b"):
                try:
                    out[k] = inspect_workbook(blobs[k], names[k])
                    status["documents"][k] = {"ok": True, "error": None}
                except IntakeError as err:
                    out[k] = None
                    status["documents"][k] = {"ok": False, "error": {"code": err.code, "message": err.message}}
            _write(run_dir / "inspection.json", out)
            status["ok"] = all(v["ok"] for v in status["documents"].values())
        else:
            request = json.loads((run_dir / "mapping_request.json").read_text(encoding="utf-8"))
            result, snaps = run_reconciliation(blobs, names, request)
            REPORT.write_all(run_dir, result)
            for k, s in snaps.items():
                _write(run_dir / ("grid_%s.json" % k), s)
            status["ok"] = True
            status["content_digest"] = result["content_digest"]
    except (IntakeError, MappingError) as err:
        status["error"] = {"code": err.code, "message": err.message}
    except Exception as err:                                  # noqa: BLE001 - reported honestly, without content
        status["error"] = {"code": "WORKER_ERROR", "message": "the Excel worker stopped unexpectedly (%s)" % type(err).__name__}
    _write(run_dir / "worker_status.json", status)
    return 0 if status["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
