"""The PRIMARY ML classifier inside the real Understanding pipeline and its hand-over to Extraction.

Uses a TINY model trained on SYNTHETIC documents (tests/fixtures/ml_toy_bundle.py). These tests prove wiring and policy:
the pipeline calls the ML model, the rule-based classifier is not called and never a fallback, a missing/uncertain model
is reported and not replaced, a declared type is kept. They say nothing about the accuracy of the real model.

Run (from the project root):
    python -m pytest ragab_nlp/tests/understanding/test_ml_primary_pipeline.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
for sub in ("understanding", "understanding/classification/ml", "understanding/classification/rule_based", "extraction", "tests/fixtures"):
    sys.path.insert(0, str(ROOT / sub))
import extraction_stage as E  # noqa: E402
import ml_toy_bundle as TB  # noqa: E402
import ml_type_resolver  # noqa: E402
import pipeline  # noqa: E402
import primary_model as P  # noqa: E402
import rule_baseline  # noqa: E402
import synthetic_docs as S  # noqa: E402
import type_classifier  # noqa: E402

EXTRACTION_SUPPORTED = ["invoice", "purchase_order", "packing_slip", "shipping_order", "credit_note", "goods_received_note"]


@pytest.fixture(scope="module")
def bundle_dir(tmp_path_factory):
    return TB.build_toy_bundle(tmp_path_factory.mktemp("accepting_bundle"), min_probability=0.0)


@pytest.fixture(scope="module")
def cfg(bundle_dir):
    return pipeline.load_config(models_dir=bundle_dir)


@pytest.fixture(scope="module")
def strict_cfg(tmp_path_factory):
    d = TB.build_toy_bundle(tmp_path_factory.mktemp("strict_bundle"), min_probability=0.99)
    return pipeline.load_config(models_dir=d)


# ---------------------------------------------------------------- 1, 3: ML is the default; rules are not called
def test_the_default_method_is_ml():
    assert pipeline.DEFAULT_TYPE_METHOD == "ml"


def test_default_pipeline_calls_the_ml_classifier(cfg, monkeypatch):
    calls = []
    real = P.classify_text
    monkeypatch.setattr(P, "classify_text", lambda bundle, text: calls.append(text) or real(bundle, text))
    tr = pipeline.understand(S.invoice_modern(), cfg)["type_resolution"]
    assert len(calls) == 1 and tr["method"] == "ml_tfidf_logreg" and tr["detected_type"] == "invoice"
    assert tr["ml"]["model_version"].startswith("tfidf-logreg-") and tr["ml"]["probabilities_calibrated"] is False


def test_default_pipeline_never_calls_the_rule_classifier(cfg, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("the rule-based classifier was called by the default pipeline")
    monkeypatch.setattr(type_classifier, "score_types", boom)
    monkeypatch.setattr(type_classifier, "resolve_type", boom)
    monkeypatch.setattr(rule_baseline, "build_resolver", boom)
    for make in TB.LABELS.values():
        res = pipeline.understand(make(), cfg)
        assert res["status"] == "understood" and res["type_resolution"]["method"] == "ml_tfidf_logreg"
    assert "anchors" not in cfg            # the rule anchors are not even loaded in the primary configuration


def test_rule_baseline_is_available_only_when_asked_for_explicitly(monkeypatch):
    base = pipeline.load_config(type_method="rules_baseline")
    tr = pipeline.understand(S.invoice_modern(), base)["type_resolution"]
    assert tr["method"] == "rules" and tr["role"] == "experimental_baseline" and tr["detected_type"] == "invoice"
    with pytest.raises(ValueError, match="unknown type_method"):
        pipeline.load_config(type_method="whatever")


# ---------------------------------------------------------------- 4: missing artifacts -> clear error, no rules fallback
def test_missing_model_gives_a_clear_error_and_no_rule_fallback(tmp_path, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("fallback to the rule-based classifier")
    monkeypatch.setattr(rule_baseline, "build_resolver", boom)
    with pytest.raises(P.MLClassifierUnavailable) as err:
        pipeline.load_config(models_dir=tmp_path / "not_trained")
    assert "train_primary.py" in str(err.value) and "NOT used instead" in str(err.value)


def test_missing_default_model_also_fails_loudly(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "DEFAULT_MODELS_DIR", tmp_path / "empty")
    with pytest.raises(P.MLClassifierUnavailable, match="not available"):
        pipeline.load_config()


def test_command_line_exits_2_with_the_training_command_and_prints_no_result(tmp_path):
    reading = tmp_path / "r.json"
    reading.write_text(json.dumps(S.invoice_modern()), encoding="utf-8")
    run = subprocess.run([sys.executable, "-I", str(ROOT / "understanding" / "pipeline.py"), "--reading-json", str(reading),
                          "--models-dir", str(tmp_path / "none"), "--summary"], capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 2 and "train_primary.py" in run.stderr and run.stdout.strip() == ""


def test_a_model_with_a_class_outside_the_registry_is_refused(tmp_path):
    d = TB.build_toy_bundle(tmp_path, extra_class="bill_of_lading_xyz")
    with pytest.raises(P.MLClassifierUnavailable, match="not document types"):
        pipeline.load_config(models_dir=d)


# ---------------------------------------------------------------- 5: low confidence stays unresolved, no rules fallback
def test_low_confidence_stays_unresolved_even_though_the_rules_would_have_answered(strict_cfg, monkeypatch):
    doc = S.invoice_modern()
    assert pipeline.understand(doc, pipeline.load_config(type_method="rules_baseline"))["type_resolution"]["detected_type"] == "invoice"

    def boom(*a, **k):
        raise AssertionError("fallback to the rule-based classifier")
    monkeypatch.setattr(type_classifier, "score_types", boom)
    res = pipeline.understand(doc, strict_cfg)
    tr = res["type_resolution"]
    assert tr["status"] == "unresolved" and tr["detected_type"] is None and tr["reason"] == "ml_probability_below_threshold"
    assert tr["ml"]["predicted_type"] == "invoice" and tr["ml"]["probability"] < tr["decision_rule"]["min_probability"] == 0.99
    assert res["status"] == "understood"     # the rest of Understanding still runs; only the type is unresolved


def test_unresolved_type_gives_no_extraction_claims(strict_cfg):
    doc = S.invoice_modern()
    res = E.extract(doc, pipeline.understand(doc, strict_cfg), E.load_rules())
    assert res["status"] == "type_unresolved" and res["header_fields"] == {}


# ---------------------------------------------------------------- 2, 8, 9, 13: hand-over to Extraction, supported/unsupported types
@pytest.mark.parametrize("label", EXTRACTION_SUPPORTED)
def test_ml_type_reaches_extraction_for_every_supported_type(cfg, label):
    doc = TB.LABELS[label]()
    u = pipeline.understand(doc, cfg)
    assert u["type_resolution"]["detected_type"] == label
    ex = E.extract(doc, u, E.load_rules())
    assert ex["document_identity"]["document_type"] == label and ex["document_identity"]["type_source"] == "auto_detected"
    assert ex["status"] in ("extracted", "partial"), ex["reason"]


def test_party_roles_follow_the_ml_type(cfg):
    u = pipeline.understand(S.invoice_modern(), cfg)
    assert u["parties"]["roles"]["supplier_seller"]["outcome"] == "resolved"       # invoice convention applied because ML said invoice


def test_a_known_but_unsupported_type_is_reported_explicitly(tmp_path):
    d = TB.build_toy_bundle(tmp_path, with_receipt=True)
    config = pipeline.load_config(models_dir=d)
    doc = S.reading(S.Page(1).add(60, 60, 300, 80, "RECEIPT").add(60, 120, 400, 140, "transaction served by cashier payment method card amount paid"))
    u = pipeline.understand(doc, config)
    assert u["type_resolution"]["detected_type"] == "receipt"
    ex = E.extract(doc, u, E.load_rules())
    assert ex["status"] == "unsupported_type" and "not covered" in ex["reason"]


def test_every_model_class_maps_to_a_registered_type(cfg):
    mapping = ml_type_resolver.load_class_map(ROOT / "config" / "document_types.json")
    for c in ("account_statement", "credit_note", "employment_certificate", "goods_received_note", "inventory_report", "invoice",
              "packing_slip", "payslip", "purchase_order", "quote", "receipt", "shipping_order", "work_order"):
        assert mapping[c] == c
    assert mapping["invoice"] == "invoice"          # Invoice = Commercial Invoice = canonical id `invoice`


def test_documents_without_readable_text_do_not_reach_the_classifier(cfg, monkeypatch):
    monkeypatch.setattr(P, "classify_text", lambda *a, **k: (_ for _ in ()).throw(AssertionError("classifier called without text")))
    scanned = S.reading(S.Page(1, status="image_only"))
    res = pipeline.understand(scanned, cfg)
    assert res["status"] == "not_understood" and res["reason"] in ("needs_ocr", "no_readable_text")


# ---------------------------------------------------------------- 6, 7: declared types
def test_declared_type_is_preserved_and_agreement_is_shown(cfg):
    tr = pipeline.understand(S.invoice_modern(), cfg, declared_type="Commercial Invoice")["type_resolution"]
    assert tr["declared_type"] == {"given": "Commercial Invoice", "canonical": "invoice", "check": "agrees"}
    assert tr["detected_type"] == "invoice" and tr["conflict"] is None and tr["ml"]["agrees_with_declared"] is True


def test_ml_disagreement_with_the_declared_type_is_exposed_and_nothing_is_overwritten(cfg):
    doc = S.invoice_modern()
    u = pipeline.understand(doc, cfg, declared_type="packing slip")
    tr = u["type_resolution"]
    assert tr["declared_type"]["canonical"] == "packing_slip" and tr["declared_type"]["check"] == "conflict"
    assert tr["detected_type"] == "invoice" and tr["conflict"] == {"declared": "packing_slip", "detected": "invoice",
                                                                    "note": "declared and detected types differ; neither is overwritten"}
    assert tr["ml"]["agrees_with_declared"] is False
    ex = E.extract(doc, u, E.load_rules())
    assert ex["document_identity"]["declared_type"] == "packing_slip" and any("conflicts" in n for n in ex["notes"])


def test_disagreement_is_still_visible_when_the_model_is_below_the_threshold(strict_cfg):
    tr = pipeline.understand(S.invoice_modern(), strict_cfg, declared_type="purchase order")["type_resolution"]
    assert tr["status"] == "unresolved" and tr["declared_type"]["check"] == "not_verified" and tr["declared_type"]["canonical"] == "purchase_order"
    assert tr["ml"]["predicted_type"] == "invoice" and tr["ml"]["agrees_with_declared"] is False


@pytest.mark.parametrize("declared, check", [("banana", "declared_type_not_recognized"), ("", "declared_type_not_recognized"),
                                              ("bill of lading", "conflict"), (None, "not_given")])
def test_unknown_declared_types_are_handled_explicitly(cfg, declared, check):
    tr = pipeline.understand(S.invoice_modern(), cfg, declared_type=declared)["type_resolution"]
    assert tr["declared_type"]["check"] == check


def test_provenance_and_identity_are_preserved(cfg):
    u = pipeline.understand(S.invoice_modern(), cfg)
    assert u["document_id"] == "doc_inv_modern" and u["input"]["page_sources"] == {1: "text_layer"}
    assert u["type_resolution"]["ml"]["page_text_sources"] == {1: "text_layer"}
    assert u["pages"][0]["label_matches"] and u["item_tables"]       # labels, zones and tables are unchanged by the classifier switch


# ---------------------------------------------------------------- architecture: the classifier lives inside understanding/
def test_the_pipeline_imports_the_ml_classifier_from_understanding_classification_ml(cfg):
    ml_dir = ROOT / "understanding" / "classification" / "ml"
    resolver_module = sys.modules[cfg["type_resolver"].__module__]
    assert Path(resolver_module.__file__).resolve() == (ml_dir / "ml_type_resolver.py").resolve()
    for mod in (P, ml_type_resolver, sys.modules["ml_classifier"]):
        assert Path(mod.__file__).resolve().parent == ml_dir.resolve(), mod.__name__
    assert P.DEFAULT_MODELS_DIR.resolve() == (ml_dir / "artifacts" / "primary").resolve()
    assert not (ROOT / "ml").exists()                       # no competing top-level ml/ package


def test_the_baseline_lives_in_classification_rule_based_and_is_not_imported_by_the_default_path(tmp_path_factory):
    rb = ROOT / "understanding" / "classification" / "rule_based"
    assert Path(rule_baseline.__file__).resolve() == (rb / "rule_baseline.py").resolve()
    assert Path(type_classifier.__file__).resolve() == (rb / "type_classifier.py").resolve()
    bundle = TB.build_toy_bundle(tmp_path_factory.mktemp("clean_interpreter_bundle"))
    code = ("import sys; sys.path.insert(0, r'%s'); import pipeline; cfg = pipeline.load_config(models_dir=r'%s'); "
            "print(sorted(m for m in ('type_classifier', 'rule_baseline', 'ml_type_resolver', 'primary_model', 'ml_classifier') if m in sys.modules))"
            % (ROOT / "understanding", bundle))
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", cwd=str(tmp_path_factory.getbasetemp()))
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == "['ml_classifier', 'ml_type_resolver', 'primary_model']"   # ML modules loaded; no rule-based module
