"""Markdown report for the synthetic OCR evaluation. Every rate is printed with its numerator, denominator and unit."""
from __future__ import annotations

from pathlib import Path

from .metrics import NORMALIZED_WER_OPS


def _pct(v) -> str:
    return "—" if v is None else f"{100 * v:.1f}%"


def _fr(f: dict | None) -> str:
    """'12.3% (45 / 366)' from a {n, of, rate} dict."""
    if not f:
        return "—"
    return f"{_pct(f['rate'])} ({f['n']:,} / {f['of']:,})"


def _ec(e: dict | None) -> str:
    """'2.6% (6,447 / 250,410)' from an {edits, ref_len, rate} dict."""
    if not e:
        return "—"
    return f"{_pct(e['rate'])} ({e['edits']:,} / {e['ref_len']:,})"


def _num(v) -> str:
    return "—" if v is None else f"{v:.4f}".rstrip("0").rstrip(".")


def write_markdown(agg: dict, path: Path, title: str) -> None:
    o = agg["overall"]
    t = o.get("text", {})
    c = o.get("counts", {})
    det = o.get("detection")
    warn = o.get("warning", {})
    fld = o.get("fields")
    L = [f"# {title}", "",
         "> **Synthetic-data evaluation.** Every number below comes from documents generated for this evaluation "
         "(ReportLab layouts, rendered at 150 DPI, damaged on purpose). The ground truth is exact by construction. "
         "No real scanned or photographed trade document was evaluated, so **none of these figures is a real-world "
         "accuracy figure.** The test split is held out from tuning, not a real-world validation set.", "",
         "Metric definitions, matching rules and the changes from the previous report: `docs/EVALUATION_METRICS.md`.", "",
         f"Documents: {agg['config']['documents']} · pages: {agg['page_status']['pages']} "
         f"({agg['page_status'].get('pages_regular_documents', '—')} in regular documents, "
         f"{agg['page_status'].get('pages_seeded_cases', '—')} in seeded cases) · text pages scored (regular documents): "
         f"{o['pages']} · all responses valid with the project validator: **{agg['all_responses_valid']}** · "
         f"validator warnings: {', '.join(agg['validator_warnings']) or 'none'}", ""]

    # ------------------------------------------------------------ 1. dataset
    L += ["## 1. Samples", "",
          "Unit: one generated document per type × layout family × seed, damaged once per condition. "
          "Items are printed strings; occluded / cut items are scored separately, never dropped.", "",
          "| Condition | Documents | Pages | Text pages | Items scored | Items occluded or cut | OCR blocks |",
          "|---|---|---|---|---|---|---|"]
    for cond, v in agg["by_condition"].items():
        sm, cc = agg.get("samples", {}).get(cond, {}), v.get("counts", {})
        L.append(f"| {cond} | {sm.get('documents', '—')} | {sm.get('pages', '—')} | {sm.get('text_pages', '—')} | "
                 f"{cc.get('items', '—'):,} | {cc.get('special_items', '—'):,} | {cc.get('blocks', '—'):,} |")

    # ------------------------------------------------------------ 2. text
    L += ["", "## 2. Text recognition", "",
          "| Metric | Unit | Value (numerator / denominator) |", "|---|---|---|",
          f"| Line CER, whitespace collapsed (**primary**) | characters | {_ec(t.get('chars_collapse'))} |",
          f"| Line CER, whitespace removed | characters | {_ec(t.get('chars_nospace'))} |",
          f"| Line CER, legacy definition (previous reports; inconsistent: the denominator leaves out the spaces "
          f"between strings that the numerator can count) | characters | {_ec(o.get('line_cer_counts'))} |",
          f"| Reading-order CER (whole page) | characters | {_ec(t.get('order_chars'))} |",
          f"| Reading-order WER, raw (backward compatible) | words | {_ec(t.get('order_words_raw'))} |",
          f"| Reading-order WER, normalized | words | {_ec(t.get('order_words_normalized'))} |",
          f"| Blocks read exactly right | blocks | {_pct(o['block_exact'])} ({c.get('exact_blocks', 0):,} / "
          f"{c.get('scored_blocks', 0):,}) |",
          f"| Printed strings attributed to a returned line (center rule) | items | {_pct(o['text_coverage'])} "
          f"({c.get('items_covered', 0):,} / {c.get('items', 0):,}) |",
          f"| Lines with no printed text under them | blocks | {o['spurious_blocks']:,} |", "",
          "Normalized WER applies exactly these operations to both texts, and nothing else:", ""]
    L += [f"{i}. {op}" for i, op in enumerate(NORMALIZED_WER_OPS, 1)]
    L += ["", "Digits, decimal and thousands separators, currency codes and symbols, case and spaces inside a value are "
          "never normalized: `608,422.56` vs `608, 422.56` and `GB09` vs `GBO9` stay errors.", "",
          "| Condition | Line CER (collapsed) | WER raw | WER normalized | Exact blocks |", "|---|---|---|---|---|"]
    for cond, v in agg["by_condition"].items():
        tv, cc = v.get("text", {}), v.get("counts", {})
        L.append(f"| {cond} | {_ec(tv.get('chars_collapse'))} | {_ec(tv.get('order_words_raw'))} | "
                 f"{_ec(tv.get('order_words_normalized'))} | {_pct(v['block_exact'])} "
                 f"({cc.get('exact_blocks', 0):,} / {cc.get('scored_blocks', 0):,}) |")

    # ------------------------------------------------------------ 3. boxes
    if det:
        ug, up, iu = det["unmatched_gt"], det["unmatched_pred"], det["iou_matched"]
        L += ["", "## 3. Bounding-box detection", "",
              f"Unit: boxes. Ground truth = printed strings (not occluded or cut); prediction = OCR line block with a "
              f"bbox. One-to-one greedy matching by descending IoU, threshold IoU ≥ {det['iou_threshold']}. "
              f"A block that covers ≥ {int(det['cover_threshold'] * 100)}% of the area of two or more strings is a "
              "merged block; it is reported, not excluded.", "",
              "| Metric | Value |", "|---|---|",
              f"| Precision (matched blocks / blocks) | {_fr(det['precision'])} |",
              f"| Recall (matched strings / strings) | {_fr(det['recall'])} |",
              f"| F1 | {_num(det['f1'])} |",
              f"| IoU of matched pairs: mean / median / p10 / min | {_num(iu.get('mean'))} / {_num(iu.get('median'))} / "
              f"{_num(iu.get('p10'))} / {_num(iu.get('min'))} (n = {iu['n']:,}) |",
              f"| Strings covered ≥ 50% by some block | {_fr(det['gt_coverage'])} |",
              f"| Unmatched strings: inside a merged block / partly overlapped / missed | {ug['in_merged_block']:,} / "
              f"{ug['partial']:,} / {ug['missed']:,} (total {det['fn']:,}) |",
              f"| Unmatched blocks: merged / duplicate / partial / spurious | {up['merged']:,} / {up['duplicate']:,} / "
              f"{up['partial']:,} / {up['spurious']:,} (total {det['fp']:,}) |",
              f"| Merged blocks · strings inside them | {det['merged_blocks']:,} · {det['items_in_merged_blocks']:,} |",
              f"| Blocks ignored (over occluded / cut strings only) · blocks without a bbox | {det['ignored_pred']:,} · "
              f"{det['pred_without_box']:,} |",
              f"| Legacy 'IoU ≥ 0.5' figure (single-string blocks only — **not** detection accuracy) | "
              f"{_fr(o.get('box_iou50_counts'))} |", "",
              "| Condition | Precision | Recall | F1 | Merged blocks |", "|---|---|---|---|---|"]
        for cond, v in agg["by_condition"].items():
            d = v.get("detection")
            if d:
                L.append(f"| {cond} | {_fr(d['precision'])} | {_fr(d['recall'])} | {_num(d['f1'])} | {d['merged_blocks']:,} |")

    # ------------------------------------------------------------ 4. warnings
    if warn:
        b, bs = warn["block"], warn["block_with_spurious"]
        L += ["", "## 4. Warning (`low_confidence`) detection", "",
              "Positive class = the output is wrong. TP = wrong and flagged, FP = right and flagged, FN = wrong and not "
              "flagged, TN = right and not flagged. A block is right only if its text equals the printed text exactly "
              "(whitespace collapsed).", "",
              "| Unit | TP | FP | FN | TN | Precision | Recall | F1 | False-negative rate |", "|---|---|---|---|---|---|---|---|---|",
              f"| Blocks over printed text | {b['tp']:,} | {b['fp']:,} | {b['fn']:,} | {b['tn']:,} | {_fr(b['precision'])} | "
              f"{_fr(b['recall'])} | {_num(b['f1'])} | {_fr(b['fnr'])} |",
              f"| … plus blocks with no printed text under them (counted as wrong) | {bs['tp']:,} | {bs['fp']:,} | "
              f"{bs['fn']:,} | {bs['tn']:,} | {_fr(bs['precision'])} | {_fr(bs['recall'])} | {_num(bs['f1'])} | {_fr(bs['fnr'])} |"]
        if fld:
            cw = fld["critical"]["warn"]
            L.append(f"| Critical field values (see section 5) | {cw['tp']:,} | {cw['fp']:,} | {cw['fn']:,} | {cw['tn']:,} | "
                     f"{_fr(cw['precision'])} | {_fr(cw['recall'])} | {_num(cw['f1'])} | {_fr(cw['fnr'])} |")
        L += ["", "Per condition. Two different units, kept apart: the **page flag** is the page-level flag the damage "
              "should raise (unit: pages); the **block warning recall** is the share of wrong blocks that carry "
              "`low_confidence` (unit: wrong blocks).", "",
              "| Condition | Expected page flag | Page flag set (pages) | Block warning recall (wrong blocks) | "
              "Block warning precision (flagged blocks) |", "|---|---|---|---|---|"]
        for cond, v in agg["by_condition"].items():
            e = agg.get("expected_flag_counts", {}).get(cond)
            bw = (v.get("warning") or {}).get("block", {})
            L.append(f"| {cond} | {e['flag'] if e else '—'} | {_fr(e) if e else '—'} | {_fr(bw.get('recall'))} | "
                     f"{_fr(bw.get('precision'))} |")

    # ------------------------------------------------------------ 5. fields
    if fld:
        L += ["", "## 5. Field-level transcription (critical values)", "",
              "Unit: printed field values from the generator truth (regular documents). Under handoff 0.1 the OCR "
              "returns lines, not fields, so this measures whether each printed value was **transcribed exactly** in "
              "the line covering it — not field extraction (that is the NLP stage). A value is correct only if it is "
              "identical; a missing or hidden value stays in the denominator.", "",
              "- *Exact match* = correct / all reference values. *Visible* excludes values under a stamp or cut by the "
              "edge. *Precision* = correct / values that have a covering line. *Recall* = correct / all values.", "",
              "| Category | Values | Correct | Incorrect (space-only) | Missing | Not visible | Exact match | "
              "Exact match, visible | Precision | Recall | F1 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        rows = [("**critical (all five)**", fld["critical"]), *[(k, v) for k, v in fld["by_category"].items()],
                ("all fields", fld["all"])]
        for name, v in rows:
            L.append(f"| {name} | {v['n']:,} | {v['correct']:,} | {v['incorrect']:,} ({v['whitespace_only']:,}) | "
                     f"{v['missing']:,} | {v['not_visible']:,} | {_fr(v['exact_match'])} | {_fr(v['exact_match_visible'])} | "
                     f"{_fr(v['precision'])} | {_fr(v['recall'])} | {_num(v['f1'])} |")
        L += ["", "| Critical field | Category | Values | Exact match | Incorrect | Missing | Not visible | "
              "Wrong and not flagged (FN) |", "|---|---|---|---|---|---|---|---|"]
        for name, v in fld["by_field"].items():
            if v["category"] in fld["critical_categories"]:
                L.append(f"| {name} | {v['category']} | {v['n']:,} | {_fr(v['exact_match'])} | {v['incorrect']:,} | "
                         f"{v['missing']:,} | {v['not_visible']:,} | {v['warn']['fn']:,} |")
        ce = agg.get("critical_field_errors")
        if ce:
            L += ["", f"**Critical values transcribed wrongly without a `low_confidence` warning: "
                      f"{ce['incorrect_unflagged']:,} of {ce['incorrect']:,} wrong values** "
                      f"({ce['incorrect_unflagged_not_whitespace_only']:,} of them differ by more than spaces). "
                      f"Missing critical values: {ce['missing']:,}.", "",
                  "Unflagged by condition: " + ", ".join(f"{k} {v}" for k, v in ce["unflagged_by_condition"].items()), "",
                  "| Condition | Field | Printed | OCR | Space-only |", "|---|---|---|---|---|"]
            for r in ce["unflagged_examples"][:25]:
                L.append(f"| {r['condition']} | {r['name']} | `{r['ref']}` | `{r['got']}` | "
                         f"{'yes' if r['whitespace_only'] else 'no'} |")
        L += ["", f"Field values that could not be mapped to a printed string: {agg.get('fields_unmapped', 0)}. "
              "Dates: the only date recorded as a field in the ground truth is `shipped_on_board_date` (bills of "
              "lading); the document date line is printed but not labelled as a field, so it is not scored here."]

    # ------------------------------------------------------------ 6. pages
    ps = agg["page_status"]
    L += ["", "## 6. Page status", "",
          f"Unit: pages (all documents, including the seeded status cases). Correct: {ps['correct']:,} of {ps['pages']:,}.", ""]
    if "confusion" in ps:
        st = list(ps["confusion"])
        L += ["| Expected \\ returned | " + " | ".join(st) + " | Recall |", "|---" * (len(st) + 2) + "|"]
        for e in st:
            L.append(f"| {e} | " + " | ".join(f"{ps['confusion'][e][g]:,}" for g in st) +
                     f" | {_fr(ps['per_class'][e]['recall'])} |")
        L += ["", "Only 6 pages per split exercise `no_text_found` and `failed` (seeded cases); the rest are expected "
              "`text_found`, so overall status accuracy says little about those two classes."]
    flags = list(next(iter(agg["flag_rates"].values()))) if agg["flag_rates"] else []
    L += ["", "Page flags (unit: pages of each condition; count / pages):", "",
          "| Condition | " + " | ".join(flags) + " |", "|---" * (len(flags) + 1) + "|"]
    for cond in agg["flag_rates"]:
        fc = agg.get("flag_counts", {}).get(cond)
        if fc:
            L.append(f"| {cond} | " + " | ".join(f"{fc[f]} / {fc['pages']}" for f in flags) + " |")

    # ------------------------------------------------------------ 7. performance
    tm = agg.get("timing")
    L += ["", "## 7. Performance", ""]
    if tm:
        hw = tm.get("hardware")
        hw_s = (f"{hw['platform']}, {hw['cpu_count']} logical CPUs, processor '{hw['processor']}', Python {hw['python']}"
                if hw else "not recorded for the run that produced these responses (sandbox: 2-core Intel Xeon 2.1 GHz)")
        L += [f"- Unit: {tm['unit']}. **Per-page latency was not measured**; a slow page inside a multi-page "
              "document is averaged with its other pages.",
              f"- Timed section: {tm['timed_section']}",
              f"- Documents: {tm['documents']:,} ({tm['pages']:,} pages). Median {tm['median']} s · p95 (nearest rank) "
              f"{tm['p95_nearest_rank']} s · max {tm['max']} s · page-weighted mean {tm['pages_weighted_mean']} s.",
              f"- Parallelism: {tm['workers']} worker processes, OMP_THREAD_LIMIT={tm['omp_thread_limit']}. "
              f"Render resolution {agg['config']['dpi']} DPI (low_res pages: 100 DPI).",
              f"- Source of the timings: {tm['source']}. Hardware: {hw_s}.",
              f"- Peak memory per worker: {agg.get('peak_rss_mb') if agg.get('peak_rss_mb') is not None else 'not measured'} MB."]
    # ------------------------------------------------------------ 8. limitations
    lk = agg.get("leakage")
    L += ["", "## 8. Dataset limitations and dev/test independence", "",
          "- Synthetic only: 4 document types, 6 layout families, 3 seeds, English, one renderer, fonts bundled with the "
          "project. Real scans (paper texture, handwriting, stamps that are not circles, multi-column tables, "
          "non-Latin text, low-quality phone photos) are not represented.",
          "- Damage is applied one condition at a time; real documents combine them."]
    if lk:
        L += [f"- Split: layout families {lk['layout_families']['dev']} (dev) vs {lk['layout_families']['test']} (test); "
              f"shared families: {lk['families_shared'] or 'none'}. Document types are the same in both splits. "
              f"Unit below: {lk['unit']}; {lk['documents']['dev']} dev and {lk['documents']['test']} test documents.", "",
              "| Category | Test distinct | Also in dev | Test occurrences also in dev | Example |", "|---|---|---|---|---|"]
        for k, v in lk["categories"].items():
            ex = f"`{v['examples'][0]}`" if v["examples"] else "—"
            L.append(f"| {k} | {v['test_distinct']:,} | {v['shared_distinct']:,} | "
                     f"{_pct(v['share_of_test_occurrences'])} ({v['shared_occurrences']:,} / {v['test_occurrences']:,}) | {ex} |")
        L += ["", "Risk: the generator draws party names, addresses, payment terms and goods descriptions from one pool "
              "for both splits, so the test split repeats much of the dev vocabulary. The OCR engine is not trained on "
              "this data, but its thresholds were tuned on dev, and any later component tuned on these strings (or a "
              "language-model step) would look better on test than on new documents.",
              "", "Recommended for a more independent test set (not applied; the dataset was not changed):",
              "1. Separate value pools per split: party names, addresses, payment terms, goods descriptions, SWIFT codes.",
              "2. Separate label vocabularies per split (label wording per layout family is partly shared).",
              "3. Add layout families that only appear in test, plus a different renderer or font set.",
              "4. Most important: a small set of real documents (with consent and redaction) as the only basis for any "
              "real-world claim."]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
