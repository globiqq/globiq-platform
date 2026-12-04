"""Experiment-level tests for Milestone 6 (calibration and abstention research). SYNTHETIC numbers only; no network, no trained model.

They check that the experiment code is correct, not that any model is good: calibrators recover a known distortion, policy parameters depend ONLY on
the calibration companies, the AUROC helper is right, the development pool never contains the test split, and the unknown-type fixtures are what they say.

Run (from the project root):
    python -m pytest ragab_nlp/tests/understanding/test_milestone6_experiment.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import types
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
for sub in ("evaluation/classifier_research", "understanding/classification/ml", "understanding", "tests/fixtures"):
    sys.path.insert(0, str(ROOT / sub))
import common as C  # noqa: E402
import framework as F  # noqa: E402
import milestone6_confidence as M6  # noqa: E402
import unknown_docs as UD  # noqa: E402

K = len(M6.CLASSES)


def peaked_probs(rng, y, sharpness):
    z = rng.normal(0, 1, (len(y), K)); z[np.arange(len(y)), y] += sharpness
    return M6.softmax(z)


def test_temperature_scaling_recovers_a_known_distortion():
    rng = np.random.default_rng(0)
    n, true_T = 6000, 2.5
    z = rng.normal(0, 2.0, (n, K))
    p_true = M6.softmax(z, true_T)                           # the real probabilities of the label
    y = np.array([rng.choice(K, p=row) for row in p_true])
    over_confident = M6.softmax(z)                            # a model that forgot the temperature
    t = M6.fit_temperature(over_confident, y)
    assert abs(t - true_T) < 0.35
    before = C.probability_metrics(over_confident, y, M6.CLASSES)["ece_10_equal_width_bins"]
    after = C.probability_metrics(M6.apply_temperature(over_confident, t), y, M6.CLASSES)["ece_10_equal_width_bins"]
    assert after < before / 2


def test_calibrators_keep_rows_normalised_and_impossible_classes_impossible():
    rng = np.random.default_rng(1)
    y = rng.integers(0, K, 400)
    P = peaked_probs(rng, y, 2.0)
    P[:, 3] = 0.0; P = P / P.sum(1, keepdims=True)           # a class the model cannot predict
    for method in M6.CALIBRATIONS:
        Q = M6.make_calibrator(method, P, y)["fn"](P)
        assert np.allclose(Q.sum(1), 1.0) and (Q[:, 3] == 0).all(), method


def test_sigmoid_calibration_is_monotone_in_the_class_probability():
    rng = np.random.default_rng(2)
    y = rng.integers(0, K, 1500)
    P = peaked_probs(rng, y, 3.0)
    prm = M6.fit_sigmoid(P, y)
    a, _ = prm[0]
    assert a > 0                                              # a larger raw probability never gives a smaller calibrated score
    base = np.full((1, K), 1.0 / K)
    lo, hi = base.copy(), base.copy(); lo[0, 0] = 0.05; hi[0, 0] = 0.60
    lo, hi = lo / lo.sum(), hi / hi.sum()
    assert M6.apply_sigmoid(hi, prm)[0, 0] > M6.apply_sigmoid(lo, prm)[0, 0]


def test_ece_is_small_for_calibrated_and_large_for_underconfident_scores():
    rng = np.random.default_rng(3)
    conf = rng.uniform(0.1, 1.0, 20000)
    ok = rng.uniform(size=conf.size) < conf
    assert C.ece(conf, ok)[0] < 0.02
    assert C.ece(np.full(5000, 0.3), np.ones(5000, bool))[0] > 0.65


def test_auroc_helper():
    assert M6.auroc([0.9, 0.8, 0.7], [0.1, 0.2]) == 1.0
    assert M6.auroc([0.1, 0.2], [0.9, 0.8]) == 0.0
    assert M6.auroc([0.5, 0.5], [0.5, 0.5]) == 0.5
    assert M6.auroc([], [1.0]) is None


def test_policy_search_abstains_more_when_unknown_documents_are_more_likely():
    rng = np.random.default_rng(4)
    y = rng.integers(0, K, 600)
    known = peaked_probs(rng, y, 5.0)
    unknown = peaked_probs(rng, rng.integers(0, K, 300), 2.0)             # weaker, but overlapping, scores
    correct = known.argmax(1) == y
    ts = []
    for share in (0.0, 0.1, 0.4):
        t, m, _ = M6.choose_policy([(known, correct, 1.0 - share), (unknown, None, share)], 10.0, use_margin=False)
        ts.append(t)
    assert ts[0] <= ts[1] <= ts[2] and ts[2] > ts[0]


def test_without_any_risk_the_cost_minimiser_does_not_abstain_on_correct_answers():
    rng = np.random.default_rng(5)
    y = rng.integers(0, K, 500)
    known = peaked_probs(rng, y, 6.0)
    correct = np.ones(len(y), bool)                                       # nothing can go wrong
    t, m, _ = M6.choose_policy([(known, correct, 1.0)], 10.0, use_margin=True)
    assert t <= known.max(1).min() + 0.011 and m <= C.margin(known).min() + 0.051


def test_coverage_floor_rule():
    P = np.array([[0.9, 0.1], [0.8, 0.2], [0.7, 0.3], [0.6, 0.4], [0.5, 0.5]])
    t = M6.coverage_floor_threshold(P, np.ones(5, bool), 0.8)
    assert 0.5 <= t <= 0.6


def fake_D(rng, n_companies=12, per_company=40):
    comp = np.repeat([f"co{i}" for i in range(n_companies)], per_company)
    y = rng.integers(0, K, len(comp))
    D = {"y": np.array(M6.CLASSES)[y], "yi": y, "comp": comp, "Pk": peaked_probs(rng, y, 3.5),
         "Pv": {"v1": peaked_probs(rng, y, 1.5), "v2": peaked_probs(rng, y, 2.5)}}
    uy = rng.integers(0, K, 200)
    D["unk_P"] = peaked_probs(rng, uy, 1.2); D["unk_idx"] = rng.integers(0, len(y), 200)
    return D


CFG = types.SimpleNamespace(cost_wrong=10.0, unknown_share=0.1, variant_share=0.1, repeats=2)


def test_policy_parameters_depend_only_on_the_calibration_companies():
    rng = np.random.default_rng(6)
    D = fake_D(rng)
    cal = np.isin(D["comp"], [f"co{i}" for i in range(6)]); ev = ~cal
    ucal = cal[D["unk_idx"]]; uev = ~ucal
    rows1 = M6.evaluate_fold_policies(D, cal, ev, ucal, uev, CFG)
    D2 = {k: (v.copy() if isinstance(v, np.ndarray) else {a: b.copy() for a, b in v.items()}) for k, v in D.items()}
    rng2 = np.random.default_rng(99)
    D2["Pk"][ev] = peaked_probs(rng2, D["yi"][ev], 0.2)                    # scramble the EVALUATION documents only
    for v in D2["Pv"]:
        D2["Pv"][v][ev] = peaked_probs(rng2, D["yi"][ev], 0.2)
    D2["unk_P"][uev] = peaked_probs(rng2, rng2.integers(0, K, int(uev.sum())), 4.0)
    rows2 = M6.evaluate_fold_policies(D2, cal, ev, ucal, uev, CFG)
    for k in rows1:
        assert rows1[k]["threshold"] == rows2[k]["threshold"] and rows1[k]["margin"] == rows2[k]["margin"], k   # chosen without looking at them
    assert rows1["none|A0_fixed_0.26_raw"]["threshold"] == 0.26
    assert any(r["coverage"] != rows2[k]["coverage"] for k, r in rows1.items())                                  # while their measured coverage did change


def test_every_policy_row_has_the_reported_fields_and_consistent_rates():
    rng = np.random.default_rng(7)
    D = fake_D(rng)
    cal = np.isin(D["comp"], [f"co{i}" for i in range(0, 12, 2)]); ev = ~cal
    rows = M6.evaluate_fold_policies(D, cal, ev, cal[D["unk_idx"]], ~cal[D["unk_idx"]], CFG)
    assert {r["calibration"] for r in rows.values()} == set(M6.CALIBRATIONS)
    for r in rows.values():
        assert abs(r["correct_answered"] + r["wrong_answered"] + r["unresolved"] - 1.0) < 1e-9
        assert abs(r["coverage"] - (r["correct_answered"] + r["wrong_answered"])) < 1e-9
        assert 0.0 <= r["unknown_accepted"] <= 1.0 and 0.0 <= r["selective_risk"] <= 1.0


def test_the_development_pool_never_contains_the_test_split(monkeypatch):
    seen = []
    monkeypatch.setattr(C, "load_cached_docs", lambda splits=("train", "validation", "test"): seen.append(tuple(splits)) or ([], 0))
    F.build_pool(variants=False)
    assert seen == [("train", "validation")]


def test_unknown_fixtures_are_labelled_distinct_from_the_taxonomy_and_unique():
    docs = UD.build()
    assert len(docs) == 58 and len({d["key"] for d in docs}) == 58
    assert {d["group"] for d in docs} == {"trade_unknown", "non_trade"}
    assert all(d["type"] not in M6.CLASSES for d in docs)                  # packing_list is NOT packing_slip, etc.
    assert "packing_list" in {d["type"] for d in docs} and "packing_slip" not in {d["type"] for d in docs}
    assert all(d["reading"]["pages"][0]["status"] == "text_readable" and d["reading"]["pages"][0]["text"].strip() for d in docs)
