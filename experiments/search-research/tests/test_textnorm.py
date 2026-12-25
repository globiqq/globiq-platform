import pytest

from globiq_search.textnorm import (N0, N1, N3, VocabSpeller, damerau_levenshtein, extract_code_candidates,
                                    light_stem, normalize_arabic, strip_boilerplate, tokenize)


def test_arabic_folds_alef_ya_diacritics_tatweel_and_digits():
    assert normalize_arabic("أَلْمَنيوم") == "المنيوم"           # alef-hamza + diacritics removed
    assert normalize_arabic("إسمنت") == normalize_arabic("اسمنت")
    assert normalize_arabic("مكتبى") == "مكتبي"                  # alef maqsura -> ya
    assert normalize_arabic("قهـــوة") == "قهوة"                  # tatweel removed
    assert normalize_arabic("٣٩٢٣٣٠") == "392330"                # Arabic-Indic digits
    assert normalize_arabic("coffee 090121") == "coffee 090121"  # Latin untouched


def test_ta_marbuta_folding_is_opt_in():
    assert normalize_arabic("حقيبة") == "حقيبة"
    assert normalize_arabic("حقيبة", ta_marbuta=True) == "حقيبه"


def test_tokenize_preserves_codes_units_and_nes():
    toks = tokenize("Cement, portland (n.e.s.) 0203.29 for 500 kg / 20 M2", N1)
    assert "0203" in toks and "29" in toks            # dotted code is split into digit tokens, zeros preserved
    assert "nes" in toks and "kg" in toks and "m2" in toks and "500" in toks
    assert tokenize("n.e.s.", N0) == ["n", "e", "s"]  # raw variant keeps the destructive split (documented contrast)


def test_stem_and_stopwords_are_conservative():
    assert light_stem("watches") == "watch" and light_stem("batteries") == "battery"
    assert light_stem("glass") == "glass" and light_stem("m2") == "m2" and light_stem("392330") == "392330"
    assert tokenize("the oil of the olives", N3) == ["oil", "olive"]


def test_empty_and_none_tokenise_to_empty():
    assert tokenize("", N1) == [] and tokenize(None, N1) == [] and tokenize("   ---  ", N1) == []


def test_extract_codes_preserves_leading_zeros_and_does_not_repair_dropped_zero():
    assert extract_code_candidates("HS 030342") == ["030342"]
    assert extract_code_candidates("0203.29") == ["020329"]
    assert extract_code_candidates("6403") == ["6403"]
    assert extract_code_candidates("20230") == []                      # 5 digits: deliberately not repaired
    assert extract_code_candidates("رمز المنتج ٣٩٢٣٣٠") == ["392330"]
    assert extract_code_candidates("buy 12345678") == []


def test_boilerplate_stripping_removes_templates_but_keeps_real_words():
    assert strip_boilerplate("Synthetic trade sample for Perfumes and toilet waters") == "Perfumes and toilet waters"
    assert strip_boilerplate("Synthetic Synthetic staple-fibre sewing thread") == "Synthetic staple-fibre sewing thread"
    assert strip_boilerplate("Synthetic demo listing. 1 KG of net saleable material.") == "1 KG of net saleable material."
    assert strip_boilerplate("Synthetic demo supplier in Bahamas. Portfolio focus: diversified trading across provisional product groups.") == ""
    assert strip_boilerplate(None) == ""


@pytest.mark.parametrize("a,b,d", [("tuna", "tuna", 0), ("tuna", "tunna", 1), ("tuna", "tnua", 1), ("kitten", "sitting", 3)])
def test_damerau_levenshtein(a, b, d):
    assert damerau_levenshtein(a, b) == d


def test_speller_fixes_close_tokens_only_and_never_codes_or_arabic():
    speller = VocabSpeller({"tuna": 5, "frozen": 9, "chocolate": 4, "cement": 3})
    assert speller.correct("froen") == "frozen" and speller.correct("chokolate") == "chocolate"
    assert speller.correct("tuna") == "tuna"                  # already in vocabulary
    assert speller.correct("392330") == "392330" and speller.correct("تونة") == "تونة"
    assert speller.correct("zzzzzz") == "zzzzzz"               # nothing within distance
    assert speller.correct("cat") == "cat"                     # shorter than min_len
