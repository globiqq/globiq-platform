"""Writes the web app's Excel test fixtures from a REAL local run (real server, real engine, real synthetic .xlsx files). Nothing is hand-written.

    python local_agent/tests/make_xl_ui_fixtures.py        (from services/document-processor)

Output: apps/web/tests/excel/fixtures/*.json
"""
import http.client
import json
import shutil
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from local_agent import orchestrator as ORC  # noqa: E402
from local_agent import server as SERVER  # noqa: E402
from local_agent import settings  # noqa: E402
from local_agent import store as STORE  # noqa: E402

OUT = settings.REPO_ROOT / "apps" / "web" / "tests" / "excel" / "fixtures"
FIX = settings.EXCEL_FIXTURES_DIR


def main():
    base = Path(tempfile.mkdtemp(prefix="la_xl_fix_"))
    httpd = SERVER.make_server("127.0.0.1", 0, ORC.Orchestrator(STORE.RunStore(base)))
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    def req(method, path, body=None, ctype=None):
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
        h = {"Host": "127.0.0.1:%d" % port}
        if ctype:
            h["Content-Type"] = ctype
        if isinstance(body, (dict, list)):
            body, h["Content-Type"] = json.dumps(body).encode(), "application/json"
        conn.request(method, path, body=body, headers=h)
        r = conn.getresponse()
        data = r.read()
        conn.close()
        return r.status, json.loads(data)

    try:
        OUT.mkdir(parents=True, exist_ok=True)
        golden = {k: v for k, v in json.loads((FIX / "golden_mapping.json").read_text(encoding="utf-8")).items() if k in ("a", "b")}
        ids = {}
        for k, name in (("a", "SYN-A_po_outstanding_details.xlsx"), ("b", "SYN-B_pending_received.xlsx")):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
            conn.request("POST", "/api/local/xl/uploads", body=(FIX / name).read_bytes(),
                         headers={"Host": "127.0.0.1:%d" % port, "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "X-File-Name": name})
            ids[k] = json.loads(conn.getresponse().read())["upload_id"]
            conn.close()
        s, created = req("POST", "/api/local/xl/runs", {"sources": {k: {"kind": "upload", "id": ids[k]} for k in ("a", "b")}, "synthetic_attestation": True})
        rid = created["run_id"]
        s, awaiting = req("GET", "/api/local/xl/runs/" + rid)
        s, _ = req("POST", "/api/local/xl/runs/%s/reconcile" % rid, {"documents": golden})
        s, completed = req("GET", "/api/local/xl/runs/" + rid)
        findings = completed["result"]["findings"]
        pick = {
            "qty": next(f for f in findings if f["rule_id"] == "XR-QTY-PO"),
            "received-return": next(f for f in findings if f["rule_id"] == "XR-QTY-RECEIVED" and any(e.get("rule") == "XE-RETURN-QTY-EQUALS-DIFF" for e in f["explanations"])),
            "unknown": next(f for f in findings if f["rule_id"] == "XR-QTY-RECEIVED" and [e["type"] for e in f["explanations"]] == ["OBSERVED_DIFFERENCE", "UNKNOWN_REASON"]),
            "missing": next(f for f in findings if f["category"] == "MISSING_ITEM" and [e["type"] for e in f["explanations"]] == ["OBSERVED_DIFFERENCE", "UNKNOWN_REASON"]),
            "amount": next(f for f in findings if f["rule_id"] == "XR-AMT-PO" and f["status"] == "MISMATCH"),
        }
        written = {"xl-run-awaiting.json": awaiting, "xl-run-completed.json": completed}
        for label, f in pick.items():
            s, ev = req("GET", "/api/local/xl/runs/%s/evidence/%s" % (rid, f["finding_id"]))
            written["xl-evidence-%s.json" % label] = ev
        s, comps = req("GET", "/api/local/xl/runs/%s/comparisons?status=MATCH&limit=25" % rid)
        written["xl-comparisons-match.json"] = comps
        s, cat = req("GET", "/api/local/xl/catalog")
        written["xl-catalog.json"] = cat
        # a tampered snapshot: the server must report the evidence as unavailable
        run_dir = httpd.RequestHandlerClass.agent.xl.store.run_dir(rid)
        grid = run_dir / "grid_b.json"
        grid.write_bytes(grid.read_bytes() + b" ")
        s, ev = req("GET", "/api/local/xl/runs/%s/evidence/%s" % (rid, pick["qty"]["finding_id"]))
        written["xl-evidence-tampered.json"] = ev
        # a refused inspection (not a workbook + a macro workbook)
        sys.path.insert(0, str(settings.PROCESSOR_DIR))
        from excel_reconciliation.xlsx_writer import Sheet, build_xlsx
        sh = Sheet("S")
        sh.set(1, 1, "Item Code")
        bad = {}
        for k, data in (("a", b"%PDF-1.4 not a workbook"), ("b", build_xlsx([sh], extra_members={"xl/vbaProject.bin": b"\0" * 16}))):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
            conn.request("POST", "/api/local/xl/uploads", body=data, headers={"Host": "127.0.0.1:%d" % port, "Content-Type": "application/octet-stream", "X-File-Name": "refused-%s.xlsx" % k})
            bad[k] = json.loads(conn.getresponse().read())["upload_id"]
            conn.close()
        s, refused = req("POST", "/api/local/xl/runs", {"sources": {k: {"kind": "upload", "id": bad[k]} for k in ("a", "b")}, "synthetic_attestation": True})
        s, refused_view = req("GET", "/api/local/xl/runs/" + refused["run_id"])
        written["xl-run-refused.json"] = refused_view
        for name, obj in written.items():
            (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print("wrote %d fixtures to %s (run %s, %d findings)" % (len(written), OUT, rid, len(findings)))
    finally:
        httpd.shutdown()
        httpd.server_close()
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    main()
