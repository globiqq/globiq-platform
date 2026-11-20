from globiq_ocr.evaluation.metrics import aggregate, cer, score_document, wer


def test_cer_wer():
    assert cer("abc", "abd") == 1 / 3
    assert wer("a b c", "a x c") == 1 / 3
    assert cer("", "") == 0.0 and cer("", "x") == 1.0


def F(name, state, raw=None, row=None, box=(0, 0, 10, 10), alts=(), score=95.0):
    return {"name": name, "row_ref": row, "state": state, "raw_text": raw, "reasons": [],
            "alternatives": [{"raw_text": a} for a in alts], "score": {"value": score} if raw else None,
            "evidence": [{"page": 0, "box": {"px": list(box)}}] if raw else [], "normalized": None}


def T(state, raw=None, box=(0, 0, 10, 10), acc=None):
    return {"state": state, "raw_text": raw, "page": 0 if raw else None, "box_px": list(box) if raw else None,
            "acceptable_states": acc or [state]}


def doc(fields):
    return {"fields": fields, "pages": [{"index": 0, "lines": []}], "tables": [], "run": {"duration_s": 1.0}}


def test_score_outcomes_and_silent_error():
    truth = {"doc_type": "commercial_invoice", "family": 1, "page_lines": [[]], "table_rows": [], "fields": {
        "invoice_number": T("extracted", "INV-1"), "po_number": T("not_present"),
        "currency": T("extracted", "USD"), "quantity#0": T("extracted", "100", box=(100, 100, 150, 140)),
        "incoterms": T("extracted", "FOB Ningbo")}}
    res = doc([F("invoice_number", "extracted", "INV-1"), F("po_number", "not_present"),
               F("currency", "extracted", "EUR"), F("quantity", "ambiguous", "1000", row=0, box=(100, 100, 150, 140),
                                                    alts=["100"]),
               F("incoterms", "not_processed")])
    s = score_document(res, truth, condition="clean")
    out = {k: v["outcome"] for k, v in s["fields"].items()}
    assert out == {"invoice_number": "correct", "po_number": "correct_state", "currency": "wrong_extracted",
                   "quantity#0": "abstain_justified", "incoterms": "missed"}
    agg = aggregate([s])
    assert agg["overall"]["silent_error_rate"] == 0.5  # 1 wrong of 2 extracted
    assert agg["overall"]["recall"] == 1 / 4


def test_line_fields_matched_by_location_not_index():
    truth = {"doc_type": "packing_list", "family": 1, "page_lines": [[]], "table_rows": [], "fields": {
        "quantity#0": T("extracted", "100", box=(100, 100, 150, 140)),
        "quantity#1": T("extracted", "60", box=(100, 200, 150, 240))}}
    # predicted row 0 was missed; predicted row_ref 0 is truth row 1
    res = doc([F("quantity", "extracted", "60", row=0, box=(100, 200, 150, 240))])
    out = {k: v["outcome"] for k, v in score_document(res, truth, "clean")["fields"].items()}
    assert out == {"quantity#0": "missed", "quantity#1": "correct"}


def test_threshold_sweep_replays_states():
    from globiq_ocr.evaluation.metrics import sweep
    rec = lambda raw, truth, score, state="extracted", reasons=(): {
        "outcome": "", "truth_state": "extracted", "acceptable": ["extracted"], "pred_state": state,
        "truth_raw": truth, "pred_raw": raw, "score": score, "reasons": list(reasons), "box_iou": None}
    scores = [{"fields": {"a": rec("100", "100", 92), "b": rec("1O0", "100", 70, "ambiguous", ["low_confidence"]),
                          "c": rec("INV-9", "INV-8", 85), "d": rec("X", "X", 60, "ambiguous", ["passes_disagree"])},
               "spurious_line_values": 0}]
    s = {row["threshold"]: row for row in sweep(scores, [60, 80, 90])}
    assert s[60]["silent_errors"] == 2       # b (now extracted, wrong) and c
    assert s[80]["silent_errors"] == 1       # c only
    assert s[90]["silent_errors"] == 0 and s[90]["abstained"] == 3
