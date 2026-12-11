"""High-level entry points used by the CLI and the Local Document Agent worker.

    inspect_workbook(data, display_name)  -> proposal (identity, document type, sheets, header rows, column roles) - nothing decided
    run_reconciliation(blobs, names, mapping_requests)  -> (result, snapshots); the mapping requests are the user's confirmations
"""
from . import PROPOSAL_SCHEMA
from . import evidence as EV
from . import identity as ID
from .intake import LIMITS, IntakeError, parse_workbook
from .mapping import EVENT_KINDS, ROLE_LABELS, ROLES, MappingError, propose_sheet_mappings, validate_mapping
from .reconcile import canonical_digest, reconcile


def _inspection_from_parsed(parsed, display_name):
    sheets, choice = propose_sheet_mappings(parsed)
    for s in sheets:
        sd = parsed.sheet(s["name"])
        s["identity"] = ID.propose_identity(sd)
        s["document_type"] = ID.propose_document_type(s["columns"]) if s["columns"] else {"type": None, "status": "UNRESOLVED", "label": None, "evidence_cells": []}
    return {"schema": PROPOSAL_SCHEMA, "display_name": display_name, "filename_used_for_inference": False, "sha256": parsed.sha256, "size_bytes": parsed.size_bytes,
            "date_system": parsed.date_system, "warnings": parsed.warnings, "sheets": sheets, "sheet_choice": choice,
            "currency": {"code": None, "status": "UNRESOLVED", "note": "No currency is read from number formats or symbols. Declare one for a local experiment or leave it unresolved."},
            "unit_of_measure": {"code": None, "status": "UNRESOLVED", "note": "No unit is assumed. Declare one or leave it unresolved."}}


def inspect_workbook(data, display_name):
    return _inspection_from_parsed(parse_workbook(data), display_name)


def vocabulary():
    return {"roles": [{"id": r, "label": ROLE_LABELS[r]} for r in ROLES], "event_kinds": list(EVENT_KINDS), "date_orders": ["DMY", "MDY"], "limits": dict(LIMITS)}


def run_reconciliation(blobs, names, mapping_requests):
    parsed, inspections, mappings = {}, {}, {}
    for k in ("a", "b"):
        parsed[k] = parse_workbook(blobs[k])
        inspections[k] = _inspection_from_parsed(parsed[k], names[k])
        try:
            mappings[k] = validate_mapping(mapping_requests.get(k), parsed[k], inspections[k]["sheets"])
        except MappingError as err:
            raise MappingError(err.code, "Document %s: %s" % (k.upper(), err.message))
    result = reconcile(parsed, names, mappings, inspections)
    snaps = {k: EV.snapshot(parsed[k], mappings[k]["sheet"], mappings[k]["header_row"]) for k in ("a", "b")}
    # Independent evidence check: re-parse the bytes from scratch and confirm every referenced cell.
    check = EV.verify_refs(result, blobs)
    result["evidence_self_check"] = {"checked": check["checked"], "verified": check["verified"], "failed": check["failed"][:50], "digest_ok": check["digest_ok"],
                                     "method": "independent re-parse of each workbook; digest, sheet, coordinate, stored value and formula compared for every reference"}
    result.pop("content_digest", None)
    result["content_digest"] = canonical_digest(result)
    return result, snaps


__all__ = ["inspect_workbook", "run_reconciliation", "vocabulary", "IntakeError", "MappingError"]
