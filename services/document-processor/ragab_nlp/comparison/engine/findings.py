"""Construction of one finding (shared by the header checks and the item checks)."""
import sys

sys.dont_write_bytecode = True

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from comparison.models import vocabulary as V  # noqa: E402

# A REQUIRES_REVIEW for these reasons means "the engine cannot decide", not "a difference was found".
UNDECIDED_REASONS = {"DIFFERENCE_ON_LIMITED_TRUST", "UNIT_ON_ONE_SIDE_ONLY", "CURRENCY_BASIS_UNCERTAIN", "REFERENCE_FORMAT_VARIANT", "NAME_PARTIAL_OVERLAP", "ROW_UNTRUSTED"}


def finding_category(outcome, reasons):
    if outcome == V.REQUIRES_REVIEW and UNDECIDED_REASONS & set(reasons):
        return V.C_INSUFFICIENT
    return V.DEFAULT_CATEGORY[outcome]


def make_finding(rule, scope, item_key, verdict, side_a, side_b, label=None):
    return {"finding_id": "%s:%s" % (rule["id"], item_key) if item_key else rule["id"], "rule_id": rule["id"], "check": label or rule.get("label"), "scope": scope, "item_key": item_key,
            "materiality": rule.get("materiality", V.MATERIAL), "outcome": verdict.outcome, "result_category": verdict.category or finding_category(verdict.outcome, verdict.reasons),
            "reason_codes": verdict.reasons, "explanation": verdict.explanation, "comparison_basis": verdict.basis, "qualifiers": verdict.qualifiers,
            "normalized": {"A": verdict.norm_a, "B": verdict.norm_b}, "sides": {"A": side_a, "B": side_b}}
