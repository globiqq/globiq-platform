"""Tests of the classifier evaluation and comparison scripts. SYNTHETIC records and documents, no network.

They check how answers are scored (unresolved is never correct and stays in the denominator), that evaluation reads the
requested held-out split, that both classifiers see exactly the same documents, and that a comparison of different
document sets is refused. They say nothing about how well any classifier performs.

Run (from the project root):
    python -m pytest ragab_nlp/tests/understanding/test_evaluate_classifier.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
import sys as _sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
for sub in ("evaluation", "understanding", "understanding/classification/ml", "tests/fixtures"):
    sys.path.insert(0, str(ROOT / sub))
import compare_primary_vs_baseline as C  # noqa: E402
import dataset_access as DA  # noqa: E402
import evaluate_classifier as EV  # noqa: E402
import ml_toy_bundle as TB  # noqa: E402
import pipeline  # noqa: E402
import primary_model as P  # noqa: E402


def rec(truth, predicted, i, prob=None):
    return {"truth": truth, "predicted": predicted, "offset": i, "document_id": f"d{i}", "split": "test", "probability": prob,
            "top": [], "ml_raw_top_type": None, "company": None, "locale": "en", "snippet": ""}


RECORDS = [rec("invoice", "invoice", 0), rec("invoice", "invoice", 1), rec("invoice", "unresolved", 2),
           rec("quote", "quote", 3), rec("quote", "invoice", 4), rec("receipt", "no_text", 5)]


def test_unresolved_and_no_text_are_never_correct_and_stay_in_the_denominator():
    m = EV.compute_metrics(RECORDS)
    assert (m["evaluated"], m["correct"], m["wrong"], m["unresolved"], m["no_text"]) == (6, 3, 1, 1, 1)
    assert m["accuracy"] == 0.5                                # 3 / 6, not 3 / 4
    assert m["coverage"] == round(4 / 6, 4) and m["selective_accuracy"] == 0.75
    inv = m["per_class"]["invoice"]
    assert inv["support"] == 3 and inv["recall"] == round(2 / 3, 4) and inv["precision"] == round(2 / 3, 4)   # unresolved lowers recall only
    assert m["per_class"]["quote"]["precision"] == 1.0 and m["per_class"]["quote"]["recall"] == 0.5
    assert m["per_class"]["receipt"]["recall"] == 0.0 and m["per_class"]["receipt"]["no_text"] == 1


def test_macro_and_weighted_averages_cover_only_classes_with_support():
    m = EV.compute_metrics(RECORDS)
    assert set(m["classes_with_support"]) == {"invoice", "quote", "receipt"} and "payslip" in m["classes_without_support"]
    assert m["per_class"]["payslip"]["support"] == 0 and m["per_class"]["payslip"]["f1"] is None
    assert m["macro"]["precision"] == round((2 / 3 + 1.0 + 0.0) / 3, 4)
    assert m["macro"]["recall"] == round((2 / 3 + 0.5 + 0.0) / 3, 4)
    weighted_recall = (3 * (2 / 3) + 2 * 0.5 + 1 * 0.0) / 6
    assert m["weighted"]["recall"] == round(weighted_recall, 4)


def test_confusion_matrix_has_unresolved_and_no_text_columns():
    c = EV.compute_metrics(RECORDS)["confusion"]
    labels, mat = c["labels"], c["matrix"]
    row = mat[labels.index("invoice")]
    assert row[labels.index("invoice")] == 2 and row[labels.index("unresolved")] == 1
    assert mat[labels.index("quote")][labels.index("invoice")] == 1 and mat[labels.index("receipt")][labels.index("no_text")] == 1
    assert sum(map(sum, mat)) == 6


def test_perfect_run_has_no_errors_to_analyse():
    perfect = [rec("invoice", "invoice", i) for i in range(4)]
    m = EV.compute_metrics(perfect)
    assert m["accuracy"] == 1.0 and m["coverage"] == 1.0 and m["unresolved"] == 0
    assert all(e["errors"] == 0 for e in EV.error_analysis(perfect).values())
    assert EV.error_analysis(RECORDS)["invoice"]["errors"] == 1 and EV.error_analysis(RECORDS)["quote"]["examples"][0]["predicted"] == "invoice"


# ---------------------------------------------------------------- same documents, held-out split
def fake_docs(split):
    docs = []
    for i, (label, make) in enumerate(TB.LABELS.items()):
        reading = make()
        docs.append({"type": label, "split": split, "offset": i, "document_id": f"{split}_{label}", "reading": reading,
                     "text": TB.doc_text(reading), "company": f"co{i}", "template": f"t{i}", "locale": "en"})
    return docs


def run_main(monkeypatch, argv, seen):
    def fake_collect(split, per_type, shift=0, pause=2.0, offline=False, with_meta=True, types=None):
        seen.append(split)
        return fake_docs(split), []
    monkeypatch.setattr(DA, "collect_documents", fake_collect)
    monkeypatch.setattr(_sys, "argv", ["evaluate_classifier.py", *argv])
    EV.main()


def test_both_classifiers_are_evaluated_on_the_same_held_out_documents_and_compared(monkeypatch, tmp_path):
    bundle = TB.build_toy_bundle(tmp_path / "bundle")
    out, seen = tmp_path / "out", []
    run_main(monkeypatch, ["--method", "ml", "--split", "test", "--models-dir", str(bundle), "--out-dir", str(out),
                           "--skip-leakage-audit", "--no-metadata"], seen)
    run_main(monkeypatch, ["--method", "rules_baseline", "--split", "test", "--out-dir", str(out), "--no-metadata"], seen)
    assert seen == ["test", "test"]                                   # the requested held-out split, for both
    ml = json.loads((out / "ml_test.json").read_text(encoding="utf-8"))
    rules = json.loads((out / "rules_baseline_test.json").read_text(encoding="utf-8"))
    assert ml["document_set_sha256"] == rules["document_set_sha256"]
    assert [d["document_id"] for d in ml["documents"]] == [d["document_id"] for d in rules["documents"]]
    assert ml["metrics"]["evaluated"] == rules["metrics"]["evaluated"] == 6
    assert "SYNTHETIC DATASET RESULTS" in (out / "ml_test.md").read_text(encoding="utf-8")
    assert ml["model"]["min_probability"] == 0.0 and (out / "ml_test_confusion.csv").exists()
    cmp = C.build(ml, rules)
    text = C.render(cmp, ml, rules)
    for row in ("Accuracy", "Macro Precision", "Macro Recall", "Macro F1", "Weighted F1", "Evaluated Documents", "Coverage", "Unresolved"):
        assert f"| {row} |" in text
    assert "ML: TF-IDF + Logistic Regression" in text and "Rule-Based" in text and "SYNTHETIC DATASET RESULTS" in text


def test_the_ml_model_is_refused_on_its_own_training_split(monkeypatch, tmp_path):
    seen = []
    with pytest.raises(SystemExit, match="fitted on the train split"):
        run_main(monkeypatch, ["--method", "ml", "--split", "train", "--out-dir", str(tmp_path)], seen)
    assert seen == []                                                 # refused before any document was fetched


def test_evaluating_the_ml_model_without_a_trained_bundle_stops_with_the_training_command(monkeypatch, tmp_path):
    with pytest.raises(SystemExit, match="train_primary.py"):
        run_main(monkeypatch, ["--method", "ml", "--split", "test", "--models-dir", str(tmp_path / "none"), "--out-dir", str(tmp_path)], [])


def test_validation_split_is_flagged_as_development_data(monkeypatch, tmp_path):
    bundle = TB.build_toy_bundle(tmp_path / "bundle")
    run_main(monkeypatch, ["--method", "ml", "--split", "validation", "--models-dir", str(bundle), "--out-dir", str(tmp_path / "o"),
                           "--skip-leakage-audit", "--no-metadata"], [])
    assert any("development data" in w for w in json.loads((tmp_path / "o" / "ml_validation.json").read_text(encoding="utf-8"))["warnings"])


def test_comparison_refuses_runs_over_different_documents_or_splits(monkeypatch, tmp_path):
    bundle = TB.build_toy_bundle(tmp_path / "bundle")
    out = tmp_path / "out"
    run_main(monkeypatch, ["--method", "ml", "--split", "test", "--models-dir", str(bundle), "--out-dir", str(out), "--skip-leakage-audit", "--no-metadata"], [])
    run_main(monkeypatch, ["--method", "rules_baseline", "--split", "test", "--out-dir", str(out), "--no-metadata"], [])
    ml = json.loads((out / "ml_test.json").read_text(encoding="utf-8"))
    rules = json.loads((out / "rules_baseline_test.json").read_text(encoding="utf-8"))
    C.check_same_documents(ml, rules)                                 # same documents: accepted
    fewer = json.loads(json.dumps(rules))
    fewer["documents"] = fewer["documents"][:-1]
    fewer["document_set_sha256"] = "0" * 64
    with pytest.raises(C.ComparisonRefused, match="did not evaluate the same documents"):
        C.check_same_documents(ml, fewer)
    other_split = json.loads(json.dumps(rules))
    other_split["sampling"]["split"] = "validation"
    with pytest.raises(C.ComparisonRefused, match="different splits"):
        C.check_same_documents(ml, other_split)
    with pytest.raises(C.ComparisonRefused, match="does not exist"):
        C.load(out / "missing.json")


def test_predictions_go_through_the_real_pipeline_for_both_methods(tmp_path):
    bundle = TB.build_toy_bundle(tmp_path / "bundle")
    docs = fake_docs("test")
    ml_records = EV.predict_documents(docs, pipeline.load_config(models_dir=bundle))
    rule_records = EV.predict_documents(docs, pipeline.load_config(type_method="rules_baseline"))
    assert [r["document_id"] for r in ml_records] == [r["document_id"] for r in rule_records] == [d["document_id"] for d in docs]
    assert all(r["probability"] is not None for r in ml_records) and all(r["probability"] is None for r in rule_records)
    assert all(r["predicted"] == r["truth"] for r in ml_records + rule_records)
