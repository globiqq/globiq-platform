"""E2 - Header (document-level) fields from heading/value candidates and Understanding's party roles.

For a SUPPORTED type (config/extraction_rules.json) every listed field gets exactly one entry:
  extracted     one value (several headings giving the SAME raw value are kept as several evidence entries)
  ambiguous     different raw values for the same field, an ambiguous label-value association, a role with
                conflicting or ambiguous evidence, a bare currency symbol, an Incoterms code without its heading
  not_present   none of the field's headings was found on the pages that were processed, all pages were processed,
                and the type is resolved; `basis` says exactly that (only configured wordings are recognised)
  not_processed_failed   pages were not processed (for example they need OCR): absence cannot be claimed (FS3)
A field the type does not list is NOT reported with a state: `not_covered` (coverage, not a field state).

Raw values only: dates stay as printed, amounts keep their symbol and separators, nothing is converted or inferred.
"""
import re

from matching_view import fold

_CODE3 = re.compile(r"(?:^|[\s(\d])([A-Z]{3})(?=[\s)]|$)")
_SYMBOL = re.compile(r"[$€£¥]")


def _instance(field_id, level, state, raw=None, evidence=None, **extra):
    out = {"field_id": field_id, "level": level, "raw_value": raw, "state": state, "evidence": evidence or []}
    out.update({k: v for k, v in extra.items() if v is not None})
    return out


def _from_candidates(field_id, level, cands, definition):
    usable = [c for c in cands if c["value_raw"] is not None]
    if not usable:
        heads = [c["label_evidence"] for c in cands]
        return _instance(field_id, level, "not_present", evidence=heads, definition_source=definition,
                         basis="the heading was found but no value is printed with it (FS7: it does not take a neighbour's value)",
                         label_quotes=[c["label_quote"] for c in cands])
    raws = []
    for c in usable:
        if c["value_raw"] not in raws:
            raws.append(c["value_raw"])
    evidence = [c["value_evidence"] for c in usable]
    labels = [c["label_quote"] for c in usable]
    if len(raws) > 1:
        return _instance(field_id, level, "ambiguous", evidence=evidence, alternatives=raws, label_quotes=labels,
                         ambiguity_reason="the same field's headings give different values; none is chosen",
                         definition_source=definition)
    if any(c["alternatives"] for c in usable):
        return _instance(field_id, level, "ambiguous", raws[0], evidence, label_quotes=labels,
                         alternatives=raws + [a for c in usable for a in c["alternatives"]],
                         ambiguity_reason="two blocks are equally close to the heading", definition_source=definition)
    return _instance(field_id, level, "extracted", raws[0], evidence, label_quotes=labels,
                     method=usable[0]["method"], definition_source=definition)


def _currency(fields, catalog_basis):
    amount_fields = ["total_value", "total_after_tax", "subtotal", "total_before_tax", "tax_amount", "freight_charge", "declared_value"]
    seen = []
    for fid in amount_fields:
        f = fields.get(fid)
        if not f or f["state"] != "extracted":
            continue
        raw = f["raw_value"] if f["raw_value"] is not None else "\n".join(i["raw_value"] for i in f.get("instances", []))
        codes = _CODE3.findall(raw)
        symbols = _SYMBOL.findall(raw)
        if codes or symbols:
            seen.append((fid, codes[0] if codes else symbols[0], "code" if codes else "symbol", f["evidence"]))
    if not seen:
        any_amount = any(fields.get(fid) and fields[fid]["state"] == "extracted" for fid in amount_fields)
        return _instance("currency", "header", "not_present",
                         basis=("amounts are printed without a currency symbol or code" if any_amount
                                else "no amount with a currency was found"), definition_source=catalog_basis)
    marks = {s[1] for s in seen}
    first = seen[0]
    if len(marks) > 1:
        return _instance("currency", "header", "ambiguous", evidence=[e for s in seen for e in s[3]], alternatives=sorted(marks),
                         ambiguity_reason="different currency marks on different amounts", definition_source=catalog_basis)
    if first[2] == "symbol":
        return _instance("currency", "header", "ambiguous", first[1], first[3], source_field=first[0],
                         ambiguity_reason="only a currency symbol is printed; a bare symbol does not establish a currency "
                                          "(guide 6.4, record_requirements). Interpretation decides, with its own evidence.",
                         definition_source=catalog_basis)
    return _instance("currency", "header", "extracted", first[1], first[3], source_field=first[0], definition_source=catalog_basis)


def _incoterms(reading, cands, rules, definition):
    labelled = [c for c in cands if c["label_id"] == "lbl_incoterms"]
    if labelled:
        return _from_candidates("incoterms", "header", labelled, definition)
    codes = set(rules["incoterms_codes"]["codes"])
    hits = []
    for page in reading.get("pages", []):
        if page.get("status") != "text_readable":
            continue
        for b in page["blocks"]:
            for line in (b.get("text") or "").splitlines():
                for token in re.findall(r"\b[A-Z]{3}\b", line):
                    if token in codes:
                        hits.append({"document_id": reading.get("document_id"), "document_version": None, "page_number": page["page_number"],
                                     "block_orders": [b["order"]], "quote": line.strip(), "bbox": list(b["bbox"]), "location_precision": "block"})
    if hits:
        return _instance("incoterms", "header", "ambiguous", hits[0]["quote"], hits, definition_source=definition,
                         ambiguity_reason="an Incoterms code appears without an Incoterms heading; it is not taken as the Incoterms of the document")
    return None


def _party_field(field_id, role_id, parties, definition, document_id=None):
    role = (parties or {}).get("roles", {}).get(role_id)
    if not role or role["outcome"] == "unresolved":
        return None, (role or {}).get("reason")
    ev = [{"document_id": document_id, "document_version": None, "page_number": c["page_number"], "block_orders": [c["block_order"]],
           "quote": c["name_line"], "bbox": c["bbox"], "location_precision": "block", "method": c["basis"], "rule": c["rule"]}
          for c in role["candidates"]]
    if role["outcome"] == "resolved":
        return _instance(field_id, "header", "extracted", role["candidates"][0]["name_line"], ev, role=role_id,
                         method="party_role:" + role["reason"], definition_source=definition), None
    return _instance(field_id, "header", "ambiguous", None, ev, role=role_id,
                     alternatives=[c["name_line"] for c in role["candidates"]],
                     ambiguity_reason=f"party role {role['outcome']}: {role['reason']}", definition_source=definition), None


def extract_header(reading, understanding, candidates, rules, catalog, doc_type, pages_skipped):
    coverage = rules["type_coverage"][doc_type]["header"]
    labels = rules["header_labels"]
    basis = catalog
    by_field = {}
    for c in candidates:
        spec = labels.get(c["label_id"])
        if not spec or not spec.get("field"):
            continue
        fid = spec["field"]
        if fid == "dates_by_role":
            fid = f"dates_by_role.{spec['role']}"
        by_field.setdefault(fid, []).append(c)
        if spec.get("also"):
            by_field.setdefault(spec["also"], []).append(c)
        if spec.get("residue_field") and c["label_residue"]:
            by_field.setdefault(spec["residue_field"], []).append(
                {**c, "value_raw": c["label_residue"], "method": "rate_on_heading_line",
                 "value_evidence": {**c["label_evidence"], "quote": c["label_quote"], "method": "rate_on_heading_line"}})
    fields = {}
    doc_number_cands = by_field.get("document_number", [])
    fields["document_reference"] = (_from_candidates("document_reference", "header", doc_number_cands, "record_requirements document_identity")
                                    if doc_number_cands else None)
    typed = rules["document_number_field"].get(doc_type)
    if typed and doc_number_cands:
        own = _from_candidates(typed, "header", doc_number_cands, basis.get(typed))
        own["method"] = (own.get("method") or "") + " (the document's own number)"
        fields[typed] = own
    for fid, cands in by_field.items():
        if fid in ("document_number",) or fid in fields:
            continue
        root = fid.split(".")[0]
        if root not in coverage:
            continue
        quotes = {c["label_quote"] for c in cands if c["value_raw"] is not None}
        if fid in ("tax_amount", "tax_rate") and len(quotes) > 1:
            # several tax lines with different rates ('Tax 4%', 'Tax 8.2%'): separate values, not a conflict; no sum is computed
            fields[fid] = _instance(fid, "header", "extracted", None, [c["value_evidence"] for c in cands if c["value_raw"] is not None],
                                    instances=[{"raw_value": c["value_raw"], "label_quote": c["label_quote"],
                                                "evidence": c["value_evidence"]} for c in cands if c["value_raw"] is not None],
                                    note="several tax lines, each kept with its own heading (rate); their sum is not computed",
                                    definition_source=basis.get(root))
            continue
        fields[fid] = _from_candidates(fid, "header", cands, basis.get(root))
    if "incoterms" in coverage and "incoterms" not in fields:
        inc = _incoterms(reading, candidates, rules, basis.get("incoterms"))
        if inc:
            fields["incoterms"] = inc
    notes = {}
    for fid, role_id in rules["party_fields"].items():
        if fid == "note" or fid not in coverage:
            continue
        inst, why = _party_field(fid, role_id, understanding.get("parties"), basis.get(fid), reading.get("document_id"))
        if inst:
            fields[fid] = inst
        else:
            notes[fid] = why
    if "currency" in coverage:
        fields["currency"] = _currency(fields, basis.get("currency"))
    # absence: only for listed fields, only when every page was processed
    for fid in coverage:
        if fid == "dates_by_role":
            if not any(k.startswith("dates_by_role.") for k in fields):
                fields["dates_by_role"] = None
            continue
        if fields.get(fid):
            continue
        if pages_skipped:
            fields[fid] = _instance(fid, "header", "not_processed_failed", definition_source=basis.get(fid),
                                    reason=f"pages {pages_skipped} were not processed (they need OCR or failed); absence cannot be claimed")
        else:
            why = notes.get(fid)
            fields[fid] = _instance(fid, "header", "not_present", definition_source=basis.get(fid),
                                    basis=(why if why else "none of the configured headings for this field was found on the processed pages "
                                           "(only configured wordings are recognised)"))
    for fid in [k for k, v in fields.items() if v is None]:
        if pages_skipped:
            fields[fid] = _instance(fid, "header", "not_processed_failed", reason="pages not processed")
        else:
            fields[fid] = _instance(fid, "header", "not_present", basis="no date heading found")
    return fields


def unmapped_candidates(candidates, rules, doc_type):
    """Heading/value pairs whose heading feeds no covered field for this type (kept for review, not dropped)."""
    coverage = set(rules["type_coverage"].get(doc_type, {}).get("header", [])) if doc_type else set()
    out = []
    for c in candidates:
        spec = rules["header_labels"].get(c["label_id"], {})
        field = spec.get("field")
        if field is None or (field not in coverage and field != "document_number"):
            out.append({"label_id": c["label_id"], "label_quote": c["label_quote"], "value_raw": c["value_raw"],
                        "page_number": c["page_number"], "method": c["method"], "maps_to": field,
                        "evidence": c["value_evidence"] or c["label_evidence"]})
    return out
