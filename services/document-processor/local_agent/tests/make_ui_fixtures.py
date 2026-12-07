"""Regenerates the web tests' run fixtures from REAL local runs (the real seven-stage chain, Stage 08 engine and Stage 09 adapter). Nothing in them is hand-written.

    python local_agent/tests/make_ui_fixtures.py <output folder>

Each file is exactly what `GET /api/local/runs/<id>` returns: {run, comparison, advisory}. The run id and times differ on every regeneration; nothing else does.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
from acceptance import STUB_DIR, Harness  # noqa: E402


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    h = Harness()
    try:
        for name, args, kw in (("run-ip03", ("inv_base", "ps_short9", "invoice_packing_slip"), {}), ("run-ip01-matched", ("inv_base", "ps_base", "invoice_packing_slip"), {}),
                               ("run-refused-classifier", ("REFUSED_DEMO_D", "po_base", "grn_po"), {}), ("run-unresolved", ("grn_base", "po_base", "grn_po"), {"declare": False}),
                               ("run-unsupported-pair", ("cn_full", "po_base", None), {})):
            run_id, _state, _rd = h.sample_run(*args, **kw)
            (out / (name + ".json")).write_text(json.dumps(h.orch.run_view(run_id), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    finally:
        h.close()
    h = Harness(worker_script=STUB_DIR / "worker_fail_extraction.py")
    try:
        run_id, _state, _rd = h.sample_run("inv_base", "ps_short9", "invoice_packing_slip")
        (out / "run-failed-stage.json").write_text(json.dumps(h.orch.run_view(run_id), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    finally:
        h.close()
    print("wrote", sorted(p.name for p in out.glob("*.json")))


if __name__ == "__main__":
    main(sys.argv[1])
