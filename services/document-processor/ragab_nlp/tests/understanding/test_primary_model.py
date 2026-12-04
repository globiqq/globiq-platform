"""Tests of the PRIMARY ML classifier module and its training script. SYNTHETIC inputs only (invented texts), no network.

They check mechanics and data discipline: what the vectorizer is fitted on, that validation only chooses the threshold,
that the test split is never read by training, that a missing/broken model fails loudly. They say nothing about accuracy.

Run (from the project root):
    python -m pytest ragab_nlp/tests/understanding/test_primary_model.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
import sys as _sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "understanding" / "classification" / "ml"))
sys.path.insert(0, str(ROOT / "tests" / "fixtures"))
import dataset_access as DA  # noqa: E402
import ml_toy_bundle as TB  # noqa: E402
import primary_model as P  # noqa: E402
import train_primary as TP  # noqa: E402


# ---------------------------------------------------------------- loading and failing loudly
def test_missing_bundle_raises_with_the_train_command_and_says_no_fallback(tmp_path):
    with pytest.raises(P.MLClassifierUnavailable) as err:
        P.load_bundle(tmp_path / "nothing_here")
    msg = str(err.value)
    assert "train_primary.py" in msg and "NOT used instead" in msg and "decision_policy.json" in msg


def test_default_models_dir_is_inside_understanding_classification_ml_artifacts_primary():
    assert P.DEFAULT_MODELS_DIR.parts[-5:] == ("understanding", "classification", "ml", "artifacts", "primary")
    assert "ml" not in P.DEFAULT_MODELS_DIR.relative_to(ROOT).parts[:1]          # not a top-level ml/ folder


def test_partial_bundle_is_refused(tmp_path):
    TB.build_toy_bundle(tmp_path)
    (tmp_path / P.POLICY_FILE).unlink()
    with pytest.raises(P.MLClassifierUnavailable, match="decision_policy.json"):
        P.load_bundle(tmp_path)


def test_corrupt_model_file_is_refused_not_crashing(tmp_path):
    TB.build_toy_bundle(tmp_path)
    (tmp_path / "logreg_model.joblib").write_bytes(b"not a model")
    with pytest.raises(P.MLClassifierUnavailable, match="could not be loaded"):
        P.load_bundle(tmp_path)


@pytest.mark.parametrize("policy", [{"format": "other", "min_probability": 0.5}, {"format": P.BUNDLE_FORMAT, "min_probability": 1.5},
                                    {"format": P.BUNDLE_FORMAT}])
def test_unusable_policy_is_refused(tmp_path, policy):
    TB.build_toy_bundle(tmp_path)
    (tmp_path / P.POLICY_FILE).write_text(json.dumps(policy), encoding="utf-8")
    with pytest.raises(P.MLClassifierUnavailable, match="decision_policy.json is unusable"):
        P.load_bundle(tmp_path)


def test_bundle_round_trip_and_version_changes_with_the_policy(tmp_path):
    TB.build_toy_bundle(tmp_path, min_probability=0.3)
    b1 = P.load_bundle(tmp_path)
    assert b1["min_probability"] == 0.3 and "invoice" in b1["classes"] and b1["version"].startswith("tfidf-logreg-")
    TB.build_toy_bundle(tmp_path, min_probability=0.4)
    assert P.load_bundle(tmp_path)["version"] != b1["version"]


def test_decision_rule_is_the_stored_threshold(tmp_path):
    TB.build_toy_bundle(tmp_path, min_probability=0.0)
    b = P.load_bundle(tmp_path)
    pred = P.classify_text(b, TB.doc_text(TB.LABELS["invoice"]()))
    assert pred["predicted_label"] == "invoice" and P.decide(b, pred)
    b["min_probability"] = 1.01
    assert not P.decide(b, pred)


# ---------------------------------------------------------------- threshold selection (validation only)
def test_threshold_is_the_largest_one_that_keeps_the_coverage_floor():
    probs = [0.95, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.9]
    correct = [True] * 9 + [False]
    t, rows = P.select_threshold(probs, correct, coverage_floor=0.8)
    kept = sum(1 for p, c in zip(probs, correct) if c and p >= t)
    assert kept / 9 >= 0.8 and t == 0.3  # at least 8 of the 9 correct answers must stay accepted: the 8th largest correct is 0.3
    assert all(r["coverage_of_correct"] < 0.8 for r in rows if r["threshold"] > t)
    assert next(r for r in rows if r["threshold"] == t)["accepted_wrong"] == 1  # the wrong 0.9 answer is still accepted


def test_threshold_selection_refuses_to_invent_a_value():
    with pytest.raises(ValueError):
        P.select_threshold([], [])
    with pytest.raises(ValueError, match="no validation document was classified correctly"):
        P.select_threshold([0.9, 0.8], [False, False])


# ---------------------------------------------------------------- training data discipline
def test_vectorizer_is_fitted_on_training_texts_only():
    train = ["alpha beta gamma", "alpha beta gamma delta", "epsilon zeta eta", "epsilon zeta eta theta"]
    labels = ["a", "a", "b", "b"]
    vec, _ = P.fit_primary(train, labels, "word", 10.0)
    vocab = set(vec.get_feature_names_out())
    assert "alpha" in vocab and "epsilon" in vocab
    assert "validationonly" not in vocab and "testonly" not in vocab


def synthetic_split(split, n_per_class, companies, extra_word):
    docs = []
    for cls in ("invoice", "quote", "payslip"):
        for i in range(n_per_class):
            text = f"{cls} header alpha beta gamma delta {cls} fields {extra_word} {extra_word}"
            docs.append({"type": cls, "split": split, "offset": i, "document_id": f"{split}_{cls}_{i}", "reading": {}, "text": text,
                         "company": f"{companies}{i % 6}", "template": f"t_{companies}{i % 6}", "locale": "en"})
    return docs


def run_training(monkeypatch, tmp_path, calls):
    def fake_collect(split, per_type, shift=0, pause=2.0, offline=False, with_meta=True, types=None):
        calls.append(split)
        if split == "train":
            return synthetic_split("train", 12, "trco", "traintoken"), []
        if split == "validation":
            return synthetic_split("validation", 8, "valco", "valtoken"), []
        raise AssertionError(f"training asked for the {split} split")
    monkeypatch.setattr(DA, "collect_documents", fake_collect)
    monkeypatch.setattr(_sys, "argv", ["train_primary.py", "--models-dir", str(tmp_path / "bundle"), "--cv-folds", "3"])
    TP.main()
    return tmp_path / "bundle"


def test_training_never_reads_the_test_split_and_never_fits_on_validation(monkeypatch, tmp_path):
    calls = []
    bundle_dir = run_training(monkeypatch, tmp_path, calls)
    assert calls == ["train", "validation"]                       # the test split is never requested
    bundle = P.load_bundle(bundle_dir)
    vocab = set(bundle["vectorizer"].get_feature_names_out())
    assert "traintoken" in vocab and "valtoken" not in vocab      # TF-IDF fitted on training text only
    report = json.loads((bundle_dir / "training_report.json").read_text(encoding="utf-8"))
    assert report["validation"]["purpose"].startswith("choose the confidence threshold ONLY")
    assert report["training_data"]["split"] == "train" and report["model_selection"]["group_aware"] is True
    assert {m["split"] for m in report["training_manifest"]} == {"train"}
    assert all(m["split"] == "validation" for m in report["validation_manifest"])
    policy = json.loads((bundle_dir / P.POLICY_FILE).read_text(encoding="utf-8"))
    assert 0.0 <= policy["min_probability"] <= 1.0 and policy["selected_on"]["split"] == "validation"
    assert "NOT passed to the rule-based" in policy["no_fallback"]


def test_validation_documents_sharing_a_company_with_training_are_excluded_from_the_threshold(monkeypatch, tmp_path):
    def fake_collect(split, per_type, shift=0, pause=2.0, offline=False, with_meta=True, types=None):
        if split == "train":
            return synthetic_split("train", 12, "trco", "traintoken"), []
        docs = synthetic_split("validation", 8, "valco", "valtoken")
        for d in docs[:6]:
            d["company"] = "trco0"                                 # leaked company
        return docs, []
    monkeypatch.setattr(DA, "collect_documents", fake_collect)
    monkeypatch.setattr(_sys, "argv", ["train_primary.py", "--models-dir", str(tmp_path / "b"), "--cv-folds", "3"])
    TP.main()
    report = json.loads((tmp_path / "b" / "training_report.json").read_text(encoding="utf-8"))
    assert report["validation"]["documents_used"] == 24 - 6
    assert len(report["validation"]["excluded_from_threshold_selection"]) == 6
    assert report["validation"]["audit_against_training"]["evaluation_documents_sharing_a_company_with_reference"] == 6


def test_group_aware_cv_keeps_a_company_in_one_fold():
    y = ["a"] * 12 + ["b"] * 12
    groups = [f"c{i % 6}" for i in range(12)] + [f"d{i % 6}" for i in range(12)]
    cv, n, grouped = TP.make_cv(y, groups, 5)
    assert grouped and n == 5
    for train_idx, test_idx in cv.split([0] * 24, y, groups):
        assert not {groups[i] for i in train_idx} & {groups[i] for i in test_idx}
    cv2, n2, grouped2 = TP.make_cv(y, None, 5)
    assert not grouped2


def test_audit_flags_shared_company_identical_text_and_near_duplicates():
    ref = [{"company": "c1", "template": "t1", "text": "alpha beta gamma 123", "document_id": "r1"},
           {"company": "c2", "template": "t2", "text": "delta epsilon zeta", "document_id": "r2"}]
    ev = [{"company": "c1", "template": "tx", "text": "something else entirely", "document_id": "e1"},
          {"company": "c9", "template": "t9", "text": "alpha beta gamma 456", "document_id": "e2"},
          {"company": None, "template": None, "text": "unrelated words", "document_id": "e3"}]
    summary, flags = DA.audit_against_reference(ref, ev)
    assert flags["e1"]["shared_company"] and not flags["e1"]["shared_template"]
    assert flags["e2"]["identical_text_digits_masked"] and not flags["e2"]["identical_text"] and not flags["e2"]["shared_company"]
    assert flags["e3"]["metadata_unknown"]
    assert summary["evaluation_documents_sharing_a_company_with_reference"] == 1
    assert summary["evaluation_documents_with_unknown_metadata"] == 1
