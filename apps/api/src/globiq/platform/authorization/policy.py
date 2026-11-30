"""Scoped implementation of accepted D1 permissions."""

from enum import Enum

from ..identity.membership.models import Role


class Action(Enum):
    READ_DETAIL = "read_detail"
    READ_LIFECYCLE = "read_lifecycle"
    REVIEW_VERSION = "review_version"
    READ_ORIGINAL = "read_original"
    DERIVE = "derive"
    EXPORT = "export"
    DISCLOSE_EXTERNALLY = "disclose_externally"


class Purpose(Enum):
    INTERNAL_CASE_WORK = "internal_case_work"


# D1.24/25. No AdminGrant entry, fallback, or rights-defined role policy.
PROJECTIONS = {
    Action.READ_DETAIL: (frozenset({Role.CONTRIBUTOR, Role.REVIEWER}), ("comparison_outcome",)),
    Action.READ_LIFECYCLE: (frozenset({Role.VIEWER}), ("execution_state", "freshness")),
}
