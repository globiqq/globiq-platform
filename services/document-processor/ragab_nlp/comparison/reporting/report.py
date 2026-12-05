"""Human-readable report (Markdown) generated ONLY from the comparison result JSON (nothing is recomputed, nothing is added). Deterministic: no timestamps.

Sections: what was compared · why it was paired · three separate axes (relationship, field outcomes, processing quality) · what matched · what differed · what could not be compared ·
what needs human review · where the evidence can be inspected · limitations. The report never says "approved", "verified" or "certified".
"""
import sys

sys.dont_write_bytecode = True

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from comparison.models import vocabulary as V  # noqa: E402


def _v(x, n=60):
    if x is None:
        return "-"
    s = str(x).replace("\n", " ").replace("|", "/")
    return s if len(s) <= n else s[: n - 1] + "…"


def _loc(side):
    loc = (side or {}).get("location")
    if not loc:
        return "no verified location"
    return "p.%s, block %s" % (loc.get("page_number"), loc.get("block_no"))


def _side_cell(side):
    if not side or not side.get("present"):
        return "*absent*" + (" (%s)" % _v(side.get("absence_reason"), 40) if side and side.get("absence_reason") else "")
    return "`%s` → `%s`" % (_v(side.get("raw_value")), _v(side.get("normalized_value"))) + ("" if side.get("trust") == "verified_location" else " ⚠ limited trust")


def _row(f):
    a, b = f["sides"]["A"], f["sides"]["B"]
    key = f["item_key"] or "(header)"
    return "| %s | %s | %s | %s | %s | %s |" % (f["rule_id"], _v(key, 30), _side_cell(a), _side_cell(b), "%s" % ", ".join(f["reason_codes"]) or "-", _v(f["explanation"], 140))


def _table(findings):
    if not findings:
        return ["*none*", ""]
    out = ["| Rule | Item | Document A: raw → compared | Document B: raw → compared | Reason | Explanation |", "|---|---|---|---|---|---|"]
    out += [_row(f) for f in findings]
    return out + [""]


def render_markdown(r):
    L = []
    oa, rel, elig = r["overall_assessment"], r.get("relationship") or {}, r["eligibility"]
    pair = r.get("pair") or {}
    L += ["# Document comparison report", "",
          "> **A comparison result is not an approval and not a compliance certification.** Relationship provenance, field outcomes and document processing quality below are three SEPARATE statements; none of them implies another.", "",
          "Comparison id `%s` · schema `%s` · engine %s · rules %s" % (r["comparison_id"], r["schema"]["version"], r["engine"]["engine_version"], r["engine"]["rules_version"]), ""]
    L += ["## 1. What was compared", "", "| | Document A (%s) | Document B (%s) |" % (pair.get("A_role", "?"), pair.get("B_role", "?")), "|---|---|---|"]
    inp = r["inputs"]
    a_key, b_key = ("first", "second")
    if pair and pair.get("orientation", {}).get("A") == "second input":
        a_key, b_key = "second", "first"
    for label, key in (("File", "file_name"), ("Document id", "document_id"), ("Type", "document_type"), ("SHA-256", "source_digest"), ("Output id", "output_id"), ("Processing outcome", "processing_outcome")):
        L.append("| %s | %s | %s |" % (label, _v(inp[a_key].get(key), 70), _v(inp[b_key].get(key), 70)))
    L += ["", "Pair: **%s**" % (pair.get("label") or "not resolved"), ""]

    L += ["## 2. Why they were paired (relationship provenance)", "", "**%s**" % rel.get("label"), "", "* Basis: %s" % rel.get("basis"), "* Independently verified: **no** (this engine cannot verify a real-world link)"]
    L += ["* " + c for c in rel.get("caveats", [])] + [""]

    L += ["## 3. Overall (field-outcome axis)", ""]
    if oa["status"] != V.S_COMPARED:
        L += ["**NOT RUN** — the comparison was refused.", ""]
        L += ["* `%s`: %s" % (x["code"], x["detail"]) for x in elig["reasons"]] + [""]
    else:
        cat = oa["result_category"]
        L += ["**%s**" % cat.replace("_", " ").upper(), "", oa["statement"], "", "* Human review needed: **%s**" % ("yes" if oa["human_review_needed"] else "no (the matched scope below is still not an approval)"),
              "* Outcome counts: " + ", ".join("%s %d" % (k, v) for k, v in oa["outcome_counts"].items() if v)]
        if oa.get("qualifiers"):
            L.append("* Qualifiers: " + ", ".join("`%s`" % q for q in oa["qualifiers"]))
        for b in oa.get("blocking_reasons", []):
            L.append("* Why not 'matched': %s" % b)
        L += ["", "Required checks:", ""] + ["* %s %s — %s" % ("✔" if q["satisfied"] else "✘", q["requirement"], q["detail"]) for q in oa.get("required_checks", [])] + [""]

    L += ["## 4. Document processing quality (separate axis)", ""]
    for label, key in (("A", "A"), ("B", "B"), ("first", "first"), ("second", "second")):
        q = (r.get("processing_quality") or {}).get(key)
        if q:
            L.append("* **%s** — outcome `%s`, classifier `%s` (score %s, threshold %s), %s attention item(s), flags: %s" % (label, q["processing_outcome"], q.get("classification_status"), _v(q.get("classifier_score")), _v(q.get("classifier_threshold")), q.get("needs_attention_count"), ", ".join(q["flags"]) or "none"))
            for u in q.get("untrusted_table_rows", []):
                L.append("  * untrusted row `%s`: %s" % (u["row_id"], ", ".join(u["reasons"])))
    L.append("")

    f = r["findings"]
    groups = [("5. What matched", [x for x in f if x["outcome"] == V.MATCH]),
              ("6. What differed", [x for x in f if x["outcome"] == V.MISMATCH]),
              ("7. What could not be compared", [x for x in f if x["outcome"] in (V.MISSING_VALUE, V.AMBIGUOUS, V.NOT_COMPARABLE)]),
              ("8. What needs human review", [x for x in f if x["outcome"] == V.REQUIRES_REVIEW])]
    for title, items in groups:
        L += ["## " + title, ""] + _table(items)

    L += ["## 9. Where to inspect the evidence", ""]
    ev_rows = []
    for x in f:
        for tag in ("A", "B"):
            s = x["sides"][tag]
            if s.get("present"):
                ev_rows.append("| %s | %s | %s | `%s` | %s | %s |" % (x["rule_id"], _v(x["item_key"] or "(header)", 24), tag, s.get("evidence_id"), s.get("evidence_status"), _loc(s)))
    L += (["| Rule | Item | Doc | Evidence id | Evidence status | Location |", "|---|---|---|---|---|---|"] + ev_rows if ev_rows else ["*no values were compared*"]) + [""]
    L += ["Open the Stage 06 evidence report and annotated PDF of each document (links recorded in the Output file's `artifacts`):", ""]
    for key in ("first", "second"):
        for a in inp[key].get("artifacts", []) or []:
            L.append("* %s — %s `%s` (exists: %s)" % (key, a.get("kind"), a.get("file"), a.get("exists")))
    L += ["", "## 10. Unresolved issues", ""]
    L += ["* [%s] `%s` %s%s — %s" % (u["severity"], u["code"], u.get("rule_id") or "", (" / " + u["item_key"]) if u.get("item_key") else "", _v(u["detail"], 200)) for u in r["unresolved_issues"]] or ["*none*"]
    L += ["", "## 11. Limits of this result", ""] + ["* " + x for x in r["limitations"]] + [""]
    return "\n".join(L)
