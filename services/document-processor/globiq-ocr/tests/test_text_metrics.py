"""Text metrics: counts, whitespace modes, normalized WER, empty inputs. Every expected value is worked out by hand."""
import pytest

from globiq_ocr.evaluation.metrics import (NORMALIZED_WER_OPS, ErrorCount, cer, char_errors, normalize_whitespace,
                                           score_page, summarize, tokenize, wer, word_errors)


def test_legacy_cer_wer_unchanged():
    assert cer("abc", "abd") == 1 / 3 and wer("a b c", "a x c") == 1 / 3 and cer("", "") == 0.0
    assert cer("", "x") == 1.0 and wer("", "x") == 1.0  # legacy convention kept for compatibility


def test_char_errors_counts_and_rate():
    e = char_errors("abc", "abd")
    assert (e.edits, e.ref_len, e.hyp_len) == (1, 3, 3) and e.rate == 1 / 3


def test_empty_reference_and_prediction():
    assert char_errors("", "").rate is None and char_errors("", "").edits == 0
    e = char_errors("", "xy")  # insertions against nothing: counted, but the rate is undefined
    assert e.edits == 2 and e.ref_len == 0 and e.rate is None
    assert char_errors("ab", "").rate == 1.0
    assert word_errors("", "").rate is None and word_errors("a b", "").edits == 2


def test_completely_wrong_output():
    assert char_errors("abc", "xyz").rate == 1.0
    w = word_errors("a b", "c d e")  # 2 substitutions + 1 insertion over 2 reference words: WER can exceed 1
    assert w.edits == 3 and w.ref_len == 2 and w.rate == 1.5


def test_error_counts_add():
    s = char_errors("ab", "ab") + char_errors("abcd", "")
    assert isinstance(s, ErrorCount) and (s.edits, s.ref_len) == (4, 6)


@pytest.mark.parametrize("mode,edits,ref_len", [("keep", 1, 4), ("collapse", 0, 3), ("remove", 0, 2)])
def test_whitespace_modes(mode, edits, ref_len):
    e = char_errors("A  B", "A B", whitespace=mode)
    assert (e.edits, e.ref_len) == (edits, ref_len)


def test_whitespace_mode_validated():
    with pytest.raises(ValueError):
        normalize_whitespace("a", "squash")


def test_normalized_wer_removes_label_colon_and_punctuation_debris():
    raw = word_errors("EXPORTER: Baltic", "EXPORTER . Baltic")
    assert (raw.edits, raw.ref_len) == (2, 2)  # one substitution, one insertion
    norm = word_errors("EXPORTER: Baltic", "EXPORTER . Baltic", normalized=True)
    assert (norm.edits, norm.ref_len) == (0, 2)
    assert NORMALIZED_WER_OPS  # the operations are published with the report


@pytest.mark.parametrize("ref,hyp,edits", [
    ("608,422.56", "608, 422.56", 2),  # a space inside an amount stays an error
    ("GB09QLPP21", "GBO9QLPP21", 1),   # O for 0
    ("USD 5", "EUR 5", 1),             # wrong currency code
    ("$17", "517", 1),                 # currency symbol read as a digit
    ("18.19", "1819", 1),              # missing decimal separator
    ("25 Jul 2026", "25 Jul 2025", 1),  # wrong year
    ("Invoice No", "invoice No", 1),   # case is not folded
])
def test_normalized_wer_keeps_meaningful_differences(ref, hyp, edits):
    assert word_errors(ref, hyp, normalized=True).edits == edits


def test_tokenize_normalized():
    assert tokenize("Invoice #: INV-1 , EUR 5.00 ; 12:30", normalized=True) == ["Invoice", "#", "INV-1", "EUR", "5.00", "12:30"]
    assert tokenize("Ａ１", normalized=True) == ["A1"]  # NFKC: full-width forms


def B(i, text, bbox, conf=95.0, flags=()):
    return {"block_id": f"b{i}", "reading_order": i, "level": "line", "text": text, "bbox": bbox,
            "confidence": conf, "quality_flags": list(flags)}


def test_line_cer_denominator_counts_the_same_characters_as_the_numerator():
    items = [{"text": "Qty", "box_px": [600, 200, 660, 230]}, {"text": "100", "box_px": [700, 200, 760, 230]}]
    page = {"status": "text_found", "quality_flags": [], "blocks": [B(0, "Qty100", [600, 200, 760, 230])]}
    r = score_page(page, items)
    assert (r["errors"], r["ref_chars"]) == (1, 6)  # legacy: the missing space is counted, its reference char is not
    assert (r["text"]["chars_collapse"]["edits"], r["text"]["chars_collapse"]["ref_len"]) == (1, 7)
    assert (r["text"]["chars_nospace"]["edits"], r["text"]["chars_nospace"]["ref_len"]) == (0, 6)


def test_reading_order_cer_aggregates_by_counts_not_by_weighted_rates():
    a = {"status": "text_found", "quality_flags": [], "blocks": [B(0, "ab", [0, 0, 20, 10])]}
    a_items = [{"text": "ab", "box_px": [0, 0, 20, 10]}]
    b = {"status": "text_found", "quality_flags": [], "blocks": []}
    b_items = [{"text": "abcd", "box_px": [0, 0, 40, 10]}, {"text": "efgh", "box_px": [50, 0, 90, 10]}]
    s = summarize([score_page(a, a_items), score_page(b, b_items)])
    # page b reference in reading order is "abcd efgh" (9 characters), all deleted: (0 + 9) / (2 + 9)
    assert s["order_cer"] == round(9 / 11, 4)
    assert s["text"]["order_chars"] == {"edits": 9, "ref_len": 11, "rate": round(9 / 11, 4)}
