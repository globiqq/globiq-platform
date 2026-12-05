"""Field normalisation and rule evaluation (requirements 4, 6, 7): every rule on hand-built candidates, so each branch is exercised in isolation.

Run (from the folder that contains ragab_nlp/):  python -m pytest ragab_nlp/tests/comparison -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparison_support as S  # noqa: E402,F401

from comparison.models import vocabulary as V  # noqa: E402
from comparison.normalization import normalizers as N  # noqa: E402
from comparison.rules import checks as K  # noqa: E402

M, X, MV, AM, NC, RR = V.MATCH, V.MISMATCH, V.MISSING_VALUE, V.AMBIGUOUS, V.NOT_COMPARABLE, V.REQUIRES_REVIEW


def cand(raw, value=None, type_="text", status="interpreted", state="extracted", ev="location_verified", unit=None, currency=None, **extra):
    interp = {"status": status, "value": raw if value is None else value, "type": type_, "unit": unit, "reason": "test", "alternatives": [], "assumptions": []}
    if currency:
        interp["currency"] = currency
    interp.update(extra)
    return {"evidence_id": "ev_0123456789abcdef", "target": {"field_id": "f", "path": "header/f"}, "raw_value": raw, "extraction_state": state, "interpreted": interp,
            "evidence": {"evidence_status": ev, "references": [{"reference_id": "ref_1", "as_given": {"page_number": 1, "block_no": 1, "quote": raw}}]}, "uncertainty": []}


def absent():
    return cand(None, state="not_present", status="not_present")


def num(raw):
    return cand(str(raw), str(raw), "decimal")


# ------------------------------------------------------------------------------------------------------------- 4. normalisation
def test_text_normalisation_collapses_whitespace_and_case_but_keeps_punctuation():
    assert N.norm_text("  Meridian  Components & Co.\nLtd ") == "meridian components & co. ltd"
    assert N.norm_text("") is None and N.norm_text(None) is None
    assert N.norm_name("Acme Ltd") != N.norm_name("Acme Limited")  # a legal suffix is identity evidence: no silent merging


def test_decimal_normalisation_is_exact_and_refuses_guessing():
    assert N.norm_decimal("550") == N.norm_decimal("550.00") == Decimal(550)
    assert N.norm_decimal("550.01") != Decimal(550)
    assert N.norm_decimal("1,100") is None and N.norm_decimal("abc") is None and N.norm_decimal(None) is None and N.norm_decimal(True) is None
    assert N.decimal_text(Decimal("550.00")) == "550" and N.decimal_text(Decimal("0.50")) == "0.50"


def test_units_are_never_aliased():
    assert N.norm_unit("EA") == N.norm_unit(" ea ")
    assert N.norm_unit("EA") != N.norm_unit("each") and N.norm_unit("kg") != N.norm_unit("kilogram")


def test_only_iso_dates_are_normalised():
    assert N.norm_date("2024-12-18") == "2024-12-18" and N.norm_date("18 Dec 2024") is None and N.norm_date("04/05/2024") is None


def test_reference_without_separators_is_a_separate_helper_never_the_comparison_value():
    assert N.norm_reference("PO-001478") != N.norm_reference("PO001478")
    assert N.reference_without_separators("PO-001 478") == N.reference_without_separators("po001478")


# ------------------------------------------------------------------------------------------------------------- references / names / dates
def test_reference_outcomes():
    assert K.cmp_reference(cand("PO001478"), cand(" po001478 ")).outcome == M
    v = K.cmp_reference(cand("PO-001478"), cand("PO001478"))
    assert v.outcome == RR and v.reasons == ["REFERENCE_FORMAT_VARIANT"]
    assert K.cmp_reference(cand("PO001478"), cand("PO001479")).outcome == X


def test_two_missing_values_are_never_a_match_and_a_missing_value_is_not_zero():
    v = K.cmp_reference(absent(), absent())
    assert v.outcome == MV and v.reasons == ["BOTH_VALUES_MISSING"]
    assert K.cmp_reference(cand("PO1"), absent()).outcome == MV
    assert K.cmp_reference(None, cand("PO1")).outcome == MV  # no candidate in Output at all
    assert K.cmp_quantity(num(0), absent(), {"cells": {}}, {"cells": {}}, "equal_strict", "uom", False).outcome == MV  # 0 on one side, nothing on the other


def test_flagged_values_are_ambiguous_not_compared():
    for flagged in (cand(None, state="ambiguous", status="not_processed"), cand(None, state="unreadable", status="not_processed"), cand("x", status="ambiguous"), cand("x", status="invalid")):
        v = K.cmp_reference(flagged, cand("x"))
        assert v.outcome == AM, flagged["extraction_state"]


def test_not_applicable_is_not_comparable():
    assert K.cmp_reference(cand(None, state="not_applicable", status="not_applicable"), cand("x")).outcome == NC


def test_name_outcomes():
    assert K.cmp_name(cand("Meridian Components & Co.\nLtd"), cand("Meridian Components & Co. Ltd")).outcome == M
    v = K.cmp_name(cand("Vista Road Bikes"), cand("Vista Road Bikes Ltd"))
    assert v.outcome == RR and v.reasons == ["NAME_PARTIAL_OVERLAP"]
    assert K.cmp_name(cand("Vista Road Bikes"), cand("Other Co")).outcome == X
    assert K.cmp_description(cand("Road Tyre"), cand("Road Tyre 700")).outcome == RR  # a description difference is never a MISMATCH


def test_date_outcomes():
    d = lambda iso, status="interpreted": cand(iso, iso, "date", status)  # noqa: E731
    assert K.cmp_date(d("2024-12-18"), d("2024-12-18")).outcome == M
    assert K.cmp_date(d("2024-12-18"), d("2024-12-19")).outcome == X
    assert K.cmp_date(cand("04/05/2024", None, None, status="ambiguous"), d("2024-05-04")).outcome == AM  # an ambiguous day/month is never resolved here
    assert K.cmp_date(cand("x", "x", "text"), d("2024-12-18")).reasons == ["DATE_NOT_INTERPRETED"]


def test_receipt_date_flags_only_an_early_receipt():
    d = lambda iso: cand(iso, iso, "date")  # noqa: E731
    assert K.cmp_receipt_date(d("2024-12-30"), d("2024-12-27"), d("2024-12-18")).outcome == M
    assert K.cmp_receipt_date(d("2024-12-20"), d("2024-12-27"), d("2024-12-18")).reasons == ["RECEIPT_EARLIER_THAN_DELIVERY_DATE"]
    assert K.cmp_receipt_date(d("2024-12-10"), d("2024-12-27"), d("2024-12-18")).reasons == ["RECEIPT_BEFORE_ORDER_DATE"]


def test_count_and_weight_rules():
    assert K.cmp_count(num(1), num(1)).outcome == M
    assert K.cmp_count(num(1), num(2)).outcome == RR  # package counts can mean different things
    w = lambda n, u: cand("%s %s" % (n, u), str(n), "mass_kg", unit="kg", raw_unit=u, raw_number=str(n), factor_to_kg="1")  # noqa: E731
    assert K.cmp_weight(w("245.00", "kg"), w("245", "kg")).outcome == M
    assert K.cmp_weight(w("245", "kg"), w("260", "kg")).outcome == RR
    v = K.cmp_weight(w("245", "kg"), w("540", "lb"))
    assert v.outcome == NC and v.reasons == ["UNIT_DIFFERENT"]  # never converted


# ------------------------------------------------------------------------------------------------------------- quantities, units, policies
def row(unit=None, ordered=None, backordered=None):
    cells = {}
    if unit:
        cells["uom"] = cand(unit)
    if ordered is not None:
        cells["quantity_ordered"] = num(ordered)
    if backordered is not None:
        cells["col_backordered"] = num(backordered)
    return {"cells": cells, "untrusted_reasons": []}


def q(a, b, policy, ra=None, rb=None, strict=False, ctx_a=None, ctx_b=None):
    ra, rb = ra or row(), rb or row()
    return K.cmp_quantity(num(a), num(b), ra, rb, policy, "uom", strict, ctx_a, ctx_b)


@pytest.mark.parametrize("a,b,expect,reason", [(550, 550, M, None), (550, 500, X, "QUANTITY_DIFFERS"), (500, 550, X, "QUANTITY_DIFFERS")])
def test_equal_strict_policy(a, b, expect, reason):
    v = q(a, b, "equal_strict")
    assert v.outcome == expect and (reason in v.reasons if reason else True)


@pytest.mark.parametrize("received,ordered,expect,reason", [(550, 550, M, None), (468, 550, RR, "RECEIVED_LESS_THAN_ORDERED"), (600, 550, RR, "RECEIVED_MORE_THAN_ORDERED")])
def test_received_versus_ordered_policy_never_calls_a_partial_receipt_a_match_or_an_error(received, ordered, expect, reason):
    v = q(received, ordered, "received_vs_ordered")
    assert v.outcome == expect and (reason in v.reasons if reason else True)


def test_invoice_vs_packing_policy():
    assert q(10, 10, "invoice_vs_packing").outcome == M
    back = {"ordered": num(10), "backordered": num(4)}
    v = q(10, 6, "invoice_vs_packing", ctx_b=back)
    assert v.outcome == RR and v.reasons == ["PARTIAL_SHIPMENT_DOCUMENTED"]
    v = q(10, 9, "invoice_vs_packing", ctx_b={"ordered": num(10), "backordered": num(0)})
    assert v.outcome == RR and v.reasons == ["SHORT_SHIPMENT_NOT_BACKORDERED"]
    v = q(10, 9, "invoice_vs_packing", ctx_b={"ordered": num(9), "backordered": num(0)})
    assert v.outcome == X and v.reasons == ["QUANTITY_DIFFERS"]
    assert q(6, 10, "invoice_vs_packing", ctx_b=back).outcome == X  # shipped MORE than invoiced is never excused by a backorder


def test_invoice_vs_shipping_order_policy():
    assert q(10, 10, "invoice_vs_shipping_order").outcome == M
    v = q(10, 6, "invoice_vs_shipping_order")
    assert v.outcome == RR and v.reasons == ["POSSIBLE_PARTIAL_SHIPMENT"]
    assert q(10, 12, "invoice_vs_shipping_order").outcome == X


def test_packing_vs_shipping_order_policy():
    assert q(10, 10, "packing_vs_shipping_order").outcome == M
    assert q(6, 10, "packing_vs_shipping_order", ctx_a={"ordered": num(10), "backordered": num(4)}).reasons == ["PARTIAL_SHIPMENT_DOCUMENTED"]
    assert q(6, 10, "packing_vs_shipping_order").outcome == X


def test_credit_vs_invoiced_policy_never_triggers_a_financial_conclusion():
    assert q(10, 10, "credit_vs_invoiced").outcome == M
    assert q(4, 10, "credit_vs_invoiced").reasons == ["PARTIAL_CREDIT"]
    v = q(12, 10, "credit_vs_invoiced")
    assert v.outcome == RR and v.reasons == ["CREDIT_EXCEEDS_INVOICED"]


def test_no_tolerance_exists():
    assert q(550, 550.0, "equal_strict").outcome == M
    assert q(550, "550.001", "equal_strict").outcome == X


def test_units_default_policy_flags_missing_units_but_still_compares():
    v = q(10, 10, "equal_strict")
    assert v.outcome == M and v.qualifiers == ["UNITS_NOT_STATED"] and "only the numbers are equal" in v.explanation


def test_strict_unit_policy_refuses_a_comparison_without_units():
    v = q(10, 10, "equal_strict", strict=True)
    assert v.outcome == NC and v.reasons == ["UNIT_NOT_STATED"]


def test_a_unit_on_one_side_only_needs_review_even_when_the_numbers_are_equal():
    v = q(10, 10, "equal_strict", ra=row("EA"))
    assert v.outcome == RR and v.reasons == ["UNIT_ON_ONE_SIDE_ONLY"] and v.category is None


def test_different_units_are_not_comparable_and_never_converted():
    v = q(10, 10, "equal_strict", ra=row("EA"), rb=row("BOX"))
    assert v.outcome == NC and v.reasons == ["UNIT_DIFFERENT"]
    assert q(10, 10, "equal_strict", ra=row("EA"), rb=row("each")).outcome == NC  # no alias table
    assert q(10, 10, "equal_strict", ra=row("EA"), rb=row("ea")).outcome == M


def test_quantity_inside_the_unit_of_the_quantity_cell_is_used_when_there_is_no_uom_column():
    a = K.cmp_quantity(cand("10", "10", "decimal", unit="pcs"), cand("10", "10", "decimal", unit="kg"), {"cells": {}}, {"cells": {}}, "equal_strict", "uom", False)
    assert a.outcome == NC


# ------------------------------------------------------------------------------------------------------------- money and currency
def money(v, **cur):
    return cand("x", str(v), "decimal", currency=cur or None)


def test_currency_basis_rules():
    gbp = {"status": "interpreted", "code": "GBP", "symbol": "£"}
    usd = {"status": "interpreted", "code": "USD", "symbol": "$"}
    assert K.cmp_money(money(5, **gbp), money(5, **gbp)).outcome == M
    v = K.cmp_money(money(5, **gbp), money(5, **usd))
    assert v.outcome == NC and v.reasons == ["CURRENCY_DIFFERENT"]
    sym = lambda s: money(5, status="ambiguous", code=None, symbol=s)  # noqa: E731
    v = K.cmp_money(sym("£"), sym("£"))
    assert v.outcome == M and v.qualifiers == ["CURRENCY_SYMBOL_ONLY"]
    assert K.cmp_money(sym("£"), sym("$")).outcome == NC
    assert K.cmp_money(money(5, **gbp), sym("£")).reasons == ["CURRENCY_BASIS_UNCERTAIN"]
    assert K.cmp_money(money(5), money(5)).qualifiers == ["CURRENCY_NOT_STATED"]


def test_money_policies():
    s = lambda v: money(v, status="ambiguous", code=None, symbol="£")  # noqa: E731
    assert K.cmp_money(s(10), s(10.5), policy="equal_strict").outcome == X
    assert K.cmp_money(s(10), s(10.5)).outcome == RR
    assert K.cmp_money(s(100), s(100), policy="credit_total").outcome == M
    assert K.cmp_money(s(40), s(100), policy="credit_total").reasons == ["PARTIAL_CREDIT_AMOUNT"]
    assert K.cmp_money(s(120), s(100), policy="credit_total").reasons == ["CREDIT_EXCEEDS_INVOICE_AMOUNT"]
    assert K.cmp_currency(s(1), s(2)).outcome == M


# ------------------------------------------------------------------------------------------------------------- trust
def test_a_difference_on_a_value_with_unverified_location_is_not_asserted_as_a_mismatch():
    v = K.cmp_reference(cand("PO1", ev="location_partially_verified"), cand("PO2"))
    assert v.outcome == RR and v.reasons[0] == "DIFFERENCE_ON_LIMITED_TRUST"
    for ev in ("missing_evidence", "invalid_reference", "not_available"):
        assert K.cmp_reference(cand("PO1"), cand("PO2", ev=ev)).outcome == RR


def test_a_difference_inside_an_untrusted_table_row_is_not_asserted_as_a_mismatch():
    bad = {"cells": {}, "untrusted_reasons": ["ROW_ALIGNMENT_AMBIGUOUS"]}
    v = K.cmp_quantity(num(5), num(6), bad, row(), "equal_strict", "uom", False)
    assert v.outcome == RR and v.reasons[0] == "DIFFERENCE_ON_LIMITED_TRUST"


def test_equal_values_on_limited_trust_stay_equal_but_the_side_is_marked_limited():
    v = K.cmp_reference(cand("PO1", ev="location_partially_verified"), cand("PO1"))
    assert v.outcome == M
    from comparison.models.document_view import trust_of
    assert trust_of(cand("PO1", ev="location_partially_verified"))[0] == "limited"
    assert trust_of(cand("PO1"))[0] == "verified_location"
