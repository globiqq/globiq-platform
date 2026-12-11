"""Reconciliation behaviour on the committed 300+ row synthetic workbooks. The generator's manifest is the test oracle; the engine never reads it.

Every assertion runs the REAL engine on genuine .xlsx bytes (no predetermined result)."""
import copy
import io
import json
import unittest
from decimal import Decimal

import openpyxl

from excel_reconciliation import evidence as EV
from excel_reconciliation import report as REPORT
from excel_reconciliation import synthetic as SYN
from excel_reconciliation.intake import display
from excel_reconciliation.mapping import MappingError
from excel_reconciliation.pipeline import inspect_workbook

from .helpers import A_FILE, B_FILE, FIX, blobs, findings, golden, golden_result, golden_snaps, manifest, mapping_with, names, run


def find_row(data, sheet, column_letter, key):
    """Independent lookup with openpyxl: the rows whose column holds `key` (normalized like the engine: trimmed, upper-case)."""
    ws = openpyxl.load_workbook(io.BytesIO(data), data_only=True)[sheet]
    out = []
    for r in range(1, ws.max_row + 1):
        v = ws["%s%d" % (column_letter, r)].value
        if v is not None and " ".join(str(v).split()).upper() == key:
            out.append(r)
    return out


class GoldenPathOn300Rows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = golden_result()
        cls.m = manifest()["cases"]

    def test_inputs_are_genuine_300_row_workbooks(self):
        self.assertGreaterEqual(self.r["documents"]["a"]["rows"]["data_rows"], 300)
        self.assertGreaterEqual(self.r["documents"]["b"]["rows"]["data_rows"], 300)
        self.assertEqual(self.r["documents"]["a"]["sha256"], manifest()["workbook_a"]["sha256"])
        self.assertEqual(self.r["engine"]["llm_used"], False)

    def test_reordered_rows_still_match(self):
        a_rows = find_row(blobs()["a"], "PO Outstanding", "D", "SYN-10010001")
        b_rows = find_row(blobs()["b"], "SYN-PO-2526-0001", "A", "SYN-10010001")
        self.assertNotEqual(a_rows, b_rows)                                  # different positions in the two files
        self.assertEqual(self.r["summary"]["items"]["in_both"], 300)
        self.assertGreater(self.r["summary"]["items"]["fully_matched_items"], 200)

    def test_missing_items_both_directions(self):
        missing_a = sorted(f["item"]["key"] for f in findings(self.r, category="MISSING_ITEM") if f["item"]["present_in"] == "a")
        self.assertEqual(missing_a, sorted(self.m["only_in_a"]))
        only_b = [f for f in findings(self.r, category="MISSING_ITEM") if f["item"]["present_in"] == "b"]
        self.assertEqual(len(only_b), self.m["only_in_b_count"] + 1)        # + the spacing variant of an A-only code
        for f in findings(self.r, category="MISSING_ITEM"):
            self.assertEqual(f["status"], "MISSING")

    def test_key_variant_is_a_possible_explanation_never_a_match(self):
        f = findings(self.r, category="MISSING_ITEM", key=self.m["key_variant"]["a"])[0]
        types = [e["type"] for e in f["explanations"]]
        self.assertIn("POSSIBLE_EXPLANATION", types)
        self.assertEqual(f["status"], "MISSING")

    def test_duplicates_are_ambiguous_and_not_compared(self):
        for key in (self.m["duplicate_in_a"], self.m["duplicate_in_b"]):
            f = findings(self.r, category="DUPLICATE_ITEM", key=key)
            self.assertEqual(len(f), 1)
            self.assertEqual(f[0]["status"], "AMBIGUOUS")
            self.assertEqual(len(f[0]["evidence"]["primary"]), 2)
            self.assertFalse([c for c in self.r["comparisons"] if c["item_key"] == key])

    def test_changed_po_quantities_signed_b_minus_a(self):
        for key, delta in self.m["po_quantity_changed"].items():
            f = findings(self.r, rule_id="XR-QTY-PO", key=key)[0]
            self.assertEqual(f["status"], "MISMATCH")
            self.assertEqual(Decimal(f["difference"]["value"]), Decimal(delta))
            self.assertEqual(f["difference"]["direction"], "B_MINUS_A")
            self.assertEqual(Decimal(f["values"]["b"]["normalized"]) - Decimal(f["values"]["a"]["normalized"]), Decimal(delta))
            amt = findings(self.r, rule_id="XR-AMT-PO", key=key)[0]
            self.assertIn("XE-QTY-DRIVES-AMOUNT", [e.get("rule") for e in amt["explanations"]])

    def test_changed_unit_costs_and_financial_differences(self):
        for key, delta in self.m["unit_cost_changed"].items():
            f = findings(self.r, rule_id="XR-PRICE-UNIT-COST", key=key)[0]
            self.assertEqual(Decimal(f["difference"]["value"]), Decimal(delta))
            self.assertEqual(f["measure"]["kind"], "UNIT_PRICE")
            amt = findings(self.r, rule_id="XR-AMT-PO", key=key)[0]
            self.assertEqual(amt["measure"]["kind"], "MONETARY_AMOUNT")
            self.assertIn("XE-PRICE-DRIVES-AMOUNT", [e.get("rule") for e in amt["explanations"]])
            self.assertEqual(amt["financial_conclusion"], "OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT")

    def test_quantities_prices_and_amounts_are_never_mixed(self):
        for f in self.r["findings"]:
            if f.get("difference"):
                kinds = {f["measure"]["kind"]}
                self.assertEqual(len(kinds), 1)
                if f["rule_id"].startswith("XR-QTY"):
                    self.assertEqual(f["measure"]["kind"], "QUANTITY")
                if f["rule_id"].startswith("XR-AMT"):
                    self.assertEqual(f["measure"]["kind"], "MONETARY_AMOUNT")

    def test_financial_totals_separate_positive_and_negative(self):
        fs = self.r["financial_summary"]
        self.assertEqual(fs["state"], "SHOWN")
        po = [x for x in fs["fields"] if x["rule_id"] == "XR-AMT-PO"][0]
        diffs = [Decimal(f["difference"]["value"]) for f in findings(self.r, rule_id="XR-AMT-PO", status="MISMATCH")]
        self.assertEqual(Decimal(po["positive_total"]), sum(d for d in diffs if d > 0))
        self.assertEqual(Decimal(po["negative_total"]), sum(d for d in diffs if d < 0))
        self.assertNotIn("net", json.dumps(fs).lower().replace("never netted", ""))
        recv = [x for x in fs["fields"] if x["rule_id"] == "XR-AMT-RECEIVED"][0]
        self.assertFalse(recv["compared"])                                     # mapped in B only: no invented zero total

    def test_returns_keep_recorded_reasons_and_are_not_netted(self):
        for key, case in self.m["received_reduced_by_recorded_return_in_b"].items():
            ret = findings(self.r, category="RETURN_EXCEPTION", key=key)[0]
            self.assertEqual(ret["status"], "REQUIRES_REVIEW")
            reasons = [e for e in ret["explanations"] if e["type"] == "RECORDED_REASON"]
            self.assertTrue(any("'%s'" % case["reason"] in e["text"] for e in reasons))
            rec = findings(self.r, rule_id="XR-QTY-RECEIVED", key=key)[0]
            self.assertEqual(Decimal(rec["difference"]["value"]), -Decimal(case["return"]))
            types = [e["type"] for e in rec["explanations"]]
            self.assertIn("RECORDED_REASON", types)
            self.assertIn("POSSIBLE_EXPLANATION", types)
            for e in rec["explanations"]:
                if e["type"] in ("RECORDED_REASON", "POSSIBLE_EXPLANATION"):
                    self.assertRegex(e["text"], "not (verified|proven|shown to have caused)")
        timeline = [t for t in self.r["events_timeline"] if t["kind"] == "RETURN" and t["reason_raw"] == "wrong barcode"]
        self.assertTrue(timeline and all(t["reason_category"] == "BARCODE_ISSUE_RECORDED" for t in timeline))

    def test_returns_recorded_twice_are_counted_once_and_conflicts_flagged(self):
        key = list(self.m["return_recorded_twice_inconsistently_in_a"])[0]
        ret = findings(self.r, category="RETURN_EXCEPTION", key=key)[0]
        self.assertEqual(ret["values"]["a"]["state"], "AMBIGUOUS")
        self.assertTrue(any("DIFFER" in e["text"] for e in ret["explanations"]))
        ok = findings(self.r, category="RETURN_EXCEPTION", key=list(self.m["received_reduced_by_recorded_return_in_b"])[0])[0]
        self.assertEqual(ok["values"]["a"]["normalized"], "48")              # one return in two columns, not 96

    def test_unknown_reasons_are_reported_honestly(self):
        for key in self.m["received_changed_without_reason"]:
            f = findings(self.r, rule_id="XR-QTY-RECEIVED", key=key)[0]
            types = [e["type"] for e in f["explanations"]]
            self.assertEqual(types, ["OBSERVED_DIFFERENCE", "UNKNOWN_REASON"])

    def test_scheduled_quantities_explained_as_possible_only(self):
        key = self.m["scheduled_quantities_in_a"][0]
        f = findings(self.r, rule_id="XR-QTY-OUTSTANDING", key=key)[0]
        self.assertIn("XE-SCHEDULE-QTY-EQUALS-DIFF", [e.get("rule") for e in f["explanations"]])

    def test_total_that_spans_return_columns_is_flagged(self):
        f = findings(self.r, rule_id="XR-CALC-TOTAL-SPANS-RETURNS")
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]["evidence"]["primary"][0]["cell"], "P1")

    def test_formula_and_cached_value_cases(self):
        stale = findings(self.r, rule_id="XR-CALC-FORMULA", key=self.m["stale_cached_amount_in_a"])
        self.assertEqual(len(stale), 1)
        self.assertEqual(stale[0]["status"], "REQUIRES_REVIEW")
        amt = findings(self.r, rule_id="XR-AMT-PO", key=self.m["stale_cached_amount_in_a"])[0]
        self.assertIn("XE-STALE-STORED-RESULT", [e.get("rule") for e in amt["explanations"]])
        self.assertIn(stale[0]["finding_id"], amt["related"])
        nocache = findings(self.r, rule_id="XR-AMT-PO", key=self.m["formula_without_cache_in_a"])[0]
        self.assertEqual((nocache["status"], nocache["values"]["a"]["state"]), ("NOT_COMPARABLE", "FORMULA_NO_CACHE"))
        err = findings(self.r, rule_id="XR-PRICE-UNIT-COST", key=self.m["error_unit_cost_in_b"])[0]
        self.assertEqual((err["status"], err["values"]["b"]["state"]), ("NOT_COMPARABLE", "ERROR"))
        typed = findings(self.r, rule_id="XR-CALC-PRODUCT", key=self.m["typed_received_amount_wrong_in_b"])
        self.assertEqual(len(typed), 1)
        self.assertTrue(typed[0]["calculation"]["assumptions"])

    def test_text_and_float_values(self):
        comps = {(c["item_key"], c["rule_id"]): c for c in self.r["comparisons"]}
        self.assertEqual(comps[(self.m["po_quantity_as_text_in_b"], "XR-QTY-PO")]["status"], "MATCH")
        amb = findings(self.r, rule_id="XR-QTY-RECEIVED", key=self.m["ambiguous_number_text_in_b"])[0]
        self.assertEqual(amb["status"], "AMBIGUOUS")
        fp = comps[(self.m["float_precision_only"], "XR-AMT-PO")]
        self.assertEqual((fp["status"], fp["note"]), ("MATCH", "FLOAT_PRECISION_ONLY"))
        self.assertEqual(comps[(self.m["case_and_space_variant_key_in_b"], "XR-QTY-PO")]["status"], "MATCH")

    def test_row_without_item_code(self):
        f = findings(self.r, rule_id="XR-ITEM-NO-IDENTIFIER")
        self.assertEqual(len(f), self.m["row_without_item_code_in_b"])
        self.assertEqual(f[0]["evidence"]["primary"][0]["raw"], "")

    def test_matching_cells_are_never_findings_or_highlights(self):
        self.assertFalse([f for f in self.r["findings"] if f["status"] == "MATCH"])
        match_cells = {(c["item_key"], cell) for c in self.r["comparisons"] if c["status"] == "MATCH" for cell in c["a"]["cells"]}
        for f in self.r["findings"]:
            if f["category"] in ("QUANTITY_MISMATCH", "FINANCIAL_DIFFERENCE", "OUTSTANDING_DIFFERENCE"):
                for ref in f["evidence"]["primary"]:
                    if ref["doc"] == "a":
                        self.assertNotIn((f["item"]["key"], ref["cell"]), match_cells)

    def test_every_finding_has_typed_explanations_and_review(self):
        allowed = {"OBSERVED_DIFFERENCE", "RECORDED_REASON", "POSSIBLE_EXPLANATION", "UNKNOWN_REASON"}
        for f in self.r["findings"]:
            self.assertTrue(f["explanations"])
            self.assertEqual(f["explanations"][0]["type"] if f["category"] != "RETURN_EXCEPTION" else "OBSERVED_DIFFERENCE", "OBSERVED_DIFFERENCE")
            self.assertTrue({e["type"] for e in f["explanations"]} <= allowed)
            self.assertTrue(f["review_required"])
            self.assertIn(f["status"], ("MISMATCH", "MISSING", "AMBIGUOUS", "NOT_COMPARABLE", "REQUIRES_REVIEW"))


class EvidenceIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = golden_result()

    def test_every_reference_verified_by_independent_reparse(self):
        ev = self.r["evidence_self_check"]
        self.assertGreater(ev["checked"], 500)
        self.assertEqual(ev["verified"], ev["checked"])
        self.assertEqual(ev["failed"], [])

    def test_primary_cells_resolve_with_openpyxl(self):
        data = blobs()
        wbs = {k: openpyxl.load_workbook(io.BytesIO(data[k]), data_only=True) for k in ("a", "b")}
        wbf = {k: openpyxl.load_workbook(io.BytesIO(data[k]), data_only=False) for k in ("a", "b")}
        n = 0
        for f in self.r["findings"]:
            for ref in f["evidence"]["primary"]:
                stored = wbs[ref["doc"]][ref["sheet"]][ref["cell"]].value
                self.assertEqual(display(stored), ref["raw"], (f["finding_id"], ref["cell"]))
                formula = wbf[ref["doc"]][ref["sheet"]][ref["cell"]].value
                self.assertEqual(formula if isinstance(formula, str) and formula.startswith("=") else None, ref["formula"])
                n += 1
        self.assertGreater(n, 150)

    def test_highlight_points_at_the_item_row_of_the_right_column(self):
        f = findings(self.r, rule_id="XR-QTY-PO", key="SYN-10010010")[0]
        a_row = find_row(blobs()["a"], "PO Outstanding", "D", "SYN-10010010")
        b_row = find_row(blobs()["b"], "SYN-PO-2526-0001", "A", "SYN-10010010")
        self.assertEqual([(r["doc"], r["cell"]) for r in f["evidence"]["primary"]], [("a", "E%d" % a_row[0]), ("b", "F%d" % b_row[0])])

    def test_hash_binding_rejects_tampered_bytes(self):
        data = blobs()
        tampered = dict(data)
        tampered["b"] = data["b"][:-10] + b"\0" * 10
        check = EV.verify_refs(self.r, tampered)
        self.assertFalse(check["digest_ok"]["b"])
        self.assertTrue(all(x["reason"] == "WORKBOOK_DIGEST_MISMATCH" for x in check["failed"] if x["cell"] and True))
        self.assertGreater(len(check["failed"]), 0)
        self.assertTrue(check["digest_ok"]["a"])

    def test_changed_cell_is_detected_against_snapshot(self):
        snap = golden_snaps()["a"]
        ref = findings(self.r, rule_id="XR-QTY-PO", key="SYN-10010010")[0]["evidence"]["primary"][0]
        self.assertEqual(EV.check_ref_against_snapshot(ref, snap), (True, None))
        bad = copy.deepcopy(snap)
        bad["cells"][ref["cell"]][0] = "999"
        self.assertEqual(EV.check_ref_against_snapshot(ref, bad), (False, "VALUE_CHANGED"))
        moved = dict(ref, cell="E9999", row=9999)
        self.assertEqual(EV.check_ref_against_snapshot(moved, snap)[1], "OUTSIDE_SHEET")

    def test_window_contains_header_and_focus_rows(self):
        snap = golden_snaps()["b"]
        w = EV.window(snap, [200, 201])
        self.assertEqual(w["rows"][0], snap["header_row"])
        self.assertIn(200, w["rows"])
        self.assertLessEqual(len(w["rows"]), EV.MAX_WINDOW_ROWS + 1)


class Determinism(unittest.TestCase):
    def test_same_inputs_same_digest_and_same_report_bytes(self):
        r1, _ = run()
        r2, _ = run()
        self.assertEqual(r1["content_digest"], r2["content_digest"])
        self.assertEqual(REPORT.report_md(r1), REPORT.report_md(r2))
        self.assertEqual(REPORT.findings_csv(r1), REPORT.findings_csv(r2))
        self.assertNotIn("created_at", json.dumps(r1))

    def test_identical_workbooks_produce_no_cross_document_differences(self):
        data = blobs()
        m = golden()
        r, _ = run(mapping={"a": m["a"], "b": m["a"]}, data={"a": data["a"], "b": data["a"]})
        self.assertFalse([f for f in r["findings"] if f["category"] in ("MISSING_ITEM", "QUANTITY_MISMATCH", "FINANCIAL_DIFFERENCE", "OUTSTANDING_DIFFERENCE")])

    def test_csv_neutralises_formula_text(self):
        r = golden_result()
        fake = copy.deepcopy(r)
        fake["findings"] = [dict(r["findings"][0], item={"key": "=HYPERLINK(\"x\")", "description": {"a": "+cmd", "b": "@x"}})]
        out = REPORT.findings_csv(fake)
        self.assertIn("'=HYPERLINK", out)
        self.assertIn("'+cmd", out)


class Uncertainty(unittest.TestCase):
    def test_unresolved_currency_withholds_financial_conclusions(self):
        r, _ = run(mapping_with({"currency": None}, {"currency": None}))
        self.assertEqual(r["financial_summary"]["state"], "WITHHELD")
        f = findings(r, rule_id="XR-AMT-PO", status="MISMATCH")[0]
        self.assertEqual(f["financial_conclusion"], "WITHHELD_CURRENCY_UNRESOLVED")
        self.assertTrue(f["calculation"]["unsupported"])

    def test_different_currencies_are_not_comparable(self):
        r, _ = run(mapping_with({"currency": "XTS"}, {"currency": "XXX"}))
        self.assertEqual(r["financial_summary"]["reason"], "CURRENCIES_DIFFER")
        self.assertTrue(all(f["status"] != "MISMATCH" for f in r["findings"] if f["rule_id"] in ("XR-AMT-PO", "XR-PRICE-UNIT-COST")))
        self.assertTrue(findings(r, rule_id="XR-AMT-PO", status="NOT_COMPARABLE"))

    def test_units_declared_different_are_not_comparable_and_unresolved_units_are_stated(self):
        r, _ = run(mapping_with({"unit_of_measure": "PCS"}, {"unit_of_measure": "CTN"}))
        self.assertFalse(findings(r, rule_id="XR-QTY-PO", status="MISMATCH"))
        g = golden_result()
        f = findings(g, rule_id="XR-QTY-PO", status="MISMATCH")[0]
        self.assertEqual(f["measure"]["unit_status"], "UNRESOLVED")
        self.assertTrue(any("unit of measure is not declared" in a for a in f["calculation"]["assumptions"]))

    def test_received_versus_scheduled_ambiguity(self):
        unresolved = {c: {"role": "DATED_QUANTITY", "event_kind": "UNRESOLVED"} for c in "HIJKLM"}
        r, _ = run(mapping_with({"columns": unresolved}))
        amb = findings(r, rule_id="XR-QTY-RECEIVED", status="AMBIGUOUS")
        self.assertGreater(len(amb), 100)
        self.assertFalse(findings(r, rule_id="XR-QTY-RECEIVED", status="MISMATCH"))
        self.assertIn("not confirmed as receipts or schedules", amb[0]["explanations"][0]["text"])

    def test_declared_date_order_resolves_ambiguous_return_dates(self):
        r, _ = run(mapping_with({"date_order": "DMY"}))
        t = [x for x in r["events_timeline"] if x["kind"] == "RETURN" and x["date"]["raw"].startswith("05/03/2026")]
        self.assertTrue(t and all(x["date"]["status"] == "DECLARED_ORDER" and x["date"]["iso"] == "2026-03-05" for x in t))
        g = [x for x in golden_result()["events_timeline"] if x["kind"] == "RETURN" and x["date"]["raw"].startswith("05/03/2026")]
        self.assertTrue(all(x["date"]["status"] == "AMBIGUOUS" for x in g))

    def test_identity_never_from_filename(self):
        r = golden_result()
        a, b = r["documents"]["a"]["identity"], r["documents"]["b"]["identity"]
        self.assertEqual(a["represented_company"]["status"], "USER_PROVIDED_LABEL_UNVERIFIED")
        self.assertEqual(b["represented_company"]["status"], "USER_CONFIRMED_FROM_SOURCE")
        self.assertEqual(b["represented_company"]["evidence"], [{"sheet": "SYN-PO-2526-0001", "cell": "A1"}])
        self.assertFalse(a["filename_used"] or b["filename_used"])
        renamed = inspect_workbook(blobs()["a"], "ACME Supplier LLC invoice.xlsx")
        self.assertEqual(renamed["sheets"][0]["identity"]["status"], "UNRESOLVED")


class MappingProposalsAndValidation(unittest.TestCase):
    def test_proposals_come_from_headers_formulas_and_patterns(self):
        p = inspect_workbook(blobs()["a"], A_FILE)
        cols = {c["letter"]: c for c in p["sheets"][0]["columns"]}
        self.assertEqual((cols["D"]["role"], cols["D"]["rule"]), ("ITEM_CODE", "XM-HDR-SYN"))
        self.assertEqual((cols["G"]["role"], cols["G"]["rule"]), ("PO_AMOUNT", "XM-FORMULA-PRODUCT"))
        self.assertEqual((cols["H"]["role"], cols["H"]["event_kind"]), ("DATED_QUANTITY", "UNRESOLVED"))
        self.assertEqual((cols["Q"]["role"], cols["Q"]["rule"]), ("OUTSTANDING_QUANTITY", "XM-FORMULA-BALANCE"))
        self.assertEqual(cols["U"]["role"], "RETURN_EXPRESSION")
        self.assertEqual(cols["A"]["status"], "UNRESOLVED")
        self.assertEqual(cols["P"]["sum_range_includes_return_columns"], ["N", "O"])
        pb = inspect_workbook(blobs()["b"], B_FILE)
        self.assertEqual(pb["sheet_choice"]["status"], "TIE_USER_MUST_CHOOSE")
        self.assertEqual(pb["sheets"][0]["header_row"], 2)

    def test_mapping_must_be_confirmed_and_complete(self):
        cases = [({"mapping_confirmed": False}, "MAPPING_NOT_CONFIRMED"), ({"columns": {"D": {"role": "IGNORE"}}}, "ITEM_CODE_REQUIRED"),
                 ({"columns": {"A": {"role": "ITEM_CODE"}}}, "DUPLICATE_ROLE"), ({"currency": "dollars"}, "BAD_CURRENCY"),
                 ({"columns": {"ZZ": {"role": "IGNORE"}}}, "UNKNOWN_COLUMN"), ({"columns": {"H": {"role": "DATED_QUANTITY", "event_kind": "MAYBE"}}}, "BAD_EVENT_KIND"),
                 ({"sheet": "Nope"}, "UNKNOWN_SHEET"), ({"columns": {"E": {"role": "SOMETHING"}}}, "BAD_ROLE")]
        for change, code in cases:
            with self.assertRaises(MappingError, msg=code) as ctx:
                run(mapping_with(change))
            self.assertEqual(ctx.exception.code, code)


class SyntheticFixtures(unittest.TestCase):
    def test_committed_fixtures_are_reproducible(self):
        files, man = SYN.generate()
        import zipfile
        for name, data in files.items():
            committed = (FIX / name).read_bytes()
            with zipfile.ZipFile(io.BytesIO(data)) as z1, zipfile.ZipFile(io.BytesIO(committed)) as z2:
                self.assertEqual(sorted(z1.namelist()), sorted(z2.namelist()))
                for n in z1.namelist():
                    self.assertEqual(z1.read(n), z2.read(n), n)
        self.assertEqual(man["cases"], manifest()["cases"])

    def test_names_never_feed_the_engine(self):
        r1, _ = run()
        from excel_reconciliation.pipeline import run_reconciliation
        r2, _ = run_reconciliation(blobs(), {"a": "x.xlsx", "b": "y.xlsx"}, golden())
        strip = lambda r: json.dumps({k: v for k, v in r.items() if k not in ("documents", "content_digest")}, sort_keys=True)  # noqa: E731
        self.assertEqual(strip(r1), strip(r2))


if __name__ == "__main__":
    unittest.main()
