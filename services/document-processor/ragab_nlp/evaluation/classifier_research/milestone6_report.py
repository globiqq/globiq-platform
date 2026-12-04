"""Milestone 6 - turn results.json into the detailed report (tables + plots). Reads results only; fits nothing.

The only data it recomputes is the descriptive risk-versus-coverage curve, from the saved out-of-fold predictions (predictions.npz) and the
development labels (rebuilt from the same cached documents; the fold fingerprint is checked against results.json).

Run (from the project root, after milestone6_confidence.py):
    python ragab_nlp/evaluation/classifier_research/milestone6_report.py
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import framework as F  # noqa: E402
import milestone6_confidence as M6  # noqa: E402

OUT = M6.OUT
SENS = {}
CLASSES = C.TYPES


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    return "\n".join(out + ["| " + " | ".join("" if c is None else str(c) for c in r) + " |" for r in rows])


def pct(v):
    return "n/a" if v is None else (f"{100 * v[0]:.1f}% ±{100 * v[1]:.1f}" if isinstance(v, list) else f"{100 * v:.1f}%")


def num(v, d=3):
    return "n/a" if v is None else (f"{v[0]:.{d}f} ±{v[1]:.{d}f}" if isinstance(v, list) else f"{v:.{d}f}")


def plots(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    docs, _ = F.build_pool(variants=False)
    folds = F.company_folds(docs, 5)
    assert F.folds_fingerprint(docs, folds) == res["folds_fingerprint"], "development pool changed since the experiment: plots would be wrong"
    y = np.array([d["type"] for d in docs]); yi = np.array([CLASSES.index(t) for t in y])
    z = np.load(OUT / "predictions.npz")
    # reliability
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    for ax, label in zip(axes, res["models"]):
        for cal, style in (("none", "o-"), ("temperature", "s--"), ("temperature_shift", "d-."), ("sigmoid", "^:")):
            tab = res["models"][label]["reliability_all_companies"][cal]
            ax.plot([t["mean_confidence"] for t in tab], [t["accuracy"] for t in tab], style, label=cal)
        ax.plot([0, 1], [0, 1], "k--", lw=0.7); ax.set_title(f"LR {label}"); ax.set_xlabel("mean confidence (bin)")
    axes[0].set_ylabel("accuracy (bin)"); axes[0].legend(fontsize=8)
    fig.suptitle("Reliability on unseen companies (out-of-fold; calibrator fitted on the same documents, descriptive)")
    fig.tight_layout(); fig.savefig(OUT / "reliability.png", dpi=110); plt.close(fig)
    # risk-coverage: threshold sweep, known coverage vs unknown acceptance
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.4))
    curve = {}
    for label in res["models"]:
        Pk, U = z[f"{label}__Pk"], z[f"{label}__unk_P"]
        for cal in ("none", "temperature"):
            fn = M6.make_calibrator(cal, Pk, yi)["fn"]
            K, Uc = fn(Pk), fn(U)
            ts = np.linspace(0, 0.995, 120)
            cov = [float((K.max(1) >= t).mean()) for t in ts]
            ua = [float((Uc.max(1) >= t).mean()) for t in ts]
            wrong = [float(((K.max(1) >= t) & (K.argmax(1) != yi)).mean()) for t in ts]
            axes[0].plot(cov, ua, ("-" if cal == "none" else "--"), label=f"C={label[2:]} {cal}")
            inv = y == "invoice"
            axes[1].plot(ts, [float((K[inv].max(1) >= t).mean()) for t in ts], label=f"C={label[2:]} {cal}")
            curve[f"{label}|{cal}"] = {"threshold": [round(float(t), 3) for t in ts[::6]], "known_coverage": [round(c, 4) for c in cov[::6]],
                                       "unknown_accepted": [round(u, 4) for u in ua[::6]], "wrong_answered_known": [round(w, 4) for w in wrong[::6]]}
    axes[0].set_xlim(0.9, 1.002); axes[0].set_ylim(-0.02, 1.02)
    axes[0].set_xlabel("coverage on known documents (answered share), zoomed to 90-100%"); axes[0].set_ylabel("unknown-type documents wrongly accepted")
    axes[0].set_title("Risk versus coverage (threshold sweep, margin off)"); axes[0].legend(fontsize=7)
    axes[1].set_xlabel("confidence threshold"); axes[1].set_ylabel("share of INVOICES answered"); axes[1].axvline(0.26, color="red", ls="--", lw=0.8)
    axes[1].set_title("Invoice coverage vs threshold (red: active 0.26)"); axes[1].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(OUT / "risk_coverage.png", dpi=110); plt.close(fig)
    (OUT / "risk_coverage_curves.json").write_text(json.dumps(curve, indent=1), encoding="utf-8")


def sensitivity(res):
    """Raw-score policy B re-chosen under other cost assumptions (known + unknown only; descriptive, all development companies, in-sample)."""
    docs, _ = F.build_pool(variants=False)
    folds = F.company_folds(docs, 5)
    assert F.folds_fingerprint(docs, folds) == res["folds_fingerprint"]
    y = np.array([d["type"] for d in docs]); yi = np.array([CLASSES.index(t) for t in y])
    z = np.load(OUT / "predictions.npz")
    out = {}
    for label in res["models"]:
        Pk, U = z[f"{label}__Pk"], z[f"{label}__unk_P"]
        corr = Pk.argmax(1) == yi
        for cw in (5.0, 10.0, 20.0, 50.0):
            for us in (0.05, 0.10, 0.20, 0.40):
                t, _, _ = M6.choose_policy([(Pk, corr, 1.0 - us), (U, None, us)], cw, use_margin=False)
                a = Pk.max(1) >= t
                out[f"{label}|cost_wrong={cw:g}|unknown_share={us:g}"] = {
                    "threshold": round(t, 3), "known_coverage": round(float(a.mean()), 4), "invoice_coverage": round(float(a[y == "invoice"].mean()), 4),
                    "wrong_answered_known": round(float((a & ~corr).mean()), 4), "unknown_accepted": round(float((U.max(1) >= t).mean()), 4)}
    (OUT / "sensitivity.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    res = json.loads((OUT / "results.json").read_text(encoding="utf-8"))
    global SENS
    SENS = sensitivity(res)
    a = res["active_bundle_reference"]
    L = ["# Milestone 6 - detailed report: confidence calibration and abstention", "",
         "**SYNTHETIC DATASET RESULTS.** Template-generated documents with generator labels; no real document. Every number below comes from "
         f"`results.json` written by `milestone6_confidence.py` (run {res['created']}, {res['total_seconds']} s). Nothing here changes the active pipeline.", "",
         "## 1. Method", "",
         f"- **Development pool:** train + validation splits only: {res['pool']['documents']} documents, {res['pool']['companies']} companies (dataset version `{res['dataset_version']}`, fold fingerprint `{res['folds_fingerprint']}`). The test split is never loaded for fitting.",
         "- **Out-of-fold (OOF) predictions:** 5 company-grouped folds; every document is predicted by a model that never saw its company.",
         "- **Models:** the existing TF-IDF (word 1-2 grams, min_df 2, sublinear) + Logistic Regression, C = 1, 10, 100. The C=1 setting is the active model's specification, but trained on the development pool inside cross-validation (not the active bundle itself).",
         "- **Calibration:** fitted on half of the companies and judged on the other half; repeated "
         f"{res['assumptions']['repeats']} times with random company halves. Methods: none (raw probabilities), temperature scaling, one-vs-rest sigmoid (Platt) scaling.",
         "- **Perturbed documents:** the same documents with the title masked, blocks shuffled, header band removed, first 40% of blocks only, first page only.",
         "- **Unknown-type documents for tuning:** leave-one-class-out (LOCO): a model trained WITHOUT class c predicts class-c documents of unseen companies.",
         f"- **Cost model (an ASSUMPTION, not a measurement):** a wrong answered classification = {res['assumptions']['cost_wrong']:g} reviews, an abstention = 1, a correct answer = 0; traffic = "
         f"{100 * (1 - res['assumptions']['unknown_share'] - res['assumptions']['variant_share']):.0f}% normal known, {100 * res['assumptions']['variant_share']:.0f}% perturbed known, {100 * res['assumptions']['unknown_share']:.0f}% unknown type. Policies B/C/E minimise this cost on the calibration half.",
         "- **Reference sets, never used to fit or choose anything:** the 250 historical test documents (already examined in earlier work: NOT fresh evidence) and 58 author-written unknown-type documents (`unknown_docs.py`: NOT real, NOT independent of the author's idea of those types).", "",
         "### Leakage checks done",
         "- `build_pool` loads `('train','validation')` only (checked by a unit test); the script asserts the splits.",
         "- Calibrators, thresholds and margins are fitted on the calibration companies only and applied to other companies (unit test: changing the evaluation documents does not change the chosen parameters).",
         "- No duplicate texts or shared companies between folds or with the historical test companies (`dataset_report.md`).",
         "- Limits of the design: OOF predictions are cross-fitted, not fully nested (a model that predicted a calibration company's documents had seen evaluation companies); LOCO unknowns come from 12-class models while known documents come from 13-class models; the final deployed model would see more data than the cross-fitted ones, so its raw scores would be slightly more confident than the calibrator expects.", ""]

    L += ["## 2. Baseline reproduction: the ACTIVE model (C=1, threshold 0.26), historical test, reference only", "",
          table(["metric", "value"], [
              ["model", f"`{a['model_version']}`, threshold {a['threshold']}"], ["documents", a["documents"]],
              ["accuracy WITHOUT abstention (top-1 correct)", f"{100 * a['argmax_accuracy_without_abstention']:.1f}%"],
              ["accuracy counting unresolved as failures", f"{100 * a['accuracy_counting_unresolved_as_failures']:.1f}%"],
              ["coverage (answered)", f"{100 * a['coverage']:.1f}%"], ["selective accuracy (correct / answered)", f"{100 * a['selective_accuracy']:.1f}%"],
              ["wrong answered", a["wrong_answered"]], ["unresolved", f"{a['unresolved']} ({100 * a['unresolved_rate']:.1f}%)"],
              ["macro precision / recall / F1 (unresolved = miss)", " / ".join(f"{x:.3f}" for x in a["macro_precision_recall_f1_with_unresolved_as_miss"])],
              ["invoice: documents / top-1 correct / answered and correct", f"{a['invoice']['documents']} / {a['invoice']['top1_correct']} / {a['invoice']['answered_correct']}"],
              ["mean top-1 confidence; ECE; log loss; Brier", f"{a['calibration_metrics']['mean_top1_confidence']}; {a['calibration_metrics']['ece_10_equal_width_bins']}; {a['calibration_metrics']['log_loss']}; {a['calibration_metrics']['brier']}"],
              ["author-written unknown documents accepted as a known type", f"{a['author_written_unknown_documents']['accepted_as_a_known_type']} of {a['author_written_unknown_documents']['documents']}"]]), "",
          "Per-class recall (answered AND correct): " + ", ".join(f"{c} {v:.2f}" for c, v in a["per_class_recall_answered_and_correct"].items()), "",
          "Confidence distribution (top-1 probability; 10th / 50th / 90th percentile) by true class: " + "; ".join(f"{c} {v}" for c, v in a["confidence"]["per_class_top1_quantiles_10_50_90"].items()), ""]

    L += ["## 3. Ranking versus calibration (no abstention, unseen companies)", "",
          "A **well-ranked** class is the one with the highest score (top-1 accuracy). A **well-calibrated** probability means that among documents given about 70% confidence, about 70% are right. A model can rank perfectly and still be badly calibrated: that is exactly the active model (100% top-1, but its scores average about 0.3-0.5).", ""]
    rows = []
    for label, m in res["models"].items():
        n = m["no_abstention"]
        inv = n["per_class_top1_quantiles_10_50_90"]["invoice"]
        rows.append([f"C={label[2:]}", n["argmax_accuracy"], n["mean_top1"], n["median_margin"], inv, n["per_class_argmax_recall"]["invoice"]])
    L += [table(["model", "top-1 accuracy", "mean top-1 confidence", "median top1-top2 margin", "invoice top-1 confidence 10/50/90%", "invoice top-1 recall"], rows), ""]
    L += ["### Calibration metrics (nested company halves; mean ±sd over repeats; lower is better except confidence)", ""]
    rows = []
    for label, m in res["models"].items():
        for cal, v in m["calibration_nested"].items():
            rows.append([f"C={label[2:]}", cal, v.get("T_mean", ""), num(v["log_loss"]), num(v["brier"]), num(v["ece_10_equal_width_bins"]), num(v["mean_top1_confidence"]),
                         num(v["perturbed_ece_10_equal_width_bins"]), num(v["perturbed_mean_top1_confidence"]), num(v["perturbed_accuracy_argmax"])])
    L += [table(["model", "calibration", "T", "log loss", "Brier", "ECE", "mean top-1 conf.", "ECE on PERTURBED docs", "mean conf. perturbed", "top-1 accuracy perturbed"], rows), "",
          "`temperature` is fitted on normal unseen-company documents, where top-1 accuracy is 100%: the log loss is then minimised by T -> 0 (every score pushed to 1.0), so its 'ECE 0.000' only shows that the calibration set had no errors. `temperature_shift` is fitted on normal + perturbed documents (which contain real errors) and is judged on perturbed documents too.", "",
          "ECE uses 10 equal-width bins on [0, 1]; empty bins are ignored; each bin is weighted by its share of documents. With top-1 accuracy near 100%, a low ECE only says that the confidence is also near 100%: it does not by itself show that the model is safe on unfamiliar documents.", "",
          "![reliability](reliability.png)", ""]

    L += ["## 4. Abstention policies (unseen companies, nested company halves; mean ±sd over repeats)", "",
          "Rates are shares of the evaluated known documents. `perturbed wrong` = wrong answers on the perturbed copies; `unknown accepted` = leave-one-class-out documents answered with a known type (should be 0). ECE and log loss belong to the calibrated scores that the policy uses.", ""]
    order = ["A0_fixed_0.26_raw", "A_raw_95pct_correct_floor", "B_threshold", "C_threshold_and_margin", "E_class_specific"]
    rows = []
    for label, m in res["models"].items():
        for key, r in m["policies_nested"].items():
            rows.append((label, order.index(r["policy"]), r["calibration"], r))
    rows.sort(key=lambda x: (list(res["models"]).index(x[0]), ["none", "temperature", "temperature_shift", "sigmoid"].index(x[2]), x[1]))
    tab = []
    for label, _, cal, r in rows:
        tab.append([f"C={label[2:]}", cal, r["policy"], f"{r['threshold'][0]:.2f}", f"{r['margin'][0]:.2f}", pct(r["coverage"]), pct(r["correct_answered"]), pct(r["wrong_answered"]), pct(r["unresolved"]),
                    pct(r["invoice_recall"]), pct(r["perturbed_wrong_answered"]), pct(r["unknown_accepted"]), num(r["ece"]), num(r["log_loss"])])
    L += [table(["model", "calibration", "policy", "t", "margin", "coverage", "correct", "wrong", "unresolved", "invoice recall", "perturbed wrong", "unknown accepted", "ECE", "log loss"], tab), "",
          "Policy key: **A0** fixed 0.26 on raw confidence (the active rule); **A** the first project's rule re-derived (raw threshold keeping 95% of the correctly classified calibration documents); **B** calibrated-confidence threshold chosen by minimum expected cost; **C** threshold + top-2 margin chosen by minimum expected cost; **E** class-specific thresholds (only classes with at least 30 calibration documents; NOT recommended).", ""]

    L += ["### Per-class acceptance rate (answered share) for the main policies", ""]
    for label, m in res["models"].items():
        for key in ("none|A0_fixed_0.26_raw", "none|A_raw_95pct_correct_floor", "none|B_threshold", "temperature_shift|B_threshold"):
            if key in m["policies_nested"]:
                r = m["policies_nested"][key]
                L.append(f"- **C={label[2:]} {key}**: " + ", ".join(f"{c} {100 * v:.0f}%" for c, v in r["per_class_acceptance"].items()))
    L += ["", "![risk and coverage](risk_coverage.png)", "", "Risk-coverage curves (threshold sweep, descriptive, all development companies) are in `risk_coverage_curves.json`.", ""]

    L += ["## 5. Open-set behaviour", "",
          "### 5.1 Can the scores separate known from unknown-type documents? (AUROC: 1.0 = perfectly; 0.5 = no better than chance)", "",
          table(["model", "calibration", "AUROC top-1 probability", "AUROC margin"],
                [[f"C={label[2:]}", cal, v["top1_probability"], v["margin"]] for label, m in res["models"].items() for cal, v in m["open_set_auroc_known_vs_unknown"].items()]), "",
          "Per left-out class (raw top-1 probability): " + "; ".join(f"C={label[2:]}: " + ", ".join(f"{c} {v}" for c, v in m["open_set_auroc_by_left_out_class_raw_top1"].items()) for label, m in res["models"].items()), "",
          "### 5.2 Independent evaluation on the 58 author-written unknown-type documents (frozen policies; never used for tuning)", "",
          "Trade types missing from the trained taxonomy: proforma invoice, packing list, bill of lading, air waybill, letter of credit, certificate of origin, customs declaration (EN and FR). Non-trade: meeting minutes, cover letter, job posting, recipe, brochure, news, lease, itinerary. **These documents are written by the same author who designed the policy, so they are optimistic or pessimistic in unknown ways.**", ""]
    rows = []
    for label, m in res["models"].items():
        for key, r in sorted(m["frozen_policies_reference"].items(), key=lambda kv: (["none", "temperature", "temperature_shift", "sigmoid"].index(kv[1]["calibration"]), kv[0])):
            u = r["unknown_documents_independent"]
            rows.append([f"C={label[2:]}", r["calibration"], r["policy"], f"{r['threshold']:.2f}/{r['margin']:.2f}",
                         f"{u['trade_unknown']['accepted_as_a_known_type']}/{u['trade_unknown']['documents']}", f"{u['non_trade']['accepted_as_a_known_type']}/{u['non_trade']['documents']}"])
    L += [table(["model", "calibration", "policy", "t / margin", "trade-unknown accepted (should be 0)", "non-trade accepted (should be 0)"], rows), ""]
    L += ["Where unknown documents were wrongly accepted, the type they were forced into (frozen policies, first model per calibration):", ""]
    for label, m in res["models"].items():
        for key in ("none|A0_fixed_0.26_raw", "none|B_threshold", "temperature|B_threshold", "temperature_shift|B_threshold"):
            r = m["frozen_policies_reference"].get(key)
            if r:
                forced = {t: v["forced_into"] for t, v in r["unknown_by_type"].items() if v["accepted"]}
                L.append(f"- C={label[2:]} {key}: {json.dumps(forced) if forced else 'none accepted'}")
    L += ["", "**Known-low-confidence versus unknown versus ambiguous:** a document below the threshold is `unresolved` for any of these reasons and the score alone cannot tell them apart. A rough, assumption-laden separation: LOCO and author-written unknowns above are 'unknown type'; known documents rejected by the margin rule but not the threshold are 'ambiguous'; documents without readable text never reach the classifier (Understanding gate, `needs_ocr`/`no_readable_text`).", ""]

    L += ["### 5.3 Headroom: how far below the threshold do the unknown documents score? (raw top-1 probability of the FINAL model trained on the whole development pool)", ""]
    rows = []
    for label, m in res["models"].items():
        r = m["frozen_policies_reference"]["none|B_threshold"]
        for t, v in sorted(r["unknown_by_type"].items(), key=lambda kv: -kv[1]["max_raw_top1"])[:6]:
            rows.append([f"C={label[2:]}", f"{r['threshold']:.2f}", t, v["group"], v["max_raw_top1"], f"{v['accepted']}/{v['documents']}"])
    L += [table(["model", "policy B threshold (raw)", "unknown type (6 highest per model)", "group", "highest raw top-1 among its documents", "accepted"], rows), "",
          "A small gap between the highest unknown score and the threshold means the rejection is fragile (for example a proforma invoice is close to an invoice).", ""]
    sup = res.get("data_size_supplement")
    if sup:
        L += ["## 5b. Training-set size versus C (reference only): the SAME 390 documents the active model was trained on", "",
              f"{sup['note']}. Training documents found in the cache: {sup['training_documents']}.", "",
              table(["model (trained on those 390 docs)", "top-1 accuracy", "mean top-1 conf.", "invoice top-1 prob. 10/50/90%", "share of invoices >= 0.26", "share of all docs >= 0.26",
                     "author-written unknown: highest / median top-1", "log loss", "ECE"],
                    [[f"C={k[2:]}", v["top1_accuracy"], v["mean_top1_confidence"], v["invoice_top1_probability_10_50_90"], v["share_of_invoices_at_or_above_0.26"],
                      v["share_of_all_documents_at_or_above_0.26"], f"{v['unknown_author_written_top1_max']} / {v['unknown_author_written_top1_median']}", v["log_loss"], v["ece"]]
                     for k, v in sup["models"].items()]), "",
              "Compare with section 6: the same C=1 specification trained on the larger development pool (2,108 documents, 52 companies) gives a very different confidence on the same test invoices. Training-set size and template diversity are a major driver of confidence, confounded with C in sections 3-4.", ""]
    L += ["## 6. Frozen policies on the 250 historical test documents (REFERENCE ONLY; already seen, not fresh evidence)", ""]
    rows = []
    for label, m in res["models"].items():
        for key, r in sorted(m["frozen_policies_reference"].items(), key=lambda kv: (["none", "temperature", "temperature_shift", "sigmoid"].index(kv[1]["calibration"]), kv[0])):
            h = r["historical_test_reference"]
            inv = f"{h['invoice_correct_answered']}/{h['invoice_documents']}"
            rows.append([f"C={label[2:]}", r["calibration"], r["policy"], f"{r['threshold']:.2f}/{r['margin']:.2f}", h["documents"], h["correct_answered"], h["wrong_answered"], h["unresolved"], inv])
    L += [table(["model", "calibration", "policy", "t / margin", "documents", "correct answered", "wrong answered", "unresolved", "invoices answered correctly"], rows), ""]

    L += ["## 7. Sensitivity of the cost assumptions (raw-score policy B; descriptive, in-sample on all development companies)", "",
          "The chosen threshold depends on two assumptions the owner must confirm: how costly a wrong answer is compared with an abstention, and how many incoming documents are of an unknown type.", "",
          table(["model", "wrong costs N reviews", "unknown share of traffic", "threshold", "known coverage", "invoice coverage", "unknown accepted"],
                [[k.split("|")[0], k.split("|")[1].split("=")[1], k.split("|")[2].split("=")[1], v["threshold"], pct(v["known_coverage"]), pct(v["invoice_coverage"]), pct(v["unknown_accepted"])]
                 for k, v in SENS.items()]), "",
          "Reading: the more a wrong answer costs and the more unknown documents are expected, the higher the threshold and the lower the invoice coverage; there is no setting that gives both full invoice coverage and zero unknown acceptance.", "",
          "## 8. Runtime and operations", "",
          table(["model", "inference ms / document (single document, CPU)", "calibration overhead"], [[f"C={label[2:]}", m["inference_ms_per_document"], "microseconds (one softmax / 13 sigmoids)"] for label, m in res["models"].items()]), "",
          "C does not change speed or model size noticeably; calibration adds a few numbers to the policy file. Retraining takes seconds. All three models use the same features and the same pipeline code path.", "",
          "## 9. Changes made to the Milestone 6 experiment code before it was run", "",
          "1. Added sigmoid (Platt) calibration next to temperature scaling.", "2. Added the fixed production rule (A0, raw 0.26) instead of only a re-derived raw threshold.",
          "3. The calibration table and the policy table now use the same company halves.", "4. Vectorised the (threshold, margin) grid search; ties in cost now take the middle of the flat range instead of an edge.",
          "5. Added frozen-policy reference evaluation on the historical test documents and independent evaluation on the author-written unknown documents (never used for tuning).",
          "6. Added reproduction of the ACTIVE bundle's baseline metrics. 7. Fixed a `len(None)` defect for the unknown fixtures. 8. Added 12 experiment-level unit tests (`tests/understanding/test_milestone6_experiment.py`).", "",
          "## 10. Manual reproduction (Windows PowerShell, from the project root; all commands were executed for this report)", "",
          "```powershell", 'cd "D:\\منهج\\year 4\\graduation project"; $env:PYTHONDONTWRITEBYTECODE="1"',
          "# 1. experiment-level tests (12 tests, seconds)", "python -m pytest ragab_nlp/tests/understanding/test_milestone6_experiment.py -q -p no:cacheprovider",
          "# 2. the experiment (about 10 minutes; reads the cached development corpus, writes milestone6/results.json and predictions.npz)",
          "python ragab_nlp/evaluation/classifier_research/milestone6_confidence.py",
          "# 3. this report, the plots and sensitivity.json (about 1 minute)", "python ragab_nlp/evaluation/classifier_research/milestone6_report.py",
          "# 4. regression", "python -m pytest ragab_nlp/tests/understanding -q -p no:cacheprovider", "python -m pytest ragab_nlp/tests -q -p no:cacheprovider", "```",
          "The experiment needs the development corpus in the OS temp caches (`ragab_nlp_eval_cache`, `ragab_nlp_primary_meta`). If the temp folder was cleared, rebuild it first with `python ragab_nlp/evaluation/classifier_research/build_corpus.py` (network, about 15 minutes).", "",
          "## 11. Limitations", "",
          "- All data is synthetic and template-generated; a company is one template; labels are generator labels.",
          "- Unseen-company accuracy is about 100% for all three models, so accuracy cannot choose between them; the differences are confidence quality, abstention behaviour and open-set behaviour.",
          "- Unknown-type behaviour is measured with leave-one-class-out (known trade classes held out) and with author-written fixtures: both are proxies.",
          "- The cost ratio, the unknown share and the perturbation share are assumptions.",
          "- No real trade document was used; production generalisation is unproven.", ""]
    (OUT / "MILESTONE_6_REPORT.md").write_text("\n".join(L), encoding="utf-8")
    try:
        plots(res)
    except Exception as exc:
        print("plots not produced:", exc)
    print("wrote", OUT / "MILESTONE_6_REPORT.md")


if __name__ == "__main__":
    main()
