"""Stage 07 - human-readable summary, GENERATED FROM THE OUTPUT JSON ONLY (a pure function: no other source, no file access, nothing recomputed from a stage).

The JSON is the single source of truth; this text is a convenience view of it (Markdown, also fine on a console). Every number and every marker in it is read from the JSON;
a value that is ambiguous, invalid or unsupported carries a '?' so it is never read as confirmed. The summary never says approved, correct or matched.
"""
import sys

sys.dont_write_bytecode = True


def _cell(v, n=46):
    t = "" if v is None else str(v)
    t = " / ".join(t.split("\n")).replace("|", "\\|").strip()
    return t if len(t) <= n else t[: n - 1] + "…"


def _n(v):
    return "null" if v is None else v


def where(c):
    """Page and block of the first reference, or the honest reason there is none."""
    for r in c["evidence"]["references"]:
        a = r["as_given"]
        if isinstance(a, dict):
            return f"p{a.get('page_number')} b{a.get('block_orders')}" + (" (INVALID: not located)" if c["evidence"]["evidence_status"] == "invalid_reference" else "")
    pc = c["evidence"].get("page_context")
    return f"page context p{pc['page_number']} (not evidence)" if pc else "-"


def shown(c):
    """The interpreted value as shown to a reader: '?' marks anything that is not a confirmed interpretation."""
    i = c["interpreted"]
    st = i["status"]
    if i.get("value") is not None:
        v = str(i["value"]) + (f" {i['unit']}" if i.get("unit") else "")
    else:
        v = "-"
    cur = i.get("currency")
    amb = c["extraction_state"] == "ambiguous" or st in ("ambiguous", "invalid", "unsupported") or (isinstance(cur, dict) and cur.get("status") == "ambiguous")
    return v + (" ?" if amb else "")


def _row(c, label):
    return f"| {_cell(label, 34)} | {_cell(c['raw_value'])} | {_cell(shown(c), 28)} | {c['value_status']['interpretation_status']} | {c['evidence']['evidence_status']} | {_cell(where(c), 30)} | `{c['evidence_id']}` |"


HEAD = "| field | raw value | interpreted | value status | evidence status | where | evidence id |\n|---|---|---|---|---|---|---|"


def render_summary(doc):
    st, d, sid, cl, att = doc["output_status"], doc["document"], doc["source_identity"], doc["classification"], doc["attention"]
    L = [f"# Output summary - {d.get('file_name') or d.get('document_id')}", "",
         f"Generated from the Output JSON (schema {doc['schema']['version']}, internal provisional) - `{doc['output_id']}`. The JSON is the source of truth; this is a view of it.", "",
         f"**Processing outcome: `{st['processing_outcome']}`** - {st['reason']}", "",
         "> Processing only. This is NOT approval, NOT a statement that the values are commercially correct and NOT a human review.", "",
         "## Document", "",
         f"- document id: `{d.get('document_id')}`   pages: {d.get('page_count')}   source binding: `{st['source_binding']}`",
         f"- source digest (SHA-256 of the exact PDF bytes): `{sid['source_digest']['value']}`",
         f"- evidence_source_version: `{sid['evidence_source_version']}`   application_document_version: `{'null' if sid['application_document_version'] is None else sid['application_document_version']}` (null until the application supplies one)"]
    ap = doc["application_supplied"]
    L.append("- application-supplied labels: " + ", ".join(f"{k}={'null' if v is None else repr(v)}" for k, v in ap.items()) + " (echo only; null unless a trusted caller passes them)")
    L += ["", "## Classification", ""]
    if cl.get("method") is None:
        L.append(f"- document type: `{_n(cl.get('document_type'))}` (status `{cl.get('type_status')}`) - {cl.get('note')}")
    else:
        sc = cl.get("score") or {}
        L += [f"- document type: `{_n(cl.get('document_type'))}`   status: `{cl.get('type_status')}`   ({cl.get('reason')})",
              f"- method {cl.get('method')}, model `{cl.get('model_version')}`; best class `{cl.get('predicted_type')}` with an UNCALIBRATED score {sc.get('value')} against the threshold {sc.get('threshold')}",
              "- top classes: " + (", ".join(f"{a['type']} {a['score']}" for a in cl.get("alternatives", [])[:3]) or "-"), "- " + cl["note"]]
    L += ["", "## Stage statuses (native, unmodified)", "", "| stage | status |", "|---|---|"] + [f"| {k} | {v if v is not None else 'not run'} |" for k, v in st["stage_statuses"].items()]
    L += ["", "## Attention", ""]
    if not att["candidates"] and not doc["errors"]:
        L.append("- nothing to report")
    L += [f"- candidates delivered: {att['candidates']} (header {att['header_candidates']}, item cells {att['item_cells']} in {att['item_rows']} row(s))",
          f"- by extraction state: {att['by_extraction_state']}", f"- by interpretation status: {att['by_interpretation_status']}", f"- by evidence status: {att['by_evidence_status']}",
          f"- candidates needing attention: {len(att['needs_attention'])}   unmapped labels: {att['unmapped_labels']}   pages needing OCR: {att['pages_needing_ocr']}   failed pages: {att['pages_failed']}   rotated pages: {att['pages_rotated']}"]
    for n in att["needs_attention"]:
        L.append(f"  - `{n['evidence_id']}` {n['target_path']}: {', '.join(n['reasons'])}")
    L.append(f"- {att['note']}")
    L += ["", "## Header fields", ""]
    if doc["header_fields"]:
        L += [HEAD] + [_row(c, c["target"]["path"].replace("header/", "")) for c in doc["header_fields"]]
    else:
        L.append("none delivered")
    L += ["", "## Item tables", ""]
    if not doc["item_tables"]:
        L += ["none delivered", ""]
    for t in doc["item_tables"]:
        L += [f"### table {', '.join(t['table_ids'] or [])}  ({len(t['rows'])} row(s))", "", HEAD]
        for r in t["rows"]:
            L += [_row(c, f"{r['row_id']} / {c['target'].get('column_label') or c['target'].get('column_id')}" + ("" if c["target"].get("catalogued") else " (uncatalogued)")) for c in r["cells"]]
        L.append("")
    nc = doc["not_covered"]
    L += ["## Not covered and unmapped", ""]
    if nc["coverage"]:
        L += [f"- covered for type `{nc['coverage'].get('type')}`: header {nc['coverage'].get('header')}; item {nc['coverage'].get('item')}", f"- {nc['coverage'].get('not_covered_note')}"]
    for u in nc["unmapped_candidates"]:
        L.append(f"- unmapped label {u.get('label_quote')!r} with value {u.get('value_raw')!r} (page {u.get('page_number')}): maps to no field; its reference is not validated by Stage 06")
    if not nc["coverage"] and not nc["unmapped_candidates"]:
        L.append("none")
    L += ["", "## Stage 06 artifacts (existing files, linked - not re-rendered)", ""]
    if not doc["artifacts"]:
        L.append("none listed in this run")
    for a in doc["artifacts"]:
        L.append(f"- {a['kind']}: `{a['file']}`" + (f"   SHA-256 `{a['sha256']}`" if a["exists"] else f"   MISSING ({a['issue']['code']})"))
    L += ["", "## Issues (document level)", ""]
    for e in doc["errors"]:
        L.append(f"- [{e['severity']}] {e['code']} ({e['stage']}){' ' + e['target'] if e.get('target') else ''}: {e['detail']}")
    if not doc["errors"]:
        L.append("none")
    L += ["", "## Consistency checks (Output's own cross-stage checks)", "", "| check | result | detail |", "|---|---|---|"] + [f"| {c['check']} | {c['result']} | {_cell(c['detail'], 110)} |" for c in doc["consistency_checks"]]
    L += ["", "## How to read this", "", f"- {doc['semantics']['processed_is_not_approved']}", f"- {doc['semantics']['location_verified']}", f"- {doc['semantics']['block_level']}",
          f"- {doc['semantics']['value_vs_evidence']}", f"- {doc['semantics']['score']}", "- '?' after an interpreted value = ambiguous, invalid or unsupported (or an ambiguous currency): it is not a confirmed value.", f"- {doc['semantics']['data']}", ""]
    return "\n".join(L)
