"""Closed vocabularies of Document Comparison 0.1 (one place, so code, schema, report and tests cannot drift apart)."""
import sys

sys.dont_write_bytecode = True

# Finding-level outcomes (what one check says about one field / item).
MATCH = "MATCH"
MISMATCH = "MISMATCH"
MISSING_VALUE = "MISSING_VALUE"
AMBIGUOUS = "AMBIGUOUS"
NOT_COMPARABLE = "NOT_COMPARABLE"
REQUIRES_REVIEW = "REQUIRES_REVIEW"
OUTCOMES = (MATCH, MISMATCH, MISSING_VALUE, AMBIGUOUS, NOT_COMPARABLE, REQUIRES_REVIEW)

# The four result categories of config/comparison_pairs.json (project vocabulary). Every finding carries one so the two vocabularies can be read side by side.
C_MATCHED = "matched_within_checked_scope"
C_POTENTIAL_MISMATCH = "potential_mismatch"
C_INSUFFICIENT = "insufficient_data"
C_NOT_COMPARABLE = "not_comparable"
CATEGORIES = (C_MATCHED, C_POTENTIAL_MISMATCH, C_INSUFFICIENT, C_NOT_COMPARABLE)
DEFAULT_CATEGORY = {MATCH: C_MATCHED, MISMATCH: C_POTENTIAL_MISMATCH, MISSING_VALUE: C_INSUFFICIENT, AMBIGUOUS: C_INSUFFICIENT,
                    NOT_COMPARABLE: C_NOT_COMPARABLE, REQUIRES_REVIEW: C_POTENTIAL_MISMATCH}

# The independent statuses of config/comparison_pairs.json (never a successful check).
S_COMPARED = "compared"
S_NOT_RUN = "not_run"
S_FAILED = "failed"
S_NOT_APPLICABLE = "not_applicable"
OVERALL_STATUSES = (S_COMPARED, S_NOT_RUN, S_FAILED, S_NOT_APPLICABLE)

MATERIAL = "material"
SUPPORTING = "supporting"
MATERIALITY = (MATERIAL, SUPPORTING)

# Relationship provenance. There is deliberately NO "verified" mode: this engine can never establish a real-world link.
REL_SYNTHETIC = "synthetic_fixture_assumed"
REL_DATASET = "dataset_candidate_unverified"
REL_UNRESOLVED = "unresolved"
RELATIONSHIP_MODES = (REL_SYNTHETIC, REL_DATASET, REL_UNRESOLVED)

TRUST_VERIFIED = "verified_location"
TRUST_LIMITED = "limited"

ELIGIBLE = "eligible"
REFUSED = "refused"

# Refusal / issue codes (stable; `detail` is free text).
REFUSAL_CODES = (
    "INPUT_INVALID", "DOCUMENT_NOT_PROCESSED", "TYPE_UNRESOLVED", "PAIR_NOT_CONFIGURED", "PAIR_TYPES_MISMATCH", "SAME_DOCUMENT",
    "RELATIONSHIP_UNRESOLVED", "EXPERIMENTAL_MODE_REQUIRED", "RELATIONSHIP_CLAIM_INVALID",
)

# Words that would turn a comparison into an approval or a verified link. The result validator rejects them as KEYS (like Output's own vocabulary check).
FORBIDDEN_KEYS = ("approved", "approval", "approve", "verified_link", "link_verified", "is_valid", "certified", "certification", "compliant", "compliance_status", "decision", "success", "verdict")

# Findings whose result is only a pointer to a human (no value is judged).
OUTCOME_ORDER = {o: i for i, o in enumerate(OUTCOMES)}
