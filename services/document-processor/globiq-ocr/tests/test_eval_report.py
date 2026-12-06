"""Report assembly: page status, timing, critical-error listing, leakage check and the markdown itself."""
import json

from globiq_ocr.evaluation.fields import category_of
from globiq_ocr.evaluation.leakage import analyze
from globiq_ocr.evaluation.metrics import score_page, summarize
from globiq_ocr.evaluation.run import _critical_errors, _nearest_rank, _timing, page_status
from globiq_ocr.evaluation.report import write_markdown


def _doc(special, statuses, **kw):
    return {"special": special, "family": 4, "pages": [{"expected_status": e, "status": g} for e, g in statuses], **kw}


def test_page_status_confusion_counts_every_page():
    docs = [_doc(None, [("text_found", "text_found")]),
            _doc("page_statuses", [("text_found", "text_found"), ("no_text_found", "no_text_found"),
                                   ("text_found", "no_text_found"), ("failed", "failed")])]
    s = page_status(docs)
    assert (s["pages"], s["correct"], s["pages_regular_documents"], s["pages_seeded_cases"]) == (5, 4, 1, 4)
    assert s["confusion"]["text_found"] == {"text_found": 2, "no_text_found": 1, "failed": 0}
    assert s["per_class"]["text_found"]["recall"] == {"n": 2, "of": 3, "rate": 0.6667}
    assert s["per_class"]["no_text_found"]["precision"] == {"n": 1, "of": 2, "rate": 0.5}


def test_nearest_rank_percentile():
    v = sorted([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
    assert _nearest_rank(v, 0.95) == 10.0 and _nearest_rank(v, 0.5) == 5.0 and _nearest_rank([3.0], 0.95) == 3.0


def test_timing_is_labelled_per_document_and_page_weighted_mean_is_exact():
    regular = [{"seconds_per_page": 2.0, "n_pages": 1, "pages": [{}]},
               {"seconds_per_page": 4.0, "n_pages": 3, "pages": [{}, {}, {}]}]
    t = _timing(regular, regular, rescore=False, workers=2)["timing"]
    assert t["per_page_latency_measured"] is False and t["unit"].startswith("document")
    assert t["pages_weighted_mean"] == 3.5  # (2*1 + 4*3) / 4
    assert t["hardware"]["cpu_count"] >= 1
    assert _timing(regular, regular, rescore=True, workers=2)["timing"]["hardware"] is None


def test_critical_errors_lists_unflagged_and_keeps_counts():
    err = lambda name, flagged, ws=False, outcome="incorrect": {"name": name, "category": category_of(name), "ref": "1",
                                                               "got": "7", "flagged": flagged, "outcome": outcome,
                                                               "whitespace_only": ws}
    docs = [{"document_id": "d1", "condition": "blur", "pages": [{"fields": {"errors": [
        err("total_value", False), err("iban", True), err("invoice_number", False, ws=True), err("vessel", False),
        {**err("po_number", None), "outcome": "missing", "got": None}]}}]}]
    c = _critical_errors(docs)
    assert (c["incorrect"], c["incorrect_unflagged"], c["incorrect_unflagged_not_whitespace_only"], c["missing"]) == (3, 2, 1, 1)
    assert c["unflagged_by_condition"]["blur"] == 2 and c["unflagged_examples"][0]["name"] == "total_value"


def test_leakage_report_counts_shared_strings(tmp_path):
    (tmp_path / "_base").mkdir()
    man = []
    for split, fam, party, inv in (("dev", 1, "Acme Ltd", "INV-1"), ("test", 4, "Acme Ltd", "INV-9")):
        stem = f"commercial_invoice_f{fam}_s1"
        man.append({"doc_type": "commercial_invoice", "family": fam, "seed": 1, "split": split, "special": None})
        (tmp_path / "_base" / f"{stem}.truth.json").write_text(json.dumps({
            "items": [[{"text": party, "box_px": [0, 0, 1, 1]}, {"text": inv, "box_px": [0, 2, 1, 3]}]],
            "fields": {"supplier_name": {"raw_text": party}, "invoice_number": {"raw_text": inv}}, "parties": []}))
    (tmp_path / "manifest.json").write_text(json.dumps(man))
    a = analyze(tmp_path)
    assert a["families_shared"] == []
    assert a["categories"]["party_names"]["shared_distinct"] == 1
    assert a["categories"]["identifiers"]["shared_distinct"] == 0
    assert a["categories"]["all printed strings"]["share_of_test_occurrences"] == 0.5


def B(i, text, bbox, flags=()):
    return {"block_id": f"b{i}", "reading_order": i, "level": "line", "text": text, "bbox": bbox, "confidence": 90.0,
            "quality_flags": list(flags)}


def test_markdown_report_is_generated_with_counts_and_synthetic_label(tmp_path):
    items = [{"text": "Invoice No: INV-1", "box_px": [100, 100, 400, 130]}, {"text": "Qty", "box_px": [600, 200, 660, 230]},
             {"text": "100", "box_px": [700, 200, 760, 230]}]
    fields = [{"name": "invoice_number", "value": "INV-1", "item_index": 0, "category": "identifier"},
              {"name": "quantity#0", "value": "100", "item_index": 2, "category": "quantity"}]
    page = {"status": "text_found", "quality_flags": [],
            "blocks": [B(0, "Invoice No: INV-l", [98, 98, 402, 132]), B(1, "Qty 100", [600, 200, 760, 230])]}
    s = summarize([score_page(page, items, fields=fields)])
    docs = [{"special": None, "family": 4, "pages": [{"expected_status": "text_found", "status": "text_found"}]}]
    agg = {"config": {"documents": 1, "dpi": 150}, "all_responses_valid": True, "validator_warnings": [],
           "overall": s, "by_condition": {"clean": s}, "samples": {"clean": {"documents": 1, "pages": 1, "text_pages": 1}},
           "flag_rates": {"clean": {"blurry": 0.0}}, "flag_counts": {"clean": {"pages": 1, "blurry": 0}},
           "expected_flag_counts": {}, "page_status": page_status(docs), "fields_unmapped": 0,
           "critical_field_errors": _critical_errors([{"document_id": "d", "condition": "clean",
                                                       "pages": [{"fields": score_page(page, items, fields=fields)["fields"]}]}]),
           **_timing([{"seconds_per_page": 2.0, "n_pages": 1, "pages": [{}]}], [], False, 2), "leakage": None}
    out = tmp_path / "r.md"
    write_markdown(agg, out, "OCR evaluation — unit")
    md = out.read_text()
    assert "Synthetic-data evaluation" in md and "none of these figures is a real-world accuracy figure" in md
    assert "| Precision (matched blocks / blocks) | 50.0% (1 / 2) |" in md  # the merged "Qty 100" block is unmatched
    assert "Recall (matched strings / strings) | 33.3% (1 / 3) |" in md
    assert "not** detection accuracy" in md
    assert "`INV-1` | `INV-l`" in md  # the unflagged wrong invoice number is listed
    assert "Per-page latency was not measured" in md


def test_console_fallback_for_windows_code_pages():
    from globiq_ocr.evaluation.report_model import to_console
    text = "O -> 0  |  . -> ∅  |  ∅ -> ␠"
    assert to_console(text, "utf-8") == text
    out = to_console(text, "cp1252")
    assert out == "O -> 0  |  . -> (none)  |  (none) -> (space)"
    out.encode("cp1252")
