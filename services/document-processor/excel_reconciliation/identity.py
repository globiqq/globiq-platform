"""Document identity and classification - PROPOSALS with evidence, never decisions.

* The file name is shown and recorded, but it is NEVER used to infer a company or a document type.
* A company identity is proposed only from a LABELLED cell in the workbook (e.g. "Supplier: ..."), with the cell reference as evidence; otherwise it is UNRESOLVED.
* The user may confirm a source candidate or type an organization label for a local synthetic experiment; a typed label is recorded as USER_PROVIDED_LABEL_UNVERIFIED.
* The issuer (who prepared the file) and the represented company (whose position the figures state) are kept apart.
* The document type is proposed from the header signature only (the columns present), as a discovery label, not an accounting definition.
"""
import re

from .intake import display

LABEL_RE = re.compile(r"^\s*(supplier|vendor|buyer|customer|company|prepared by|issued by|issuer)\s*[:\-]\s*(.{2,80}?)\s*$", re.IGNORECASE)
ROLE_OF_LABEL = {"supplier": ("REPRESENTED", "SUPPLIER"), "vendor": ("REPRESENTED", "SUPPLIER"), "buyer": ("REPRESENTED", "BUYER"), "customer": ("REPRESENTED", "BUYER"),
                 "company": ("REPRESENTED", "UNRESOLVED"), "prepared by": ("ISSUER", None), "issued by": ("ISSUER", None), "issuer": ("ISSUER", None)}

DOC_TYPES = {
    "PO_OUTSTANDING_SCHEDULE": {"label": "PO outstanding / delivery schedule (discovery label)",
                                "needs": {"ITEM_CODE", "PO_QUANTITY"}, "any_of": {"DATED_QUANTITY", "RETURN_EXPRESSION", "RECORDED_TOTAL_QUANTITY"}},
    "PO_RECEIPT_STATUS": {"label": "PO received / pending status (discovery label)",
                          "needs": {"ITEM_CODE", "PO_QUANTITY", "RECEIVED_QUANTITY"}, "any_of": {"OUTSTANDING_QUANTITY", "OUTSTANDING_AMOUNT"}},
}


def identity_candidates(sheet, scan_rows=12):
    out = []
    for (r, c), cell in sorted(sheet.cells.items()):
        if r > scan_rows or cell.kind != "text" or cell.is_formula:
            continue
        m = LABEL_RE.match(display(cell.value))
        if not m:
            continue
        label = m.group(1).lower()
        kind, company_role = ROLE_OF_LABEL[label]
        out.append({"kind": kind, "company_role": company_role, "label_word": m.group(1), "value": m.group(2).strip(), "cell": cell.coord, "sheet": sheet.name,
                    "rule": "XI-LABELLED-CELL"})
    return out[:10]


def propose_identity(sheet):
    cands = identity_candidates(sheet)
    represented = [c for c in cands if c["kind"] == "REPRESENTED"]
    issuers = [c for c in cands if c["kind"] == "ISSUER"]
    return {"status": "PROPOSED_FROM_SOURCE_LABEL" if represented else "UNRESOLVED",
            "represented_company": represented[0] if len(represented) == 1 else None,
            "issuer": issuers[0] if len(issuers) == 1 else None,
            "candidates": cands,
            "filename_used": False,
            "note": "Proposed only from a labelled cell inside the workbook; never from the file name. Unconfirmed until the user confirms it."}


def propose_document_type(columns):
    roles = {c["role"] for c in columns if c["role"] != "UNRESOLVED"}
    matches = [k for k, spec in DOC_TYPES.items() if spec["needs"] <= roles and spec["any_of"] & roles]
    if len(matches) == 1:
        k = matches[0]
        ev = [c["header_cell"] for c in columns if c["role"] in DOC_TYPES[k]["needs"] | DOC_TYPES[k]["any_of"]]
        return {"type": k, "label": DOC_TYPES[k]["label"], "status": "PROPOSED", "rule": "XI-HEADER-SIGNATURE", "evidence_cells": ev,
                "note": "A discovery label from the columns present; not an approved accounting definition."}
    return {"type": None, "label": None, "status": "UNRESOLVED", "rule": "XI-HEADER-SIGNATURE", "evidence_cells": [],
            "note": "The columns do not match exactly one known layout." if not matches else "The columns match more than one layout."}


def effective_identity(mapping_identity, proposal):
    """Combine the user's identity input with the proposal. -> the identity recorded in the result."""
    rep = proposal.get("represented_company")
    label = mapping_identity.get("organization_label")
    if mapping_identity.get("confirm_source_candidate") and rep:
        org = {"label": rep["value"], "status": "USER_CONFIRMED_FROM_SOURCE", "evidence": [{"sheet": rep["sheet"], "cell": rep["cell"]}]}
    elif label:
        org = {"label": label, "status": "USER_PROVIDED_LABEL_UNVERIFIED", "evidence": []}
    else:
        org = {"label": None, "status": "UNRESOLVED", "evidence": []}
    issuer = proposal.get("issuer")
    issuer_label = mapping_identity.get("issuer_label")
    if issuer_label:
        iss = {"label": issuer_label, "status": "USER_PROVIDED_LABEL_UNVERIFIED", "evidence": []}
    elif issuer:
        iss = {"label": issuer["value"], "status": "PROPOSED_FROM_SOURCE_LABEL_UNCONFIRMED", "evidence": [{"sheet": issuer["sheet"], "cell": issuer["cell"]}]}
    else:
        iss = {"label": None, "status": "UNRESOLVED", "evidence": []}
    return {"represented_company": org, "company_role": mapping_identity.get("role", "UNRESOLVED"), "issuer": iss, "filename_used": False}
