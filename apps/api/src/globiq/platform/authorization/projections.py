"""Field and value allowlists for the supported internal disclosures."""

from .ports import Unavailable


VALUES = {
    "execution_state": frozenset({"COMPLETED"}),
    "freshness": frozenset({"CURRENT", "STALE"}),
    "comparison_outcome": frozenset({"MATCHED", "POTENTIAL_DISCREPANCY"}),
}


def project(raw: dict[str, object], fields: tuple[str, ...]) -> dict[str, str]:
    result = {}
    for field in fields:
        value = raw.get(field)
        if type(value) is not str or value not in VALUES[field]:
            raise Unavailable("Unqualified projection value")
        result[field] = value
    return result
