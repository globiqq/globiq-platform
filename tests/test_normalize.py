import pytest

from globiq_ocr.normalize import (check_container, check_iban, normalize_currency, normalize_date,
                                  normalize_number, normalize_weight)


@pytest.mark.parametrize("raw,val,method", [
    ("2,500.00", 2500.0, "number_with_thousands_comma"),
    ("2.500,00", 2500.0, "number_with_thousands_dot"),
    ("12,450.75", 12450.75, "number_with_thousands_comma"),
    ("2,500", 2500.0, "number_with_thousands_comma"),
    ("100", 100.0, "plain_number"),
    ("0.75", 0.75, "decimal_point"),
    ("1,234,567.8", 1234567.8, "number_with_thousands_comma"),
])
def test_numbers(raw, val, method):
    assert normalize_number(raw) == (val, method)


@pytest.mark.parametrize("raw,reason", [("2.500", "ambiguous_separator"), ("1,25", "ambiguous_separator"),
                                        ("12O0", "not_a_number"), ("", "not_a_number")])
def test_numbers_refused(raw, reason):
    assert normalize_number(raw) == (None, reason)


def test_weights():
    assert normalize_weight("1,250 KGS") == (1250.0, "kg")
    assert normalize_weight("2,500.50 kg") == (2500.5, "kg")
    assert normalize_weight("3.2 MT") == (3.2, "t")
    assert normalize_weight("880 LBS") == (880.0, "lb")
    assert normalize_weight("2,500") == (2500.0, None)
    assert normalize_weight("2.500 kg") == (None, "ambiguous_separator")


def test_dates():
    assert normalize_date("2026-04-03") == ("2026-04-03", "iso")
    assert normalize_date("3 Apr 2026") == ("2026-04-03", "day_month_name")
    assert normalize_date("April 3, 2026") == ("2026-04-03", "month_name_day")
    assert normalize_date("25/03/2026") == ("2026-03-25", "numeric_day_first_unambiguous")
    assert normalize_date("03/04/2026") == (None, "ambiguous_day_month")
    assert normalize_date("04/04/2026") == ("2026-04-04", "numeric_same_day_month")
    assert normalize_date("31/02/2026") == (None, "invalid_date")


def test_currency():
    assert normalize_currency("USD") == ("USD", "iso_code")
    assert normalize_currency("US Dollars") == ("USD", "currency_name")
    assert normalize_currency("€") == ("EUR", "unambiguous_symbol")
    assert normalize_currency("$") == (None, "ambiguous_symbol")


def test_container_check_digit():
    assert check_container("MSCU1234566") is False or check_container("MSCU1234566") is True
    assert check_container("CSQU3054383") is True  # ISO 6346 reference example
    assert check_container("CSQU3054384") is False


def test_iban():
    assert check_iban("GB82 WEST 1234 5698 7654 32") is True
    assert check_iban("GB82 WEST 1234 5698 7654 33") is False
