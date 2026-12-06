"""Field-type validation of OCR text for critical values. Every expected value is worked out by hand.

The rules under test:
- a look-alike character (O/0, I/1, S/5, ...) is corrected only where a checksum confirms the result (IBAN, container
  number) and exactly one candidate passes it; elsewhere the reading is offered as a suggestion and never applied;
- a separator repair in a number is applied only if the OCR line was not flagged low_confidence;
- nothing is replaced globally, and a value that is already well formed is returned unchanged.
These limits come from the validation split: unconfirmed look-alike fixes in numbers were wrong 4 times out of 7, and
separator repairs on flagged lines 10 times out of 80 (docs/FIELD_VALIDATION.md, section 5).
"""
import pytest

from globiq_ocr.field_validation import FIELD_TYPES, validate
from globiq_ocr.field_validation.checks import container_check_digit, iban_ok


# ---------------------------------------------------------------- IBAN

def test_iban_valid_as_printed():
    r = validate("iban", "GB58OFXI03603665258293")  # the letters O and I are part of the bank code
    assert (r.status, r.value) == ("valid", "GB58OFXI03603665258293")


def test_iban_printed_in_groups_of_four_is_the_same_iban():
    r = validate("iban", "GB58 OFXI 0360 3665 2582 93")
    assert (r.status, r.value) == ("valid", "GB58OFXI03603665258293")


def test_iban_digits_read_for_letters_in_the_bank_code_are_corrected_and_confirmed_by_checksum():
    r = validate("iban", "GB580FX103603665258293")  # OCR read O as 0 and I as 1
    assert (r.status, r.value, r.reason) == ("corrected", "GB58OFXI03603665258293", "lookalike_checksum_confirmed")


def test_iban_letter_read_for_a_digit_is_corrected():
    r = validate("iban", "GBO9QLPP21218148541625")  # check digits must be digits
    assert iban_ok("GB09QLPP21218148541625")
    assert (r.status, r.value) == ("corrected", "GB09QLPP21218148541625")


def test_iban_with_a_real_digit_error_is_invalid_not_guessed():
    r = validate("iban", "GB58OFXI03603665258294")  # last digit wrong: no look-alike can explain it
    assert (r.status, r.reason, r.value) == ("invalid", "checksum_failed", None)


def test_iban_wrong_length_and_bad_characters():
    assert validate("iban", "GB58OFXI0360366525829").reason == "wrong_length"
    assert validate("iban", "GB58-OFXI-0360").reason == "bad_characters"


def test_iban_unknown_country_is_checked_but_never_corrected():
    assert validate("iban", "MU17BOMM0101101030300200000MUR").status == "valid"  # Mauritius: checksum only
    r = validate("iban", "MU17BOMM0I0110103030O200000MUR")
    assert (r.status, r.reason) == ("invalid", "checksum_failed")


# ---------------------------------------------------------------- container number (ISO 6346)

def test_container_check_digit_by_hand():
    # CSQU305438: C=13 S=30 Q=28 U=32, weights 1,2,4,...,512 -> sum 6185, 6185 mod 11 = 3
    assert container_check_digit("CSQU305438") == 3


def test_container_valid_and_lookalike_corrected():
    assert validate("container_number", "CSQU3054383").status == "valid"
    assert validate("container_number", "CSQU 305438-3").value == "CSQU3054383"
    r = validate("container_number", "C5QU3O54383")  # S read as 5 (letter position), O read for 0 (digit position)
    assert (r.status, r.value) == ("corrected", "CSQU3054383")


def test_container_wrong_check_digit_is_invalid():
    assert validate("container_number", "CSQU3054384").reason == "checksum_failed"
    assert validate("container_number", "CSQX3054383").reason == "bad_format"  # category letter must be U, J or Z


# ---------------------------------------------------------------- amounts, counts, measures

@pytest.mark.parametrize("text,value", [
    ("608,422.56", "608422.56"), ("51.41", "51.41"), ("EUR 751,528.92", "EUR 751528.92"),
    ("$5,060.16", "$ 5060.16"), ("0.90", "0.90"), ("1,246,782.63", "1246782.63"), ("751.00 EUR", "EUR 751.00"),
])
def test_amount_valid(text, value):
    r = validate("amount", text)
    assert (r.status, r.value) == ("valid", value)


@pytest.mark.parametrize("text,value,why", [
    ("482.378.40", "482378.40", "two dots: only the last can be the decimal point"),
    ("608, 422.56", "608422.56", "space after a thousands comma"),
    ("160,781 35", "160781.35", "a space between digits is a misread separator; only '.' gives a number"),
    ("26.889 39", "26889.39", "only ',' in place of the space gives a valid number (26.889,39)"),
    ("EUR 751.528. 92", "EUR 751528.92", "one separator swap plus one space"),
])
def test_amount_unique_repair(text, value, why):
    r = validate("amount", text)
    assert (r.status, r.value) == ("corrected", value), why


@pytest.mark.parametrize("text,reason", [
    ("1,234", "ambiguous"),              # 1234 (US) or 1.234 (EU) without a convention
    ("88,157.25 95", "bad_format"),      # a stray number after the amount is never merged into it
    ("12 34.56", "bad_format"),          # a spurious space inside a digit group: no valid reading
    ("4n", "bad_characters"),
    ("1O5.00", "bad_characters"),        # a letter in a number: suggested (105.00), never applied
    ("", "empty"),
])
def test_amount_not_guessed(text, reason):
    r = validate("amount", text)
    assert (r.status, r.reason) == ("invalid", reason)


def test_lookalike_letters_in_numbers_are_suggestions_only():
    r = validate("amount", "1O5.00")
    assert (r.status, r.candidates) == ("invalid", ("105.00",))
    r = validate("count", "ll")  # it may be 11 - or the 'SS' that was really 50
    assert (r.status, r.value, r.candidates) == ("invalid", None, ("11",))


def test_separator_repair_is_not_applied_on_a_low_confidence_line():
    assert validate("amount", "482.378.40").status == "corrected"
    r = validate("amount", "482.378.40", low_confidence=True)
    assert (r.status, r.reason, r.candidates) == ("invalid", "repair_needs_review", ("482378.40",))
    assert validate("amount", "482,378.40", low_confidence=True).status == "valid"  # nothing to repair


def test_checksum_confirmed_corrections_do_not_depend_on_the_flag():
    assert validate("iban", "GB580FX103603665258293", low_confidence=True).status == "corrected"


def test_document_convention_resolves_ambiguity_and_flags_missing_decimals():
    assert validate("amount", "1,234", decimal_separator=".").value == "1234"
    assert validate("amount", "1,234", decimal_separator=",").value == "1.234"
    r = validate("amount", "5141", decimal_separator=".", decimals=2)  # printed 51.41, decimal point lost
    assert (r.status, r.reason) == ("invalid", "wrong_decimals")
    assert validate("amount", "51.41", decimal_separator=".", decimals=2).status == "valid"


def test_count_is_an_integer():
    assert validate("count", "3,529").value == "3529"
    assert validate("count", "9.008").value == "9008"   # only an integer reading exists (European grouping)
    r = validate("count", "9.008", decimal_separator=".")
    assert (r.status, r.value) == ("corrected", "9008")  # with US convention: '.' read for ','
    assert validate("count", "12.5").reason == "not_an_integer"


def test_measure_with_unit():
    assert validate("measure", "301,639.22 kg").value == "301639.22 kg"
    assert validate("measure", "301,639.22 KGS").value == "301639.22 kg"
    assert validate("measure", "15.58").value == "15.58"
    assert validate("measure", "15.58 parsecs").reason == "bad_format"


# ---------------------------------------------------------------- dates, currency, SWIFT, HS code, identifiers

@pytest.mark.parametrize("text", ["25 Jul 2026", "25 jul 2026", "25 July 2026", "2026-07-25", "Jul 25, 2026"])
def test_date_formats_give_one_canonical_date(text):
    assert validate("date", text).value == "2026-07-25"


def test_date_checks():
    assert validate("date", "31 Feb 2026").reason == "not_a_date"
    assert validate("date", "05/07/2026").reason == "ambiguous"  # 5 July or May 7
    assert validate("date", "05/07/2026", date_order="DMY").value == "2026-07-05"
    r = validate("date", "25 Jul 2O26")  # letter O in the year: suggested, not applied
    assert (r.status, r.candidates) == ("invalid", ("2026-07-25",))
    assert validate("date", "25 Juq 2026").reason == "bad_format"  # month letters are never guessed


def test_currency():
    assert (validate("currency", "USD").status, validate("currency", "EUR").value) == ("valid", "EUR")
    r = validate("currency", "USO")
    assert (r.status, r.reason) == ("invalid", "unknown_currency")
    r = validate("currency", "U5D")  # digit in a letter position: suggested, not applied (no checksum)
    assert (r.status, r.candidates) == ("invalid", ("USD",))
    assert validate("currency", "€").value == "€"


def test_swift():
    assert validate("swift", "ABNANL2A").status == "valid"
    assert validate("swift", "DEUTDEFF500").status == "valid"
    assert (validate("swift", "ABNAM 2A").status, validate("swift", "ABNAM 2A").reason) == ("invalid", "bad_format")
    r = validate("swift", "A8NANL2A")  # digit in a letter position: no checksum, so suggested only
    assert (r.status, r.candidates) == ("invalid", ("ABNANL2A",))


def test_hs_code_digits_are_what_matter():
    for t in ("8911.46.92", "8911 46 92", "89114692", "8911.4692"):
        assert validate("hs_code", t).value == "89114692"
    assert validate("hs_code", "8911.46.9").reason == "wrong_length"
    r = validate("hs_code", "89I1.46.92")
    assert (r.status, r.candidates) == ("invalid", ("89114692",))


def test_identifier_is_never_changed_by_lookalikes():
    for t in ("SKU-87542", "OOLU1234567", "INV-2025-6102", "SL235143", "B0OK-01"):
        r = validate("identifier", t)
        assert (r.status, r.value) == ("valid", t)
    assert validate("identifier", "$L235143").status == "valid"  # no format known: cannot tell it is wrong


def test_identifier_spaces_next_to_a_hyphen_are_removed_other_spaces_are_invalid():
    assert validate("identifier", "INV -2025-6102").value == "INV-2025-6102"
    assert validate("identifier", "INV - 2026-0928").value == "INV-2026-0928"
    assert validate("identifier", "883 208-444").reason == "unexpected_whitespace"
    assert validate("identifier", "SKU-860 34").reason == "unexpected_whitespace"


def test_unknown_type_and_listing():
    assert validate("colour", "red").status == "unchecked"
    assert set(FIELD_TYPES) == {"iban", "container_number", "swift", "currency", "date", "amount", "count", "measure",
                                "hs_code", "identifier"}


def test_validator_agrees_with_the_generator_checksums():
    import random

    from globiq_ocr.evaluation.generator import _container, _iban
    rng = random.Random(7)
    for _ in range(200):
        assert validate("iban", _iban(rng)).status == "valid"
        assert validate("container_number", _container(rng)).status == "valid"


def test_valid_input_is_never_changed():
    # a value that already passes is returned as is, even if a look-alike variant would pass too
    assert validate("iban", "GB09QLPP21218148541625").status == "valid"
    assert validate("amount", "100.00").value == "100.00"
