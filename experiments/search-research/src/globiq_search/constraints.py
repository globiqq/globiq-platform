"""Explicit structured constraints evaluated with Decimal arithmetic (no floats, no implicit FX or unit conversion).

This is a *research subset* used to give retrieval runs an identical, documented candidate scope. It is not the
full commercial-filtering contract (that belongs to notebook 07). Unknown/unsupported constraints are reported,
never silently dropped or relaxed.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation

import pandas as pd

SUPPORTED_BY_GRAIN = {
    "product": {"unit"},
    "listing": {"market_code", "unit", "max_unit_price_usd", "min_stock", "max_moq", "status_scope"},
    "company": {"market_code", "role", "business_type"},
}
STATUS_SCOPES = ("catalog_visible", "active_only")      # inactive listings are never in the catalog scope
DEFAULT_STATUS_SCOPE = "catalog_visible"


def _dec(value) -> Decimal | None:
    try:
        return None if value is None else Decimal(str(value))
    except InvalidOperation:
        return None


def split_constraints(constraints: dict | None, grain: str) -> tuple[dict, dict]:
    """Return (applicable, unsupported_for_this_grain)."""
    constraints = constraints or {}
    ok = SUPPORTED_BY_GRAIN[grain]
    return ({k: v for k, v in constraints.items() if k in ok and v is not None},
            {k: v for k, v in constraints.items() if k not in ok and v is not None})


def row_violations(row: pd.Series, constraints: dict, grain: str) -> list[str]:
    """Names of violated applicable constraints for one projection row (empty list = satisfies all)."""
    applicable, _ = split_constraints(constraints, grain)
    out: list[str] = []
    for key, wanted in applicable.items():
        if key == "unit" and row["unit"] != wanted:
            out.append("unit")
        elif key in ("market_code",) and int(row["market_code"]) != int(wanted):
            out.append("market_code")
        elif key == "role" and row["role"] != wanted:
            out.append("role")
        elif key == "business_type" and row["business_type"] != wanted:
            out.append("business_type")
        elif key == "max_unit_price_usd":
            per_unit = _dec(row["price_per_unit"])
            if row["price_currency"] != "USD" or per_unit is None or per_unit > _dec(wanted):
                out.append("max_unit_price_usd")
        elif key == "min_stock":
            stock = _dec(row["stock"])
            if stock is None or stock < _dec(wanted):
                out.append("min_stock")
        elif key == "max_moq":
            moq = _dec(row["moq"])
            if moq is None or moq > _dec(wanted):
                out.append("max_moq")
        elif key == "status_scope":
            if wanted == "active_only" and row["status"] != "active":
                out.append("status_scope")
    return out


def candidate_scope(df: pd.DataFrame, grain: str, constraints: dict | None = None, *, apply_filters: bool = True) -> pd.Series:
    """Boolean mask of candidates. Listing grain always excludes inactive listings (catalog policy); explicit
    constraints narrow further when ``apply_filters`` is true. Order matches ``df``."""
    mask = pd.Series(True, index=df.index)
    if grain == "listing":
        mask &= df["catalog_visible"]
    if apply_filters and constraints:
        applicable, _ = split_constraints(constraints, grain)
        if applicable:
            bad = df.apply(lambda r: bool(row_violations(r, applicable, grain)), axis=1)
            mask &= ~bad
    return mask


def violation_rate(df: pd.DataFrame, ranked_ids: list[str], constraints: dict | None, grain: str, k: int) -> tuple[int, int]:
    """(violating results, evaluated results) among the top-k returned ids, for applicable constraints."""
    applicable, _ = split_constraints(constraints, grain)
    if not applicable or not ranked_ids:
        return 0, len(ranked_ids[:k])
    index = df.set_index("entity_id")
    bad = sum(bool(row_violations(index.loc[i], applicable, grain)) for i in ranked_ids[:k])
    return bad, len(ranked_ids[:k])
