"""Text-shape signals that add low_confidence to a line. They never change text. Hand-made examples, including
correct values that must NOT fire (IBANs, container numbers, HS codes, dates, ZIP and UK postcodes, standalone
reference numbers, decimals like 0.125). The postcode and reference-number cases come from Ragab's sample documents,
where an earlier version of the checks raised false alarms."""
import pytest

from globiq_ocr.text_signals import SIGNALS, line_signals, page_convention

US_PAGE = ["Total: 1,234.56", "Net Weight: 12,500.00 kg", "Unit price 9.89"]
EU_PAGE = ["Summe: 1.234,56", "Gewicht: 12.500,00 kg"]


def test_page_convention():
    assert page_convention(US_PAGE) == "US" and page_convention(EU_PAGE) == "EU"
    assert page_convention(["Invoice No: INV-1", "12.50"]) is None           # no evidence
    assert page_convention(["1,234.56", "1.234,56"]) is None                  # mixed: no decision


@pytest.mark.parametrize("text,signal", [
    ("41.144 31", "split_decimal"),             # printed 41,144.31
    ("160,781 35", "split_decimal"),
])
def test_signal_fires_without_page_context(text, signal):
    assert signal in line_signals(text, None)


@pytest.mark.parametrize("text,signal", [
    ("Total Packages: 1.380", "convention_conflict"),   # dot grouping on a comma-grouping page
    ("6.581 CTN 313", "convention_conflict"),
    ("70,951.51 7662763 100", "long_ungrouped"),         # printed 76,627.63 in a table row
    ("171468 3.00", "long_ungrouped"),
])
def test_signal_needs_the_page_convention(text, signal):
    assert signal in line_signals(text, "US")
    assert signal not in line_signals(text, None)


@pytest.mark.parametrize("text", [
    "IBAN: GB58OFXI03603665258293", "Container No: MSCU1234567", "HS Code: 8911.46.92", "Seal No: SL235143",
    "Date: 25 Jul 2026", "Invoice No: INV-2026-0928", "Total: EUR 751,528.92", "Unit price 0.125",
    "Houston, TX 77002", "Copper Wire 2.5mm", "Qty 3,529", "SKU-87542 Basmati Rice 25kg", "Year 2026",
    "Weight 12,500.00 kg", "1,035,182.24", "PO-2025-3744", "SWIFT: ABNANL2A", "B2B", "MP3",
    "EC1A 1BB London", "SW1A 0AA", "17219", "Frozen Strawberries IQF",
])
def test_correct_values_do_not_fire(text):
    assert line_signals(text, "US") == set()


def test_eu_page_conflict_is_the_mirror_image():
    assert "convention_conflict" in line_signals("Menge: 1,380", "EU")
    assert line_signals("Menge: 1.380", "EU") == set()


def test_signal_names():
    assert set(SIGNALS) == {"split_decimal", "convention_conflict", "long_ungrouped"}


def test_a_standalone_number_is_not_flagged_even_if_it_could_be_a_damaged_amount():
    # '171468' alone may be a damaged 1,714.68 or an order number; only table rows (2+ numbers) are judged
    assert line_signals("171468", "US") == set()
