"""Stage 05 Interpretation: the isolated readers (numbers, dates, currency, total weight). Pure functions, SYNTHETIC strings only: no Reading, no ML, no PDF.

Each test pins a rule of config/interpretation_rules.json (owner decisions Q1-Q6, 2026-11-28; guide N1-N7). They prove the rules behave as written, not that they are
right for real documents.

Run (from the project root):
    python -m pytest ragab_nlp/tests/interpretation/test_interp_readers.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "interpretation"))
import currency_reader as CR  # noqa: E402
import date_reader as DR  # noqa: E402
import number_reader as NR  # noqa: E402
import weight_reader as WR  # noqa: E402

RULES = json.loads((ROOT / "config" / "interpretation_rules.json").read_text(encoding="utf-8"))
MONTHS = RULES["dates"]["month_names"]
NBSP, NNBSP = " ", " "


# ====================================================================================== numbers (INT-A1, INT-A2, INT-A4)
@pytest.mark.parametrize("raw, value, rest", [
    ("2 498,12 €", "2498.12", "€"), (f"2{NBSP}498,12 €", "2498.12", "€"), (f"1{NNBSP}168,55 €", "1168.55", "€"),
    ("£720.60", "720.60", "£"), ("$2,356.95", "2356.95", "$"), ("1.857,80", "1857.80", ""), ("56,52 €", "56.52", "€"),
    ("12", "12", ""), ("0,123", "0.123", ""), ("0.123", "0.123", ""), ("1,2345", "1.2345", ""), ("1.234.567", "1234567", ""),
    ("1,234,567", "1234567", ""), ("1 234", "1234", ""), ("10.00", "10.00", "")])
def test_numbers_whose_own_structure_is_unambiguous_are_read_without_help(raw, value, rest):
    r = NR.read_number(raw)
    assert r["status"] == "interpreted" and r["value"] == value and r["rest"] == rest and r["rule"] == "INT-A1"


def test_trailing_zeros_and_digits_are_kept_as_printed():
    assert NR.read_number("10,50")["value"] == "10.50" and NR.read_number("007")["value"] == "007"      # nothing is rounded or reformatted


@pytest.mark.parametrize("raw", ["1,234", "1.234", "999,999"])
def test_a_single_mark_followed_by_three_digits_is_ambiguous_without_evidence(raw):
    r = NR.read_number(raw)
    assert r["status"] == "ambiguous" and r["value"] is None and r["rule"] == "INT-A2"
    ip, fp = raw.replace(",", ".").split(".")
    assert r["alternatives"] == [f"{ip}.{fp}", f"{ip}{fp}"]                      # both readings listed, none chosen


def test_the_same_number_is_resolved_by_unambiguous_amounts_of_the_same_document():
    assert NR.read_number("1,234", {"decimal_char": ","})["value"] == "1.234"
    assert NR.read_number("1,234", {"decimal_char": "."})["value"] == "1234"
    r = NR.read_number("1,234", {"decimal_char": ","})
    assert r["rule"] == "INT-A2" and r["assumptions"]                             # the assumption is recorded
    assert NR.read_number("1.234", {"decimal_char": "."})["value"] == "1.234"


@pytest.mark.parametrize("ctx", [None, "conflict"])
def test_no_evidence_or_conflicting_evidence_leaves_the_number_ambiguous(ctx):
    assert NR.read_number("1,234", {"decimal_char": ctx})["status"] == "ambiguous"


@pytest.mark.parametrize("raw", ["-5", "+5", "−5", "5 pcs 6", "abc", "", "12 34", "1'234", "1,23,4", "1.2.3", ".5", "5,", "1,234.567,8"])
def test_numbers_without_an_approved_reading_are_unsupported_and_never_invented(raw):
    r = NR.read_number(raw)
    assert r["status"] == "unsupported" and r["value"] is None and r["rule"] == "INT-A4" and r["reason"]


def test_document_decimal_context():
    assert NR.document_decimal_context(["2 260,74 €", "56,52 €"]) == ","
    assert NR.document_decimal_context(["£1.13", "£3.40"]) == "."
    assert NR.document_decimal_context(["£1.13", "56,52 €"]) == "conflict"
    assert NR.document_decimal_context(["12", "1 234", "1,234"]) is None          # integers and ambiguous numbers give no evidence
    assert NR.document_decimal_context([]) is None


# ====================================================================================== dates (INT-D1..D4)
@pytest.mark.parametrize("raw, iso", [("2023-08-07", "2023-08-07"), ("2025/03/05", "2025-03-05"), ("5 Mar 2025", "2025-03-05"), ("05 March 2025", "2025-03-05"),
                                      ("1 janvier 2025", "2025-01-01"), ("31 octobre 2011", "2011-10-31"), ("13 mai 2024", "2024-05-13"), ("March 5, 2025", "2025-03-05"),
                                      ("1st May 2025", "2025-05-01"), ("5 août 2024", "2024-08-05"), ("23 Feb 2023", "2023-02-23")])
def test_year_first_and_month_name_dates_are_interpreted(raw, iso):
    r = DR.read_date(raw, None, MONTHS)
    assert r["status"] == "interpreted" and r["value"] == iso and r["rule"] == "INT-D1"


@pytest.mark.parametrize("raw, iso", [("13/02/2025", "2025-02-13"), ("02/23/2025", "2025-02-23"), ("05/05/2025", "2025-05-05"), ("30.01.2025", "2025-01-30")])
def test_a_numeric_date_with_only_one_valid_order_or_two_equal_orders_is_interpreted(raw, iso):
    r = DR.read_date(raw, None, MONTHS)
    assert r["status"] == "interpreted" and r["value"] == iso and r["rule"] == "INT-D1"


@pytest.mark.parametrize("raw, alts", [("02/12/2025", ["2025-12-02", "2025-02-12"]), ("09.08.2024", ["2024-08-09", "2024-09-08"]), ("05/09/2015", ["2015-09-05", "2015-05-09"])])
def test_a_day_month_date_is_ambiguous_without_evidence_and_keeps_both_candidates(raw, alts):
    r = DR.read_date(raw, None, MONTHS)
    assert r["status"] == "ambiguous" and r["value"] is None and r["rule"] == "INT-D3" and r["alternatives"] == alts


def test_another_date_of_the_same_shape_in_the_same_document_resolves_the_order():
    ctx = DR.document_date_context(["02/12/2025", "02/23/2025"])
    assert ctx == {"/": "mdy"}
    r = DR.read_date("02/12/2025", ctx, MONTHS)
    assert r["status"] == "interpreted" and r["value"] == "2025-02-12" and r["rule"] == "INT-D2" and r["assumptions"]
    assert DR.read_date("02/12/2025", {"/": "dmy"}, MONTHS)["value"] == "2025-12-02"


def test_evidence_of_another_separator_or_conflicting_evidence_does_not_resolve():
    assert DR.read_date("02/12/2025", {".": "mdy"}, MONTHS)["status"] == "ambiguous"        # a dot date says nothing about slash dates
    assert DR.document_date_context(["13/02/2025", "02/23/2025"]) == {"/": "conflict"}
    r = DR.read_date("02/12/2025", {"/": "conflict"}, MONTHS)
    assert r["status"] == "ambiguous" and "disagree" in r["reason"]


def test_the_language_or_locale_is_never_used_to_choose_an_order():
    # a French-looking document: still ambiguous, whatever the language of the labels
    assert DR.read_date("09.08.2024", {}, MONTHS)["status"] == "ambiguous"
    assert "locale" not in DR.read_date.__code__.co_varnames and "language" not in DR.read_date.__code__.co_varnames


@pytest.mark.parametrize("raw", ["31/04/2025", "2025-02-30", "32/13/2025", "30/02/2025", "2025-13-01", "31 April 2025"])
def test_dates_that_are_not_valid_under_any_reading_are_invalid(raw):
    r = DR.read_date(raw, None, MONTHS)
    assert r["status"] == "invalid" and r["value"] is None and r["rule"] == "INT-D4"


@pytest.mark.parametrize("raw", ["02/12/25", "foo 12 2025", "Q1 2025", "from 1 May to 5 May 2025", "next week", "2025"])
def test_unsupported_date_layouts_are_not_guessed(raw):
    assert DR.read_date(raw, None, MONTHS)["status"] == "unsupported"


# ====================================================================================== currency (INT-C1..C3)
CUR = RULES["currency"]


@pytest.mark.parametrize("text", ["€", "$", "£", "¥", "€ ", " $"])
def test_a_bare_symbol_never_establishes_a_currency(text):
    r = CR.read_currency(text, CUR)
    assert r["status"] == "ambiguous" and r["code"] is None and r["symbol"] == text.strip() and r["rule"] == "INT-C3"


@pytest.mark.parametrize("text, code", [("EUR", "EUR"), ("USD", "USD"), ("GBP €", "GBP"), ("CHF", "CHF"), ("euros", "EUR"), ("pound sterling", "GBP"), ("US dollars", "USD"),
                                         ("Francs suisses", "CHF"), ("EUR €", "EUR")])
def test_an_explicit_code_or_a_name_identifying_one_currency_is_recognised(text, code):
    r = CR.read_currency(text, CUR)
    assert r["status"] == "interpreted" and r["code"] == code and r["rule"] in ("INT-C1", "INT-C2")


@pytest.mark.parametrize("text", ["dollars", "pounds", "francs", "dinar"])
def test_a_name_shared_by_several_currencies_is_ambiguous(text):
    assert CR.read_currency(text, CUR)["status"] == "ambiguous"


def test_conflicting_explicit_currencies_are_ambiguous_and_unknown_codes_unsupported():
    assert CR.read_currency("EUR USD", CUR)["status"] == "ambiguous"
    assert CR.read_currency("XYZ", CUR)["status"] == "unsupported"
    assert CR.read_currency("", CUR)["status"] == "not_present" and CR.read_currency("net", CUR)["status"] == "not_present"


def test_the_currency_list_has_no_symbol_to_code_shortcut():
    assert set(CUR["symbols"]) == {"$", "€", "£", "¥"} and "€" not in CUR["written_names"] and "$" not in CUR["written_names"]


# ====================================================================================== total weight (INT-W1..W5)
WT = RULES["weights"]


@pytest.mark.parametrize("raw, kg", [("64.25 kg", "64.25"), ("12,14 kg", "12.14"), ("7,11 KG", "7.11"), ("10.59 kgs", "10.59"), ("101,68 kilogrammes", "101.68")])
def test_total_weight_in_kg_is_interpreted_with_raw_value_and_unit_kept(raw, kg):
    r = WR.read_total_weight(raw, WT)
    assert r["status"] == "interpreted" and r["kg_value"] == kg and r["rule"] == "INT-W1" and r["factor"] == "1" and r["raw_unit"]


@pytest.mark.parametrize("raw, kg", [("2.5 metric ton", "2500.0"), ("2,5 tonnes", "2500.0"), ("1 metric tonne", "1000"), ("0.5 tonne", "500.0")])
def test_a_metric_tonne_is_converted_only_with_explicit_wording_and_the_evidence_is_recorded(raw, kg):
    r = WR.read_total_weight(raw, WT)
    assert r["status"] == "interpreted" and r["kg_value"] == kg and r["rule"] == "INT-W2" and r["factor"] == "1000" and r["evidence_for_unit"]


@pytest.mark.parametrize("raw", ["2.5 t", "2.5 ton", "2.5 tons", "3 T"])
def test_a_bare_ton_is_ambiguous_and_not_converted(raw):
    r = WR.read_total_weight(raw, WT)
    assert r["status"] == "ambiguous" and r["kg_value"] is None and r["rule"] == "INT-W3"


def test_a_missing_unit_never_defaults_to_kg():
    r = WR.read_total_weight("12", WT)
    assert r["status"] == "ambiguous" and r["kg_value"] is None and r["rule"] == "INT-W4"


@pytest.mark.parametrize("raw, unit", [("12 lbs", "lbs"), ("500 g", "g"), ("3 oz", "oz"), ("5 furlongs", "furlongs")])
def test_units_outside_the_approved_table_are_unsupported_with_raw_kept(raw, unit):
    r = WR.read_total_weight(raw, WT)
    assert r["status"] == "unsupported" and r["kg_value"] is None and r["rule"] == "INT-W5" and r["raw_unit"] == unit


def test_weight_uses_the_same_separator_policy():
    assert WR.read_total_weight("1,234 kg", WT)["status"] == "ambiguous"
    assert WR.read_total_weight("1,234 kg", WT, {"decimal_char": ","})["kg_value"] == "1.234"
    assert WR.read_total_weight("-5 kg", WT)["status"] == "unsupported"
