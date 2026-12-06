"""Character alignment and confusion analysis. Expected values are worked out by hand."""
from globiq_ocr.evaluation.confusion import (EPS, char_ops, confusion_matrix, merge_pairs, pairs_from_ops,
                                             summarize_confusion)
from globiq_ocr.evaluation.metrics import score_page, summarize


def test_char_ops_substitution_deletion_insertion():
    assert char_ops("O1", "01") == [("S", "O", "0"), ("M", "1", "1")]
    assert char_ops("18.19", "1819") == [("M", "1", "1"), ("M", "8", "8"), ("D", ".", ""), ("M", "1", "1"), ("M", "9", "9")]
    assert char_ops("71", "171") == [("I", "", "1"), ("M", "7", "7"), ("M", "1", "1")]
    assert char_ops("", "") == [] and char_ops("ab", "") == [("D", "a", ""), ("D", "b", "")]


def test_number_of_edit_ops_equals_edit_distance():
    from globiq_ocr.evaluation.metrics import edit_distance
    for r, h in [("GB09QLPP", "GBO9QLPP"), ("301,794.58", "301, 704.58"), ("Logistics", "Logstcs"), ("abc", "xyzw")]:
        assert sum(op != "M" for op, _, _ in char_ops(r, h)) == edit_distance(r, h)


def test_pairs_and_summary_by_hand():
    pairs = merge_pairs([pairs_from_ops(char_ops("O0O", "000")), pairs_from_ops(char_ops("I5", "15")),
                         pairs_from_ops(char_ops("a.b", "ab"))])
    s = summarize_confusion(pairs, matched=7)
    assert (s["substitutions"], s["deletions"], s["insertions"]) == (3, 1, 0)
    assert s["top_pairs"][0] == {"actual": "O", "predicted": "0", "count": 2, "share_of_errors": 0.5,
                                 "share_of_substitutions": round(2 / 3, 4)}
    assert {"actual": ".", "predicted": EPS, "count": 1, "share_of_errors": 0.25, "share_of_substitutions": None} in s["top_pairs"]
    assert s["lookalike"]["O/0"] == {"O->0": 2, "0->O": 0}


def test_spaces_are_shown_with_a_visible_symbol():
    s = summarize_confusion(pairs_from_ops(char_ops("1,794", "1, 794")), matched=5)
    assert s["top_pairs"][0]["actual"] == EPS and s["top_pairs"][0]["predicted"] == "␠"


def test_confusion_matrix_rows_are_actual_columns_predicted():
    m = confusion_matrix(pairs_from_ops(char_ops("OOI", "001")), size=5)
    assert set(m["labels"]) == {"O", "0", "I", "1"}
    lab = m["labels"].index
    assert m["counts"][lab("O")][lab("0")] == 2 and m["counts"][lab("I")][lab("1")] == 1
    assert m["counts"][lab("0")][lab("O")] == 0


def B(i, text, bbox, flags=()):
    return {"block_id": f"b{i}", "reading_order": i, "level": "line", "text": text, "bbox": bbox, "confidence": 90.0,
            "quality_flags": list(flags)}


def test_page_character_counts_agree_with_line_cer():
    items = [{"text": "IBAN: GB09", "box_px": [0, 0, 200, 20]}, {"text": "Qty", "box_px": [0, 40, 60, 60]},
             {"text": "100", "box_px": [0, 80, 60, 100]}]
    page = {"status": "text_found", "quality_flags": [],
            "blocks": [B(0, "IBAN: GBO9", [0, 0, 200, 20]), B(1, "Qty", [0, 40, 60, 60]), B(2, "x", [500, 500, 520, 520])]}
    r = score_page(page, items)
    c = r["chars"]
    # 1 substitution (0->O), 3 deletions ("100" unread), 1 insertion ("x" over nothing)
    assert (c["sub"], c["del"], c["ins"]) == (1, 3, 1)
    assert c["sub"] + c["del"] + c["ins"] == r["text"]["chars_collapse"]["edits"]
    assert c["matched"] == r["text"]["chars_collapse"]["ref_len"] - c["sub"] - c["del"] == 12
    s = summarize([r])
    assert s["character_accuracy"] == {"n": 12, "of": 16, "rate": 0.75}
    # "100" unread deletes "0" twice, so the most frequent error pair is 0 -> nothing
    assert s["confusion"]["top_pairs"][0] == {"actual": "0", "predicted": "∅", "count": 2, "share_of_errors": 0.4,
                                              "share_of_substitutions": None}
    assert s["exact_pages"] == {"n": 0, "of": 1, "rate": 0.0}


def test_exact_page():
    items = [{"text": "Total", "box_px": [0, 0, 100, 20]}]
    page = {"status": "text_found", "quality_flags": [], "blocks": [B(0, "Total", [0, 0, 100, 20])]}
    s = summarize([score_page(page, items)])
    assert s["exact_pages"] == {"n": 1, "of": 1, "rate": 1.0} and s["character_accuracy"]["rate"] == 1.0
    assert s["confusion"]["substitutions"] == 0 and s["confusion"]["top_pairs"] == []
