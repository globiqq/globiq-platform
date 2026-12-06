"""Document-level bootstrap intervals for headline metrics, and the held-out split definition."""
from globiq_ocr.evaluation.intervals import HEADLINE, bootstrap, doc_counts
from globiq_ocr.evaluation.run import HOLDOUT_FAMILIES, HOLDOUT_SEEDS, SEEDS, SPLIT_ALIASES


def page(errors, ref, exact, scored, tp=8, fp=1, fn=1):
    return {"ref_chars": ref, "errors": errors, "exact": exact, "scored_blocks": scored,
            "text": {"order_words_normalized": {"edits": errors, "ref_len": ref // 5}},
            "detection": {"tp": tp, "pred": tp + fp, "gt": tp + fn}}  # per-page record: no fp / fn keys


def test_doc_counts_sum_the_pages_of_a_document():
    c = doc_counts([page(2, 100, 9, 10), page(0, 100, 10, 10)])
    assert c["line_cer"] == (2, 200) and c["block_exact"] == (19, 20)
    assert c["box_f1"] == (32, 36)  # 2*TP = 32; 2*TP + FP + FN = 32 + 2 + 2


def test_identical_documents_give_a_zero_width_interval():
    docs = [[page(1, 100, 9, 10)] for _ in range(30)]
    r = bootstrap(docs, b=200, seed=1)
    assert r["line_cer"]["estimate"] == 0.01 and r["line_cer"]["ci95"] == [0.01, 0.01]


def test_interval_contains_the_estimate_and_is_reproducible():
    docs = [[page(k % 4, 100, 8 + k % 3, 10)] for k in range(40)]
    a, b = bootstrap(docs, b=300, seed=3), bootstrap(docs, b=300, seed=3)
    assert a == b
    for k in HEADLINE:
        if a[k]["estimate"] is not None:
            lo, hi = a[k]["ci95"]
            assert lo <= a[k]["estimate"] <= hi, k


def test_holdout_split_uses_test_families_and_unused_seeds():
    assert SPLIT_ALIASES["holdout"] == "holdout"
    assert HOLDOUT_FAMILIES == [4, 5, 6]
    assert not set(HOLDOUT_SEEDS) & set(SEEDS) and 9 not in HOLDOUT_SEEDS


def test_dataset_info_describes_every_split():
    # regression (v0.8): the first held-out run crashed after OCR because the holdout split had no note
    from globiq_ocr.evaluation.run import SPLIT_ALIASES as S, dataset_info
    for split in set(S.values()):
        info = dataset_info([], [], [], split, "synthetic")
        assert info["split_note"] and info["label"].startswith("synthetic-")


def test_holdout_seeds_can_be_chosen_for_a_fresh_held_out_set():
    # v0.9: a second held-out set (seeds 21-23) for an estimate nothing was ever chosen on
    from globiq_ocr.evaluation.run import HOLDOUT2_SEEDS, parse_seeds
    assert parse_seeds("21,22,23") == [21, 22, 23] == HOLDOUT2_SEEDS
    assert not set(HOLDOUT2_SEEDS) & (set(SEEDS) | set(HOLDOUT_SEEDS) | {9})
