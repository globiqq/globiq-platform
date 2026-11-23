"""End-to-end evaluation on a small hand-built dataset (saved responses, --rescore; no OCR run).

Documents (test split unless noted):
  A  commercial_invoice, clean, read perfectly, with field truth (invoice number)
  B  packing_list, blur, two reading errors, page 2 failed although it has printed text
  C  commercial_invoice, clean, no truth file at all          -> processed, no accuracy
  D  commercial_invoice, clean, no saved response              -> skipped, with the reason
  E  real document, no ground truth                            -> only with --source real
  F  dev split                                                 -> never in the test report
"""
import csv
import json

import pytest

from globiq_ocr.cli import main

W, H = 1240, 1755


def _req(doc, n):
    return {"schema_version": "ocr_request/0.1", "document_id": doc,
            "pages": [{"page_number": i, "image_file": f"{doc}/p{i:04d}.png",
                       "image": {"format": "png", "width": W, "height": H, "dpi": 150}, "rotation_applied_deg": 0}
                      for i in range(1, n + 1)]}


def _blk(page, i, text, bbox, flags=()):
    return {"block_id": f"p{page}-b{i:04d}", "reading_order": i, "level": "line", "text": text, "bbox": bbox,
            "confidence": 90.0, "quality_flags": list(flags)}


def _page(n, blocks, status="text_found", flags=(), failure=None):
    return {"page_number": n, "status": status, "failure": failure,
            "image": None if status == "failed" else {"width": W, "height": H, "coordinate_system": "image_pixels_top_left"},
            "quality_flags": list(flags), "blocks": blocks}


def _resp(doc, pages):
    flagged = any("low_confidence" in b["quality_flags"] for p in pages for b in p["blocks"])
    return {"schema_version": "ocr_response/0.1", "document_id": doc,
            "engine": {"name": "test", "version": "1", "confidence_semantics": "test confidence 0-100",
                       "low_confidence_rule": "test rule" if flagged else None}, "pages": pages}


INV = {"text": "Invoice No: INV-1", "box_px": [100, 100, 400, 130]}
TOT = {"text": "Total: 18.19", "box_px": [100, 200, 400, 230]}


@pytest.fixture
def dataset(tmp_path):
    root, rep = tmp_path / "data", tmp_path / "reports"
    for d in ("outgoing", "incoming", "truth", "_base"):
        (root / d).mkdir(parents=True)
    rep.mkdir()
    man, prev = [], []

    def add(doc, meta, npages, pages=None, truth=None):
        man.append({"document_id": doc, "special": None, **meta})
        (root / "outgoing" / doc).mkdir()
        (root / "outgoing" / doc / "request.json").write_text(json.dumps(_req(doc, npages)))
        if pages is not None:
            (root / "incoming" / doc).mkdir()
            (root / "incoming" / doc / "response.json").write_text(json.dumps(_resp(doc, pages)))
            prev.append({"document_id": doc, "seconds_per_page": 2.0, "peak_rss_mb": 100.0})
        if truth is not None:
            (root / "truth" / f"{doc}.json").write_text(json.dumps({"document_id": doc, "pages": truth}))

    syn = lambda t, c, f, s, split="test": {"doc_type": t, "condition": c, "family": f, "seed": s, "split": split,
                                            "source": "synthetic"}
    add("A", syn("commercial_invoice", "clean", 4, 1), 1,
        [_page(1, [_blk(1, 0, "Invoice No: INV-1", [100, 100, 400, 130]), _blk(1, 1, "Total: 18.19", [100, 200, 400, 230])])],
        {"1": {"items": [INV, TOT], "expected_status": "text_found"}})
    (root / "_base" / "commercial_invoice_f4_s1.truth.json").write_text(json.dumps({
        "items": [[INV, TOT]], "parties": [],
        "fields": {"invoice_number": {"raw_text": "INV-1", "page": 0, "box_px": [300, 100, 400, 130]},
                   "total_value": {"raw_text": "18.19", "page": 0, "box_px": [300, 200, 400, 230]}}}))
    add("B", syn("packing_list", "blur", 5, 1), 2,
        [_page(1, [_blk(1, 0, "Invoice No: INV-l", [100, 100, 400, 130]), _blk(1, 1, "Total: 1819", [100, 200, 400, 230])],
               flags=["blurry"]),
         _page(2, [], status="failed", failure={"code": "engine_error", "message": "RuntimeError"})],
        {"1": {"items": [INV, TOT], "expected_status": "text_found"},
         "2": {"items": [INV], "expected_status": "text_found"}})
    add("C", syn("commercial_invoice", "clean", 6, 1), 1, [_page(1, [_blk(1, 0, "Hello", [10, 10, 100, 30])])])
    add("D", syn("commercial_invoice", "clean", 6, 2), 1)
    add("E", {"doc_type": "commercial_invoice", "split": "test", "source": "real"}, 1,
        [_page(1, [_blk(1, 0, "Real text", [10, 10, 100, 30])])], {"1": {"items": None}})
    add("F", syn("commercial_invoice", "clean", 1, 1, split="dev"), 1,
        [_page(1, [_blk(1, 0, "Invoice No: INV-1", [100, 100, 400, 130])])],
        {"1": {"items": [INV], "expected_status": "text_found"}})
    (root / "manifest.json").write_text(json.dumps(man))
    (rep / "ocr_scores_test.json").write_text(json.dumps(prev))
    return root, rep


def _csv(path, dict_rows=True):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f) if dict_rows else csv.reader(f))


def _run(root, rep, *extra):
    return main(["evaluate", "--data", str(root), "--report", str(rep), "--rescore", "--no-charts", *extra])


def test_test_split_report_end_to_end(dataset, capsys):
    root, rep = dataset
    assert _run(root, rep, "--split", "test") == 0
    out = capsys.readouterr().out
    assert "OCR EVALUATION REPORT" in out and "synthetic-test" in out and "N/A" in out
    agg = json.loads((rep / "synthetic-test" / "ocr_evaluation_report.json").read_text(encoding="utf-8"))
    ds = agg["dataset"]
    assert (ds["documents_selected"], ds["documents_scored"], ds["documents_skipped"]) == (4, 3, 1)
    assert ds["skipped"] == [{"document_id": "D", "reason": "no saved response to re-score"}]
    assert (ds["pages_processed"], ds["pages_unannotated"], ds["documents_without_truth_file"]) == (4, 1, 1)
    # document-type aggregation: C counts as a commercial invoice document but has no text to score
    g = agg["groups"]["doc_type"]
    assert set(g) == {"commercial_invoice", "packing_list"}
    assert (g["commercial_invoice"]["documents"], g["commercial_invoice"]["text_pages"]) == (2, 1)
    assert g["commercial_invoice"]["summary"]["text"]["chars_collapse"]["edits"] == 0
    assert g["packing_list"]["failed_pages"] == 1
    # B line CER: "INV-l" (1 sub) + "1819" (1 del) + unread page-2 string (17 chars): (1+1+17) / (17+12+17)
    assert g["packing_list"]["summary"]["text"]["chars_collapse"] == {"edits": 19, "ref_len": 46, "rate": round(19 / 46, 4)}
    assert agg["groups"]["doc_type_ranking"]["best"] == "commercial_invoice"
    # image-quality aggregation from the dataset's damage metadata, and from the pipeline's own flags
    assert set(agg["groups"]["condition"]) == {"clean", "blur"}
    assert set(agg["groups"]["detected_flag"]) == {"blurry", "none"}
    # failed page: counted as a failure, its printed text as deletions
    rel = agg["reliability"]
    assert rel["failed"] == {"n": 1, "of": 4, "rate": 0.25} and rel["failed_unexpected"] == 1
    assert rel["failure_codes"] == {"engine_error": 1}
    # character confusion over every line: l for 1, deleted decimal point, and the unread page
    pairs = {(r, h): n for r, h, n in agg["confusion_pairs"]}
    assert pairs[("1", "l")] == 1 and pairs[(".", "")] == 1
    # critical fields only from document A (the only one with field truth)
    assert agg["overall"]["fields"]["critical"]["correct"] == 2
    na = " ".join(n["metric"] for n in agg["not_available"])
    assert "without ground truth" in na and "before vs after preprocessing" in na
    # the dev document never leaks into the test report
    assert "F" not in {r["document_id"] for r in _csv(rep / "synthetic-test" / "per_document.csv")}


def test_report_files_are_generated(dataset):
    root, rep = dataset
    _run(root, rep, "--split", "test")
    out = rep / "synthetic-test"
    for f in ("ocr_evaluation_report.json", "ocr_evaluation_report.md", "ocr_evaluation_report.html",
              "ocr_evaluation_report.txt", "character_confusion.csv", "character_confusion_matrix.csv",
              "per_document.csv"):
        assert (out / f).exists(), f
    md = (out / "ocr_evaluation_report.md").read_text(encoding="utf-8")
    assert md.startswith("# OCR evaluation report: synthetic-test") and "| CER (line, whitespace collapsed) |" in md
    html = (out / "ocr_evaluation_report.html").read_text(encoding="utf-8")
    assert html.startswith("<!DOCTYPE html>") and "not real-world accuracy figures" in html and "<table>" in html
    assert "charts disabled" in html
    rows = _csv(out / "per_document.csv")
    assert [r["document_id"] for r in rows] == ["A", "B", "C", "D"]
    assert rows[3]["skipped"] == "True" and rows[3]["skip_reason"] == "no saved response to re-score"
    assert rows[0]["cer"] == "0.0" and rows[2]["cer"] == ""  # C has no ground truth: no rate, not zero
    conf = _csv(out / "character_confusion.csv", dict_rows=False)
    assert conf[0] == ["actual", "predicted", "kind", "count", "share_of_errors"]
    assert (rep / "ocr_eval_test.md").exists() and (rep / "ocr_eval_test.json").exists()  # previous outputs kept


def test_validation_alias_and_json_format(dataset, capsys):
    root, rep = dataset
    (rep / "ocr_scores_dev.json").write_text(json.dumps([{"document_id": "F", "seconds_per_page": 1.0}]))
    assert _run(root, rep, "--split", "validation", "--format", "json") == 0
    out = json.loads(capsys.readouterr().out)
    assert set(out) == {"line_cer", "order_cer", "text_coverage", "block_exact", "box_iou50"} and out["line_cer"] == 0
    agg = json.loads((rep / "synthetic-validation" / "ocr_evaluation_report.json").read_text(encoding="utf-8"))
    assert agg["dataset"]["documents_scored"] == 1 and agg["config"]["split"] == "dev"


def test_real_documents_without_ground_truth_get_no_accuracy(dataset, capsys):
    root, rep = dataset
    synthetic_scores = (rep / "ocr_scores_test.json").read_text()
    assert _run(root, rep, "--split", "test", "--source", "real") == 0
    agg = json.loads((rep / "real-test" / "ocr_evaluation_report.json").read_text(encoding="utf-8"))
    assert agg["dataset"]["documents_scored"] == 1 and agg["dataset"]["pages_unannotated"] == 1
    assert agg["overall"]["pages"] == 0 and agg["overall"]["line_cer"] is None
    assert agg["reliability"]["succeeded"] == {"n": 1, "of": 1, "rate": 1.0}
    assert "All text, detection and field metrics" in " ".join(n["metric"] for n in agg["not_available"])
    out = capsys.readouterr().out
    cer_line = next(line for line in out.splitlines() if line.startswith("CER (line"))
    assert "REAL documents" in out and cer_line.split()[-2:] == ["N/A", "characters"]
    # a real-document run never overwrites the synthetic result files
    assert (rep / "ocr_scores_test_real.json").exists()
    assert (rep / "ocr_scores_test.json").read_text() == synthetic_scores


def test_empty_selection_still_produces_a_report(dataset, capsys):
    root, rep = dataset
    assert _run(root, rep, "--split", "dev", "--source", "real") == 0
    agg = json.loads((rep / "real-validation" / "ocr_evaluation_report.json").read_text(encoding="utf-8"))
    assert agg["dataset"]["documents_selected"] == 0 and agg["reliability"]["pages"] == 0
    assert agg["reliability"]["succeeded"]["rate"] is None
    assert "N/A" in capsys.readouterr().out


def test_existing_commands_unchanged(dataset):
    root, _ = dataset
    with pytest.raises(SystemExit):
        main(["evaluate", "--split", "nonsense"])
    assert main(["evaluate", "--report", str(root)]) == 2  # neither --build nor --data
