"""v0.9 Stage 2: cross-field arithmetic checks (field_validation.consistency).

Regression for the remaining v0.8 silent errors: quantities and amounts misread with high confidence ('5,571' read
'5,971', '6,569.84' read '6,969.84') are well formed. On an invoice line, quantity x unit price must equal the amount;
the line items must add up to the total. A mismatch says one of the values is wrong, not which: every value of the
failing line goes to review. Nothing is recomputed into a value.
"""
from globiq_ocr.field_validation import ACCEPTED, NEEDS_REVIEW, REJECTED, FieldContext, review
from globiq_ocr.field_validation.consistency import line_item_checks, total_check

US = dict(decimal_separator=".", money_decimals=2)
OK = dict(confidence=96.0, quality_flags=[], page_flags=[], source_box=[1, 2, 3, 4], page_number=1)


def test_consistent_line_has_no_reasons():
    out = line_item_checks([{"quantity": "5,571", "unit_price": "12.40", "amount": "69,080.40"}], **US)
    assert out == [{"quantity": (), "unit_price": (), "amount": ()}]


def test_misread_quantity_flags_the_whole_line():
    out = line_item_checks([{"quantity": "5,971", "unit_price": "12.40", "amount": "69,080.40"}], **US)
    assert out[0] == {k: ("line_arithmetic_mismatch",) for k in ("quantity", "unit_price", "amount")}


def test_misread_amount_flags_the_whole_line():
    out = line_item_checks([{"quantity": "52", "unit_price": "126.42", "amount": "6,969.84"}], **US)
    assert out[0]["amount"] == ("line_arithmetic_mismatch",)


def test_only_the_failing_line_is_flagged():
    out = line_item_checks([{"quantity": "52", "unit_price": "126.42", "amount": "6,573.84"},
                            {"quantity": "52", "unit_price": "126.42", "amount": "6,969.84"}], **US)
    assert out[0]["amount"] == () and out[1]["amount"] == ("line_arithmetic_mismatch",)


def test_rounding_to_the_amounts_precision_is_allowed():
    out = line_item_checks([{"quantity": "3", "unit_price": "0.333", "amount": "1.00"}], decimal_separator=".")
    assert out[0]["amount"] == ()


def test_incomplete_or_unreadable_line_is_not_checked():
    out = line_item_checks([{"quantity": "52", "unit_price": None, "amount": "6,969.84"},
                            {"quantity": "5O", "unit_price": "1.00", "amount": "50.00"}], **US)
    assert out == [{"quantity": (), "unit_price": (), "amount": ()}] * 2


def test_ambiguous_numbers_without_a_convention_are_not_checked():
    out = line_item_checks([{"quantity": "5,971", "unit_price": "12.40", "amount": "69,080.40"}])
    assert out[0]["quantity"] == ()


def test_comma_decimal_convention():
    out = line_item_checks([{"quantity": "5.971", "unit_price": "12,40", "amount": "69.080,40"}],
                           decimal_separator=",", money_decimals=2)
    assert out[0]["amount"] == ("line_arithmetic_mismatch",)


def test_currency_and_units_around_the_numbers_are_allowed():
    out = line_item_checks([{"quantity": "52", "unit_price": "USD 126.42", "amount": "$6,573.84"}], **US)
    assert out[0]["amount"] == ()


def test_total_mismatch_flags_the_total_only():
    assert total_check(["6,573.84", "1,000.00"], "7,573.84", **US) == ()
    assert total_check(["6,573.84", "1,000.00"], "7,973.84", **US) == ("total_mismatch",)
    assert total_check(["6,573.84", None], "7,973.84", **US) == ()  # a missing line: not checked


def test_review_sends_a_value_with_a_consistency_reason_to_review():
    ctx = FieldContext(consistency_reasons=("line_arithmetic_mismatch",))
    r = review("measure", "5,971", decimal_separator=".", context=ctx, **OK)
    assert r.decision == NEEDS_REVIEW and "line_arithmetic_mismatch" in r.reasons and r.raw_value == "5,971"
    assert r.extracted_value == "5971"            # the reading itself is well formed; it is not changed


def test_consistency_reason_never_rescues_an_invalid_value():
    ctx = FieldContext(consistency_reasons=("line_arithmetic_mismatch",))
    assert review("amount", "6,9O9.84", decimal_separator=".", decimals=2, context=ctx, **OK).decision == REJECTED


def test_without_consistency_reasons_nothing_changes():
    assert review("amount", "6,969.84", decimal_separator=".", decimals=2, context=FieldContext(), **OK).decision == ACCEPTED
