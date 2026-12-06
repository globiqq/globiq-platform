"""Stage 09 advisory boundary: constants and explicit, deterministic mapping rules.

CANDIDATE contract support code (not approved, not published; see README.md). Pure functions only: no I/O, no network, no database,
no clock, no randomness. Nothing here creates Backend authority.

Every mapper returns a *mapping object*: {"status", "backend_target", "reason", "decision_refs"}. The status is one of MAPPING_STATUSES.
An unresolved mapping stays explicit; a mapper never turns a failure into a match, an approval or a verified relationship.
"""

CONTRACT_NAME = "globiq.stage09_advisory"
CONTRACT_VERSION = "stage09-advisory/1"
SOURCE_CONTRACT_NAME = "globiq.document_comparison"
SOURCE_CONTRACT_VERSION = "cmp-0.1"

MAPPED = "MAPPED"
UNMAPPED = "UNMAPPED"
UNSUPPORTED = "UNSUPPORTED"
POLICY_BLOCKED = "POLICY_BLOCKED"
REQUIRES_DECISION = "REQUIRES_DECISION"
MAPPING_STATUSES = (MAPPED, UNMAPPED, UNSUPPORTED, POLICY_BLOCKED, REQUIRES_DECISION)

# Backend vocabulary, copied from the Backend source (apps/api/.../documents/models.py, mock_extractor.py, comparison/models.py,
# findings/models.py). A test compares these constants with the Backend files, so they cannot drift silently.
BACKEND_FAMILIES = ("COMMERCIAL_INVOICE", "PACKING_LIST")
BACKEND_CANDIDATE_FIELDS = ("supplier_name", "buyer_name", "invoice_number", "po_number", "total_value", "currency",
                            "incoterms", "item_description", "quantity", "uom", "net_weight", "gross_weight")
BACKEND_REVIEWABLE_FIELDS = ("quantity",)  # review, comparison and Finding support exactly this field today
BACKEND_RUN_OUTCOMES = ("NOT_RUN", "INCONCLUSIVE", "MATCHED", "POTENTIAL_DISCREPANCY")
BACKEND_VALUE_STATES = ("PRESENT", "NOT_APPLICABLE", "MISSING", "AMBIGUOUS", "UNAVAILABLE", "UNREADABLE")

# Source (cmp-0.1 / Stage 07) vocabulary.
SOURCE_OUTCOMES = ("MATCH", "MISMATCH", "MISSING_VALUE", "AMBIGUOUS", "NOT_COMPARABLE", "REQUIRES_REVIEW")
SOURCE_CATEGORIES = ("matched_within_checked_scope", "potential_mismatch", "insufficient_data", "not_comparable")
SOURCE_OVERALL_STATUSES = ("compared", "not_run", "failed", "not_applicable")
RELATIONSHIP_MODES = ("synthetic_fixture_assumed", "dataset_candidate_unverified", "unresolved")
STAGE07_VALUE_STATES = ("extracted", "not_present", "unreadable", "ambiguous", "not_applicable", "not_processed_failed")
EVIDENCE_STATUSES = ("location_verified", "location_partially_verified", "invalid_reference", "missing_evidence",
                     "not_required", "not_available")

# Proposal D-04 (OPEN, not approved). It is quoted so a reader can see the intended target; it is never applied to a value.
PROPOSED_VALUE_STATE_MAP = {"extracted": "PRESENT", "not_present": "MISSING", "ambiguous": "AMBIGUOUS",
                            "unreadable": "UNREADABLE", "not_applicable": "NOT_APPLICABLE", "not_processed_failed": "UNAVAILABLE"}

# Document types. Recorded decisions only (Phase 01 decision review): invoice is an NLP-owner decision whose Backend acceptance is
# still open (BD-7); packing_slip is declined (owner decision Q8); a type the Backend has no family for is unsupported.
NLP_TYPES_WITHOUT_BACKEND_FAMILY = ("credit_note", "goods_received_note", "purchase_order", "shipping_order")

QUANTITY_FIELDS = frozenset({"quantity", "quantity_ordered", "quantity_received", "quantity_shipped"})
WEIGHT_FIELDS = frozenset({"total_weight"})

FORBIDDEN_KEYS = frozenset({"approved", "verified", "certified", "compliant", "decision", "success", "approved_by",
                            "verified_by", "disposition"})


def mapping(status, backend_target, reason, decision_refs=()):
    assert status in MAPPING_STATUSES, status
    return {"status": status, "backend_target": backend_target, "reason": reason, "decision_refs": sorted(set(decision_refs))}


def map_document_type(nlp_type):
    """NLP document type -> Backend family. Only recorded decisions map; nothing is inferred."""
    if nlp_type == "invoice":
        return mapping(MAPPED, "COMMERCIAL_INVOICE",
                       "recorded NLP-owner decision (2026-11-20); Backend acceptance of this mapping is still an open question (BD-7)",
                       ["BD-7", "D-03"])
    if nlp_type == "packing_slip":
        return mapping(POLICY_BLOCKED, None,
                       "owner decision Q8: packing_slip is not mapped to PACKING_LIST; equivalence is undecided (D-PL)", ["D-03", "Q8"])
    if nlp_type == "packing_list":
        return mapping(REQUIRES_DECISION, None,
                       "NLP defines packing_list separately from packing_slip; no decision maps it to the Backend PACKING_LIST", ["D-03"])
    if nlp_type in NLP_TYPES_WITHOUT_BACKEND_FAMILY:
        return mapping(UNSUPPORTED, None, "the Backend has no document family for this type (families: %s)" % ", ".join(BACKEND_FAMILIES),
                       ["D-03"])
    return mapping(UNMAPPED, None, "document type %r is not known to this contract" % (nlp_type,), ["D-03"])


def map_field(field_id):
    """cmp-0.1 field id -> Backend field vocabulary (exact names only; 'quantity_shipped' is not 'quantity')."""
    if field_id in BACKEND_REVIEWABLE_FIELDS:
        return mapping(MAPPED, field_id, "exact name; the Backend reviews, compares and records findings for this field")
    if field_id in BACKEND_CANDIDATE_FIELDS:
        return mapping(UNSUPPORTED, field_id,
                       "exact name of a Backend candidate field, but the Backend does not review, compare or record findings for it",
                       ["D-04"])
    return mapping(UNMAPPED, None, "no Backend field with this exact name; no equivalence is assumed", ["D-04"])


def map_outcome(source_outcome):
    """Stage 08 outcome -> Backend run outcome. Never translated: the Backend derives its own outcome from reviewed values (D-01)."""
    if source_outcome not in SOURCE_OUTCOMES:
        return mapping(UNMAPPED, None, "unknown source outcome %r" % (source_outcome,), ["D-01"])
    return mapping(UNSUPPORTED, None,
                   "advisory vocabulary is preserved verbatim; no Backend ComparisonRun outcome is derived from it "
                   "(Backend outcomes: %s)" % ", ".join(BACKEND_RUN_OUTCOMES), ["D-01"])


def map_value_state(extraction_state, present):
    """Stage 07 state -> Backend candidate value state: the proposal is shown, the status stays REQUIRES_DECISION (D-04 is open)."""
    if extraction_state is None:
        return mapping(UNMAPPED, None, "no extraction state was carried for this side%s" % ("" if present else " (value absent)"), ["D-04"])
    target = PROPOSED_VALUE_STATE_MAP.get(extraction_state)
    if target is None:
        return mapping(UNMAPPED, None, "unknown Stage 07 state %r" % (extraction_state,), ["D-04"])
    return mapping(REQUIRES_DECISION, None,
                   "proposed target %s (D-04, not approved); the original state is preserved and nothing is converted" % target, ["D-04"])


def map_units(field_id, reason_codes, qualifiers):
    """Unit comparability. cmp-0.1 carries no unit value on a side, only flags; the Backend needs a present, equal unit."""
    if field_id not in QUANTITY_FIELDS and field_id not in WEIGHT_FIELDS:
        return None  # not a unit-bearing field: no unit mapping applies (reported as null, never as MAPPED)
    codes = set(reason_codes) | set(qualifiers)
    if "UNIT_DIFFERENT" in codes:
        return mapping(UNSUPPORTED, None, "the documents print different units; no conversion without an approved rule", ["D-05"])
    if "UNIT_ON_ONE_SIDE_ONLY" in codes:
        return mapping(REQUIRES_DECISION, None, "a unit is printed on one document only; the scopes cannot be compared", ["D-05"])
    if "UNIT_NOT_STATED" in codes or "UNITS_NOT_STATED" in codes:
        return mapping(POLICY_BLOCKED, None, "no unit stated: the Backend rule returns INCONCLUSIVE without a present, equal unit (D-05)",
                       ["D-05"])
    return mapping(REQUIRES_DECISION, None, "cmp-0.1 carries no unit value for this side, so unit equality cannot be established here",
                   ["D-05"])


def map_scope(finding_scope):
    """Stage 08 aligns by item code (or header); the Backend compares per requested lot under an attested mapping."""
    return mapping(UNMAPPED, None, "scope %r is an item/header scope; the Backend lot scope has no mapping rule (gap G-04)" % (finding_scope,),
                   ["D-01"])


def map_evidence(evidence_id, evidence_status):
    """Stage 06 evidence reference -> Backend evidence. The Backend stores no Stage 06 id and has no dereference (M5)."""
    if evidence_id is None:
        return mapping(UNMAPPED, None, "no evidence id on this side (%s); none is invented" % (evidence_status,), ["D-10"])
    return mapping(REQUIRES_DECISION, None,
                   "the Backend has no field for a Stage 06 evidence id and no dereference; block-level evidence is carried unresolved "
                   "(WP-M5-01, WP-M5-03)", ["D-10", "D-11"])


def unresolved_binding():
    """Backend document-version identity: always unresolved at this boundary; an ID is never generated."""
    return {"status": "UNRESOLVED", "reason": "NO_BACKEND_VERSION_MAPPING", "document_version_id": None}
