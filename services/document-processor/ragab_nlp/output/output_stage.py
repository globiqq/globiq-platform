"""Stage 07 - Output (graduation MVP, INTERNAL PROVISIONAL schema out-0.1, rules out-0.1.0).

Input : the stage results of ONE document - Reading, Understanding, Extraction, Interpretation, Evidence (and optionally the Intake record, the PDF file for a digest re-check and the
        Stage 06 report files). Nothing else is read; the PDF is never opened for text.
Output: ONE complete canonical JSON document (schema out-0.1) per processed input. It is assembled READ-ONLY: every value, status and reference is copied unchanged from the stage that
        produced it, joined by the Stage 06 evidence id / target path. Output adds only identity, grouping, mechanical counts, stable issue codes and the cross-stage consistency checks.

What this stage is NOT (owner decisions of 2026-12-04, Q1-Q8): it does not compare documents, does not match, produces no findings, no comparison eligibility, no approval and no human review;
it does not re-validate evidence, does not render a second PDF and does not talk to the Backend (no adapter, no ingress). out-0.1 is an NLP-internal result contract: it is NOT the Backend-AI
interface, NOT the Ragab-Asmaa contract (OI-01), NOT a production schema. `processed` never means approved or commercially correct. The output is deterministic (no timestamps).

Run (from the project root; the ML model must be trained, as for Extraction):
    python ragab_nlp/output/output_stage.py --pdf ragab_nlp/evaluation/manual_review/demo_pdfs/demo_B_purchase_order.pdf --summary
    python ragab_nlp/output/output_stage.py --pdf <pdf> --report-dir out --out out/07_output.json --summary-out out/07_output_summary.md
    python ragab_nlp/output/output_stage.py --check out/07_output.json
Exit codes: 0 processed / partial; 1 not_processed / failed / rejected_inputs (or --check found a problem); 2 program error (unreadable file, wrong kind of JSON, missing ML model - never a rules fallback).
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RULES_PATH = ROOT / "config" / "output_rules.json"
SCHEMA_PATH = HERE / "out-0.1.schema.json"
VERSION = "0.1"
SCHEMA_VERSION = "out-0.1"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
OUTCOMES = ("processed", "partial", "not_processed", "failed", "rejected_inputs")
KNOWN_STATUS = {"intake": {"accepted", "rejected"},
                "reading": {"completed", "completed_with_failures", "failed", "not_read"},
                "understanding": {"understood", "not_understood"},
                "extraction": {"extracted", "partial", "type_unresolved", "unsupported_type", "not_processed"},
                "interpretation": {"interpreted", "not_interpreted"},
                "evidence": {"evidenced", "not_evidenced", "rejected_inputs"}}
STAGE_KIND = {"reading": "reading", "understanding": "understanding", "extraction": "extraction", "interpretation": "interpretation", "evidence": "evidence"}
sys.path.insert(0, str(ROOT / "evidence"))
import evidence_render as RN  # noqa: E402  (read-only reuse: page_drawable decides what Stage 06 draws)
import evidence_stage as EV  # noqa: E402  (read-only reuse: resolve(), sha256_file())


def load_rules(path=None):
    return json.loads(Path(path or RULES_PATH).read_text(encoding="utf-8"))


def load_schema(path=None):
    return json.loads(Path(path or SCHEMA_PATH).read_text(encoding="utf-8"))


def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _hash(prefix, obj):
    return prefix + hashlib.sha256(_canon(obj).encode("utf-8")).hexdigest()[:16]


def _sorted_counts(it):
    return dict(sorted(Counter(it).items()))


def _ck(checks, cid, result, detail):
    checks.append({"check": cid, "result": result, "detail": detail})


def _valid_digest(v):
    return isinstance(v, str) and HEX64.match(v) is not None


# ------------------------------------------------------------------------------------------------------------ application-supplied labels
def check_application_supplied(supplied, rules):
    """Echo-only labels passed by a trusted caller. Returns the three-slot dict (null by default). Raises ValueError for an unknown slot or a malformed value; never generates anything."""
    spec = rules["application_supplied"]
    out = {k: None for k in spec["fields"]}
    for k, v in (supplied or {}).items():
        if k not in out:
            raise ValueError(f"unknown application-supplied slot {k!r}; the slots are {spec['fields']}")
        if v is None:
            continue
        if not isinstance(v, str) or not v.strip() or len(v) > spec["max_length"] or any(ord(c) < 32 or ord(c) == 127 for c in v):
            raise ValueError(f"application-supplied {k!r} must be a non-empty single-line text of at most {spec['max_length']} characters (or null)")
        out[k] = v
    return out


# ------------------------------------------------------------------------------------------------------------ joins (read-only lookups in the stage results)
def _hdr_node(stage, target):
    f = ((stage or {}).get("header_fields") or {}).get(target.get("field_id"))
    if f is None:
        return None
    if target.get("kind") == "header_field_instance":
        inst = f.get("instances") or []
        i = target.get("instance_index")
        return inst[i] if isinstance(i, int) and not isinstance(i, bool) and 0 <= i < len(inst) else None
    return f


def _rows(stage):
    out = {}
    for chain in (stage or {}).get("items") or []:
        for row in chain.get("rows", []):
            if row.get("kind", "row") == "row":
                out[row.get("row_id")] = row
    return out


def _cell_node(rows, target, key):
    row = rows.get(target.get("row_id"))
    if row is None:
        return None
    return next((c for c in row.get("cells", []) if c.get(key) == target.get("column_id")), None)


def _count_candidates(stage):
    """Candidates a stage result holds: header fields (every conflicting instance counts) + item cells of real rows."""
    n = 0
    for f in ((stage or {}).get("header_fields") or {}).values():
        n += len(f["instances"]) if f.get("instances") else 1
    return n + sum(len(r.get("cells", [])) for r in _rows(stage).values())


# ------------------------------------------------------------------------------------------------------------ one candidate
_INTERP_STRUCTURAL = {"field_id", "level", "raw_value", "extraction_state", "evidence", "row_id", "column_label", "original_field_name", "instances", "interpretation_status",
                      "interpreted_value", "interpreted_type", "unit", "reason", "alternatives", "assumptions", "rule_id", "rule_version", "label_quotes", "method", "definition_source"}
_EXT_STRUCTURAL = {"field_id", "level", "raw_value", "state", "evidence", "instances", "column", "column_label"}


def _interpreted(node):
    node = node or {}
    out = {"status": node.get("interpretation_status"), "value": node.get("interpreted_value"), "type": node.get("interpreted_type"), "unit": node.get("unit"),
           "reason": node.get("reason"), "alternatives": copy.deepcopy(node.get("alternatives") or []), "assumptions": copy.deepcopy(node.get("assumptions") or []),
           "rule_id": node.get("rule_id"), "rule_version": node.get("rule_version")}
    for k in node:                                   # currency object, symbol ...: whatever Interpretation adds is carried unchanged, never dropped
        if k not in _INTERP_STRUCTURAL:
            out[k] = copy.deepcopy(node[k])
    return out


def _extraction_detail(node):
    return {k: copy.deepcopy(v) for k, v in (node or {}).items() if k not in _EXT_STRUCTURAL}


def _navigation(rec, pages):
    """Can a viewer show this candidate on the page? Uses Stage 06's own drawing rule (evidence_render.page_drawable); nothing is computed beyond it."""
    st = rec["evidence_status"]
    if st in ("location_verified", "location_partially_verified"):
        usable = [r for r in rec["references"] if r["reference_status"] != "invalid_reference" and isinstance(r["as_given"], dict) and r["as_given"].get("bbox") and isinstance(r["as_given"].get("page_number"), int)]
        if not usable:
            return {"available": False, "granularity": "none", "reason": "no usable box in the references: page-level support only"}
        why = []
        for r in usable:
            ok, reason = RN.page_drawable(pages.get(r["as_given"]["page_number"]) or {"status": None})
            if ok:
                return {"available": True, "granularity": "block", "reason": "the whole text block that contains the value (block-level, not word-level)"}
            why.append(reason)
        return {"available": False, "granularity": "none", "reason": why[0]}
    reasons = {"invalid_reference": "invalid reference: no location is offered", "missing_evidence": "no reference exists for this candidate (nothing is invented): page context only",
               "not_required": "the value is absent or not applicable: no location is expected", "not_available": "the page was not processed: nothing to locate"}
    return {"available": False, "granularity": "none", "reason": reasons.get(st, f"evidence status {st!r}: no navigation is offered")}


def _uncertainty(rec, interp, rules):
    sev = {k: v["severity"] for k, v in rules["error_codes"].items()}
    out = []

    def add(code, source, detail):
        out.append({"code": code, "severity": sev[code], "source": source, "detail": detail})

    est, ist = rec["value_status"]["extraction_state"], rec["value_status"]["interpretation_status"]
    cur = (interp or {}).get("currency")
    is_currency = rec["target"].get("field_id") == "currency" or rec["target"].get("original_field_name") == "currency"
    if est == "ambiguous" or ist == "ambiguous":
        if is_currency:
            add("CURRENCY_AMBIGUOUS", "interpretation", (interp or {}).get("reason") or "the currency is ambiguous")
        else:
            add("VALUE_AMBIGUOUS", "interpretation" if ist == "ambiguous" else "extraction", (interp or {}).get("reason") or f"extraction state {est}, interpretation status {ist}")
    if isinstance(cur, dict) and cur.get("status") == "ambiguous" and not is_currency:
        add("CURRENCY_AMBIGUOUS", "interpretation.currency", cur.get("reason") or "the bare currency symbol does not establish a currency")
    if est == "unreadable":
        add("VALUE_UNREADABLE", "extraction", "the value is on the page but could not be read")
    if est == "not_processed_failed":
        add("CANDIDATE_NOT_PROCESSED", "extraction", "this part was not processed: that is not the same as 'not present'")
    if ist == "invalid":
        add("VALUE_INVALID", "interpretation", (interp or {}).get("reason") or "invalid")
    if ist == "unsupported":
        add("VALUE_UNSUPPORTED", "interpretation", (interp or {}).get("reason") or "unsupported")
    es = rec["evidence_status"]
    failed = sorted({c["check"] for r in rec["references"] for c in r["checks"] if c["result"] == "fail"} | {c["check"] for c in rec["record_checks"] if c["result"] == "fail"})
    limited = sorted({c["check"] for r in rec["references"] for c in r["checks"] if c["result"] == "unavailable"})
    if es == "location_partially_verified":
        add("EVIDENCE_PARTIAL", "evidence", f"no check failed; could not be completed: {', '.join(limited) or 'n/a'}")
    elif es == "invalid_reference":
        add("EVIDENCE_INVALID_REFERENCE", "evidence", f"failed checks: {', '.join(failed) or 'n/a'}")
    elif es == "missing_evidence":
        add("EVIDENCE_MISSING", "evidence", "no source reference exists for this candidate")
    elif es == "not_available":
        add("EVIDENCE_NOT_AVAILABLE", "evidence", "nothing to validate: the page was not processed")
    return out


def _candidate(rec, ext_node, int_node, pages, rules):
    t = copy.deepcopy(rec["target"])
    if t["kind"] == "item_cell":
        t["catalogued"] = t.get("original_field_name") is not None
    ev = {"evidence_status": rec["evidence_status"], "location_precision": rec["location_precision"], "reference_ids": list(rec["reference_ids"]),
          "references": [{"reference_id": r["reference_id"], "reference_status": r["reference_status"], "as_given": copy.deepcopy(r["as_given"]), "checks": copy.deepcopy(r["checks"])} for r in rec["references"]],
          "record_checks": copy.deepcopy(rec["record_checks"])}
    for k in ("page_context", "note"):
        if k in rec:
            ev[k] = copy.deepcopy(rec[k])
    unc = _uncertainty(rec, int_node, rules)
    if t["kind"] == "item_cell" and not t["catalogued"]:
        unc.append({"code": "UNCATALOGUED_COLUMN", "severity": rules["error_codes"]["UNCATALOGUED_COLUMN"]["severity"], "source": "extraction",
                    "detail": f"column {t.get('column_id')!r} has no catalogue field: only the column id exists"})
    return {"evidence_id": rec["evidence_id"], "target": t, "raw_value": rec["candidate"]["raw_value"], "extraction_state": rec["candidate"]["extraction_state"],
            "interpreted": _interpreted(int_node), "value_status": copy.deepcopy(rec["value_status"]), "evidence": ev, "navigation": _navigation(rec, pages),
            "extraction_detail": _extraction_detail(ext_node), "uncertainty": unc, "provenance": copy.deepcopy(rec["provenance"])}


# ------------------------------------------------------------------------------------------------------------ consistency checks on the stage results
def check_identity(stages, digests):
    ids = {n: s.get("document_id") for n, s in stages.items() if s is not None}
    got = {n: d for n, d in digests.items() if d is not None}
    same_id = len(set(ids.values())) == 1 and None not in ids.values()
    same_dg = len(set(got.values())) <= 1 and all(_valid_digest(d) for d in got.values())
    detail = f"document ids {ids}; digests {({n: d[:12] + '...' if isinstance(d, str) else d for n, d in got.items()})}"
    return same_id and same_dg, detail, same_id, same_dg


def _assemble_candidates(evidence, extraction, interpretation, reading, rules):
    """-> (header_fields, item_tables, mismatches). mismatches = list of (check id, text) for OUT-V3 / OUT-V4 (the candidates are still assembled so the problem can be shown)."""
    pages = {p["page_number"]: p for p in reading.get("pages", [])}
    ext_rows, int_rows = _rows(extraction), _rows(interpretation)
    header, cells_by_row, mism = [], {}, []
    for rec in evidence.get("records", []):
        t = rec["target"]
        if t["kind"] == "item_cell":
            en, inn = _cell_node(ext_rows, t, "column"), _cell_node(int_rows, t, "field_id")
            e_raw, e_state = (en or {}).get("raw_value"), (en or {}).get("state")
        else:
            en, inn = _hdr_node(extraction, t), _hdr_node(interpretation, t)
            e_raw, e_state = (en or {}).get("raw_value"), ("extracted" if t["kind"] == "header_field_instance" and en else (en or {}).get("state"))
        c = _candidate(rec, en, inn, pages, rules)
        path = t["path"]
        if en is None:
            mism.append(("OUT-V3", f"{path}: no such field/cell in Extraction"))
        elif (c["raw_value"], c["extraction_state"]) != (e_raw, e_state):
            mism.append(("OUT-V3", f"{path}: Output raw/state {c['raw_value']!r}/{c['extraction_state']!r}, Extraction {e_raw!r}/{e_state!r}"))
        if inn is None:
            mism.append(("OUT-V4", f"{path}: no such field/cell in Interpretation"))
        else:
            cand = rec["candidate"]
            pairs = (("interpreted_value", "value"), ("interpreted_type", "type"), ("unit", "unit"), ("interpretation_status", "status"))
            bad = [k for k, ok in pairs if inn.get(k) != c["interpreted"][ok] or cand.get(k) != inn.get(k)]
            if (inn.get("raw_value"), inn.get("extraction_state")) != (c["raw_value"], c["extraction_state"]):
                bad.append("raw_value/extraction_state")
            if bad:
                mism.append(("OUT-V4", f"{path}: differs from Interpretation in {', '.join(bad)}"))
        if t["kind"] == "item_cell":
            cells_by_row.setdefault(t["row_id"], []).append(c)
        else:
            header.append(c)
    tables = []
    ext_chains = (extraction or {}).get("items") or []
    for i, chain in enumerate((interpretation or {}).get("items") or []):
        ech = ext_chains[i] if i < len(ext_chains) and ext_chains[i].get("table_ids") == chain.get("table_ids") else None
        rows = []
        for row in chain.get("rows", []):
            er = ext_rows.get(row.get("row_id")) or {}
            rows.append({"row_id": row.get("row_id"), "table_id": row.get("table_id"), "page_number": row.get("page_number"), "kind": er.get("kind", "row"), "alignment": row.get("alignment"),
                         "alignment_count": er.get("alignment_count"), "alignment_basis": er.get("alignment_basis"), "cells": cells_by_row.pop(row.get("row_id"), [])})
        tables.append({"table_ids": copy.deepcopy(chain.get("table_ids")), "column_ids": copy.deepcopy(chain.get("column_ids")),
                       "columns": copy.deepcopy(ech.get("columns")) if ech else None, "rows": rows})
    if cells_by_row:
        mism.append(("OUT-V2", f"evidence records for rows not present in Interpretation: {sorted(cells_by_row)}"))
    return header, tables, mism


def _all_candidates(header, tables):
    return header + [c for t in tables for r in t["rows"] for c in r["cells"]]


# ------------------------------------------------------------------------------------------------------------ vocabulary scan
def forbidden_key_paths(obj, rules, path="$"):
    """Paths of keys that mean approval / match / finding / comparison / eligibility / success. human_review is allowed only as null."""
    bad, forbidden = [], set(rules["forbidden_keys"])
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() in forbidden:
                bad.append(f"{path}.{k}")
            if k == "human_review" and v is not None:
                bad.append(f"{path}.{k} (must be null)")
            bad += forbidden_key_paths(v, rules, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            bad += forbidden_key_paths(v, rules, f"{path}[{i}]")
    return bad


def validate_schema(doc, schema=None):
    """-> list of messages ([] = valid) or None when jsonschema is not installed (the check is then UNAVAILABLE, never silently passed)."""
    try:
        import jsonschema
    except ImportError:
        return None
    v = jsonschema.Draft202012Validator(schema or load_schema())
    return [f"{'/'.join(str(p) for p in e.absolute_path) or '$'}: {e.message}" for e in sorted(v.iter_errors(doc), key=lambda e: [str(p) for p in e.absolute_path])][:20]


def compute_output_id(doc, rules):
    body = {k: v for k, v in doc.items() if k not in ("output_id", "application_supplied", "artifacts")}
    return _hash("out_", {"scheme": rules["id_scheme"]["scheme"], "document": body})


# ------------------------------------------------------------------------------------------------------------ artifacts (links to Stage 06 files; nothing is rendered here)
def _artifacts(items, base, doc_id, digest, rules):
    out = []
    for a in items or []:
        p = Path(a["path"])
        try:
            rel = p.resolve().relative_to(Path(base).resolve()).as_posix() if base else str(a["path"])
        except ValueError:
            rel = str(a["path"])
        exists = p.is_file()
        entry = {"kind": a["kind"], "file": rel, "exists": exists, "size_bytes": p.stat().st_size if exists else None, "sha256": EV.sha256_file(p) if exists else None,
                 "belongs_to": {"document_id": doc_id, "source_digest": digest},
                 "note": "listed by the caller as a Stage 06 artifact of this document; Output did not render, validate or open it (the SHA-256 lets a consumer detect a stale file)"}
        if not exists:
            entry["issue"] = {"code": "ARTIFACT_MISSING", "severity": rules["error_codes"]["ARTIFACT_MISSING"]["severity"], "detail": f"{rel} does not exist; it is not available to a consumer"}
        out.append(entry)
    return out


# ------------------------------------------------------------------------------------------------------------ the assembler
def _view_intake(intake):
    if not intake:
        return None
    md = intake.get("metadata") or {}
    return {"status": intake.get("status"), "document_id": intake.get("document_id"), "file_name": intake.get("file_name") or (intake.get("source") or {}).get("local_file"),
            "size_bytes": intake.get("size_bytes", md.get("size_bytes")), "content_sha256": intake.get("content_sha256") or md.get("content_sha256"),
            "page_count": intake.get("page_count"), "failure": copy.deepcopy(intake.get("failure"))}


def _classification(und, ext, interp):
    ident = (interp or ext or {}).get("document_identity") or {}
    if und is None or not isinstance(und.get("type_resolution"), dict):
        return {"document_type": ident.get("document_type"), "type_source": ident.get("type_source"), "type_status": ident.get("type_status") or "not_determined",
                "declared_type": copy.deepcopy(ident.get("declared_type")), "conflict": copy.deepcopy(ident.get("type_conflict")), "method": None, "status": None, "reason": None,
                "model_version": None, "predicted_type": None, "score": None, "alternatives": [], "decision_rule": None,
                "note": "no Understanding result: the document type was not determined"}
    tr = und["type_resolution"]
    ml = tr.get("ml") or {}
    cand = (tr.get("candidates") or [{}])[0]
    return {"document_type": tr.get("detected_type"), "type_source": ident.get("type_source"), "type_status": ident.get("type_status") or tr.get("status"),
            "declared_type": copy.deepcopy(ident.get("declared_type") if ident.get("declared_type") is not None else tr.get("declared_type")), "conflict": copy.deepcopy(ident.get("type_conflict") if ident.get("type_conflict") is not None else tr.get("conflict")),
            "method": tr.get("method"), "status": tr.get("status"), "reason": tr.get("reason"), "model_version": ml.get("model_version"), "predicted_type": ml.get("predicted_type"),
            "score": ({"value": ml.get("probability"), "kind": cand.get("score_kind", "probability_uncalibrated"), "threshold": (tr.get("decision_rule") or {}).get("min_probability"),
                       "calibrated": bool(ml.get("probabilities_calibrated", False))} if ml else None),
            "alternatives": [{"type": t, "score": s} for t, s in (ml.get("top") or [])], "decision_rule": copy.deepcopy(tr.get("decision_rule")),
            "note": "the score is an UNCALIBRATED classifier output: it is not a probability of correctness; below the threshold the document type stays unresolved (no guess, no rules fallback)"}


def _semantics(rules):
    return {"processed_is_not_approved": "processing_outcome describes processing only. 'processed' never means approved, commercially correct or human-reviewed.",
            "values": "raw_value is the text exactly as read; interpreted values come from Stage 05 by named rules; nothing is rounded, merged, corrected or invented here",
            "location_verified": "source LOCATION support only (the cited block exists in Reading and agrees with the quote and the candidate); NOT factual correctness, NOT human approval",
            "block_level": "a reference marks the whole text block that contains the value, not the value itself (location_precision 'block')",
            "value_vs_evidence": "value_status (extraction state, interpretation status) and evidence_status are separate: an ambiguous value with a valid location is still ambiguous",
            "score": "the classifier score is uncalibrated and is not a probability of correctness",
            "missing_is_not_zero": "not_present, not_applicable and not_processed_failed are different from an empty or zero value and from each other",
            "not_covered": "fields not listed under not_covered.coverage are not covered for this document type: no state is claimed (not covered is not missing)",
            "no_human_review": "human_review is always null here: an application records any human decision separately; Output holds no approval vocabulary",
            "application_supplied": "attempt_id, document_version_id and processor_profile_revision are echo-only labels passed by a trusted caller; they never replace the SHA-256 digest or the evidence identity and are never generated here",
            "output_id": "a content identity of the delivered facts (see config/output_rules.json id_scheme); it is not an approval and not a Backend id",
            "scope": "internal provisional out-0.1: not the Backend-AI interface, not the Ragab-Asmaa contract (OI-01), not a production schema; no comparison, matching or findings are produced",
            "data": "all documents used so far are synthetic; nothing here is a statement about real-world accuracy",
            "not_implemented": rules["not_implemented"]}


def _page_issues(reading, rules):
    sev = lambda c: rules["error_codes"][c]["severity"]  # noqa: E731
    out = []
    for p in (reading or {}).get("pages", []):
        n, st, ocr = p.get("page_number"), p.get("status"), p.get("needs_ocr")
        if st == "failed":
            out.append({"code": "PAGE_FAILED", "severity": sev("PAGE_FAILED"), "stage": "reading", "target": f"page {n}", "detail": f"Reading could not read page {n}: {(p.get('failure') or {}).get('message')}"})
        elif ocr == "yes":
            out.append({"code": "PAGE_NEEDS_OCR", "severity": sev("PAGE_NEEDS_OCR"), "stage": "reading", "target": f"page {n}", "detail": f"page {n} has no usable text layer (status {st}); it was not read"})
        elif ocr == "possible":
            out.append({"code": "PAGE_POSSIBLY_NEEDS_OCR", "severity": sev("PAGE_POSSIBLY_NEEDS_OCR"), "stage": "reading", "target": f"page {n}", "detail": f"page {n} may need OCR (status {st})"})
        if p.get("rotation", 0):
            out.append({"code": "PAGE_ROTATED", "severity": sev("PAGE_ROTATED"), "stage": "reading", "target": f"page {n}", "detail": f"page {n} has rotation {p['rotation']}: boxes are in unrotated space (OI-25) and are not drawn"})
    return out


def build_output(reading, understanding=None, extraction=None, interpretation=None, evidence=None, intake=None, pdf_path=None, artifacts=None, artifact_base=None,
                 application_supplied=None, rules=None):
    """The Output document (dict, schema out-0.1) for ONE document. Read-only: no argument is modified. Raises ValueError only for a caller error (a result of the wrong stage, a missing
    stage result while the earlier ones succeeded, a malformed application-supplied label); every problem in the DATA is reported inside the document."""
    rules = rules or load_rules()
    app = check_application_supplied(application_supplied, rules)
    given = {"reading": reading, "understanding": understanding, "extraction": extraction, "interpretation": interpretation, "evidence": evidence}
    for name, obj in given.items():
        if obj is not None and (not isinstance(obj, dict) or obj.get("stage") != STAGE_KIND[name]):
            raise ValueError(f"Output needs the {name} result (stage == {STAGE_KIND[name]!r}); got {obj.get('stage') if isinstance(obj, dict) else type(obj).__name__!r}")
    iv = _view_intake(intake)
    intake_rejected = iv is not None and iv["status"] != "accepted"
    if reading is None and not intake_rejected:
        raise ValueError("Output needs the Reading result (only a rejected Intake record can stand in for it)")
    reading_ok = reading is not None and reading.get("status") in ("completed", "completed_with_failures")
    if reading_ok and any(given[n] is None for n in ("understanding", "extraction", "interpretation", "evidence")):
        raise ValueError("Output needs the Understanding, Extraction, Interpretation and Evidence results of a document that Reading read")
    sev = lambda c: rules["error_codes"][c]["severity"]  # noqa: E731

    def issue(code, stage, detail, target=None):
        d = {"code": code, "severity": sev(code), "stage": stage, "detail": detail}
        if target is not None:
            d["target"] = target
        return d

    statuses = {"intake": iv["status"] if iv else None, "reading": (reading or {}).get("status"), "understanding": (understanding or {}).get("status"), "extraction": (extraction or {}).get("status"),
                "interpretation": (interpretation or {}).get("status"), "evidence": (evidence or {}).get("status")}
    errors, checks = [], []
    stages = {n: s for n, s in (("reading", reading), ("understanding", understanding), ("extraction", extraction), ("interpretation", interpretation), ("evidence", evidence)) if s is not None}
    digests = {"reading": (reading or {}).get("intake_content_sha256"), "evidence": ((evidence or {}).get("source_identity") or {}).get("source_digest", {}).get("value"),
               "intake": iv["content_sha256"] if iv else None}
    if iv and iv["document_id"] is not None:
        stages["intake"] = {"document_id": iv["document_id"]}
    ok_id, id_detail, same_id, same_dg = check_identity(stages, digests)
    doc_id = next((s.get("document_id") for s in stages.values() if s.get("document_id")), None)
    digest = next((d for d in (digests["reading"], digests["evidence"], digests["intake"]) if _valid_digest(d)), None)
    # --- the offered PDF file (OUT-V6)
    out_file = {"status": "not_checked", "file": None, "computed_sha256": None}
    if pdf_path is not None:
        out_file["file"] = Path(pdf_path).name
        try:
            got = EV.sha256_file(pdf_path)
        except OSError as err:
            out_file.update(status="unreadable", detail=f"{type(err).__name__}: {err}")
        else:
            out_file["computed_sha256"] = got
            out_file["status"] = "no_recorded_digest" if digest is None else ("verified" if got == digest else "digest_mismatch")
    ev_check = ((evidence or {}).get("source_identity") or {}).get("source_file_check") or {"status": "not_checked"}
    mismatch = ev_check.get("status") == "digest_mismatch" or out_file["status"] == "digest_mismatch"
    if mismatch:
        binding = "digest_mismatch"
    elif digest is None:
        binding = "no_digest"
    elif ev_check.get("status") == "verified" or out_file["status"] == "verified":
        binding = "bound_and_rechecked"
    else:
        binding = "bound_not_rechecked"
    # --- outcome
    outcome, reason, codes = None, None, []
    unknown = [f"{n} status {s!r}" for n, s in statuses.items() if s is not None and s not in KNOWN_STATUS[n]]
    ext_status = statuses["extraction"]
    cand_visible = False
    if intake_rejected:
        outcome, reason = "failed", f"Intake rejected the file ({(iv['failure'] or {}).get('code')}): nothing was read"
        errors.append(issue("INTAKE_REJECTED", "intake", f"{(iv['failure'] or {}).get('code')}: {(iv['failure'] or {}).get('message')}"))
    elif unknown:
        outcome, reason = "failed", f"unknown stage status: {'; '.join(unknown)}"
        errors.append(issue("UNKNOWN_STAGE_STATUS", "output", reason))
    elif not reading_ok:
        outcome, reason = "failed", f"Reading status '{statuses['reading']}': {(reading.get('failure') or {}).get('message')}"
        errors.append(issue("READING_FAILED", "reading", reason))
    elif not ok_id or statuses["evidence"] == "rejected_inputs":
        outcome, reason = "rejected_inputs", "the stage results do not describe the same document: nothing is delivered"
        errors.append(issue("INPUTS_DIFFERENT_DOCUMENTS", "output", id_detail if not ok_id else f"Evidence rejected its inputs: {evidence.get('reason')}"))
    elif mismatch:
        outcome, reason = "rejected_inputs", "the offered PDF file is not the document that was read (SHA-256 differs): candidates are withheld, evidence is never migrated to another file"
        errors.append(issue("SOURCE_DIGEST_MISMATCH", "evidence" if ev_check.get("status") == "digest_mismatch" else "output",
                            f"recorded {digest}; offered file {(ev_check.get('computed_sha256') if ev_check.get('status') == 'digest_mismatch' else out_file['computed_sha256'])}"))
    elif ext_status in ("type_unresolved", "unsupported_type"):
        outcome, reason = "not_processed", f"extraction status '{ext_status}': {extraction.get('reason')}. Safe refusal: no candidate is delivered"
        errors.append(issue("TYPE_UNRESOLVED" if ext_status == "type_unresolved" else "TYPE_UNSUPPORTED", "extraction", extraction.get("reason") or ext_status))
    elif ext_status == "not_processed":
        ocr = any(p.get("needs_ocr") == "yes" for p in reading.get("pages", []))
        outcome = "not_processed" if ocr else "failed"
        reason = f"Extraction did not process the document: {extraction.get('reason')}"
        errors.append(issue("EXTRACTION_NOT_PROCESSED", "extraction", extraction.get("reason") or "not_processed"))
    elif statuses["interpretation"] != "interpreted" or statuses["evidence"] != "evidenced":
        outcome, reason = "failed", f"a later stage did not complete: interpretation '{statuses['interpretation']}', evidence '{statuses['evidence']}'"
        errors.append(issue("STAGE_NOT_COMPLETED", "interpretation" if statuses["interpretation"] != "interpreted" else "evidence", f"{reason}; Evidence reason: {(evidence or {}).get('reason')}"))
    else:
        cand_visible = True
    # --- candidates and the cross-stage checks
    header, tables, mism = [], [], []
    ev_summary = (evidence or {}).get("summary") or {}
    _ck(checks, "OUT-V1", "pass" if ok_id else "fail", id_detail)
    if cand_visible:
        header, tables, mism = _assemble_candidates(evidence, extraction, interpretation, reading, rules)
        allc = _all_candidates(header, tables)
        ids = [c["evidence_id"] for c in allc]
        recs = evidence.get("records", [])
        v2 = []
        if len(ids) != len(set(ids)) or len(ids) != len(recs) or set(ids) != {r["evidence_id"] for r in recs}:
            v2.append(f"{len(ids)} candidates in Output, {len(recs)} Evidence records")
        if len(recs) != ev_summary.get("records") or len(recs) != len(evidence.get("index") or {}):
            v2.append(f"records {len(recs)}, summary {ev_summary.get('records')}, index {len(evidence.get('index') or {})}")
        if _sorted_counts(c["evidence"]["evidence_status"] for c in allc) != (ev_summary.get("evidence_status") or {}):
            v2.append("evidence status counts differ from Evidence's summary")
        v2 += [m[1] for m in mism if m[0] == "OUT-V2"]
        _ck(checks, "OUT-V2", "fail" if v2 else "pass", "; ".join(v2) or f"{len(ids)} records appear exactly once; counts equal Evidence's summary and index")
        for cid, label in (("OUT-V3", "raw value and extraction state equal Extraction's"), ("OUT-V4", "interpreted value, type, unit and status equal Interpretation's and Evidence's")):
            bad = [m[1] for m in mism if m[0] == cid]
            _ck(checks, cid, "fail" if bad else "pass", "; ".join(bad[:5]) or f"all {len(allc)} candidates: {label}")
        bad5 = [i for i in ids if EV.resolve(evidence, i, expected_source_digest=digest, expected_document_id=doc_id)["status"] != "resolved"]
        _ck(checks, "OUT-V5", "fail" if bad5 else "pass", f"{len(bad5)} evidence ids do not resolve with the document's own digest" if bad5 else f"all {len(ids)} evidence ids resolve (Stage 06 resolve()) with the document's own digest and id")
        n_ext = _count_candidates(extraction)
        _ck(checks, "OUT-V9", "pass" if n_ext == len(allc) == _count_candidates(interpretation) else "fail", f"Extraction {n_ext}, Interpretation {_count_candidates(interpretation)}, Output {len(allc)} candidates")
    else:
        for cid in ("OUT-V2", "OUT-V3", "OUT-V4", "OUT-V5", "OUT-V9"):
            _ck(checks, cid, "not_applicable", "no candidates are delivered for this outcome")
    _ck(checks, "OUT-V6", {"verified": "pass", "digest_mismatch": "fail", "not_checked": "not_applicable"}.get(out_file["status"], "unavailable"),
        {"verified": "the offered PDF re-hashes to the recorded digest", "digest_mismatch": f"the offered PDF's SHA-256 {out_file['computed_sha256']} differs from the recorded digest {digest}",
         "not_checked": "no PDF was offered to Output in this run" + (f" (Evidence's own file check: {ev_check.get('status')})" if ev_check.get("status") != "not_checked" else "")}.get(out_file["status"], f"cannot compare: {out_file.get('detail') or out_file['status']}"))
    not_interp = statuses["interpretation"] is not None and statuses["interpretation"] != "interpreted"
    n_rec = len((evidence or {}).get("records") or [])
    if not_interp:
        _ck(checks, "OUT-V8", "fail" if (header or tables or n_rec) else "pass", f"interpretation status '{statuses['interpretation']}': candidates delivered {len(_all_candidates(header, tables))}, Evidence records {n_rec} (both must be 0)")
    else:
        _ck(checks, "OUT-V8", "not_applicable", "the document was interpreted (or never reached Interpretation)")
    # --- the page-level facts
    pages = [{"page_number": p.get("page_number"), "status": p.get("status"), "needs_ocr": p.get("needs_ocr"), "rotation": p.get("rotation", 0), "width": p.get("width"), "height": p.get("height"),
              "non_space_chars": p.get("non_space_chars"), "text_blocks": len([b for b in p.get("blocks", []) if b.get("type") == "text"]), "tables": len(p.get("tables", [])), "failure": copy.deepcopy(p.get("failure"))}
             for p in (reading or {}).get("pages", [])]
    page_issues = _page_issues(reading, rules) if reading_ok else []
    if cand_visible:
        partial_why = [i for i in page_issues if i["code"] in ("PAGE_FAILED", "PAGE_NEEDS_OCR", "PAGE_POSSIBLY_NEEDS_OCR")]
        notproc = [c for c in _all_candidates(header, tables) if c["extraction_state"] == "not_processed_failed"]
        if statuses["reading"] == "completed_with_failures" or partial_why or ext_status == "partial" or notproc:
            outcome, reason = "partial", "delivered, but part of the document was not processed (" + ("; ".join(sorted({i["code"] for i in partial_why} | ({"CANDIDATE_NOT_PROCESSED"} if notproc else set()) | ({"extraction partial"} if ext_status == "partial" else set())))) + "): see errors and attention"
        else:
            outcome, reason = "processed", "every stage reached its normal status. This is processing only: not approved, not commercially correct, not human-reviewed"
    errors += page_issues
    if evidence is not None and statuses["evidence"] == "evidenced":
        errors.append(issue("APPLICATION_VERSION_NOT_SUPPLIED", "evidence", "application_document_version is null: the content digest is the only version token of this standalone MVP"))
    if binding == "bound_not_rechecked" and statuses["evidence"] in ("evidenced", "not_evidenced"):
        errors.append(issue("SOURCE_NOT_RECHECKED", "output", "no PDF file was offered, so the digest recorded by Intake was not re-hashed in this run"))
    if binding == "no_digest" and not intake_rejected:
        errors.append(issue("NO_SOURCE_DIGEST", "output", "no valid SHA-256 digest is recorded"))
    unmapped = []
    if cand_visible:
        for u in (extraction or {}).get("unmapped_candidates") or []:
            unmapped.append(copy.deepcopy(u))
            errors.append(issue("UNMAPPED_LABEL", "extraction", f"label {u.get('label_quote')!r} with value {u.get('value_raw')!r} maps to no field of this type", target=u.get("label_id")))
    art = _artifacts(artifacts, artifact_base, doc_id, digest, rules)
    allc = _all_candidates(header, tables)
    att_rules = rules["attention_reasons"]
    needs = []
    for c in allc:
        why = []
        if c["extraction_state"] in att_rules["extraction_state"]:
            why.append(f"extraction_state={c['extraction_state']}")
        if c["value_status"]["interpretation_status"] in att_rules["interpretation_status"]:
            why.append(f"interpretation_status={c['value_status']['interpretation_status']}")
        if c["evidence"]["evidence_status"] in att_rules["evidence_status"]:
            why.append(f"evidence_status={c['evidence']['evidence_status']}")
        cur = c["interpreted"].get("currency")
        if isinstance(cur, dict) and cur.get("status") == "ambiguous":
            why.append("interpreted.currency.status=ambiguous")
        if why:
            needs.append({"evidence_id": c["evidence_id"], "target_path": c["target"]["path"], "reasons": why, "codes": [u["code"] for u in c["uncertainty"] if u["severity"] != "info"]})
    attention = {"candidates": len(allc), "header_candidates": len(header), "item_cells": len(allc) - len(header), "item_rows": sum(len(t["rows"]) for t in tables),
                 "by_extraction_state": _sorted_counts(c["extraction_state"] for c in allc), "by_interpretation_status": _sorted_counts(c["value_status"]["interpretation_status"] for c in allc),
                 "by_evidence_status": _sorted_counts(c["evidence"]["evidence_status"] for c in allc), "needs_attention": needs, "unmapped_labels": len(unmapped),
                 "pages_needing_ocr": [p["page_number"] for p in pages if p["needs_ocr"] == "yes"], "pages_failed": [p["page_number"] for p in pages if p["status"] == "failed"],
                 "pages_rotated": [p["page_number"] for p in pages if p["rotation"]],
                 "note": "counts and reasons are mechanical; they are not a verdict, not a success rate and not a quality score"}
    cov = copy.deepcopy((extraction or {}).get("coverage")) if cand_visible else None
    doc = {"schema": {"name": "globiq.document_output", "version": SCHEMA_VERSION, "status": "INTERNAL PROVISIONAL - NLP-internal result contract", "provisional": True,
                      "note": "not the Backend-AI interface, not the Ragab-Asmaa contract (OI-01), not a production schema, API or database contract"},
           "output_id": None,
           "output_status": {"processing_outcome": outcome, "reason": reason, "source_binding": binding, "stage_statuses": statuses, "human_review": None,
                             "note": "processing_outcome describes processing only; it is not approval and not a business judgement"},
           "document": {"document_id": doc_id, "file_name": ((reading or {}).get("source") or {}).get("local_file") or (iv or {}).get("file_name"), "page_count": (reading or {}).get("page_count") if reading_ok else (iv or {}).get("page_count"),
                        "source": copy.deepcopy((reading or {}).get("source"))},
           "source_identity": {"document_id": doc_id, "source_digest": {"algorithm": "sha256", "value": digest, "origin": "SHA-256 of the exact PDF bytes, recorded by Intake and carried by Reading"},
                               "evidence_source_version": f"sha256:{digest}" if digest else None,
                               "application_document_version": ((evidence or {}).get("source_identity") or {}).get("application_document_version"),
                               "note": "the digest is a content token, not a business versioning system; application_document_version is null until the application supplies one",
                               "evidence_file_check": copy.deepcopy(ev_check), "output_file_check": out_file},
           "application_supplied": app,
           "classification": _classification(understanding, extraction, interpretation),
           "pages": pages, "reading_summary": copy.deepcopy((reading or {}).get("summary")) if reading_ok else None,
           "header_fields": header, "item_tables": tables,
           "not_covered": {"coverage": cov, "unmapped_candidates": unmapped,
                           "note": "fields outside coverage are not covered for this document type (no state is claimed); an unmapped candidate's reference is exactly as Extraction gave it and is NOT validated by Stage 06"},
           "interpretation_context": copy.deepcopy((interpretation or {}).get("context")) if cand_visible else None,
           "attention": attention, "consistency_checks": checks, "errors": errors, "artifacts": art,
           "stage_versions": {"reading": f"{((reading or {}).get('reader') or {}).get('library')} {((reading or {}).get('reader') or {}).get('version')}" if reading else None,
                              "understanding": {"method": ((understanding or {}).get("type_resolution") or {}).get("method"), "model_version": (((understanding or {}).get("type_resolution") or {}).get("ml") or {}).get("model_version"),
                                                "config_version": (understanding or {}).get("config_version")} if understanding else None,
                              "extraction": {"version": extraction.get("version"), "config_version": extraction.get("config_version")} if extraction else None,
                              "interpretation": {"version": interpretation.get("version"), "rules_version": interpretation.get("rules_version")} if interpretation else None,
                              "evidence": {"version": evidence.get("version"), "rules_version": evidence.get("rules_version")} if evidence else None,
                              "output": {"stage_version": VERSION, "rules_version": rules["rules_version"], "schema_version": SCHEMA_VERSION}},
           "semantics": _semantics(rules)}
    # --- checks that need the finished document: vocabulary (V7) and schema (V10)
    doc["output_id"] = "out_" + "0" * 16                # placeholder so the schema check sees a well-formed id; the real id is computed last
    _ck(checks, "OUT-V7", "pass", "provisional")
    _ck(checks, "OUT-V10", "pass", "provisional")
    bad7 = forbidden_key_paths(doc, rules)
    sch = validate_schema(doc)
    checks[-2].update(result="fail" if bad7 else "pass", detail=f"forbidden keys: {bad7[:5]}" if bad7 else "no key means approval, match, finding, comparison, eligibility or success; human_review is null")
    checks[-1].update(result="unavailable" if sch is None else ("fail" if sch else "pass"),
                      detail="jsonschema is not installed: the schema check could not be run" if sch is None else (f"schema errors: {sch[:3]}" if sch else "the document validates against out-0.1.schema.json"))
    checks.sort(key=lambda c: int(c["check"].split("-V")[1]))
    failed = [c for c in checks if c["result"] == "fail" and c["check"] not in ("OUT-V1", "OUT-V6")]
    if failed:                                        # an internal inconsistency: the outcome is failed; candidates are withheld, the reasons are shown
        if cand_visible:
            doc["header_fields"], doc["item_tables"], doc["not_covered"]["unmapped_candidates"], doc["not_covered"]["coverage"], doc["interpretation_context"] = [], [], [], None, None
            doc["attention"] = dict(attention, candidates=0, header_candidates=0, item_cells=0, item_rows=0, by_extraction_state={}, by_interpretation_status={}, by_evidence_status={}, needs_attention=[], unmapped_labels=0)
        doc["output_status"].update(processing_outcome="failed", reason=f"cross-stage consistency check failed ({', '.join(c['check'] for c in failed)})" + (": candidates are withheld" if cand_visible else ""))
        doc["errors"] = [e for e in doc["errors"] if e["code"] != "UNMAPPED_LABEL"] + [issue("CONSISTENCY_CHECK_FAILED", "output", f"{c['check']}: {c['detail']}") for c in failed]
    if sch is None:
        doc["errors"].append(issue("CONSISTENCY_CHECK_UNAVAILABLE", "output", "OUT-V10 could not be run: jsonschema is not installed"))
    doc["output_id"] = compute_output_id(doc, rules)
    return doc


# ------------------------------------------------------------------------------------------------------------ validating an Output file (--check)
def validate_output(doc, rules=None):
    """Independent verification of a finished Output document: schema, vocabulary, content identity and internal counts. -> list of check dicts (result pass | fail | unavailable)."""
    rules = rules or load_rules()
    checks = []
    if not isinstance(doc, dict):
        return [{"check": "CHK-1", "result": "fail", "detail": "the file does not hold one JSON object"}]
    sch = validate_schema(doc)
    _ck(checks, "CHK-1", "unavailable" if sch is None else ("fail" if sch else "pass"), "jsonschema is not installed" if sch is None else ("; ".join(sch[:3]) if sch else "validates against out-0.1.schema.json"))
    bad = forbidden_key_paths(doc, rules)
    _ck(checks, "CHK-2", "fail" if bad else "pass", f"forbidden keys: {bad[:5]}" if bad else "no key means approval, match, finding, comparison, eligibility or success; human_review is null")
    try:
        want = compute_output_id(doc, rules)
    except (TypeError, ValueError) as err:
        want = None
        _ck(checks, "CHK-3", "fail", f"cannot compute the content identity: {err}")
    else:
        _ck(checks, "CHK-3", "pass" if want == doc.get("output_id") else "fail",
            "output_id equals the content identity" if want == doc.get("output_id") else f"output_id {doc.get('output_id')} differs from the content identity {want}: the document was changed after it was produced")
    try:
        allc = _all_candidates(doc.get("header_fields") or [], doc.get("item_tables") or [])
        att = doc.get("attention") or {}
        ok = att.get("candidates") == len(allc) and att.get("by_evidence_status") == _sorted_counts(c["evidence"]["evidence_status"] for c in allc) and len({c["evidence_id"] for c in allc}) == len(allc)
        _ck(checks, "CHK-4", "pass" if ok else "fail", f"{len(allc)} candidates; attention counts {'equal' if ok else 'DIFFER from'} the candidates")
        refused = (doc.get("output_status") or {}).get("processing_outcome") in ("not_processed", "failed", "rejected_inputs")
        _ck(checks, "CHK-5", "fail" if refused and allc else "pass", "a refused / failed / rejected document must have zero candidates" if refused and allc else "candidates agree with the processing outcome")
    except (TypeError, KeyError) as err:
        _ck(checks, "CHK-4", "fail", f"the candidate structure is damaged: {type(err).__name__}: {err}")
    return checks


# ------------------------------------------------------------------------------------------------------------ chain + CLI
def run_chain_pdf(pdf, declared_type=None, models_dir=None, report_dir=None, application_supplied=None, artifact_base=None):
    """PDF -> Intake (file validation) -> Reading -> Understanding (ACTIVE ML) -> Extraction -> Interpretation -> Evidence -> Output. Raises RuntimeError when the ML model is missing (no fallback)."""
    for sub in ("intake", "reading", "understanding", "extraction", "interpretation"):
        sys.path.insert(0, str(ROOT / sub))
    import extraction_stage
    import intake_stage
    import interpretation_stage
    import pipeline
    import reading_stage
    data = Path(pdf).read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    base = {"stage": "intake (local validation only; NOT a dataset fetch)", "document_id": "doc_" + sha[:12], "file_name": Path(pdf).name, "size_bytes": len(data), "content_sha256": sha}
    try:
        meta, warnings = intake_stage.validate_pdf_bytes(data)
    except intake_stage.IntakeError as err:
        intake = dict(base, status="rejected", failure={"code": err.code, "message": err.message})
        return {"intake": intake, "output": build_output(None, intake=intake, application_supplied=application_supplied, rules=load_rules())}
    intake = dict(base, status="accepted", failure=None, page_count=meta["page_count"], pdf_format=meta["pdf_format"], is_encrypted=meta["is_encrypted"], is_repaired=meta["is_repaired"], warnings=warnings)
    config = pipeline.load_config(models_dir=models_dir)                # RuntimeError when the model is missing: no rules fallback
    reading = reading_stage.read_document(reading_stage.local_pdf_record(pdf))
    und, ext, interp, ev = EV.run_chain(reading, config, extraction_stage.load_rules(), interpretation_stage.load_rules(), declared_type, pdf_path=pdf, rules=EV.load_rules())
    arts = []
    if report_dir:
        info = RN.write_report_files(ev, reading, pdf, report_dir)
        arts.append({"kind": "evidence_report_html", "path": info["html"]})
        if (info.get("annotated_pdf") or {}).get("written"):
            arts.append({"kind": "evidence_annotated_pdf", "path": info["annotated_pdf"]["written"]})
    out = build_output(reading, und, ext, interp, ev, intake=intake, pdf_path=pdf, artifacts=arts, artifact_base=artifact_base, application_supplied=application_supplied)
    return {"intake": intake, "reading": reading, "understanding": und, "extraction": ext, "interpretation": interp, "evidence": ev, "output": out}


def _load_json(path, what):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        data = data[0] if isinstance(data, list) and len(data) == 1 and isinstance(data[0], dict) else data
        if isinstance(data, list):
            raise ValueError("the file holds several results; give a file with exactly one")
        return data
    except (OSError, ValueError) as err:
        print(f"ERROR: cannot read the {what} file '{path}': {type(err).__name__}: {err}", file=sys.stderr)
        sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description="Stage 07 - Output: one complete canonical JSON (out-0.1, internal provisional) per processed input, assembled read-only from Stages 01-06.")
    ap.add_argument("--pdf", help="local PDF: Intake -> Reading -> Understanding (ML) -> Extraction -> Interpretation -> Evidence -> Output (the PDF is also re-hashed)")
    for n in ("reading", "understanding", "extraction", "interpretation", "evidence", "intake"):
        ap.add_argument(f"--{n}-json", help=f"the {n.capitalize()} result (JSON){' - optional' if n == 'intake' else ''}")
    ap.add_argument("--source-pdf", help="optional with the JSON files: re-hash this PDF and compare with the recorded digest")
    ap.add_argument("--evidence-report-html", help="existing Stage 06 HTML report to list under artifacts (JSON mode)")
    ap.add_argument("--evidence-annotated-pdf", help="existing Stage 06 annotated PDF to list under artifacts (JSON mode)")
    ap.add_argument("--report-dir", help="with --pdf: also write the Stage 06 HTML report and annotated PDF copy here and list them under artifacts")
    ap.add_argument("--attempt-id", help="application-supplied label (echoed, never generated)")
    ap.add_argument("--document-version-id", help="application-supplied label (echoed, never generated)")
    ap.add_argument("--processor-profile-revision", help="application-supplied label (echoed, never generated)")
    ap.add_argument("--declared-type")
    ap.add_argument("--models-dir")
    ap.add_argument("--summary", action="store_true", help="print the human-readable summary instead of the JSON")
    ap.add_argument("--out", help="write the Output JSON here")
    ap.add_argument("--summary-out", help="write the Markdown summary here")
    ap.add_argument("--check", metavar="OUTPUT_JSON", help="verify an existing Output file (schema, vocabulary, content identity, counts) and exit")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rules = load_rules()
    if args.check:
        doc = _load_json(args.check, "Output")
        res = validate_output(doc, rules)
        for c in res:
            print(f"{c['check']} {c['result']:<12}{c['detail']}")
        bad = [c for c in res if c["result"] == "fail"]
        print(f"CHECK RESULT: {'FAIL' if bad else 'PASS'} ({sum(c['result'] == 'pass' for c in res)} passed, {len(bad)} failed, {sum(c['result'] == 'unavailable' for c in res)} unavailable)")
        sys.exit(1 if bad else 0)
    jsons = {n: getattr(args, f"{n}_json") for n in ("reading", "understanding", "extraction", "interpretation", "evidence")}
    if args.pdf and (any(jsons.values()) or args.intake_json):
        ap.error("give either --pdf or the JSON files, not both (use --source-pdf with the JSON files)")
    if not args.pdf and not all(jsons.values()):
        ap.error("give --pdf, or all of --reading-json, --understanding-json, --extraction-json, --interpretation-json and --evidence-json")
    supplied = {k: v for k, v in (("attempt_id", args.attempt_id), ("document_version_id", args.document_version_id), ("processor_profile_revision", args.processor_profile_revision)) if v is not None}
    base = Path(args.out).resolve().parent if args.out else None
    try:
        if args.pdf:
            try:
                res = run_chain_pdf(args.pdf, args.declared_type, args.models_dir, args.report_dir, supplied, artifact_base=base)
            except RuntimeError as err:
                print(f"ERROR: {err}", file=sys.stderr)
                sys.exit(2)
            except OSError as err:
                print(f"ERROR: cannot read '{args.pdf}': {type(err).__name__}: {err}", file=sys.stderr)
                sys.exit(2)
            doc = res["output"]
        else:
            arts = [{"kind": k, "path": p} for k, p in (("evidence_report_html", args.evidence_report_html), ("evidence_annotated_pdf", args.evidence_annotated_pdf)) if p]
            doc = build_output(_load_json(jsons["reading"], "Reading"), _load_json(jsons["understanding"], "Understanding"), _load_json(jsons["extraction"], "Extraction"),
                               _load_json(jsons["interpretation"], "Interpretation"), _load_json(jsons["evidence"], "Evidence"),
                               intake=_load_json(args.intake_json, "Intake") if args.intake_json else None, pdf_path=args.source_pdf, artifacts=arts, artifact_base=base, application_supplied=supplied)
    except ValueError as err:
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(2)
    sys.path.insert(0, str(HERE))
    import output_summary
    text = output_summary.render_summary(doc)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.summary_out:
        Path(args.summary_out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.summary_out).write_text(text, encoding="utf-8")
    print(text if args.summary else json.dumps(doc, indent=2, ensure_ascii=False))
    sys.exit(0 if doc["output_status"]["processing_outcome"] in ("processed", "partial") else 1)


if __name__ == "__main__":
    main()
