"""Unit tests for the TF-IDF + Logistic Regression module. SYNTHETIC toy texts, not dataset documents.

They check mechanics (what the model sees, that the artifacts round-trip, that unseen classes cannot be
predicted); they say nothing about accuracy on real documents.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/understanding/test_ml_classifier.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "understanding" / "classification" / "ml"))
import ml_classifier as M  # noqa: E402

TRAIN = [("invoice", "INVOICE number date bill to payment terms total due"),
         ("invoice", "Invoice no date bill to payment terms subtotal total"),
         ("invoice", "invoice bill to customer id payment terms freight total"),
         ("quote", "QUOTATION number date valid until customer id bill to total"),
         ("quote", "Quotation valid until bill to subtotal total accepted by"),
         ("quote", "quotation valid until customer id total accepted by signature"),
         ("receipt", "RECEIPT number date time transaction served by payment method paid"),
         ("receipt", "Receipt time transaction served by customer amount paid"),
         ("receipt", "receipt transaction served by payment method total paid")]
TEXTS = [t for _, t in TRAIN]
LABELS = [l for l, _ in TRAIN]


def reading(text, status="text_readable", **extra):
    return {"status": "completed", "document_id": "x", "pages": [{"page_number": 1, "status": status, "text": text}], **extra}


def fitted(kind="word"):
    vec = M.make_vectorizer(kind)
    X = vec.fit_transform(TEXTS)
    return vec, M.make_model(10.0).fit(X, LABELS)


@pytest.mark.parametrize("kind", M.FEATURE_KINDS)
def test_trains_and_predicts_known_classes_with_every_feature_kind(kind):
    vec, model = fitted(kind)
    assert set(model.classes_) == {"invoice", "quote", "receipt"}
    out = M.predict_reading(reading("QUOTATION valid until bill to total"), vec, model)
    assert out["status"] == "predicted" and out["predicted_type"] == "quote"
    assert abs(sum(p for _, p in M.predict_texts(vec, model, ["invoice bill to"])[0][2]) - 1.0) < 1e-3  # 3 classes: top-3 sums to 1


def test_a_class_absent_from_training_can_never_be_predicted():
    vec, model = fitted()
    out = M.predict_reading(reading("GOODS RECEIVED NOTE number date supplier received by"), vec, model)
    assert out["predicted_type"] in {"invoice", "quote", "receipt"}  # forced into a known class: no 'unresolved' exists
    assert "goods_received_note" not in model.classes_


def test_prediction_uses_only_the_page_text():
    vec, model = fitted()
    a = M.predict_reading(reading("receipt transaction served by"), vec, model)
    b = M.predict_reading(reading("receipt transaction served by", source={"config": "invoice", "file_name": "invoice/x.pdf"},
                                  document_type="invoice"), vec, model)
    assert a == b


def test_no_readable_text_is_reported_not_guessed():
    vec, model = fitted()
    scanned = M.predict_reading(reading("", status="image_only"), vec, model)
    assert scanned == {"status": "no_text", "predicted_type": None, "probability": None, "top": []}
    assert M.reading_text({"pages": [{"status": "image_only", "text": "ignored"}]}) is None


def test_vectorizer_and_model_are_saved_as_separate_files_and_round_trip(tmp_path):
    vec, model = fitted()
    M.save_artifacts(vec, model, tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted([M.VECTORIZER_FILE, M.MODEL_FILE])
    vec2, model2 = M.load_artifacts(tmp_path)
    text = ["QUOTATION valid until bill to total"]
    assert M.predict_texts(vec, model, text) == M.predict_texts(vec2, model2, text)


def test_vectorizer_vocabulary_comes_from_training_text_only():
    vec = M.make_vectorizer("word")
    vec.fit(TEXTS)
    vocabulary = set(vec.get_feature_names_out())
    unseen = vec.transform(["zzyzx qwertyuiop"])
    assert "zzyzx" not in vocabulary and unseen.nnz == 0  # words never seen in training add no features


def test_model_is_reproducible():
    (_, m1), (_, m2) = fitted(), fitted()
    assert (m1.coef_ == m2.coef_).all()


MODELS = ROOT / "understanding" / "classification" / "ml" / "artifacts" / "legacy_experiment"   # archived first experiment


@pytest.mark.skipif(not (MODELS / M.REPORT_FILE).exists(), reason="trained artifacts not present")
def test_saved_training_report_is_consistent_with_the_saved_model():
    report = M.load_report(MODELS)
    vec, model = M.load_artifacts(MODELS)
    td = report["training_data"]
    assert td["split"] == "train" and td["documents_used"] == sum(td["documents_per_class"][c] for c in td["classes_learned"])
    assert [str(c) for c in model.classes_] == report["final_model"]["classes"] == sorted(td["classes_learned"])
    assert all(m["offset"] is not None for m in report["training_manifest"]) and len(report["training_manifest"]) == td["documents_used"]
    assert "validation" not in json.dumps(report["training_data"]).replace("never used", "")
