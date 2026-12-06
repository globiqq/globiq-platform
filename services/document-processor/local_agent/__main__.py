"""Command line for the Local Document Agent.

    python -m local_agent serve [--port 8765]
    python -m local_agent run --first-sample inv_base --second-sample ps_short9 --declare-synthetic [--pair invoice_packing_slip] [--out-dir <existing or new folder>]
    python -m local_agent run --first-file a.pdf --second-file b.pdf --declare-synthetic
    python -m local_agent samples

Run it from `services/document-processor` (the folder that holds `local_agent/` and `ragab_nlp/`).
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

from . import settings
from . import samples as SAMPLES
from .orchestrator import Orchestrator, RunError
from .server import make_server
from .store import RunStore


def _cmd_serve(args):
    server = make_server(args.host, args.port)
    print("Local Document Agent listening on http://%s:%d  (loopback only; synthetic test documents only; Ctrl+C to stop)" % (args.host, args.port))
    print("Workspace (temporary, deleted at start and after 2 hours): %s" % server.RequestHandlerClass.agent.orchestrator.store.base)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def _cmd_samples(_args):
    cat = SAMPLES.public_catalogue(SAMPLES.load_catalogue())
    for d in cat["documents"]:
        print("%-28s %-16s %s" % (d["id"], d["intended_document_type"], d["sha256"][:16]))
    print()
    for s in cat["scenarios"]:
        print("%-52s %-24s %s + %s" % (s["case_id"], s["pair_id"], s["first"], s["second"]))
    return 0


def _cmd_run(args):
    store = RunStore(args.workspace)
    orch = Orchestrator(store)
    sources = {}
    for role in ("first", "second"):
        sample, path = getattr(args, role + "_sample"), getattr(args, role + "_file")
        if bool(sample) == bool(path):
            print("give exactly one of --%s-sample / --%s-file" % (role, role), file=sys.stderr)
            return 2
        if sample:
            sources[role] = {"kind": "sample", "id": sample}
        else:
            data = Path(path).read_bytes()
            sources[role] = {"kind": "upload", "id": store.stage_upload(data, Path(path).name)["upload_id"]}
    request = {"sources": sources, "pair_id": args.pair, "relationship": "declared_synthetic" if args.declare_synthetic else "unresolved",
               "synthetic_attestation": True if args.declare_synthetic else None, "strict_units": args.strict_units}
    try:
        run_id = orch.create_run(request)
    except RunError as err:
        print("REFUSED %s: %s" % (err.code, err.message), file=sys.stderr)
        return 1
    state = orch.execute(run_id)
    print("run %s: %s" % (run_id, state["state"]))
    for role in ("first", "second"):
        d = state["documents"][role]
        print("  %-6s %s %s  stages: %s" % (role, d["display_name"], d["sha256"][:12], " ".join("%s=%s" % (s["stage"], s["native_status"]) for s in d["processing"]["stages"])))
    print("  comparison: %s %s %s" % (state["comparison"]["state"], state["comparison"]["result_category"], state["comparison"]["refusal_codes"] or ""))
    print("  outcome: %s - %s" % (state["outcome"]["code"], state["outcome"]["message"]))
    if args.out_dir:
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        for name in ("report.json", "report.md"):
            shutil.copyfile(store.run_dir(run_id) / name, out / name)
        print("  report written to %s" % out)
    return 0 if state["comparison"]["state"] == "compared" else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="local_agent", description="Local Document Agent: two synthetic PDFs -> seven NLP stages -> Stage 08 comparison -> report.")
    sub = ap.add_subparsers(dest="command", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--host", default=settings.DEFAULT_HOST)
    s.add_argument("--port", type=int, default=settings.DEFAULT_PORT)
    s.set_defaults(fn=_cmd_serve)
    sub.add_parser("samples").set_defaults(fn=_cmd_samples)
    r = sub.add_parser("run")
    for role in ("first", "second"):
        r.add_argument("--%s-sample" % role)
        r.add_argument("--%s-file" % role)
    r.add_argument("--pair")
    r.add_argument("--declare-synthetic", action="store_true", help="declare that both files are synthetic test documents forming one test transaction (a test assumption, not verified)")
    r.add_argument("--strict-units", action="store_true")
    r.add_argument("--workspace", help="private workspace folder (default: <system temp>/globiq_local_agent)")
    r.add_argument("--out-dir", help="copy report.json and report.md here")
    r.set_defaults(fn=_cmd_run)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
