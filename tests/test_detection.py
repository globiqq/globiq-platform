"""Box detection metrics: one-to-one matching at IoU >= 0.5, with every unmatched or merged box accounted for."""
from globiq_ocr.evaluation.detection import IOU_THRESHOLD, iou, match_boxes, score_detection, summarize_detection

QTY = [600, 200, 660, 230]
HUNDRED = [700, 200, 760, 230]
INV = [100, 100, 400, 130]


def items(*boxes, special=()):
    out = [{"text": f"t{i}", "box_px": b} for i, b in enumerate(boxes)]
    out += [{"text": f"s{i}", "box_px": b, "occluded": True} for i, b in enumerate(special)]
    return out


def blk(*boxes):
    return [{"text": f"b{i}", "bbox": b, "quality_flags": []} for i, b in enumerate(boxes)]


def test_iou_by_hand():
    assert iou([0, 0, 100, 10], [0, 0, 100, 20]) == 0.5
    assert iou([0, 0, 10, 10], [20, 20, 30, 30]) == 0.0
    assert IOU_THRESHOLD == 0.5


def test_match_is_one_to_one_and_greedy_by_iou():
    # both predictions overlap the first truth box; the higher IoU wins, the other is left unmatched
    pairs = match_boxes([[0, 0, 100, 10], [0, 0, 100, 12]], [[0, 0, 100, 10], [500, 0, 600, 10]])
    assert pairs == [(0, 0, 1.0)]


def test_perfect_page():
    d = score_detection(blk(INV, QTY, HUNDRED), items(INV, QTY, HUNDRED))
    s = summarize_detection([d])
    assert (s["tp"], s["fp"], s["fn"]) == (3, 0, 0)
    assert s["precision"]["rate"] == 1.0 and s["recall"]["rate"] == 1.0 and s["f1"] == 1.0
    assert s["iou_matched"]["n"] == 3 and s["iou_matched"]["mean"] == 1.0


def test_missing_predicted_box():
    s = summarize_detection([score_detection(blk(INV, QTY), items(INV, QTY, HUNDRED))])
    assert (s["tp"], s["fp"], s["fn"]) == (2, 0, 1) and s["unmatched_gt"]["missed"] == 1
    assert s["recall"] == {"n": 2, "of": 3, "rate": round(2 / 3, 4)} and s["f1"] == 0.8


def test_extra_predicted_box():
    s = summarize_detection([score_detection(blk(INV, QTY, HUNDRED, [900, 900, 1000, 930]), items(INV, QTY, HUNDRED))])
    assert (s["tp"], s["fp"], s["fn"]) == (3, 1, 0) and s["unmatched_pred"]["spurious"] == 1
    assert s["precision"] == {"n": 3, "of": 4, "rate": 0.75}


def test_merged_block_is_reported_not_excluded():
    # one block over two strings: IoU with each = 1800 / 4800 = 0.375, so no match; both strings are covered
    s = summarize_detection([score_detection(blk([600, 200, 760, 230]), items(QTY, HUNDRED))])
    assert (s["tp"], s["fp"], s["fn"]) == (0, 1, 2)
    assert s["merged_blocks"] == 1 and s["unmatched_pred"]["merged"] == 1 and s["unmatched_gt"]["in_merged_block"] == 2
    assert s["gt_coverage"] == {"n": 2, "of": 2, "rate": 1.0}  # text is under a box even though no box matches
    assert s["recall"]["rate"] == 0.0


def test_duplicate_boxes():
    s = summarize_detection([score_detection(blk(QTY, [600, 200, 660, 231]), items(QTY))])
    assert (s["tp"], s["fp"], s["fn"]) == (1, 1, 0) and s["unmatched_pred"]["duplicate"] == 1


def test_partial_overlap():
    # 500 / 1500 = 0.333 < 0.5
    s = summarize_detection([score_detection(blk([50, 0, 150, 10]), items([0, 0, 100, 10]))])
    assert (s["tp"], s["fp"], s["fn"]) == (0, 1, 1)
    assert s["unmatched_pred"]["partial"] == 1 and s["unmatched_gt"]["partial"] == 1


def test_iou_exactly_at_threshold_counts():
    s = summarize_detection([score_detection(blk([0, 0, 100, 20]), items([0, 0, 100, 10]))])
    assert s["tp"] == 1


def test_box_on_occluded_string_is_ignored_not_a_false_positive():
    s = summarize_detection([score_detection(blk(INV, [100, 500, 300, 530]), items(INV, special=[[100, 500, 300, 530]]))])
    assert (s["tp"], s["fp"], s["fn"]) == (1, 0, 0) and s["ignored_pred"] == 1 and s["excluded_gt_special"] == 1


def test_no_boxes_at_all():
    s = summarize_detection([score_detection([], items(INV))])
    assert (s["tp"], s["fp"], s["fn"]) == (0, 0, 1) and s["precision"]["rate"] is None and s["f1"] is None


def test_fragmented_string_is_counted():
    # one printed string [0,0,200,10] read as two boxes, each lying inside it
    s = summarize_detection([score_detection(blk([0, 0, 95, 10], [105, 0, 200, 10]), items([0, 0, 200, 10]))])
    assert s["fragmented_items"] == 1 and s["fragment_blocks"] == 2
    assert (s["tp"], s["fp"], s["fn"]) == (0, 2, 1)  # IoU of each half is below 0.5


def test_not_fragmented_when_one_box_covers_the_string():
    s = summarize_detection([score_detection(blk([0, 0, 200, 10]), items([0, 0, 200, 10]))])
    assert s["fragmented_items"] == 0 and s["fragment_blocks"] == 0
