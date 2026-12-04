"""Stage 05 - Interpretation (graduation MVP, interpretation rules interp-0.1.0).

Input : the result of Stage 04 Extraction (never the PDF). Output: the same fields and item cells, each with
        raw_value (unchanged) | extraction_state (unchanged) | interpretation_status | interpreted_value | rule_id + rule_version | evidence (copied, never invented).

What is interpreted (owner decisions Q1-Q6, 2026-11-28): amounts, quantities and counts, tax rates, dates, currency (explicit code or supported name only) and
TOTAL weight in kg. Everything else (names, references, descriptions, item codes, units of measure, payment terms...) is passed through unchanged.
Deferred (Q5): quantity x unit price and subtotal/tax/freight consistency checks.

Safety rules: an Extraction `ambiguous` is never promoted; a value no rule can read is `unsupported` (raw kept); a missing value is never zero; a bare currency symbol never
becomes a code; a date/number whose reading is open stays `ambiguous` with its alternatives; the input is never modified; the output is deterministic (no timestamps).
A machine-generated interpretation is a CANDIDATE, not a human-approved truth.

Run (from the project root; the ML model must be trained, as for Extraction):
    python ragab_nlp/interpretation/interpretation_stage.py --pdf pdfs_for_testing/pdf2.pdf --summary
    python ragab_nlp/interpretation/interpretation_stage.py --extraction-json extraction.json --summary
    python ragab_nlp/interpretation/interpretation_stage.py --reading-json reading.json --out interpretation.json
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import currency_reader  # noqa: E402
import date_reader  # noqa: E402
import number_reader  # noqa: E402
import weight_reader  # noqa: E402

VERSION = "0.1"
RULES_PATH = ROOT / "config" / "interpretation_rules.json"
STATUSES = ("interpreted", "ambiguous", "not_present", "not_applicable", "unsupported", "invalid", "passed_through", "not_processed")
SEVERITY = {"invalid": 5, "unsupported": 4, "ambiguous": 3, "not_processed": 2}     # used to summarise several instances of one field


def load_rules(path=None):
    return json.loads(Path(path or RULES_PATH).read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------------------ one value
def _outcome(status, rule, reason=None, value=None, vtype=None, unit=None, currency=None, alternatives=None, assumptions=None, extra=None):
    return {"status": status, "rule": rule, "reason": reason, "value": value, "type": vtype, "unit": unit, "currency": currency,
            "alternatives": alternatives or [], "assumptions": assumptions or [], "extra": extra or {}}


def classify(field_id, level, scope):
    """Interpretation kind of a header field id or an item column id."""
    if level == "header":
        if field_id in scope["header_amount_fields"]:
            return "amount"
        if field_id in scope["header_count_fields"]:
            return "quantity"
        if field_id in scope["header_percent_fields"]:
            return "percent"
        if field_id in scope["header_currency_fields"]:
            return "currency"
        if field_id.startswith(scope["header_date_prefix"]) or field_id in scope["header_date_fields"]:
            return "date"
        if field_id in scope["header_total_weight_fields"]:
            return "total_weight"
        if field_id in scope["header_weight_unsupported_fields"]:
            return "weight_unsupported"
        return "passthrough"
    if field_id in scope["item_amount_columns"]:
        return "amount"
    if field_id in scope["item_quantity_columns"]:
        return "quantity"
    if field_id in scope["item_weight_unsupported_columns"]:
        return "weight_unsupported"
    return "passthrough"


def interpret_value(kind, raw, ctx, rules):
    """Interpret one extracted RAW value of a given kind. Returns an _outcome dict. No state handling here."""
    if kind == "passthrough":
        return _outcome("passed_through", "INT-X1", "outside the interpretation scope: kept unchanged", value=raw, vtype="text")
    if kind == "weight_unsupported":
        return _outcome("unsupported", "INT-W6", "net weight, gross weight and item-level weight are not Total Weight and have no approved conversion rule; the raw value is kept")
    if kind == "date":
        r = date_reader.read_date(raw, ctx["date_order"], rules["dates"]["month_names"])
        return _outcome(r["status"], r["rule"], r["reason"], value=r["value"], vtype="date", alternatives=r["alternatives"], assumptions=r["assumptions"], extra={"order": r["order"]})
    if kind == "currency":
        r = currency_reader.read_currency(raw, rules["currency"])
        st = {"not_present": "unsupported"}.get(r["status"], r["status"])
        return _outcome(st, r["rule"], r["reason"], value=r["code"], vtype="currency_code", extra={"symbol": r["symbol"]})
    if kind == "total_weight":
        r = weight_reader.read_total_weight(raw, rules["weights"], ctx["decimal"])
        return _outcome(r["status"], r["rule"], r["reason"], value=r["kg_value"], vtype="mass_kg", unit="kg" if r["kg_value"] is not None else None,
                        alternatives=r["alternatives"], assumptions=r["assumptions"],
                        extra={"raw_unit": r["raw_unit"], "factor_to_kg": r["factor"], "evidence_for_unit": r["evidence_for_unit"], "raw_number": r["number"]})
    n = number_reader.read_number(raw, ctx["decimal"])
    if n["status"] != "interpreted":
        base = _outcome(n["status"], n["rule"], n["reason"], alternatives=n["alternatives"])
        if kind == "amount" and n["rest"]:
            base["currency"] = _currency_block(n["rest"], rules)
        return base
    if kind == "amount":
        return _outcome("interpreted", n["rule"], n["reason"], value=n["value"], vtype="decimal", currency=_currency_block(n["rest"], rules), assumptions=n["assumptions"])
    if kind == "quantity":
        if n["rest"]:
            return _outcome("unsupported", "INT-A4", f"text '{n['rest']}' printed with the quantity: units are not interpreted (a quantity cell holds the number only)")
        return _outcome("interpreted", "INT-Q1", n["reason"], value=n["value"], vtype="decimal", assumptions=n["assumptions"])
    if kind == "percent":
        if n["rest"].replace(" ", "") != "%":
            return _outcome("unsupported", "INT-A4", "a tax rate is read only with its percent sign")
        from decimal import Decimal
        if not Decimal("0") <= Decimal(n["value"]) <= Decimal("100"):
            return _outcome("invalid", "INT-P2", f"{n['value']} % is outside 0-100")
        return _outcome("interpreted", "INT-P1", n["reason"], value=n["value"], vtype="percent", unit="%", assumptions=n["assumptions"])
    raise ValueError(kind)


def _currency_block(rest, rules):
    c = currency_reader.read_currency(rest, rules["currency"])
    return {"status": c["status"], "code": c["code"], "symbol": c["symbol"], "rule_id": c["rule"], "reason": c["reason"]}


# ------------------------------------------------------------------------------------------------------------ one record
def _record(rules, field_id, level, raw, ext_state, evidence, out, **extra):
    rec = {"field_id": field_id, "level": level, "raw_value": raw, "extraction_state": ext_state,
           "interpretation_status": out["status"], "interpreted_value": out["value"], "interpreted_type": out["type"], "unit": out["unit"],
           "reason": out["reason"], "alternatives": copy.deepcopy(out["alternatives"]), "assumptions": out["assumptions"],
           "rule_id": out["rule"], "rule_version": rules["rules_version"], "evidence": copy.deepcopy(evidence)}
    if out["currency"] is not None:
        rec["currency"] = out["currency"]
    rec.update(out["extra"])
    rec.update(extra)
    return rec


def interpret_field(rules, ctx, field_id, level, raw, ext_state, evidence, alternatives=None, note=None, **extra):
    """Apply the state rules (INT-S1) and then the value rules. `raw` and `ext_state` come from Extraction untouched."""
    kind = classify(field_id, level, rules["scope"])
    if ext_state == "not_present":
        out = _outcome("not_present", "INT-S1", note or "Extraction found the field absent (or a printed dash: an empty cell, never zero)")
    elif ext_state == "not_applicable":
        out = _outcome("not_applicable", "INT-S1", "Extraction marked the field as not applicable")
    elif ext_state == "not_processed_failed":
        out = _outcome("not_processed", "INT-S1", "Extraction could not process the page: nothing is interpreted (never reported as not_present)")
    elif ext_state == "ambiguous":
        # an ambiguous extraction is never promoted; the explanation of a bare currency symbol is still given
        why = "the extraction itself is ambiguous: not promoted to a confirmed value" + (f" ({note})" if note else "")
        out = _outcome("ambiguous", "INT-S1", why, alternatives=list(alternatives or []))      # alternatives exactly as Extraction gave them (None = 'the cell may be empty')
        if kind == "currency" and raw:
            c = currency_reader.read_currency(raw, rules["currency"])
            out.update(rule=c["rule"], reason=c["reason"])
            out["extra"] = {"symbol": c["symbol"]}
    elif ext_state != "extracted":
        out = _outcome("unsupported", "INT-S1", f"unexpected extraction state '{ext_state}': nothing is interpreted")
    elif raw is None:
        out = _outcome("unsupported", "INT-S1", "the extraction is marked extracted but holds no raw value: nothing is interpreted")
    else:
        out = interpret_value(kind, raw, ctx, rules)
    return _record(rules, field_id, level, raw, ext_state, evidence, out, **extra)


def _worst(statuses):
    if all(s == "interpreted" for s in statuses):
        return "interpreted"
    if all(s == "passed_through" for s in statuses):
        return "passed_through"
    return max(statuses, key=lambda s: SEVERITY.get(s, 0))


# ------------------------------------------------------------------------------------------------------------ document
def _raws(extraction, scope, kind_of):
    """Raw values of the extracted fields of one kind, used to build the document context."""
    out = []
    for fid, f in (extraction.get("header_fields") or {}).items():
        if classify(fid, "header", scope) in kind_of:
            if f.get("state") == "extracted" and f.get("raw_value") is not None:
                out.append(f["raw_value"])
            for i in f.get("instances") or []:
                if i.get("raw_value") is not None:
                    out.append(i["raw_value"])
    if "amount" in kind_of:
        for chain in extraction.get("items") or []:
            for row in chain.get("rows", []):
                for c in row.get("cells", []):
                    if row.get("kind") == "row" and c.get("state") == "extracted" and c.get("raw_value") is not None and classify(c.get("column"), "item", scope) == "amount":
                        out.append(c["raw_value"])
    return out


def interpret(extraction, rules=None):
    """Interpretation result for one Extraction result. Never raises on unusable extraction output; says why instead."""
    rules = rules or load_rules()
    if not isinstance(extraction, dict) or extraction.get("stage") != "extraction":
        raise ValueError("Interpretation needs the result of Stage 04 Extraction (stage == 'extraction'); it does not read PDFs or Reading results")
    ident = copy.deepcopy(extraction.get("document_identity") or {})
    result = {"stage": "interpretation", "version": VERSION, "rules_version": rules["rules_version"], "status": None, "reason": None,
              "document_id": extraction.get("document_id"), "source": copy.deepcopy(extraction.get("source")),
              "extraction": {"status": extraction.get("status"), "reason": extraction.get("reason"), "version": extraction.get("version")},
              "document_identity": ident, "context": {}, "header_fields": {}, "items": [], "summary": {}, "notes": [],
              "deferred_enhancements": [d["id"] for d in rules["deferred_enhancements"]]}
    if extraction.get("status") not in ("extracted", "partial"):
        result.update(status="not_interpreted", reason=f"extraction status '{extraction.get('status')}': Extraction claimed no field, so none is interpreted")
        result["notes"].append("Safe refusal: a document whose type is unresolved or unsupported (or that was not processed) gets no interpreted field.")
        return result
    scope = rules["scope"]
    amounts = _raws(extraction, scope, {"amount"})
    ctx = {"decimal": {"decimal_char": number_reader.document_decimal_context(amounts)},
           "date_order": date_reader.document_date_context(_raws(extraction, scope, {"date"}))}
    cur = (extraction.get("header_fields") or {}).get("currency") or {}
    doc_code = None
    if cur.get("state") == "extracted" and cur.get("raw_value"):
        c = currency_reader.read_currency(cur["raw_value"], rules["currency"])
        doc_code = c["code"] if c["status"] == "interpreted" else None
    result["context"] = {"decimal_mark_from_unambiguous_amounts": ctx["decimal"]["decimal_char"], "amounts_used_for_that_evidence": len(amounts),
                         "numeric_date_order_by_separator": ctx["date_order"], "document_currency_code": doc_code,
                         "document_currency_code_note": ("recorded only; NOT applied to bare-symbol amounts (rule INT-C4)" if doc_code else None)}
    for fid, f in (extraction.get("header_fields") or {}).items():
        if f.get("instances"):
            inst = [interpret_field(rules, ctx, fid, "header", i.get("raw_value"), "extracted", i.get("evidence"), label_quote=i.get("label_quote")) for i in f["instances"]]
            result["header_fields"][fid] = {"field_id": fid, "level": "header", "raw_value": f.get("raw_value"), "extraction_state": f.get("state"),
                                            "interpretation_status": _worst([i["interpretation_status"] for i in inst]), "interpreted_value": None, "instances": inst,
                                            "rule_version": rules["rules_version"], "reason": f.get("note") or "several lines of the same field, each interpreted separately; the status is the most severe of them"}
        else:
            result["header_fields"][fid] = interpret_field(rules, ctx, fid, "header", f.get("raw_value"), f.get("state"), f.get("evidence"),
                                                           alternatives=f.get("alternatives"), note=f.get("ambiguity_reason") or f.get("basis"))
    for chain in extraction.get("items") or []:
        rows = []
        for row in chain.get("rows", []):
            if row.get("kind") != "row":
                continue
            cells = [interpret_field(rules, ctx, c.get("column"), "item", c.get("raw_value"), c.get("state"), c.get("evidence"), alternatives=c.get("alternatives"),
                                     note=c.get("ambiguity_reason") or c.get("note"), row_id=row.get("row_id"), column_label=c.get("column_label"), original_field_name=c.get("field_id"))
                     for c in row.get("cells", [])]
            rows.append({"row_id": row.get("row_id"), "page_number": row.get("page_number"), "table_id": row.get("table_id"), "alignment": row.get("alignment"), "cells": cells})
        result["items"].append({"table_ids": chain.get("table_ids"), "column_ids": chain.get("column_ids"), "rows": rows})
    hc = Counter(r["interpretation_status"] for r in result["header_fields"].values())
    ic = Counter(c["interpretation_status"] for ch in result["items"] for r in ch["rows"] for c in r["cells"])
    result["summary"] = {"header_fields": dict(hc), "item_cells": dict(ic), "item_rows": sum(len(ch["rows"]) for ch in result["items"])}
    result["status"], result["reason"] = "interpreted", ("pages not processed by Extraction are reported as not_processed" if extraction.get("status") == "partial" else "ok")
    return result


# ------------------------------------------------------------------------------------------------------------ chain + CLI
def run_chain(reading, config, extraction_rules, rules=None, declared_type=None):
    """Reading -> Understanding (config decides the classifier: the ACTIVE ML model by default) -> Extraction -> Interpretation."""
    sys.path.insert(0, str(ROOT / "understanding"))
    sys.path.insert(0, str(ROOT / "extraction"))
    import extraction_stage
    import pipeline
    und = pipeline.understand(reading, config, declared_type)
    ext = extraction_stage.extract(reading, und, extraction_rules)
    return und, ext, interpret(ext, rules)


def _where(rec):
    ev = rec.get("evidence")
    ev = ev[0] if isinstance(ev, list) and ev else (ev if isinstance(ev, dict) else None)
    return f"p{ev['page_number']} b{ev['block_orders']}" if ev else "-"


def print_summary(res):
    print(f"{res['document_id']}  {res['status']} ({res['reason']})  type={res['document_identity'].get('document_type')}  rules {res['rules_version']}")
    for n in res["notes"]:
        print(f"   note: {n}")
    if res["status"] != "interpreted":
        return
    c = res["context"]
    print(f"   context: decimal mark from unambiguous amounts {c['decimal_mark_from_unambiguous_amounts']!r}; numeric date order {c['numeric_date_order_by_separator']}")
    for fid, r in res["header_fields"].items():
        if r.get("instances"):
            for i in r["instances"]:
                print(f"   {fid:<30}{i['interpretation_status']:<15}{str(i['raw_value'])!r:<16}-> {i['interpreted_value']!s:<14}[{i['rule_id']}] {_where(i)}")
            continue
        extra = ""
        if r.get("currency"):
            extra = f"  currency: {r['currency']['status']} {r['currency'].get('code') or r['currency'].get('symbol') or ''}"
        print(f"   {fid:<30}{r['interpretation_status']:<15}{str(r['raw_value'])!r:<26}-> {str(r['interpreted_value']):<14}[{r['rule_id']}] {_where(r)}{extra}")
        if r["interpretation_status"] in ("ambiguous", "unsupported", "invalid") and r.get("reason"):
            print(f"        why: {r['reason']}" + (f"  alternatives {r['alternatives']}" if r.get("alternatives") else ""))
    for ch in res["items"]:
        print(f"   items {ch['table_ids']} rows={len(ch['rows'])}")
        for row in ch["rows"][:50]:
            show = {c["field_id"].replace("col_", ""): (c["interpreted_value"] if c["interpretation_status"] == "interpreted" else f"<{c['interpretation_status']}>")
                    for c in row["cells"] if c["interpretation_status"] != "passed_through"}
            print(f"      {row['row_id']:<10}{row['alignment']:<10}{show}")
    print(f"   summary: header {res['summary']['header_fields']}; item cells {res['summary']['item_cells']}")


def main():
    ap = argparse.ArgumentParser(description="Stage 05 - Interpretation (consumes Stage 04 Extraction output).")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--pdf", help="local PDF: Reading -> Understanding (ML) -> Extraction -> Interpretation")
    src.add_argument("--reading-json", help="Reading result JSON: Understanding (ML) -> Extraction -> Interpretation")
    src.add_argument("--extraction-json", help="Extraction result JSON (from extraction_stage.py --out): Interpretation only")
    ap.add_argument("--type-method", default="ml", choices=("ml", "rules_baseline"), help="ml = the ACTIVE classifier (default)")
    ap.add_argument("--models-dir")
    ap.add_argument("--declared-type")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rules = load_rules()
    results = []
    if args.extraction_json:
        try:
            data = json.loads(Path(args.extraction_json).read_text(encoding="utf-8-sig"))
            results = [interpret(x, rules) for x in (data if isinstance(data, list) else [data])]
        except (OSError, ValueError, KeyError, TypeError) as err:      # unreadable file, not JSON, or not an Extraction result: a clear error, no traceback
            print(f"ERROR: cannot interpret '{args.extraction_json}': {type(err).__name__}: {err}. Expected the JSON written by extraction_stage.py (\"stage\": \"extraction\").", file=sys.stderr)
            sys.exit(2)
    else:
        sys.path.insert(0, str(ROOT / "understanding"))
        sys.path.insert(0, str(ROOT / "extraction"))
        sys.path.insert(0, str(ROOT / "reading"))
        import extraction_stage
        import pipeline
        import reading_stage
        try:
            config = pipeline.load_config(type_method=args.type_method, models_dir=args.models_dir)
        except RuntimeError as err:
            print(f"ERROR: {err}", file=sys.stderr)
            sys.exit(2)
        loaded = extraction_stage.load_rules()
        if args.pdf:
            readings = [reading_stage.read_document(reading_stage.local_pdf_record(args.pdf))]
        else:
            try:
                data = json.loads(Path(args.reading_json).read_text(encoding="utf-8-sig"))
            except (OSError, ValueError) as err:
                print(f"ERROR: cannot read '{args.reading_json}': {type(err).__name__}: {err}", file=sys.stderr)
                sys.exit(2)
            readings = [(x["reading"] if "reading" in x else x) for x in (data if isinstance(data, list) else [data])]
        results = [run_chain(r, config, loaded, rules, args.declared_type)[2] for r in readings]
    if args.out:
        Path(args.out).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.summary:
        for r in results:
            print_summary(r)
    else:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    sys.exit(0 if all(r["status"] == "interpreted" for r in results) else 1)


if __name__ == "__main__":
    main()
