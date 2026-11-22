from globiq_ocr.evaluation.metrics import cer, score_page, summarize, wer


def test_cer_wer():
    assert cer("abc", "abd") == 1 / 3 and wer("a b c", "a x c") == 1 / 3 and cer("", "") == 0.0


def B(i, text, bbox, conf=95.0, flags=()):
    return {"block_id": f"b{i}", "reading_order": i, "level": "line", "text": text, "bbox": bbox,
            "confidence": conf, "quality_flags": list(flags)}


ITEMS = [{"text": "Invoice No: INV-1", "box_px": [100, 100, 400, 130]},
         {"text": "Qty", "box_px": [600, 200, 660, 230]}, {"text": "100", "box_px": [600, 250, 660, 280]}]


def test_perfect_page():
    page = {"status": "text_found", "quality_flags": [], "blocks": [
        B(0, "Invoice No: INV-1", [98, 98, 402, 132]), B(1, "Qty", [600, 200, 660, 230]), B(2, "100", [600, 250, 660, 280])]}
    s = summarize([score_page(page, ITEMS)])
    assert s["line_cer"] == 0 and s["text_coverage"] == 1 and s["block_exact"] == 1 and s["box_iou50"] == 1


def test_errors_flags_and_missing_text():
    page = {"status": "text_found", "quality_flags": [], "blocks": [
        B(0, "Invoice No: INV-l", [98, 98, 402, 132], conf=60, flags=["low_confidence"]),
        B(1, "Qty", [600, 200, 660, 230]), B(2, "junk", [900, 900, 1000, 930])]}
    r = score_page(page, ITEMS)
    s = summarize([r])
    # 1 substitution + 3 missing chars ("100") + 4 spurious chars ("junk")
    assert r["errors"] == 1 + 3 + 4 and s["spurious_blocks"] == 1
    assert s["low_conf"]["errors_caught"] == 1.0 and s["low_conf"]["flag_precision"] == 1.0
    assert abs(s["text_coverage"] - 2 / 3) < 1e-3


def test_occluded_strings_excluded_from_cer():
    items = ITEMS + [{"text": "2,500 kg", "box_px": [100, 500, 300, 530], "occluded": True}]
    page = {"status": "text_found", "quality_flags": ["occluded"], "blocks": [
        B(0, "Invoice No: INV-1", [98, 98, 402, 132]), B(1, "Qty", [600, 200, 660, 230]),
        B(2, "100", [600, 250, 660, 280]), B(3, "2,5#0", [100, 500, 300, 530], conf=30, flags=["low_confidence", "occluded"])]}
    s = summarize([score_page(page, items)])
    assert s["line_cer"] == 0 and s["occluded_items_flagged"] == 1.0


def test_reading_order_reference_uses_upright_positions():
    # a page turned 90 degrees: in the image, the first printed line is a column on the right
    items = [{"text": "first line", "box_px": [900, 100, 930, 400], "upright_px": [100, 100, 400, 130]},
             {"text": "second line", "box_px": [800, 100, 830, 400], "upright_px": [100, 200, 400, 230]}]
    page = {"status": "text_found", "quality_flags": ["rotated"], "blocks": [
        B(0, "first line", [900, 100, 930, 400]), B(1, "second line", [800, 100, 830, 400])]}
    assert score_page(page, items)["order_cer"] == 0


def test_merged_line_on_upside_down_page_is_joined_in_upright_order():
    # two strings on one printed line; the page was turned 180 degrees, so in the image the first is on the right
    items = [{"text": "3421.85.72", "box_px": [700, 500, 900, 530], "upright_px": [300, 1200, 500, 1230]},
             {"text": "687", "box_px": [600, 500, 660, 530], "upright_px": [540, 1200, 600, 1230]}]
    page = {"status": "text_found", "quality_flags": ["rotated"],
            "blocks": [B(0, "3421.85.72 687", [600, 500, 900, 530])]}
    r = score_page(page, items)
    assert r["errors"] == 0 and r["exact"] == 1
