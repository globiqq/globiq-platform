import pandas as pd

from globiq_search.constraints import candidate_scope, row_violations, split_constraints, violation_rate


def listing(**kw):
    base = {"entity_id": "L1", "status": "active", "catalog_visible": True, "unit": "KG", "market_code": 12,
            "price_currency": "USD", "price_per_unit": "4.0000", "stock": "100.000", "moq": "10.000"}
    base.update(kw)
    return pd.Series(base)


def test_boundaries_are_inclusive_and_decimal_exact():
    assert row_violations(listing(price_per_unit="4.0000"), {"max_unit_price_usd": "4.0"}, "listing") == []
    assert row_violations(listing(price_per_unit="4.0001"), {"max_unit_price_usd": "4.0"}, "listing") == ["max_unit_price_usd"]
    assert row_violations(listing(stock="100.000"), {"min_stock": 100}, "listing") == []
    assert row_violations(listing(stock="99.999"), {"min_stock": 100}, "listing") == ["min_stock"]
    assert row_violations(listing(moq="10.000"), {"max_moq": 10}, "listing") == []
    assert row_violations(listing(moq="10.001"), {"max_moq": 10}, "listing") == ["max_moq"]


def test_market_unit_status_checks():
    assert row_violations(listing(), {"market_code": 12, "unit": "KG"}, "listing") == []
    assert row_violations(listing(), {"market_code": 13}, "listing") == ["market_code"]
    assert row_violations(listing(), {"unit": "PCS"}, "listing") == ["unit"]
    assert row_violations(listing(status="out_of_stock"), {"status_scope": "active_only"}, "listing") == ["status_scope"]
    assert row_violations(listing(status="out_of_stock"), {"status_scope": "catalog_visible"}, "listing") == []


def test_non_usd_price_cannot_satisfy_usd_limit_no_implicit_fx():
    assert row_violations(listing(price_currency="EUR"), {"max_unit_price_usd": "100"}, "listing") == ["max_unit_price_usd"]


def test_unsupported_constraints_are_separated_not_dropped():
    applicable, unsupported = split_constraints({"market_code": 1, "max_unit_price_usd": 3}, "company")
    assert applicable == {"market_code": 1} and unsupported == {"max_unit_price_usd": 3}


def test_candidate_scope_excludes_inactive_even_without_filters():
    df = pd.DataFrame([listing(entity_id="A"), listing(entity_id="B", status="inactive", catalog_visible=False),
                       listing(entity_id="C", status="out_of_stock")])
    assert candidate_scope(df, "listing", None, apply_filters=False).tolist() == [True, False, True]
    assert candidate_scope(df, "listing", {"status_scope": "active_only"}).tolist() == [True, False, False]
    assert candidate_scope(df, "listing", {"status_scope": "active_only"}, apply_filters=False).tolist() == [True, False, True]


def test_violation_rate_counts_only_top_k():
    df = pd.DataFrame([listing(entity_id="A"), listing(entity_id="B", market_code=99)])
    assert violation_rate(df, ["A", "B"], {"market_code": 12}, "listing", 2) == (1, 2)
    assert violation_rate(df, ["A", "B"], {"market_code": 12}, "listing", 1) == (0, 1)
    assert violation_rate(df, [], {"market_code": 12}, "listing", 10) == (0, 0)
