"""One report model, three renderings (terminal, Markdown, HTML).

`build_sections(agg)` turns the aggregate from run.evaluate into a list of sections. Every number comes from `agg`;
anything that cannot be computed is shown as N/A, and the reason is listed in the last section.
"""
from __future__ import annotations

from dataclasses import dataclass, field

NA = "N/A"


@dataclass
class Table:
    headers: list[str]
    rows: list[list[str]]
    align: str = ""  # one char per column: l / r (default: first column left, others right)


@dataclass
class Section:
    title: str
    notes: list[str] = field(default_factory=list)
    kv: list[tuple[str, str, str]] = field(default_factory=list)  # label, value, detail
    tables: list[Table] = field(default_factory=list)


# ---------------------------------------------------------------- formatting


def pct(rate, digits: int = 2) -> str:
    return NA if rate is None else f"{100 * rate:.{digits}f}%"


def frac_s(f: dict | None) -> str:
    return "" if not f or f.get("of") in (None, 0) else f"{f['n']:,} / {f['of']:,}"


def ec_s(e: dict | None) -> str:
    return "" if not e or not e.get("ref_len") else f"{e['edits']:,} / {e['ref_len']:,}"


def num(v, digits: int = 2) -> str:
    return NA if v is None else f"{v:.{digits}f}"


def f1_pct(v) -> str:
    return NA if v is None else f"{100 * v:.2f}%"


def _g(d: dict | None, *path):
    for k in path:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def _prf(det: dict | None) -> str:
    if not det or det.get("precision", {}).get("rate") is None:
        return NA
    return f"{100 * det['precision']['rate']:.1f} / {100 * det['recall']['rate']:.1f} / " \
           f"{NA if det['f1'] is None else f'{100 * det['f1']:.1f}'}"


# ---------------------------------------------------------------- model


def build_sections(agg: dict) -> list[Section]:
    o, ds, rel = agg["overall"], agg["dataset"], agg["reliability"]
    t, det, fld = o.get("text") or {}, o.get("detection"), o.get("fields")
    out: list[Section] = []

    src_note = ("SYNTHETIC documents generated for this evaluation. Ground truth is exact by construction. "
                "These are not real-world accuracy figures." if ds["source"] == "synthetic" else
                "REAL documents. Accuracy is computed only on pages that have ground-truth text.")
    out.append(Section("Dataset", notes=[src_note, ds["split_note"]], kv=[
        ("Dataset", ds["label"], ""),
        ("Documents scored", f"{ds['documents_scored']:,}",
         f"{ds['documents_regular']:,} regular, {ds['documents_seeded_cases']:,} seeded test cases; "
         f"{ds['documents_selected']:,} selected"),
        ("Skipped documents", f"{ds['documents_skipped']:,}",
         "; ".join(f"{s['document_id']}: {s['reason']}" for s in ds["skipped"][:5])),
        ("Pages processed", f"{ds['pages_processed']:,}",
         f"{ds.get('pages_scored', ds['pages_with_text_truth']):,} scored for accuracy (regular documents); "
         f"{ds['pages_unannotated']:,} without ground truth"),
        ("Failed pages", f"{rel['failed']['n']:,}",
         f"{rel['failed_expected']:,} expected (seeded corrupt files), {rel['failed_unexpected']:,} unexpected"),
        ("Document types", f"{len(ds['doc_types']):,}", ", ".join(ds["doc_types"])),
    ]))

    cf = _g(fld, "critical")
    out.append(Section("Overall OCR metrics", notes=[
        "Unit and denominator are shown for every rate. Definitions: docs/EVALUATION_METRICS.md, section 9."],
        tables=[Table(["metric", "value", "numerator / denominator", "unit"], [
            ["CER (line, whitespace collapsed)", pct(_g(t, "chars_collapse", "rate")), ec_s(t.get("chars_collapse")), "characters"],
            ["Character accuracy", pct(_g(o, "character_accuracy", "rate")), frac_s(o.get("character_accuracy")), "characters"],
            ["WER (raw)", pct(_g(t, "order_words_raw", "rate")), ec_s(t.get("order_words_raw")), "words"],
            ["WER (normalized)", pct(_g(t, "order_words_normalized", "rate")), ec_s(t.get("order_words_normalized")), "words"],
            ["Exact line accuracy", pct(o.get("block_exact")),
             frac_s({"n": _g(o, "counts", "exact_blocks"), "of": _g(o, "counts", "scored_blocks")}), "lines"],
            ["Exact page accuracy", pct(_g(o, "exact_pages", "rate")), frac_s(o.get("exact_pages")), "pages"],
            ["Detection precision", pct(_g(det, "precision", "rate")), frac_s(_g(det, "precision")), "boxes"],
            ["Detection recall", pct(_g(det, "recall", "rate")), frac_s(_g(det, "recall")), "boxes"],
            ["Detection F1", f1_pct(_g(det, "f1")), "", "boxes"],
            ["Critical field accuracy", pct(_g(cf, "exact_match", "rate")), frac_s(_g(cf, "exact_match")), "field values"],
            ["Critical CER", pct(_g(cf, "cer", "rate")), ec_s(_g(cf, "cer")), "characters"],
            ["Critical accuracy after field validation", pct(_g(cf, "validation", "convention", "accuracy", "rate")),
             frac_s(_g(cf, "validation", "convention", "accuracy")), "field values"],
        ], "lrrl")]))

    if det:
        ug, up = det["unmatched_gt"], det["unmatched_pred"]
        out.append(Section("Text detection", notes=[
            f"One-to-one matching of OCR line boxes to printed strings at IoU >= {det['iou_threshold']}."], kv=[
            ("Printed strings (ground truth)", f"{det['gt']:,}", ""),
            ("OCR line boxes", f"{det['pred']:,}", f"{det['ignored_pred']:,} more ignored (over stamped/cut text only)"),
            ("Matched", f"{det['tp']:,}", ""),
            ("Missing text (not detected at all)", f"{ug['missed']:,}", ""),
            ("Strings inside a merged line box", f"{ug['in_merged_block']:,}", f"in {det['merged_blocks']:,} merged boxes"),
            ("Strings only partly boxed", f"{ug['partial']:,}", ""),
            ("Fragmented strings (split over 2+ boxes)", f"{det.get('fragmented_items', 0):,}",
             f"{det.get('fragment_blocks', 0):,} boxes"),
            ("Extra boxes over no printed text", f"{up['spurious']:,}", ""),
            ("Duplicate / partial boxes", f"{up['duplicate']:,} / {up['partial']:,}", ""),
            ("Mean IoU of matched boxes", num(_g(det, "iou_matched", "mean"), 3), f"n = {det['iou_matched']['n']:,}"),
        ]))

    if fld:
        crit = fld["critical"]
        ce = agg.get("critical_field_errors") or {}
        rows = []
        for name, v in [*fld["by_category"].items()]:
            if name in fld["critical_categories"]:
                rows.append([name, f"{v['n']:,}", f"{v['correct']:,}", f"{v['incorrect']:,}", f"{v['missing']:,}",
                             f"{v['not_visible']:,}", pct(v["exact_match"]["rate"]), pct(v["cer"]["rate"]),
                             f"{v['warn']['tp']:,}", f"{v['warn']['fn']:,}"])
        ids = {k: v for k, v in fld["by_field"].items() if k in ("invoice_number", "po_number", "iban", "bl_number",
                                                                 "container_number", "total_value", "currency",
                                                                 "shipped_on_board_date", "hs_code")}
        rows2 = [[k, v["category"], f"{v['n']:,}", pct(v["exact_match"]["rate"]), f"{v['incorrect']:,}",
                  f"{v['warn']['fn']:,}"] for k, v in ids.items()]
        out.append(Section("Critical field analysis", notes=[
            "Critical values: identifiers (invoice, PO, B/L, container, seal, IBAN, SWIFT, tax ID, HS code, item code), "
            "amounts, quantities, dates, currency. Correct = copied exactly; a high confidence never makes a value correct.",
            "Under handoff 0.1 the OCR returns lines, not fields: this measures transcription of printed values, "
            "not field extraction."], kv=[
            ("Critical fields tested", f"{crit['n']:,}", ""),
            ("Exact matches", f"{crit['correct']:,}", pct(crit["exact_match"]["rate"])),
            ("Incorrect values", f"{crit['incorrect']:,}", f"{crit['whitespace_only']:,} differ only by spaces"),
            ("Missing (no OCR line over the value)", f"{crit['missing']:,}", ""),
            ("Not visible (stamped or cut)", f"{crit['not_visible']:,}", ""),
            ("Incorrect values flagged low_confidence", f"{crit['warn']['tp']:,}", pct(crit["warn"]["recall"]["rate"])),
            ("Incorrect values NOT flagged", f"{crit['warn']['fn']:,}",
             f"{ce.get('incorrect_unflagged_not_whitespace_only', 0):,} differ by more than spaces"),
        ], tables=[Table(["category", "n", "correct", "wrong", "missing", "hidden", "exact", "CER", "flagged",
                          "unflagged"], rows),
                   Table(["field", "category", "n", "exact", "wrong", "unflagged"], rows2, "llrrrr")]))
        ex = ce.get("unflagged_examples") or []
        if ex:
            out[-1].tables.append(Table(["condition", "field", "printed", "OCR"],
                                        [[r["condition"], r["name"], r["ref"], str(r["got"])] for r in ex[:12]], "llll"))

    val = _g(fld, "critical", "validation")
    if val:
        def vrow(label, key, fmt):
            return [label] + [fmt(val[sc]) for sc in ("no_hints", "convention")]
        cnt = lambda k: (lambda v: f"{v[k]:,}")
        fr = lambda k: (lambda v: f"{pct(v[k]['rate'])} ({frac_s(v[k])})")
        rows = [vrow("Correct after validation", "accuracy", fr("accuracy")),
                vrow("  accepted as read (OCR exact)", "", cnt("accepted_correct")),
                vrow("  same value, different format", "", cnt("format_equivalent")),
                vrow("  corrected to the right value", "", cnt("fixed")),
                vrow("Wrong corrections", "", cnt("wrong_correction")),
                vrow("Wrong value accepted unchanged", "", cnt("silent_error")),
                vrow("Wrong value rejected for review", "", cnt("caught")),
                vrow("Correct value rejected (false alarm)", "", cnt("false_rejection")),
                vrow("Missing / not visible", "", lambda v: f"{v['missing']:,} / {v['not_visible']:,}"),
                vrow("Accepted values that are wrong", "", fr("silent_wrong")),
                vrow("Values sent to review", "", fr("review")),
                vrow("Wrong values neither flagged nor rejected", "", fr("undetected_errors"))]
        out.append(Section("Critical field validation (post-OCR, by field type)", notes=[
            "globiq_ocr.field_validation run on each critical value with its field type and the line's "
            "low_confidence flag, as the NLP side would after extracting the field. The OCR response is unchanged.",
            "Look-alike characters are corrected only when a checksum confirms it (IBAN, container number); "
            "separator repairs only on lines not flagged low_confidence; everything else is a suggestion.",
            "no hints = field type only. convention = the document uses '.' as decimal point and 2 decimals for "
            "money (inferable from its other amounts). Details: docs/FIELD_VALIDATION.md."],
            tables=[Table(["", "no hints", "convention known"], rows, "lrr")]))

    dec = _g(fld, "critical", "decision")
    if dec:
        def drow(label, fn):
            return [label] + [fn(dec[sc]) for sc in ("convention", "no_hints")]
        c_ = lambda k: (lambda v: f"{v['counts'][k]:,}")
        r_ = lambda k: (lambda v: f"{pct(v[k]['rate'])} ({frac_s(v[k])}) [{', '.join(pct(x) for x in v[k]['ci95'])}]"
                        if v[k].get("ci95") else "n/a")
        rows = [drow("Accepted, correct", c_("accepted_correct")),
                drow("Accepted, same value, other format", c_("accepted_equivalent")),
                drow("Accepted, WRONG VALUE (silent error)", c_("accepted_wrong")),
                drow("Needs review, wrong (caught)", c_("needs_review_wrong")),
                drow("Needs review, correct (review burden)", c_("needs_review_correct")),
                drow("Needs review, same value, other format", c_("needs_review_equivalent")),
                drow("Rejected, wrong (caught)", c_("rejected_wrong")),
                drow("Rejected, correct (false rejection)", c_("rejected_correct")),
                drow("Missing (no OCR line over the value)", c_("missing")),
                drow("Critical warning recall (wrong values)", r_("warning_recall")),
                drow("  same, counting format differences as wrong", r_("warning_recall_transcription")),
                drow("Critical warning precision", r_("warning_precision")),
                drow("Accuracy of accepted values", r_("accepted_accuracy")),
                drow("Auto-accept rate", r_("auto_accept_rate"))]
        frows = []
        for name, v in fld["by_field"].items():
            d = _g(v, "decision", "convention")
            if d:
                frows.append([name, v["category"], f"{d['visible']:,}", f"{d['counts']['accepted_correct']:,}",
                              f"{d['counts']['accepted_wrong']:,}", f"{d['counts']['needs_review_wrong'] + d['counts']['rejected_wrong']:,}",
                              f"{d['counts']['needs_review_correct'] + d['counts']['rejected_correct']:,}",
                              f"{d['counts']['missing']:,}", pct(d["warning_recall"]["rate"]),
                              pct(d["accepted_accuracy"]["rate"])])
        out.append(Section("Critical value review decisions (accepted / needs review / rejected)", notes=[
            "field_validation.review on each visible critical value as OCR read it at its printed position, with the "
            "covering line's confidence and flags and the page's flags. A format check alone never accepts a value.",
            "Same value, other format: the transcription differs from the print but the extracted canonical value "
            "equals the printed value ('8911 46 92' for '8911.46.92'). "
            "Warning recall = wrong values not accepted / wrong values. Brackets: Wilson 95% interval (values on one "
            "page are not independent; see the bootstrap intervals for headline numbers). Details: docs/REVIEW_DECISIONS.md."],
            tables=[Table(["", "convention known", "no hints"], rows, "lrr"),
                    Table(["field", "category", "visible", "accepted ok", "accepted WRONG", "caught", "review burden",
                           "missing", "warn recall", "accepted acc."], frows, "llrrrrrrrr")]))

    why = _g(fld, "critical", "decision_reasons", "convention")
    if why:
        rows = [[r, f"{c['wrong']:,}", f"{c['correct']:,}", f"{c['only_wrong']:,}", f"{c['only_correct']:,}"]
                for r, c in sorted(why.items(), key=lambda kv: -(kv[1]["wrong"] + kv[1]["correct"]))]
        out.append(Section("Why critical values went to review (convention known)", notes=[
            "Per reason: wrong and correct values it sent to review or rejected; 'only' = values it alone sent. A rule "
            "whose 'only correct' count is large and 'only wrong' small is where the review burden comes from; "
            "removing it would let its 'only wrong' values through unreviewed."],
            tables=[Table(["reason", "wrong values", "correct values", "only reason: wrong", "only reason: correct"],
                          rows, "lrrrr")]))

    iv = agg.get("intervals")
    if iv:
        labels = {"line_cer": "CER (line)", "order_wer_normalized": "WER (normalized)", "block_exact": "Exact line accuracy",
                  "box_f1": "Detection F1", "critical_exact": "Critical exact transcription",
                  "critical_warning_recall": "Critical warning recall (review decisions)",
                  "critical_warning_precision": "Critical warning precision (review decisions)",
                  "critical_accepted_accuracy": "Accuracy of accepted critical values"}
        rows = [[labels.get(k, k), pct(v["estimate"]), " – ".join(pct(x) for x in v["ci95"]) if v["ci95"] else "n/a",
                 f"{v['documents']:,}"] for k, v in iv.items()]
        out.append(Section("95% intervals (document-level bootstrap)", notes=[
            "Whole documents resampled with replacement, 1,000 times, fixed seed. Sampling variation inside this "
            "dataset only; says nothing about documents unlike these."],
            tables=[Table(["metric", "estimate", "95% interval", "documents"], rows, "lrrr")]))

    ro, tc = o.get("reading_order"), _g(fld, "table_cells")
    if ro or tc:
        kv = []
        if ro:
            kv.append(("Reading order (consecutive strings in order)", pct(ro["rate"]), frac_s(ro)))
        if tc:
            kv.append(("Table cells read as their own exact block", pct(_g(tc, "exact_block_rate", "rate")),
                       frac_s(tc.get("exact_block_rate"))))
        out.append(Section("Layout quality", notes=[
            "Reading order: pairs of consecutive printed strings (visual row order) held by different OCR blocks; "
            "correct when the blocks come in the same order. Table cells: line-item values (unit price, amount, "
            "HS code, item code, ...) whose covering block is exactly the cell's text."], kv=kv))

    w = o.get("warning")
    if w:
        rows = []
        for label, c in [("lines", w["block"]), ("critical values", _g(fld, "critical", "warn"))]:
            if c:
                rows.append([label, f"{c['tp']:,}", f"{c['fp']:,}", f"{c['fn']:,}", f"{c['tn']:,}",
                             pct(c["precision"]["rate"]), pct(c["recall"]["rate"]), f1_pct(c["f1"]), pct(c["fnr"]["rate"])])
        out.append(Section("Confidence warning effectiveness (low_confidence)", notes=[
            "Positive = the output is wrong. TP wrong+flagged, FP right+flagged, FN wrong+unflagged, TN right+unflagged."],
            tables=[Table(["unit", "TP", "FP", "FN", "TN", "precision", "recall", "F1", "miss rate"], rows)]))

    g = agg.get("groups") or {}

    def grow(name, x, time=True):
        s = x["summary"]
        tt = s.get("text") or {}
        return [name, f"{x['documents']:,}", f"{x['pages']:,}", pct(_g(tt, "chars_collapse", "rate")),
                pct(_g(tt, "order_words_raw", "rate")), pct(s.get("block_exact")), _prf(s.get("detection")),
                pct(_g(s, "fields", "critical", "exact_match", "rate"))] + \
               ([num(x["seconds_per_page"]) if time else NA, f"{x['failed_pages']:,}"])

    head = ["", "docs", "pages", "CER", "WER", "exact lines", "det P / R / F1", "critical", "s/page", "failed"]
    if g.get("doc_type"):
        rk = g["doc_type_ranking"]
        notes = ["Types discovered from the dataset metadata. s/page = page-weighted mean of per-document times."]
        if rk.get("best"):
            notes.append(f"Best: {rk['best']}; worst: {rk['worst']} (ranked by {rk['by']}).")
        out.append(Section("Performance by document type", notes=notes, tables=[Table(
            ["type"] + head[1:], [grow(k, v) for k, v in g["doc_type"].items()])]))
    if g.get("condition"):
        out.append(Section("Image quality: damage applied by the generator", notes=[
            "Each document is damaged once per condition, so every row covers the same documents."],
            tables=[Table(["condition"] + head[1:], [grow(k, v) for k, v in g["condition"].items()])]))
    if g.get("detected_flag"):
        out.append(Section("Image quality: flags raised by the OCR pipeline", notes=[
            "Pages grouped by the quality flags the pipeline itself set (a page can carry several). "
            "'none' = no page flag. Time per flag is not separable (N/A)."],
            tables=[Table(["page flag"] + head[1:], [grow(k, v, time=False) for k, v in g["detected_flag"].items()])]))

    cfu = o.get("confusion")
    if cfu:
        rows = [[f"{r['actual']} -> {r['predicted']}", f"{r['count']:,}", pct(r["share_of_errors"], 1),
                 pct(r["share_of_substitutions"], 1) if r["share_of_substitutions"] is not None else "-"]
                for r in cfu["top_pairs"][:20]]
        look = [[k, *[f"{a} {n:,}" for a, n in v.items()]] for k, v in cfu["lookalike"].items() if sum(v.values())]
        out.append(Section("Character confusion analysis", notes=[
            f"Character alignment of every line: {cfu['matched']:,} correct, {cfu['substitutions']:,} substitutions, "
            f"{cfu['deletions']:,} deletions, {cfu['insertions']:,} insertions. ∅ = no character (deletion or "
            "insertion), ␠ = space."],
            tables=[Table(["actual -> predicted", "count", "% of errors", "% of substitutions"], rows, "lrrr")]
            + ([Table(["look-alike pair", "one way", "other way"], look, "lrr")] if look else [])))

    tm = agg.get("timing") or {}
    out.append(Section("Reliability", notes=[
        "Times are per document (process_request time / its pages); per-page latency is not measured (see N/A).",
        "Timed: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation."], kv=[
        ("Average time per page", f"{num(tm.get('pages_weighted_mean'))} s", "page-weighted mean"),
        ("Median time per page", f"{num(tm.get('median'))} s", "median of per-document means"),
        ("Maximum time per page", f"{num(tm.get('max'))} s", "largest per-document mean"),
        ("Successful page rate", pct(rel["succeeded"]["rate"]), frac_s(rel["succeeded"])),
        ("Failed page rate", pct(rel["failed"]["rate"]), frac_s(rel["failed"])),
        ("Skipped documents", f"{rel['documents_skipped']:,}", ""),
        ("Timing source", "", tm.get("source") or NA),
        ("Hardware", "", _hw(tm.get("hardware"))),
    ]))
    out.append(Section("Not available", notes=[f"{n['metric']}: {n['reason']}" for n in agg.get("not_available", [])]))
    return out


def _hw(h: dict | None) -> str:
    if not h:
        return "not recorded for the run that produced these timings"
    return f"{h.get('platform')}, {h.get('cpu_count')} logical CPUs, Python {h.get('python')}"


# ---------------------------------------------------------------- renderers


def _table_text(tb: Table) -> list[str]:
    cols = len(tb.headers)
    align = (tb.align or "l" + "r" * (cols - 1)).ljust(cols, "r")
    w = [max(len(str(r[i])) for r in [tb.headers, *tb.rows]) for i in range(cols)]
    fmt = lambda r: "  ".join(str(c).ljust(w[i]) if align[i] == "l" else str(c).rjust(w[i])
                              for i, c in enumerate(r)).rstrip()
    return [fmt(tb.headers), "  ".join("-" * x for x in w), *[fmt(r) for r in tb.rows]] if tb.rows else ["(no rows)"]


def render_text(sections: list[Section], title: str = "OCR EVALUATION REPORT", width: int = 78) -> str:
    L = ["=" * width, title.center(width), "=" * width]
    for s in sections:
        L += ["", s.title.upper(), "-" * width]
        for n in s.notes:
            L += _wrap(n, width)
        if s.kv:
            lw = max(len(k) for k, _, _ in s.kv)
            vw = max(len(v) for _, v, _ in s.kv)
            L += [f"{k.ljust(lw)}  {v.rjust(vw)}  {d}".rstrip() for k, v, d in s.kv]
        for tb in s.tables:
            L += ["", *_table_text(tb)]
    L += ["", "=" * width]
    return "\n".join(L) + "\n"


def to_console(text: str, encoding: str | None) -> str:
    """Text the console can print: the visible symbols for 'no character' and 'space' get ASCII stand-ins when the
    console encoding (e.g. cp1252 on older Windows consoles) cannot encode them; anything else becomes '?'."""
    enc = encoding or "utf-8"
    try:
        text.encode(enc)
        return text
    except (UnicodeEncodeError, LookupError):
        text = text.replace("∅", "(none)").replace("␠", "(space)")
        return text.encode(enc, errors="replace").decode(enc, errors="replace")


def _wrap(text: str, width: int) -> list[str]:
    import textwrap
    return textwrap.wrap(text, width) or [""]


def _md_cell(c: str) -> str:
    return str(c).replace("|", "\\|")


def render_markdown(sections: list[Section], title: str) -> str:
    L = [f"# {title}", ""]
    for s in sections:
        L += [f"## {s.title}", ""]
        for n in s.notes:
            L += [f"> {n}" if s.title == "Dataset" else n, ""]
        if s.kv:
            L += ["| | Value | Detail |", "|---|---:|---|"]
            L += [f"| {_md_cell(k)} | {_md_cell(v)} | {_md_cell(d)} |" for k, v, d in s.kv]
            L.append("")
        for tb in s.tables:
            al = (tb.align or "l" + "r" * (len(tb.headers) - 1)).ljust(len(tb.headers), "r")
            L += ["| " + " | ".join(_md_cell(h) for h in tb.headers) + " |",
                  "|" + "|".join("---:" if a == "r" else "---" for a in al) + "|"]
            L += ["| " + " | ".join(f"`{_md_cell(c)}`" if s.title == "Critical field analysis" and tb.headers[0] ==
                                    "condition" and i >= 2 else _md_cell(c) for i, c in enumerate(r)) + " |"
                  for r in tb.rows]
            L.append("")
    return "\n".join(L)
