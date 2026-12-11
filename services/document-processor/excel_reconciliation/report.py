"""Exports: reconciliation.json (the full deterministic result), report.md (human-readable), findings.csv (one row per finding).

All three are pure functions of the result: the same result always yields the same bytes. The CSV neutralises cell text that a spreadsheet would treat as a formula.
"""
import csv
import io
import json
from pathlib import Path

from .rules import CATEGORY_LABELS

CSV_COLUMNS = ["finding_id", "category", "status", "rule_id", "item_code", "description_a", "description_b", "field", "value_a", "cells_a", "value_b", "cells_b",
               "difference_b_minus_a", "unit", "currency", "financial_conclusion", "explanation_types", "review_required"]


def _safe_csv(v):
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s


def _val(side):
    if not side:
        return None
    return side.get("normalized") if side.get("normalized") is not None else side.get("state")


def _cells(side):
    if not side:
        return ""
    return " ".join("%s!%s" % (c["sheet"], c["cell"]) for c in side.get("cells", []))


def findings_csv(result):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for f in result["findings"]:
        item = f.get("item") or {}
        desc = item.get("description") or {}
        va, vb = (f.get("values") or {}).get("a"), (f.get("values") or {}).get("b")
        diff = f.get("difference") or {}
        m = f.get("measure") or {}
        row = [f["finding_id"], f["category"], f["status"], f["rule_id"], item.get("key"), desc.get("a"), desc.get("b"), f.get("field"),
               _val(va), _cells(va), _val(vb), _cells(vb), diff.get("signed"), m.get("unit") or (m.get("unit_status") if m.get("kind") == "QUANTITY" else None),
               m.get("currency") or (m.get("currency_status") if m.get("kind") in ("UNIT_PRICE", "MONETARY_AMOUNT") else None), f.get("financial_conclusion"),
               "|".join(sorted({e["type"] for e in f.get("explanations", [])})), "yes" if f.get("review_required") else "no"]
        w.writerow([_safe_csv(x) for x in row])
    return buf.getvalue()


def _md_escape(s):
    return ("" if s is None else str(s)).replace("|", "\\|").replace("\n", " ")


def report_md(result):
    docs, s, fs = result["documents"], result["summary"], result["financial_summary"]
    h = s["headline"]
    L = ["# Excel trade reconciliation - local test report", "",
         "> LOCAL, NON-AUTHORITATIVE test result produced by the deterministic engine `%s` (%s). No LLM was used. Not an approval, a settlement or a Backend record." % (
             result["engine"]["name"], result["engine"]["version"]), "",
         "Content digest: `%s`  " % result["content_digest"], "Direction: %s" % result["direction"]["statement"], "", "## Documents", "",
         "| | Document A | Document B |", "|---|---|---|"]

    def row(label, fn):
        L.append("| %s | %s | %s |" % (label, _md_escape(fn(docs["a"])), _md_escape(fn(docs["b"]))))
    row("File name (label only)", lambda d: d["display_name"])
    row("SHA-256", lambda d: "`%s`" % d["sha256"])
    row("Worksheet / header row", lambda d: "%s / row %d" % (d["sheet"], d["header_row"]))
    row("Company (represented)", lambda d: "%s (%s)" % (d["identity"]["represented_company"]["label"] or "unresolved", d["identity"]["represented_company"]["status"]))
    row("Company role", lambda d: d["identity"]["company_role"])
    row("Issuer", lambda d: "%s (%s)" % (d["identity"]["issuer"]["label"] or "unresolved", d["identity"]["issuer"]["status"]))
    row("Document type (proposal)", lambda d: "%s (%s)" % (d["document_type"]["type"] or "unresolved", d["document_type"]["status"]))
    row("Currency", lambda d: "%s (%s)" % (d["currency"]["code"] or "unresolved", d["currency"]["status"]))
    row("Unit of measure", lambda d: "%s (%s)" % (d["unit_of_measure"]["code"] or "unresolved", d["unit_of_measure"]["status"]))
    row("Data rows", lambda d: d["rows"]["data_rows"])
    L += ["", "## Discrepancy summary", "", "| Measure | Count |", "|---|---|"]
    for k, label in (("total_discrepancies", "Total findings (all need review)"), ("quantity_discrepancies", "Quantity discrepancies"), ("monetary_discrepancies", "Monetary discrepancies"),
                     ("missing_or_duplicate_items", "Missing or duplicate items"), ("returns_or_exceptions", "Returns or exceptions requiring review"), ("unresolved_cases", "Unresolved cases")):
        L.append("| %s | %d |" % (label, h[k]))
    L += ["", "Items: %s" % ", ".join("%s %s" % (k.replace("_", " "), v) for k, v in s["items"].items()), "",
          "Comparisons: %d (%s). Matching values are kept for audit and are not findings." % (s["comparisons_total"], ", ".join("%s %d" % kv for kv in s["comparisons_by_status"].items())), "",
          "## Financial totals", ""]
    if fs["state"] == "SHOWN":
        L += ["Currency %s (%s). %s" % (fs["currency"], fs["currency_basis"], fs["statement"]), "", "| Field | Positive differences | Negative differences |", "|---|---|---|"]
        for x in fs["fields"]:
            if x["compared"]:
                L.append("| %s | +%s (%d items) | %s (%d items) |" % (x["label"], x["positive_total"], x["positive_count"], x["negative_total"], x["negative_count"]))
            else:
                L.append("| %s | %s | - |" % (x["label"], x["note"]))
    else:
        L.append("Withheld: %s" % fs["message"])
    L += ["", "## Findings", ""]
    for f in result["findings"]:
        item = f.get("item") or {}
        L.append("### %s - %s - %s" % (f["finding_id"], CATEGORY_LABELS[f["category"]], f["status"]))
        L.append("")
        L.append("Rule `%s`. Item `%s`%s." % (f["rule_id"], item.get("key") or "-", (" - " + " / ".join(x for x in (item.get("description") or {}).values() if x)) if item.get("description") else ""))
        for k in ("a", "b"):
            side = (f.get("values") or {}).get(k)
            if side:
                L.append("- %s: %s (raw `%s`) at %s" % (k.upper(), side.get("normalized") or side.get("state"), _md_escape(side.get("raw")), _cells(side) or "no cell"))
        if f.get("difference"):
            L.append("- Difference: %s" % f["difference"]["expression"])
        if f.get("financial_conclusion"):
            L.append("- Financial conclusion: %s" % f["financial_conclusion"])
        for e in f["explanations"]:
            L.append("- **%s**: %s" % (e["type"], _md_escape(e["text"])))
        calc = f.get("calculation") or {}
        for a in calc.get("assumptions", []):
            L.append("- Assumption: %s" % _md_escape(a))
        for u in calc.get("unsupported", []):
            L.append("- Not supported: %s" % _md_escape(u))
        L.append("")
    ev = result.get("evidence_self_check") or {}
    L += ["## Evidence integrity", "", "%d of %d cell references were confirmed by an independent re-parse of the two workbooks (digest, sheet, cell, stored value, formula)." % (
        ev.get("verified", 0), ev.get("checked", 0)), "", "## Limitations", ""]
    L += ["- %s" % x for x in result["limitations"]]
    return "\n".join(L) + "\n"


def write_all(out_dir, result):
    out = Path(out_dir)
    (out / "reconciliation.json").write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    (out / "report.md").write_text(report_md(result), encoding="utf-8")
    (out / "findings.csv").write_text(findings_csv(result), encoding="utf-8", newline="")
    return {"files": ["reconciliation.json", "report.md", "findings.csv"]}
