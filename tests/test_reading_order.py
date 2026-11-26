"""Reading-order accuracy: share of consecutive printed strings (in visual row order) whose blocks come in order."""
from globiq_ocr.evaluation.metrics import score_page, summarize


def B(i, text, bbox):
    return {"block_id": f"b{i}", "reading_order": i, "level": "line", "text": text, "bbox": bbox, "confidence": 95.0,
            "quality_flags": []}


ITEMS = [{"text": "Seller", "box_px": [100, 100, 200, 120]}, {"text": "Buyer", "box_px": [600, 100, 700, 120]},
         {"text": "Total", "box_px": [100, 300, 200, 320]}]


def page(order):
    boxes = {"Seller": [99, 99, 201, 121], "Buyer": [599, 99, 701, 121], "Total": [99, 299, 201, 321]}
    return {"status": "text_found", "quality_flags": [], "blocks": [B(i + 1, t, boxes[t]) for i, t in enumerate(order)]}


def test_blocks_in_reading_order_score_every_pair_correct():
    r = score_page(page(["Seller", "Buyer", "Total"]), ITEMS)
    assert r["reading_order"] == {"pairs": 2, "correct": 2}


def test_swapped_blocks_lose_the_pairs_they_break():
    r = score_page(page(["Buyer", "Seller", "Total"]), ITEMS)
    assert r["reading_order"] == {"pairs": 2, "correct": 1}


def test_summary_reports_the_rate():
    pages = [score_page(page(["Seller", "Buyer", "Total"]), ITEMS), score_page(page(["Total", "Seller", "Buyer"]), ITEMS)]
    assert summarize(pages)["reading_order"] == {"n": 3, "of": 4, "rate": 0.75}
