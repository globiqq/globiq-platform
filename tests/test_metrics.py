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
