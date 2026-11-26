"""Review decisions for critical values: accepted / needs_review / rejected (field_validation.review)."""
import pytest

from globiq_ocr.field_validation import ACCEPTED, NEEDS_REVIEW, REJECTED, review


def _ok(**kw):
    base = dict(confidence=96.0, quality_flags=[], page_flags=[], source_box=[10.0, 20.0, 90.0, 40.0], page_number=1)
    base.update(kw)
    return base


def test_clean_valid_value_is_accepted_and_keeps_every_field():
    r = review("container_number", "MSCU6639870", **_ok())
    assert r.decision == ACCEPTED
    assert r.raw_value == "MSCU6639870"
    assert r.extracted_value == "MSCU6639870"
    assert r.validation_status == "valid"
    assert r.confidence == 96.0
    assert r.source_box == [10.0, 20.0, 90.0, 40.0]
    assert r.page_number == 1
    assert r.reasons == ("checks_passed",)


def test_raw_value_is_never_modified():
    raw = " GB58 OFXI 0360 3665 2582 93 "
    r = review("iban", raw, **_ok())
    assert r.raw_value == raw


def test_checksum_confirmed_correction_is_not_auto_accepted():
    # O and I read as 0 and 1; the checksum confirms one reading, but a confirmed correction is still a change
    r = review("iban", "GB580FX103603665258293", **_ok())
    assert r.decision == NEEDS_REVIEW
    assert r.validation_status == "corrected"
    assert r.extracted_value is None
    assert "GB58OFXI03603665258293" in r.candidates
    assert "correction_not_auto_accepted" in r.reasons


def test_valid_check_digit_alone_does_not_accept_a_flagged_line():
    r = review("container_number", "MSCU6639870", **_ok(quality_flags=["low_confidence"]))
    assert r.decision == NEEDS_REVIEW
    assert "line_low_confidence" in r.reasons
    assert r.extracted_value == "MSCU6639870"  # the value is well formed; it still needs a human look


def test_failed_checksum_is_rejected():
    r = review("container_number", "MSCU6639871", **_ok())
    assert r.decision == REJECTED
    assert "checksum_failed" in r.reasons
    assert r.extracted_value is None


def test_empty_value_is_rejected():
    assert review("amount", "", **_ok()).decision == REJECTED
    assert review("amount", None, **_ok()).raw_value == ""


@pytest.mark.parametrize("kw,reason", [
    (dict(confidence=70.0), "confidence_below_threshold"),
    (dict(confidence=None), "no_confidence"),
    (dict(quality_flags=["occluded"]), "line_occluded"),
    (dict(page_flags=["blurry"]), "page_blurry"),
])
def test_each_weak_signal_alone_sends_a_valid_value_to_review(kw, reason):
    r = review("amount", "1,234.56", decimal_separator=".", decimals=2, **_ok(**kw))
    assert r.decision == NEEDS_REVIEW
    assert reason in r.reasons
    assert r.validation_status == "valid"


def test_occluded_or_unreadable_page_flags_do_not_force_review_by_default_but_can():
    # line-level occlusion is checked per line; on the development split these page flags caught no extra error
    kw = dict(decimal_separator=".", decimals=2)
    assert review("amount", "1,234.56", **kw, **_ok(page_flags=["occluded", "unreadable_region"])).decision == ACCEPTED
    r = review("amount", "1,234.56", review_page_flags=("blurry", "unreadable_region"), **kw,
               **_ok(page_flags=["unreadable_region"]))
    assert r.decision == NEEDS_REVIEW and "page_unreadable_region" in r.reasons


def test_default_policy_values():
    from globiq_ocr.field_validation import ACCEPT_CONFIDENCE, REVIEW_PAGE_FLAGS
    assert ACCEPT_CONFIDENCE == 80.0 and REVIEW_PAGE_FLAGS == ("blurry",)


def test_rotated_or_skewed_page_alone_does_not_force_review():
    r = review("amount", "1,234.56", decimal_separator=".", decimals=2, **_ok(page_flags=["rotated", "skewed"]))
    assert r.decision == ACCEPTED


def test_separator_repair_is_never_accepted():
    r = review("amount", "482.378.40", decimal_separator=".", decimals=2, **_ok())
    assert r.decision == NEEDS_REVIEW
    assert r.validation_status == "corrected"
    assert r.extracted_value is None


def test_lookalike_letter_in_number_is_rejected_with_suggestion_only():
    r = review("amount", "1,2O4.56", decimal_separator=".", decimals=2, **_ok())
    assert r.decision == REJECTED
    assert r.extracted_value is None
    assert r.raw_value == "1,2O4.56"


def test_unknown_field_type_needs_review():
    r = review("tonnage_class", "A1", **_ok())
    assert r.decision == NEEDS_REVIEW
    assert "unknown_field_type" in r.reasons


def test_all_reasons_are_reported_not_only_the_first():
    r = review("container_number", "MSCU6639871", **_ok(confidence=50.0, quality_flags=["low_confidence"]))
    assert r.decision == REJECTED
    assert {"checksum_failed", "confidence_below_threshold", "line_low_confidence"} <= set(r.reasons)


def test_review_from_block_reads_confidence_flags_and_box():
    from globiq_ocr.field_validation import review_block_value
    block = {"text": "Container: MSCU6639870", "bbox": [1.0, 2.0, 3.0, 4.0], "confidence": 97.5,
             "quality_flags": [], "reading_order": 3}
    page = {"page_number": 2, "quality_flags": ["skewed"]}
    r = review_block_value("container_number", "MSCU6639870", block, page)
    assert r.decision == ACCEPTED
    assert (r.confidence, r.source_box, r.page_number) == (97.5, [1.0, 2.0, 3.0, 4.0], 2)


def test_review_from_block_rejects_a_value_that_is_not_in_the_block_text():
    from globiq_ocr.field_validation import review_block_value
    block = {"text": "Container: MSCU6639870", "bbox": [1, 2, 3, 4], "confidence": 97.5, "quality_flags": []}
    with pytest.raises(ValueError):
        review_block_value("container_number", "MSCU0000000", block, {"page_number": 1, "quality_flags": []})


def test_review_as_dict_is_json_ready():
    d = review("currency", "USD", **_ok()).as_dict()
    assert d["decision"] == "accepted" and d["raw_value"] == "USD" and d["source_box"] == [10.0, 20.0, 90.0, 40.0]
    assert isinstance(d["reasons"], list) and isinstance(d["candidates"], list)


def test_ambiguous_number_needs_review_not_rejection():
    # '1,234' is a valid amount under one convention and a different one under the other: it is not an invalid read
    r = review("amount", "1,234", **_ok())
    assert r.decision == NEEDS_REVIEW
    assert "ambiguous" in r.reasons
    assert review("amount", "1,234", decimal_separator=".", **_ok()).decision == ACCEPTED
