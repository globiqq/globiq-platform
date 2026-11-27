"""v0.9 Stage 1: document- and column-context checks on number precision (field_validation.context).

Regression for the v0.8 held-out silent errors: CBM values printed '1.68' and read '168' were well formed and
accepted. Context is supporting evidence only: a value is flagged for review, never changed.
"""
import pytest

from globiq_ocr.field_validation import ACCEPTED, NEEDS_REVIEW, REJECTED, FieldContext, review

OK = dict(confidence=96.0, quality_flags=[], page_flags=[], source_box=[1.0, 2.0, 3.0, 4.0], page_number=1)
CBM_COLUMN = ("15.58", "13.54", "9.37")


def cbm(value, *column, **kw):
    ctx = kw.pop("context", None) or FieldContext(unit="m3", column_values=tuple(column))
    return review("measure", value, context=ctx, **OK, **kw)


# --- CBM: the regression ------------------------------------------------------------------------------------------

def test_correct_cbm_in_a_two_decimal_column_is_accepted():
    r = cbm("1.54", *CBM_COLUMN)
    assert r.decision == ACCEPTED
    assert r.expected_format["decimals"] == 2 and r.expected_format["source"] == "column"


def test_lost_decimal_point_in_a_two_decimal_column_needs_review():
    r = cbm("154", *CBM_COLUMN)
    assert r.decision == NEEDS_REVIEW
    assert "decimals_differ_from_column" in r.reasons
    assert r.raw_value == "154"                       # never transformed
    assert "1.54" not in r.candidates and r.candidates == ()   # never inferred from magnitude
    assert r.expected_format["observed_decimals"] == 0 and r.expected_format["decimals"] == 2


@pytest.mark.parametrize("printed,read", [("1.54", "154"), ("1.61", "161"), ("4.11", "411"), ("11.62", "1162"),
                                          ("1.68", "168")])
def test_every_held_out_decimal_loss_case_is_flagged(printed, read):
    assert cbm(read, *CBM_COLUMN).decision == NEEDS_REVIEW
    assert cbm(printed, *CBM_COLUMN).decision == ACCEPTED


def test_explicit_two_decimals_rejects_a_value_without_decimals():
    # the caller declares the format: a value that does not have it is not a valid reading of this field
    r = review("measure", "154", context=FieldContext(unit="m3", decimals=2), **OK)
    assert r.decision == REJECTED and "wrong_decimals" in r.reasons
    assert r.expected_format["source"] == "explicit"


def test_expected_format_mask_sets_the_decimals():
    assert review("measure", "154", context=FieldContext(expected_format="#,##0.00"), **OK).decision == REJECTED
    assert review("measure", "1.54", context=FieldContext(expected_format="0.00"), **OK).decision == ACCEPTED
    r = review("measure", "1.54", context=FieldContext(expected_format="weird"), **OK)
    assert r.decision == NEEDS_REVIEW and "expected_format_unrecognized" in r.reasons


def test_cbm_with_decimals_and_no_established_convention_is_accepted():
    r = cbm("1.54")
    assert r.decision == ACCEPTED and r.expected_format["source"] == "unknown"


def test_integer_measure_without_any_convention_needs_review():
    # insufficient formatting evidence: '154' may or may not have lost a decimal point; never decided by magnitude
    r = cbm("154")
    assert r.decision == NEEDS_REVIEW and "decimal_convention_unknown" in r.reasons


def test_one_neighbour_is_not_enough_to_establish_a_convention():
    r = cbm("154", "15.58")
    assert "decimals_differ_from_column" not in r.reasons
    assert "decimal_convention_unknown" in r.reasons


# --- other precision conventions ---------------------------------------------------------------------------------

def test_three_decimal_column():
    # '1.540' is ambiguous (1.54 or 1540) unless the decimal separator is known, so the convention needs it
    col = ("2.150", "3.075", "0.980")
    assert cbm("1.540", *col, decimal_separator=".").decision == ACCEPTED
    assert cbm("1.540", *col).decision == NEEDS_REVIEW and "ambiguous" in cbm("1.540", *col).reasons
    r = cbm("1.54", *col, decimal_separator=".")
    assert r.decision == NEEDS_REVIEW and r.expected_format["decimals"] == 3


def test_comma_decimal_column():
    col = ("15,58", "13,54", "9,37")
    assert review("measure", "1,54", decimal_separator=",", context=FieldContext(column_values=col), **OK).decision == ACCEPTED
    r = review("measure", "154", decimal_separator=",", context=FieldContext(column_values=col), **OK)
    assert r.decision == NEEDS_REVIEW and "decimals_differ_from_column" in r.reasons


def test_majority_convention_tolerates_one_odd_neighbour():
    assert "decimals_differ_from_column" in cbm("154", "15.58", "13.54", "9.37", "7").reasons


def test_mixed_precision_column_establishes_no_convention():
    r = cbm("1.5", "2.25", "3", "4.125")
    assert "decimals_differ_from_column" not in r.reasons
    assert r.expected_format["source"] == "unknown" and r.decision == ACCEPTED


def test_ambiguous_neighbours_are_not_evidence():
    # '1,540' could be 1540 or 1.540 without a known convention: it does not count either way
    r = cbm("154", "1,540", "2,310", "3,775")
    assert r.expected_format["support"] == 0


# --- units and mixed measurement columns ------------------------------------------------------------------------

def test_values_in_another_unit_are_ignored():
    col = ("15.58 m3", "13.54 m3", "9.37 m3")
    r = review("measure", "1,200 kg", decimal_separator=".", context=FieldContext(column_values=col), **OK)
    assert "decimals_differ_from_column" not in r.reasons
    assert "decimal_convention_unknown" in r.reasons      # an integer weight with no evidence about weights


def test_cbm_and_m3_are_the_same_unit():
    r = review("measure", "154 cbm", context=FieldContext(column_values=("15.58 m3", "13.54 m3")), **OK)
    assert "decimals_differ_from_column" in r.reasons


def test_mixed_column_uses_only_the_values_unit():
    col = ("12.50 kg", "8.75 kg", "15 m3", "20 m3")
    assert "decimals_differ_from_column" in review("measure", "1,200 kg", decimal_separator=".",
                                                   context=FieldContext(column_values=col), **OK).reasons
    assert review("measure", "18 m3", context=FieldContext(column_values=col), **OK).decision == ACCEPTED


def test_context_unit_applies_to_bare_numbers():
    r = review("measure", "154", context=FieldContext(unit="m3", column_values=("15.58 m3", "13.54 m3")), **OK)
    assert "decimals_differ_from_column" in r.reasons


# --- legitimate integers --------------------------------------------------------------------------------------------

def test_integer_column_accepts_integers():
    assert cbm("15", "12", "8", "20").decision == ACCEPTED


def test_value_with_decimals_in_an_integer_column_needs_review():
    assert "decimals_differ_from_column" in cbm("15.50", "12", "8", "20").reasons


def test_package_count_is_never_held_to_a_decimal_convention():
    r = review("count", "154", context=FieldContext(column_values=("1.54", "2.10", "3.75")), **OK)
    assert r.decision == ACCEPTED and "decimal_convention_unknown" not in r.reasons


def test_document_context_is_used_when_the_column_is_too_small():
    ctx = FieldContext(unit="m3", column_values=("15.58",), document_values=("3.25 m3", "41.70 m3"))
    r = review("measure", "168", context=ctx, **OK)
    assert "decimals_differ_from_document" in r.reasons


# --- amount and quantity must not change ----------------------------------------------------------------------------

@pytest.mark.parametrize("ftype,value,kw", [
    ("amount", "6,969.84", dict(decimal_separator=".", decimals=2)),
    ("amount", "1,234.56", dict(decimal_separator=".", decimals=2)),
    ("amount", "5141", dict(decimal_separator=".", decimals=2)),
    ("count", "7,920", dict(decimal_separator=".")),
    ("count", "1,040", dict(decimal_separator=".")),
])
def test_amount_and_quantity_decisions_are_identical_with_and_without_context(ftype, value, kw):
    plain = review(ftype, value, **OK, **kw)
    with_ctx = review(ftype, value, context=FieldContext(column_values=("1,234.50", "88.10", "15.58")), **OK, **kw)
    assert (plain.decision, plain.reasons, plain.extracted_value) == (with_ctx.decision, with_ctx.reasons,
                                                                       with_ctx.extracted_value)


def test_amount_without_hints_uses_column_context_but_no_unknown_convention_rule():
    col = ("1,234.50", "88.10", "15.58")
    assert "decimals_differ_from_column" in review("amount", "5141", context=FieldContext(column_values=col), **OK).reasons
    assert "decimal_convention_unknown" not in review("amount", "5141", **OK).reasons


# --- safety ----------------------------------------------------------------------------------------------------------

def test_a_failed_validation_never_becomes_accepted_through_context():
    r = cbm("1.5A", *CBM_COLUMN)
    assert r.decision == REJECTED


def test_context_from_a_plain_dict():
    r = review("measure", "154", context={"unit": "m3", "column_values": list(CBM_COLUMN)}, **OK)
    assert "decimals_differ_from_column" in r.reasons


def test_traceability_fields_are_reported():
    r = review("measure", "154", context=FieldContext(unit="m3", column_values=CBM_COLUMN), ocr_pass="S1", **OK)
    d = r.as_dict()
    assert d["ocr_pass"] == "S1" and d["raw_value"] == "154" and d["source_box"] == [1.0, 2.0, 3.0, 4.0]
    assert d["expected_format"] == {"decimals": 2, "source": "column", "unit": "m3", "support": 3, "of": 3,
                                    "observed_decimals": 0}


def test_no_context_keeps_the_v08_result_for_non_measures():
    for ftype, value in (("amount", "1,234.56"), ("count", "154"), ("iban", "GB58OFXI03603665258293")):
        assert review(ftype, value, **OK).expected_format is None


def test_unitless_quantity_with_one_neighbour_is_not_sent_to_review():
    # v0.9 Stage 1 finding: two correct quantities ('494', '344') went to review because quantities use the
    # 'measure' validator; the unknown-convention rule now needs a unit (the caller says it is a physical measure)
    r = review("measure", "494", context=FieldContext(column_values=("344",)), decimal_separator=".", **OK)
    assert r.decision == ACCEPTED and "decimal_convention_unknown" not in r.reasons
    assert review("measure", "494", decimal_separator=".", **OK).decision == ACCEPTED
    r = review("measure", "494", context=FieldContext(unit="kg", column_values=("344",)), decimal_separator=".", **OK)
    assert "decimal_convention_unknown" in r.reasons


def test_review_block_value_takes_the_pass_from_the_ocr_trace():
    from globiq_ocr.field_validation import review_block_value
    block = {"block_id": "p1-b0007", "text": "CBM 154", "bbox": [1, 2, 3, 4], "confidence": 96.0, "quality_flags": []}
    page = {"page_number": 1, "quality_flags": []}
    trace = {"document_id": "d_x", "pages": [{"page_number": 1, "blocks": [{"block_id": "p1-b0007", "source_pass": "S1"}]}]}
    r = review_block_value("measure", "154", block, page, trace=trace,
                           context=FieldContext(unit="m3", column_values=CBM_COLUMN))
    assert (r.ocr_pass, r.page_number, r.source_box, r.raw_value) == ("S1", 1, [1, 2, 3, 4], "154")
    assert review_block_value("measure", "154", block, page).ocr_pass is None
