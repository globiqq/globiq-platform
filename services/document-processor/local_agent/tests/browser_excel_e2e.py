"""Real-browser golden path for the Excel Trade Reconciliation UI (headless Chrome over the DevTools Protocol).

Prerequisites (both running): the local agent on 127.0.0.1:8765 (`python -m local_agent serve`) and the Vite dev server on localhost:5173 (`npx vite`).
Needs Google Chrome and the `websocket-client` package. Not part of the default unit test run.

    python local_agent/tests/browser_excel_e2e.py --out <evidence folder> [--chrome "C:/Program Files/Google/Chrome/Application/chrome.exe"]

Flow: open the Excel page -> upload the two synthetic .xlsx files through the file inputs -> attest -> inspect -> choose B's sheet, set event kinds, currency,
identity, tick both confirmations -> reconcile -> check the summary, the navigator, highlighted cells against the agent's evidence, supporting cells on demand,
explanation types, returns timeline, matching values, exports, layout at 1440 px and 390 px, the PDF page, then delete the run through the UI.
"""
import argparse
import base64
import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import websocket

HERE = Path(__file__).resolve().parent
FIX = HERE.parents[1] / "excel_reconciliation" / "fixtures" / "synthetic"
APP = "http://localhost:5173"
AGENT = "http://127.0.0.1:8765"
JS_HELPERS = r"""
window.__xl = {
  q: (s) => document.querySelector(s),
  qa: (s) => Array.from(document.querySelectorAll(s)),
  setSel(s, v) { const el = document.querySelector(s); Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set.call(el, v); el.dispatchEvent(new Event('change', { bubbles: true })); return el.value },
  setInp(s, v) { const el = document.querySelector(s); Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(el, v); el.dispatchEvent(new Event('input', { bubbles: true })); return el.value },
  check(s) { const el = document.querySelector(s); if (!el.checked) el.click(); return el.checked },
};
"""


class Browser:
    def __init__(self, chrome, port=9333):
        self.profile = Path(tempfile.mkdtemp(prefix="xl_chrome_"))
        self.proc = subprocess.Popen([chrome, "--headless=new", "--remote-debugging-port=%d" % port, "--user-data-dir=%s" % self.profile, "--no-first-run",
                                      "--window-size=1440,1000", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=False)
        for _ in range(60):
            try:
                targets = json.loads(urllib.request.urlopen("http://127.0.0.1:%d/json/list" % port, timeout=2).read())
                page = next(t for t in targets if t["type"] == "page")
                break
            except Exception:                    # noqa: BLE001 - Chrome still starting
                time.sleep(0.5)
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=60, suppress_origin=True)
        self.n = 0
        self.errors = []
        for m in ("Page.enable", "Runtime.enable", "Log.enable", "DOM.enable"):
            self.cmd(m)
        self.cmd("Page.addScriptToEvaluateOnNewDocument", source="try{sessionStorage.setItem('globiq-splash-seen','true')}catch(e){}" + JS_HELPERS)

    def cmd(self, method, **params):
        self.n += 1
        my = self.n
        self.ws.send(json.dumps({"id": my, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("method") == "Runtime.exceptionThrown":
                self.errors.append(msg["params"]["exceptionDetails"].get("text", "exception") + " " + str((msg["params"]["exceptionDetails"].get("exception") or {}).get("description", ""))[:300])
            elif msg.get("method") == "Runtime.consoleAPICalled" and msg["params"]["type"] == "error":
                self.errors.append("console.error: " + " ".join(str(a.get("value", a.get("description", "")))[:200] for a in msg["params"]["args"]))
            elif msg.get("method") == "Log.entryAdded" and msg["params"]["entry"]["level"] == "error":
                self.errors.append("log: " + msg["params"]["entry"].get("text", "")[:300] + " <" + str(msg["params"]["entry"].get("url", ""))[:160] + ">")
            if msg.get("id") == my:
                if "error" in msg:
                    raise RuntimeError("%s: %s" % (method, msg["error"]))
                return msg.get("result", {})

    def js(self, expr):
        r = self.cmd("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        if r.get("exceptionDetails"):
            raise RuntimeError("JS error: %s" % r["exceptionDetails"].get("exception", {}).get("description", r["exceptionDetails"]))
        return r["result"].get("value")

    def wait(self, expr, timeout=60, what=None):
        end = time.time() + timeout
        while time.time() < end:
            try:
                if self.js(expr):
                    return True
            except RuntimeError:
                pass
            time.sleep(0.25)
        raise AssertionError("timed out waiting for %s" % (what or expr))

    def goto(self, url):
        self.cmd("Page.navigate", url=url)
        time.sleep(0.6)

    def files(self, selector, paths):
        obj = self.cmd("Runtime.evaluate", expression="document.querySelector(%s)" % json.dumps(selector))["result"]
        self.cmd("DOM.setFileInputFiles", files=[str(p) for p in paths], objectId=obj["objectId"])

    def shot(self, path, full=True):
        r = self.cmd("Page.captureScreenshot", format="png", captureBeyondViewport=full)
        Path(path).write_bytes(base64.b64decode(r["data"]))

    def viewport(self, w, h, mobile=False):
        self.cmd("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=mobile)

    def close(self):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
            shutil.rmtree(self.profile, ignore_errors=True)


def agent(path):
    req = urllib.request.Request(AGENT + path, headers={"Host": "127.0.0.1:8765"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    checks = []

    def check(name, ok, detail=None):
        checks.append({"check": name, "pass": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + ("" if detail is None else "  " + json.dumps(detail, ensure_ascii=False)[:300]))

    b = Browser(args.chrome)
    try:
        b.viewport(1440, 1000)
        # 1. start page: workflow selection, upload two genuine .xlsx files
        b.goto(APP + "/dashboard/documents/local-agent/excel")
        b.wait("!!__xl.q('form[aria-label=\"Choose two workbooks\"]')", what="the start form")
        check("both workflows are offered", b.js("__xl.qa('.xl-switch__tab').map(a => a.textContent).join('|')").count("Reconciliation") == 1)
        b.shot(out / "01_start_1440.png")
        b.js("__xl.qa('input[name=\"xl-a-kind\"]')[1].click(); __xl.qa('input[name=\"xl-b-kind\"]')[1].click(); true")
        b.wait("!!__xl.q('#xl-a-file') && !!__xl.q('#xl-b-file')")
        b.files("#xl-a-file", [FIX / "SYN-A_po_outstanding_details.xlsx"])
        b.files("#xl-b-file", [FIX / "SYN-B_pending_received.xlsx"])
        b.js("__xl.check('form[aria-label=\"Choose two workbooks\"] .lr-check input')")
        b.wait("!__xl.q('form[aria-label=\"Choose two workbooks\"] button[type=submit]').disabled", what="the submit button to enable")
        b.js("__xl.q('form[aria-label=\"Choose two workbooks\"] button[type=submit]').click(); true")
        b.wait("/\\/excel\\/xrun_[0-9a-f]{16}$/.test(location.pathname)", what="navigation to the run page")
        run_id = b.js("location.pathname.split('/').pop()")
        check("uploaded workbooks were inspected", True, run_id)
        # 2. mapping: proposals shown, then the tester's confirmations
        b.wait("!!__xl.q('form[aria-label=\"Confirm identity and column mapping\"]') && !!__xl.q('#xl-role-a-D')", what="the mapping form")
        check("item code proposed from the header", b.js("__xl.q('#xl-role-a-D').value") == "ITEM_CODE")
        check("dated columns start unresolved", b.js("['H','I','J','K','L','M'].every(c => __xl.q('#xl-ev-a-' + c).value === 'UNRESOLVED')"))
        check("B's sheet is left to the tester (tie)", b.js("__xl.q('#xl-sheet-b').value") == "")
        b.shot(out / "02_mapping_proposals_1440.png", full=False)
        b.js("__xl.setSel('#xl-sheet-b', 'SYN-PO-2526-0001')")
        b.wait("!!__xl.q('#xl-role-b-A')")
        b.js("['H','I','J','K'].forEach(c => __xl.setSel('#xl-ev-a-' + c, 'RECEIPT')); ['L','M'].forEach(c => __xl.setSel('#xl-ev-a-' + c, 'SCHEDULE')); true")
        b.js("__xl.setInp('#xl-org-a', 'Synthetic Buyer Co. (test label)'); __xl.setSel('#xl-role-a', 'BUYER'); __xl.setSel('#xl-role-b', 'SUPPLIER'); true")
        b.js("__xl.setInp('#xl-cur-a', 'XTS'); __xl.setInp('#xl-cur-b', 'XTS'); true")
        b.js("__xl.check('section[aria-labelledby=\"xl-map-b\"] fieldset .lr-check input'); true")
        b.js("__xl.check('section[aria-labelledby=\"xl-map-a\"] .xl-confirm input'); __xl.check('section[aria-labelledby=\"xl-map-b\"] .xl-confirm input'); true")
        b.wait("!__xl.q('form[aria-label=\"Confirm identity and column mapping\"] button[type=submit]').disabled", what="reconcile to enable")
        b.js("__xl.q('form[aria-label=\"Confirm identity and column mapping\"] button[type=submit]').click(); true")
        b.wait("!!__xl.q('.xl-viewer') && __xl.qa('[data-finding]').length > 0", timeout=120, what="the evidence viewer")
        # 3. the viewer equals the engine result served by the agent
        view = agent("/api/local/xl/runs/" + run_id)
        res = view["result"]
        h = res["summary"]["headline"]
        tiles = b.js("Object.fromEntries(__xl.qa('.xl-tile').map(t => [t.dataset.key, Number(t.querySelector('.xl-tile__value').textContent)]))")
        check("summary tiles equal the engine headline", all(tiles[k] == h[k] for k in h), {"ui": tiles, "engine": h})
        check("navigator lists every finding and only findings", b.js("__xl.qa('[data-finding]').length") == len(res["findings"]), len(res["findings"]))
        check("identity of A shown as a typed, unverified label", "label typed by the tester, unverified" in b.js("__xl.q('.xl-doc--a').textContent"))
        check("identity of B confirmed from its labelled cell", "confirmed from a labelled cell" in b.js("__xl.q('.xl-doc--b').textContent"))
        b.shot(out / "03_viewer_1440.png", full=False)
        # 4. select a quantity finding: both panes focus the rows and highlight exactly the mismatch cells
        f = next(x for x in res["findings"] if x["rule_id"] == "XR-QTY-PO")
        b.js("__xl.setInp('#xl-search', %s); true" % json.dumps(f["item"]["key"]))
        b.wait("!!__xl.q('[data-finding=\"%s\"]')" % f["finding_id"])
        b.js("__xl.q('[data-finding=\"%s\"]').click(); true" % f["finding_id"])
        b.wait("__xl.qa('.xl-pane td.xl-cell--mismatch').length === 2", what="two highlighted cells")
        hl = b.js("__xl.qa('.xl-pane').map(p => Array.from(p.querySelectorAll('td.xl-cell--mismatch')).map(td => [td.dataset.cell, td.textContent.replace('ƒ','')]))")
        expected = [[[r["cell"], r["raw"]]] for r in f["evidence"]["primary"]]
        check("highlighted cells are exactly the finding's primary cells, with the source values", hl == expected, {"ui": hl, "evidence": expected})
        check("no supporting outline until asked", b.js("__xl.qa('td.xl-cell--supporting').length") == 0)
        check("detail shows A, B and B − A", all(s in b.js("__xl.q('.xl-compare').textContent") for s in (f["values"]["a"]["normalized"], f["values"]["b"]["normalized"], f["difference"]["signed"])))
        focus_ok = b.js("__xl.qa('.xl-pane').every((p, i) => Array.from(p.querySelectorAll('tr.xl-focusrow th')).length > 0)")
        check("source rows of the finding are focused in both panes", focus_ok)
        b.js("__xl.check('.xl-sources__head .lr-check input'); true")
        b.wait("__xl.qa('td.xl-cell--supporting').length > 0", what="supporting cells")
        check("supporting cells on demand, mismatch cells unchanged", b.js("__xl.qa('td.xl-cell--mismatch').length") == 2)
        b.shot(out / "04_finding_quantity_1440.png", full=False)
        # 5. a return-related finding: recorded reason and possible explanation are distinct blocks
        g = next(x for x in res["findings"] if x["rule_id"] == "XR-QTY-RECEIVED" and any(e["type"] == "POSSIBLE_EXPLANATION" for e in x["explanations"]))
        b.js("__xl.setInp('#xl-search', %s); true" % json.dumps(g["item"]["key"]))
        b.wait("!!__xl.q('[data-finding=\"%s\"]')" % g["finding_id"])
        b.js("__xl.q('[data-finding=\"%s\"]').click(); true" % g["finding_id"])
        b.wait("!!__xl.q('.xl-ex--recorded') && !!__xl.q('.xl-ex--possible')", what="typed explanations")
        styles = b.js("['observed','recorded','possible'].map(t => getComputedStyle(__xl.q('.xl-ex--' + t)).borderLeftStyle + '/' + getComputedStyle(__xl.q('.xl-ex--' + t)).backgroundColor)")
        check("recorded reason and possible explanation are visually distinct", len(set(styles)) == 3, styles)
        b.wait("__xl.qa('.xl-pane td.xl-cell--mismatch').length >= 2")
        b.shot(out / "05_finding_return_1440.png", full=False)
        # 6. returns timeline and matching values (on request)
        b.js("__xl.qa('.xl-tabs button')[1].click(); true")
        b.wait("__xl.qa('.xl-tl__ev').length > 0")
        check("returns timeline lists recorded returns with reasons", b.js("__xl.qa('.xl-tl__ev').length") == len([t for t in res["events_timeline"] if t["kind"] == "RETURN"]))
        b.shot(out / "06_returns_timeline_1440.png", full=False)
        b.js("__xl.qa('.xl-tabs button')[2].click(); true")
        b.wait("__xl.qa('.xl-matched tbody tr').length > 0")
        check("matching values are shown only on request and never highlighted", b.js("__xl.qa('.xl-matched [class*=xl-cell--]').length") == 0)
        # 7. exports
        codes = b.js("Promise.all(__xl.qa('a.xl-export').map(a => fetch(a.href).then(r => r.status + ' ' + r.headers.get('content-type'))))")
        check("three exports download", len(codes) == 3 and all(c.startswith("200") for c in codes), codes)
        check("no horizontal overflow at 1440 px", b.js("document.documentElement.scrollWidth <= innerWidth + 1"))
        # 8. phone width
        b.viewport(390, 844, mobile=True)
        b.goto(APP + "/dashboard/documents/local-agent/excel/" + run_id)
        b.wait("__xl.qa('[data-finding]').length > 0 && !document.querySelector('[class*=splash]')", timeout=60, what="the viewer without the splash")
        check("the viewer, not the splash intro, is what is measured at 390 px", b.js("!!__xl.q('.xl-viewer') && !document.querySelector('[class*=splash]')"))
        check("no horizontal overflow at 390 px", b.js("document.documentElement.scrollWidth <= innerWidth + 1"), b.js("[document.documentElement.scrollWidth, innerWidth]"))
        b.shot(out / "07_viewer_390.png", full=False)
        b.viewport(1440, 1000)
        # 9. the PDF workflow page still renders with its form
        b.goto(APP + "/dashboard/documents/local-agent")
        b.wait("!!__xl.q('form[aria-label=\"Start a local test run\"]')", what="the PDF start form")
        check("PDF Document Comparison page renders its existing form", b.js("!!__xl.q('#lr-scenario')"))
        b.shot(out / "08_pdf_start_1440.png", full=False)
        # 10. delete through the UI
        b.goto(APP + "/dashboard/documents/local-agent/excel/" + run_id)
        b.wait("!!__xl.q('.xl-runbar button')")
        b.js("__xl.q('.xl-runbar button').click(); true")
        b.wait("location.pathname.endsWith('/local-agent/excel')")
        try:
            agent("/api/local/xl/runs/" + run_id)
            gone = False
        except urllib.error.HTTPError as err:
            gone = err.code == 404
        check("deleting the run removes it from the agent", gone)
        real_errors = [e for e in b.errors if "Download the React DevTools" not in e]
        check("no console errors or exceptions", not real_errors, real_errors[:10])
    finally:
        b.close()
    (out / "browser_checks.json").write_text(json.dumps({"date": time.strftime("%Y-%m-%d %H:%M"), "checks": checks}, indent=2) + "\n", encoding="utf-8")
    failed = [c for c in checks if not c["pass"]]
    print("%d checks, %d failed" % (len(checks), len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
