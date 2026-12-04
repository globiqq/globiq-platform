"""Milestone 6 - confidence calibration and abstention policy evaluation (OFFLINE, isolated from the active pipeline).

Models compared: the existing TF-IDF (word 1-2 grams) + Logistic Regression with C = 1, 10, 100 (framework.CANDIDATES M0 / M1a / M1b).
Nothing here changes the active bundle, its 0.26 threshold, Understanding or Extraction. No new model family.

DATA (all leakage-safe by company):
  development pool  train + validation splits only (2,108 documents, 52 companies). The test split is NEVER used to fit a model, a calibrator,
                    a threshold or a margin.
  out-of-fold (OOF) every development document is predicted by a model that never saw its company (5 company-grouped folds).
  perturbed         the same documents with the title masked, blocks shuffled, header band removed, first 40% of blocks, first page only.
  unknown (LOCO)    leave-one-class-out: for class c a model is trained WITHOUT c and predicts the c documents of unseen companies.
                    A type the model cannot name: the only correct behaviour is to abstain.
  REFERENCE ONLY    the 250 historical test documents (already seen in earlier work) and the author-written unknown-type documents
                    (unknown_docs.py). They are evaluated ONCE with policies that were frozen on development data and are never used to choose anything.

CALIBRATION is fitted on the OOF predictions of CALIBRATION companies and judged on the other companies (repeated random company halves, 30x).
The same halves are used for every table. A calibrator is a re-scaling of the model's scores:
  none         the raw Logistic Regression probabilities;
  temperature  one parameter T: p' = softmax(log p / T) (identical to scaling the logits), fitted on NORMAL unseen-company documents;
  temperature_shift  the same, fitted on normal + PERTURBED documents, so that the calibration set contains some real errors;
  sigmoid      one-vs-rest Platt scaling of each class probability, then renormalised.

POLICIES (chosen on calibration companies only, applied to the other companies):
  A0 fixed 0.26 on raw confidence (the active production rule; meaningful only for the C=1 model);
  A  the first project's rule re-derived: raw threshold keeping 95% of the correctly classified calibration documents;
  B  calibrated-confidence threshold chosen by minimum expected COST;
  C  calibrated-confidence threshold + top-2 margin chosen by minimum expected COST;
  E  class-specific thresholds (only for classes with enough calibration documents) - evaluated, not recommended.
COST: a wrong answered classification costs `cost_wrong` (default 10) human reviews, an abstention 1, a correct answer 0, over a traffic mixture of
known documents, perturbed documents (`variant_share`) and unknown-type documents (`unknown_share`). The mixture and the cost ratio are ASSUMPTIONS,
reported with a sensitivity table. A low threshold is never chosen "to remove abstentions": it is chosen only if its expected cost is lower.

Run (from the project root):
    python ragab_nlp/evaluation/classifier_research/milestone6_confidence.py
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import time
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed
from sklearn.linear_model import LogisticRegression

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import framework as F  # noqa: E402
import learners as L  # noqa: E402

CLASSES = C.TYPES
OUT = C.RESULTS / "milestone6"
MODELS = {"C=1": "M0_word_lr_C1", "C=10": "M1a_word_lr_C10", "C=100": "M1b_word_lr_C100"}
CALIBRATIONS = ("none", "temperature", "temperature_shift", "sigmoid")
GRID_T = np.round(np.arange(0.0, 0.995, 0.01), 3)
GRID_M = np.round(np.arange(0.0, 0.905, 0.05), 3)
ACTIVE_THRESHOLD = 0.26


# ======================================================================================================== calibrators
def softmax(z, t=1.0):
    return F.softmax(z, t)


def fit_temperature(P, yi):
    """Temperature minimising the log loss of softmax(log P / T) on the calibration documents."""
    logp = np.log(np.clip(P, 1e-9, 1))
    best, bt = 1e18, 1.0
    for t in np.exp(np.linspace(np.log(0.05), np.log(5.0), 120)):
        q = softmax(logp, t)
        nll = -np.mean(np.log(np.clip(q[np.arange(len(yi)), yi], 1e-12, 1)))
        if nll < best:
            best, bt = nll, float(t)
    return bt


def apply_temperature(P, t):
    P = np.asarray(P, float)
    out = softmax(np.log(np.clip(P, 1e-9, 1)), t)
    out[P == 0] = 0.0                                  # a class the model cannot predict stays impossible
    s = out.sum(1, keepdims=True)
    return np.divide(out, s, out=np.zeros_like(out), where=s > 0)


def _logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def fit_sigmoid(P, yi):
    """One-vs-rest Platt scaling: for each class k, sigmoid(a_k * logit(p_k) + b_k) fitted on the calibration documents."""
    params = []
    for k in range(P.shape[1]):
        y = (yi == k).astype(int)
        if y.sum() == 0 or y.sum() == len(y):
            params.append((1.0, 0.0))
            continue
        m = LogisticRegression(C=1e3, solver="lbfgs", max_iter=1000).fit(_logit(P[:, k]).reshape(-1, 1), y)
        params.append((float(m.coef_[0, 0]), float(m.intercept_[0])))
    return params


def apply_sigmoid(P, params):
    P = np.asarray(P, float)
    out = np.zeros_like(P)
    for k, (a, b) in enumerate(params):
        out[:, k] = 1.0 / (1.0 + np.exp(-(a * _logit(P[:, k]) + b)))
    out[P == 0] = 0.0
    s = out.sum(1, keepdims=True)
    return np.divide(out, s, out=np.zeros_like(out), where=s > 0)


def make_calibrator(method, P, yi, extra=None):
    """extra = (P_extra, yi_extra): perturbed-document predictions used only by 'temperature_shift'."""
    if method == "none":
        return {"method": "none", "fn": lambda Q: np.asarray(Q, float)}
    if method in ("temperature", "temperature_shift"):
        if method == "temperature_shift" and extra is not None:
            P, yi = np.vstack([P, extra[0]]), np.concatenate([yi, extra[1]])
        t = fit_temperature(P, yi)
        # with (almost) no errors in the calibration set the log loss keeps falling as T -> 0: report when T sits on the search boundary
        return {"method": method, "T": round(t, 4), "T_at_lower_search_bound": bool(t <= 0.0501), "fn": lambda Q, t=t: apply_temperature(Q, t)}
    if method == "sigmoid":
        prm = fit_sigmoid(P, yi)
        return {"method": method, "params": [(round(a, 3), round(b, 3)) for a, b in prm], "fn": lambda Q, prm=prm: apply_sigmoid(Q, prm)}
    raise ValueError(method)


# ======================================================================================================== decision policies
def answered(p1, mg, cls_idx, t, m, class_t=None):
    thr = np.full(len(p1), t) if not class_t else np.array([class_t.get(CLASSES[i], t) for i in cls_idx])
    return (p1 >= thr) & (mg >= m)


def stats(P):
    return P.max(1), C.margin(P), P.argmax(1)


def choose_policy(groups, cost_wrong, use_margin):
    """Grid search of (threshold, margin) minimising the expected cost. groups: list of (P, correct_or_None, share). Vectorised."""
    Ms = GRID_M if use_margin else np.array([0.0])
    total = np.zeros((len(GRID_T), len(Ms)))
    for P, correct, share in groups:
        if len(P) == 0:
            continue
        p1, mg, _ = stats(P)
        a = (p1[:, None, None] >= GRID_T[None, :, None]) & (mg[:, None, None] >= Ms[None, None, :])
        wrong = a & (~correct[:, None, None] if correct is not None else True)
        total += share * (wrong * cost_wrong + ~a).mean(0)
    best = total.min()
    cand = np.argwhere(total <= best + 1e-12)
    # equal expected cost over a flat range of the grid: take the MIDDLE of that range (neither the loosest nor the strictest edge),
    # and the larger margin among the margins tied at that threshold
    i = int(np.median(cand[:, 0]))
    i = int(min(cand[:, 0], key=lambda v: abs(v - i)))
    j = int(cand[cand[:, 0] == i][:, 1].max())
    return float(GRID_T[i]), float(Ms[j]), float(best)


def choose_class_thresholds(groups_by_class, t0, m0, cost_wrong, min_docs=30):
    """Per-class thresholds; only classes with at least `min_docs` calibration documents get their own."""
    out = {}
    for c, (counts, grp) in groups_by_class.items():
        if counts < min_docs:
            continue
        best = (1e18, t0)
        for t in GRID_T:
            cst = 0.0
            for P, correct, share in grp:
                if len(P) == 0:
                    continue
                p1, mg, ci = stats(P)
                thr = np.where(ci == CLASSES.index(c), t, t0)
                a = (p1 >= thr) & (mg >= m0)
                wrong = a & (~correct if correct is not None else True)
                cst += share * float((wrong * cost_wrong + ~a).mean())
            if cst < best[0] - 1e-12:
                best = (cst, float(t))
        out[c] = best[1]
    return out


def coverage_floor_threshold(P, correct, floor=0.95):
    p = P.max(1)[correct]
    return float(np.round(np.quantile(p, 1 - floor), 2)) if len(p) else 0.0


# ======================================================================================================== predictions
def oof(learner, folds, variant=None):
    ks = sorted(set(folds))
    def job(k):
        tr, te = np.where(folds != k)[0], np.where(folds == k)[0]
        return te, learner.predict_idx(tr, te, variant)
    out = np.zeros((len(folds), len(CLASSES)))
    for te, p in Parallel(n_jobs=5)(delayed(job)(k) for k in ks):
        out[te] = p
    return out


def loco(learner, y, folds):
    def job(c, k):
        tr, te = np.where((folds != k) & (y != c))[0], np.where((folds == k) & (y == c))[0]
        return c, te, (learner.predict_idx(tr, te) if len(te) and len(tr) else None)
    acc = {c: ([], []) for c in CLASSES}
    for c, te, p in Parallel(n_jobs=5)(delayed(job)(c, k) for c in CLASSES for k in sorted(set(folds))):
        if p is not None:
            acc[c][0].append(te); acc[c][1].append(p)
    idx = np.concatenate([np.concatenate(acc[c][0]) for c in CLASSES if acc[c][0]]).astype(int)
    P = np.vstack([np.vstack(acc[c][1]) for c in CLASSES if acc[c][1]])
    cls = np.array([c for c in CLASSES if acc[c][0] for _ in np.concatenate(acc[c][0])])
    return idx, P, cls


def auroc(pos, neg):
    """P(a known document scores higher than an unknown one); ties count 1/2."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return None
    # average ranks for ties
    allv = np.concatenate([pos, neg])
    order = np.argsort(allv, kind="mergesort"); sv = allv[order]; r = np.empty(len(allv))
    i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        r[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


# ======================================================================================================== experiment
def evaluate_fold_policies(D, cal_mask, ev_mask, ucal, uev, cfg):
    """One repeat: fit calibrators and policies on the calibration companies, measure on the others. D holds the predictions of one model."""
    yi, y = D["yi"], D["y"]
    rows = {}
    for cal_name in CALIBRATIONS:
        extra = (np.vstack([D["Pv"][v][cal_mask] for v in D["Pv"]]), np.tile(yi[cal_mask], len(D["Pv"])))
        cal = make_calibrator(cal_name, D["Pk"][cal_mask], yi[cal_mask], extra)
        fn = cal["fn"]
        Kc, Ke = fn(D["Pk"][cal_mask]), fn(D["Pk"][ev_mask])
        corr_c = Kc.argmax(1) == yi[cal_mask]
        corr_e = Ke.argmax(1) == yi[ev_mask]
        Vc = {v: fn(D["Pv"][v][cal_mask]) for v in D["Pv"]}; Ve = {v: fn(D["Pv"][v][ev_mask]) for v in D["Pv"]}
        Uc, Ue = fn(D["unk_P"][ucal]), fn(D["unk_P"][uev])
        share_k = 1.0 - cfg.unknown_share - cfg.variant_share
        gc = [(Kc, corr_c, share_k), (np.vstack(list(Vc.values())), np.concatenate([Vc[v].argmax(1) == yi[cal_mask] for v in Vc]), cfg.variant_share),
              (Uc, None, cfg.unknown_share)]
        chosen = {}
        if cal_name == "none":
            chosen["A0_fixed_0.26_raw"] = (ACTIVE_THRESHOLD, 0.0, None)
            chosen["A_raw_95pct_correct_floor"] = (coverage_floor_threshold(Kc, corr_c), 0.0, None)
        if True:                                         # cost-chosen policies are also evaluated on RAW scores (isolates policy from calibration)
            tB, _, _ = choose_policy(gc, cfg.cost_wrong, use_margin=False)
            tC, mC, _ = choose_policy(gc, cfg.cost_wrong, use_margin=True)
            chosen["B_threshold"] = (tB, 0.0, None)
            chosen["C_threshold_and_margin"] = (tC, mC, None)
            by_class = {}
            pred_c = Kc.argmax(1)
            for c in CLASSES:
                n_c = int((pred_c == CLASSES.index(c)).sum())
                by_class[c] = (n_c, gc)
            chosen["E_class_specific"] = (tC, mC, choose_class_thresholds(by_class, tC, mC, cfg.cost_wrong))
        for pol, (t, m, ct) in chosen.items():
            p1, mg, ci = stats(Ke)
            a = answered(p1, mg, ci, t, m, ct)
            yk = y[ev_mask]
            ok, wrong = a & corr_e, a & ~corr_e
            inv = yk == "invoice"
            va = [(float(answered(*stats(Ve[v]), t, m, ct).mean()),
                   float((answered(*stats(Ve[v]), t, m, ct) & (Ve[v].argmax(1) != yi[ev_mask])).mean())) for v in Ve]
            ua = answered(*stats(Ue), t, m, ct)
            ll = C.probability_metrics(Ke, yi[ev_mask], CLASSES)
            Vall = np.vstack([Ve[v] for v in Ve]); yv = np.tile(yi[ev_mask], len(Ve))
            llv = C.probability_metrics(Vall, yv, CLASSES)
            key = f"{cal_name}|{pol}"
            rows[key] = {"calibration": cal_name, "policy": pol, "threshold": t, "margin": m,
                         "coverage": float(a.mean()), "correct_answered": float(ok.mean()), "wrong_answered": float(wrong.mean()),
                         "unresolved": float((~a).mean()), "selective_risk": (float(wrong.sum() / a.sum()) if a.sum() else 0.0),
                         "invoice_recall": float(ok[inv].sum() / inv.sum()) if inv.any() else None,
                         "per_class_acceptance": {c: float(a[yk == c].mean()) for c in CLASSES if (yk == c).any()},
                         "min_class_acceptance": min(float(a[yk == c].mean()) for c in CLASSES if (yk == c).any()),
                         "perturbed_coverage": float(np.mean([x[0] for x in va])), "perturbed_wrong_answered": float(np.mean([x[1] for x in va])),
                         "unknown_accepted": float(ua.mean()),
                         "ece": ll["ece_10_equal_width_bins"], "log_loss": ll["log_loss"], "brier": ll["brier"], "mean_top1_confidence": ll["mean_top1_confidence"],
                         "ece_perturbed": llv["ece_10_equal_width_bins"], "log_loss_perturbed": llv["log_loss"], "top1_accuracy_perturbed": llv["accuracy_argmax"],
                         "mean_top1_confidence_perturbed": llv["mean_top1_confidence"]}
    return rows


def aggregate(rep_rows):
    keys = rep_rows[0].keys()
    out = {}
    for k in keys:
        base = rep_rows[0][k]
        row = {"calibration": base["calibration"], "policy": base["policy"]}
        for m in base:
            if m in ("calibration", "policy"):
                continue
            if m == "per_class_acceptance":
                row[m] = {c: round(float(np.mean([r[k][m][c] for r in rep_rows if c in r[k][m]])), 4) for c in base[m]}
            elif base[m] is None:
                row[m] = None
            else:
                vals = [r[k][m] for r in rep_rows if r[k][m] is not None]
                row[m] = [round(float(np.mean(vals)), 4), round(float(np.std(vals)), 4)]
        out[k] = row
    return out


def calibration_tables(D, cfg):
    """Nested calibration metrics for each method (fit on half the companies, measured on the other half)."""
    comps = np.array(sorted(set(D["comp"])))
    rng = np.random.default_rng(0)
    rows = {m: [] for m in CALIBRATIONS}
    for r in range(cfg.repeats):
        half = set(rng.choice(comps, len(comps) // 2, replace=False))
        cal = np.array([c in half for c in D["comp"]]); ev = ~cal
        for m in CALIBRATIONS:
            extra = (np.vstack([D["Pv"][v][cal] for v in D["Pv"]]), np.tile(D["yi"][cal], len(D["Pv"])))
            c = make_calibrator(m, D["Pk"][cal], D["yi"][cal], extra)
            pm = C.probability_metrics(c["fn"](D["Pk"][ev]), D["yi"][ev], CLASSES); pm.pop("reliability_table")
            pv = C.probability_metrics(c["fn"](np.vstack([D["Pv"][v][ev] for v in D["Pv"]])), np.tile(D["yi"][ev], len(D["Pv"])), CLASSES); pv.pop("reliability_table")
            pm.update({"perturbed_" + k: pv[k] for k in ("log_loss", "ece_10_equal_width_bins", "mean_top1_confidence", "accuracy_argmax")})
            pm["T"] = c.get("T")
            rows[m].append(pm)
    keys = ("log_loss", "brier", "ece_10_equal_width_bins", "mean_top1_confidence", "accuracy_argmax", "perturbed_log_loss", "perturbed_ece_10_equal_width_bins",
            "perturbed_mean_top1_confidence", "perturbed_accuracy_argmax")
    out = {m: {k: [round(float(np.mean([x[k] for x in v])), 4), round(float(np.std([x[k] for x in v])), 4)] for k in keys} for m, v in rows.items()}
    for m, v in rows.items():
        if v[0]["T"] is not None:
            out[m]["T_mean"] = round(float(np.mean([x["T"] for x in v])), 4)
    return out


def summarize_predictions(P, y, label=""):
    """No-abstention view: argmax accuracy, margin, per-class confidence quantiles."""
    p1, mg = P.max(1), C.margin(P)
    ok = np.array(CLASSES)[P.argmax(1)] == y
    return {"argmax_accuracy": round(float(ok.mean()), 4), "mean_top1": round(float(p1.mean()), 4), "median_margin": round(float(np.median(mg)), 4),
            "per_class_top1_quantiles_10_50_90": {c: [round(float(q), 3) for q in np.quantile(p1[y == c], [0.1, 0.5, 0.9])] for c in CLASSES if (y == c).any()},
            "per_class_argmax_recall": {c: round(float(ok[y == c].mean()), 4) for c in CLASSES if (y == c).any()}}


def frozen_policy(D, cal_name, pol, cfg):
    """Calibrator and policy fitted on ALL development companies (to be applied to reference data only)."""
    cal = make_calibrator(cal_name, D["Pk"], D["yi"], (np.vstack(list(D["Pv"].values())), np.tile(D["yi"], len(D["Pv"]))))
    fn = cal["fn"]
    K = fn(D["Pk"]); corr = K.argmax(1) == D["yi"]
    V = {v: fn(D["Pv"][v]) for v in D["Pv"]}
    share_k = 1.0 - cfg.unknown_share - cfg.variant_share
    g = [(K, corr, share_k), (np.vstack(list(V.values())), np.concatenate([V[v].argmax(1) == D["yi"] for v in V]), cfg.variant_share),
         (fn(D["unk_P"]), None, cfg.unknown_share)]
    if pol == "A0_fixed_0.26_raw":
        t, m = ACTIVE_THRESHOLD, 0.0
    elif pol == "A_raw_95pct_correct_floor":
        t, m = coverage_floor_threshold(K, corr), 0.0
    elif pol == "B_threshold":
        t, m, _ = choose_policy(g, cfg.cost_wrong, False)
    else:
        t, m, _ = choose_policy(g, cfg.cost_wrong, True)
    return {"calibrator": cal, "threshold": t, "margin": m}


def decide(Q, t, m):
    p1, mg, ci = stats(Q)
    return answered(p1, mg, ci, t, m), ci, p1, mg


def reference_eval(Q, truth, fr):
    """Counts for reference data: Q are RAW probabilities of the model; the frozen calibrator and policy are applied."""
    K = fr["calibrator"]["fn"](Q)
    a, ci, p1, mg = decide(K, fr["threshold"], fr["margin"])
    pred = np.array(CLASSES)[ci]
    out = {"documents": len(a), "answered": int(a.sum()), "unresolved": int((~a).sum())}
    if truth is not None and all(t in CLASSES for t in truth):
        t = np.array(truth)
        out.update(correct_answered=int((a & (pred == t)).sum()), wrong_answered=int((a & (pred != t)).sum()), argmax_correct=int((pred == t).sum()),
                   invoice_documents=int((t == "invoice").sum()), invoice_correct_answered=int((a & (pred == t) & (t == "invoice")).sum()),
                   per_class_answered={c: [int((a & (t == c)).sum()), int((t == c).sum())] for c in CLASSES if (t == c).any()})
    return out, a, pred, p1, mg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--repeats", type=int, default=30)
    ap.add_argument("--cost-wrong", type=float, default=10.0)
    ap.add_argument("--unknown-share", type=float, default=0.10)
    ap.add_argument("--variant-share", type=float, default=0.10)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    t_start = time.time()

    docs, info = F.build_pool(variants=True)                 # train + validation ONLY (the test split is never loaded here)
    assert all(d["split"] in ("train", "validation") for d in docs)
    folds = F.company_folds(docs, 5)
    y = np.array([d["type"] for d in docs]); yi = np.array([CLASSES.index(t) for t in y]); comp = np.array([d["company"] for d in docs])

    # reference data (never used to fit or choose anything)
    test_docs, _ = C.load_cached_docs(("test",))
    hist = C.historical_test_ids()
    test_docs = [d for d in test_docs if d["document_id"] in hist]
    test_truth = [d["type"] for d in test_docs]
    import unknown_docs as UD
    unk = UD.build()

    result = {"experiment": "milestone6", "created": time.strftime("%Y-%m-%dT%H:%M:%S"), "dataset_version": info["dataset_version"],
              "folds_fingerprint": F.folds_fingerprint(docs, folds), "pool": {"documents": len(docs), "companies": int(len(set(comp))), "per_class": info["per_class"]},
              "assumptions": {"cost_wrong": args.cost_wrong, "cost_abstain": 1.0, "unknown_share": args.unknown_share, "variant_share": args.variant_share,
                              "repeats": args.repeats, "active_threshold": ACTIVE_THRESHOLD},
              "reference_sets": {"historical_test_documents": len(test_docs), "author_written_unknown_documents": len(unk)}, "models": {}}
    D_all = {}
    for label, cname in MODELS.items():
        if label not in args.models.split(","):
            continue
        t0 = time.time()
        learner = L.PipelineLearner(cname, docs)
        D = {"y": y, "yi": yi, "comp": comp, "Pk": oof(learner, folds), "Pv": {v: oof(learner, folds, v) for v in F.VARIANTS}}
        D["unk_idx"], D["unk_P"], D["unk_cls"] = loco(learner, y, folds)
        pred_s = time.time() - t0
        D_all[label] = D
        rng = np.random.default_rng(1)
        comps = np.array(sorted(set(comp)))
        unk_comp = comp[D["unk_idx"]]
        reps = []
        for r in range(args.repeats):
            half = set(rng.choice(comps, len(comps) // 2, replace=False))
            cal = np.array([c in half for c in comp]); ev = ~cal
            ucal = np.array([c in half for c in unk_comp]); uev = ~ucal
            reps.append(evaluate_fold_policies(D, cal, ev, ucal, uev, args))
        m = {"learner": cname, "prediction_seconds": round(pred_s, 1), "no_abstention": summarize_predictions(D["Pk"], y),
             "calibration_nested": calibration_tables(D, args), "policies_nested": aggregate(reps)}
        # open-set separability of the raw and calibrated scores (known OOF documents versus leave-one-class-out unknowns)
        sep = {}
        for cal_name in CALIBRATIONS:
            cal = make_calibrator(cal_name, D["Pk"], yi, (np.vstack(list(D["Pv"].values())), np.tile(yi, len(D["Pv"]))))
            K, U = cal["fn"](D["Pk"]), cal["fn"](D["unk_P"])
            sep[cal_name] = {"top1_probability": round(auroc(K.max(1), U.max(1)), 4), "margin": round(auroc(C.margin(K), C.margin(U)), 4)}
        m["open_set_auroc_known_vs_unknown"] = sep
        m["open_set_auroc_by_left_out_class_raw_top1"] = {c: round(auroc(D["Pk"][yi != CLASSES.index(c)].max(1), D["unk_P"][D["unk_cls"] == c].max(1)), 3) for c in CLASSES if (D["unk_cls"] == c).any()}
        # reliability tables (all companies, in-sample calibrator: descriptive only)
        m["reliability_all_companies"] = {cal_name: C.probability_metrics(make_calibrator(cal_name, D["Pk"], yi, (np.vstack(list(D["Pv"].values())), np.tile(yi, len(D["Pv"]))))["fn"](D["Pk"]), yi, CLASSES)["reliability_table"] for cal_name in CALIBRATIONS}
        # frozen policies -> reference data
        learner.fit_full()
        t1 = time.time()
        Pt = learner.predict_readings([d["reading"] for d in test_docs])
        t_inf = (time.time() - t1) / len(test_docs) * 1000
        Pu = learner.predict_readings([u["reading"] for u in unk])
        m["inference_ms_per_document"] = round(t_inf, 2)
        refs = {}
        for cal_name in CALIBRATIONS:
            for pol in (("A0_fixed_0.26_raw", "A_raw_95pct_correct_floor") if cal_name == "none" else ()) + ("B_threshold", "C_threshold_and_margin"):
                fr = frozen_policy(D, cal_name, pol, args)
                rt, a_t, pred_t, p1_t, mg_t = reference_eval(Pt, test_truth, fr)
                ru, a_u, pred_u, p1_u, mg_u = reference_eval(Pu, None, fr)
                groups = {}
                for g in ("trade_unknown", "non_trade"):
                    sel = np.array([u["group"] == g for u in unk])
                    groups[g] = {"documents": int(sel.sum()), "accepted_as_a_known_type": int(a_u[sel].sum()), "rejected": int((~a_u[sel]).sum())}
                by_type = {}
                for u, acc, pr, p in zip(unk, a_u, pred_u, p1_u):
                    d = by_type.setdefault(u["type"], {"group": u["group"], "documents": 0, "accepted": 0, "forced_into": {}, "max_raw_top1": 0.0})
                    d["documents"] += 1
                    d["max_raw_top1"] = round(max(d["max_raw_top1"], float(Pu[unk.index(u)].max())), 4)
                    if acc:
                        d["accepted"] += 1; d["forced_into"][pr] = d["forced_into"].get(pr, 0) + 1
                refs[f"{cal_name}|{pol}"] = {"calibration": cal_name, "policy": pol, "threshold": fr["threshold"], "margin": fr["margin"],
                                             "calibrator": {k: v for k, v in fr["calibrator"].items() if k != "fn"},
                                             "historical_test_reference": rt, "unknown_documents_independent": groups, "unknown_by_type": by_type}
        m["frozen_policies_reference"] = refs
        m["historical_test_confidence"] = summarize_predictions(Pt, np.array(test_truth))
        result["models"][label] = m
        print(f"{label}: done in {time.time() - t0:.0f}s", flush=True)

    # ---- the ACTIVE bundle: baseline reproduction (reference)
    sys.path.insert(0, str(C.ROOT / "understanding" / "classification" / "ml"))
    import primary_model as P
    bundle = P.load_bundle()
    Pt = bundle["model"].predict_proba(bundle["vectorizer"].transform([d["text"] for d in test_docs]))
    Pt13 = np.zeros((len(test_docs), len(CLASSES)))
    for j, c in enumerate(bundle["model"].classes_):
        Pt13[:, CLASSES.index(str(c))] = Pt[:, j]
    a = Pt13.max(1) >= bundle["min_probability"]
    pred = np.array(CLASSES)[Pt13.argmax(1)]
    tt = np.array(test_truth)
    from sklearn.metrics import precision_recall_fscore_support
    answers = np.where(a, pred, "unresolved")
    pr, rc, f1, _ = precision_recall_fscore_support(tt, answers, labels=CLASSES, average="macro", zero_division=0)
    Pu13 = np.zeros((len(unk), len(CLASSES)))
    pu = bundle["model"].predict_proba(bundle["vectorizer"].transform([FT_text(u["reading"]) for u in unk]))
    for j, c in enumerate(bundle["model"].classes_):
        Pu13[:, CLASSES.index(str(c))] = pu[:, j]
    au = Pu13.max(1) >= bundle["min_probability"]
    yi_t = np.array([CLASSES.index(t) for t in test_truth])
    pm = C.probability_metrics(Pt13, yi_t, CLASSES); pm.pop("reliability_table")
    result["active_bundle_reference"] = {
        "model_version": bundle["version"], "threshold": bundle["min_probability"], "documents": len(test_docs),
        "argmax_accuracy_without_abstention": round(float((pred == tt).mean()), 4),
        "accuracy_counting_unresolved_as_failures": round(float((a & (pred == tt)).mean()), 4), "coverage": round(float(a.mean()), 4),
        "selective_accuracy": round(float((a & (pred == tt)).sum() / a.sum()), 4), "wrong_answered": int((a & (pred != tt)).sum()),
        "unresolved": int((~a).sum()), "unresolved_rate": round(float((~a).mean()), 4),
        "macro_precision_recall_f1_with_unresolved_as_miss": [round(float(pr), 4), round(float(rc), 4), round(float(f1), 4)],
        "per_class_recall_answered_and_correct": {c: round(float((a & (pred == tt))[tt == c].mean()), 4) for c in CLASSES if (tt == c).any()},
        "invoice": {"documents": int((tt == "invoice").sum()), "answered_correct": int((a & (pred == tt))[tt == "invoice"].sum()), "top1_correct": int((pred == tt)[tt == "invoice"].sum())},
        "confidence": summarize_predictions(Pt13, tt), "calibration_metrics": pm,
        "author_written_unknown_documents": {"documents": len(unk), "accepted_as_a_known_type": int(au.sum()), "rejected": int((~au).sum())},
        "note": "reference only: the 250 documents were already examined in earlier work; the unknown fixtures are author-written"}
    # ---- supplement: C versus training-set size. The three C values trained on EXACTLY the 390 documents of the active model (reference only)
    import ml_classifier as MC
    manifest = json.loads((Path(bundle["directory"]) / "training_report.json").read_text(encoding="utf-8"))["training_manifest"]
    tr_fields, tr_y = [], []
    for mm in manifest:
        f = C.DA.CE.CACHE / f"train__{mm['type']}__{mm['offset']}.json"
        if f.exists():
            tr_fields.append(__import__("features").document_fields(json.loads(f.read_text(encoding="utf-8")))); tr_y.append(mm["type"])
    sup = {"training_documents": len(tr_y), "note": "same documents as the active model; evaluated on the historical test documents (reference only; nothing is tuned on them)", "models": {}}
    import features as FT
    test_f = [FT.document_fields(d["reading"]) for d in test_docs]; unk_f = [FT.document_fields(u["reading"]) for u in unk]
    for label, cname in MODELS.items():
        pipe = F.CANDIDATES[cname](); pipe.fit(tr_fields, np.array(tr_y))
        def to13(Q):
            out = np.zeros((Q.shape[0], len(CLASSES)))
            for j, c in enumerate(pipe.classes_):
                out[:, CLASSES.index(str(c))] = Q[:, j]
            return out
        Qt, Qu = to13(pipe.predict_proba(test_f)), to13(pipe.predict_proba(unk_f))
        inv = tt == "invoice"
        sup["models"][label] = {"top1_accuracy": round(float((np.array(CLASSES)[Qt.argmax(1)] == tt).mean()), 4), "mean_top1_confidence": round(float(Qt.max(1).mean()), 4),
                                "invoice_top1_probability_10_50_90": [round(float(q), 3) for q in np.quantile(Qt[inv].max(1), [0.1, 0.5, 0.9])],
                                "share_of_invoices_at_or_above_0.26": round(float((Qt[inv].max(1) >= 0.26).mean()), 3),
                                "share_of_all_documents_at_or_above_0.26": round(float((Qt.max(1) >= 0.26).mean()), 3),
                                "unknown_author_written_top1_max": round(float(Qu.max(1).max()), 3), "unknown_author_written_top1_median": round(float(np.median(Qu.max(1))), 3),
                                "log_loss": C.probability_metrics(Qt, yi_t, CLASSES)["log_loss"], "ece": C.probability_metrics(Qt, yi_t, CLASSES)["ece_10_equal_width_bins"]}
    result["data_size_supplement"] = sup
    result["total_seconds"] = round(time.time() - t_start, 1)
    (OUT / "results.json").write_text(json.dumps(result, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    np.savez_compressed(OUT / "predictions.npz", **{f"{k}__Pk": v["Pk"] for k, v in D_all.items()}, **{f"{k}__unk_P": v["unk_P"] for k, v in D_all.items()})
    F.register("milestone6", {"dataset_version": info["dataset_version"], "summary": "see evaluation/results/classifier_research/milestone6/results.json"})
    print("wrote", OUT / "results.json", flush=True)


def FT_text(reading):
    import ml_classifier as M
    return M.reading_text(reading) or ""


if __name__ == "__main__":
    main()
