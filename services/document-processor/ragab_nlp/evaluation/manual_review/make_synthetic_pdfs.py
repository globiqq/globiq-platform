"""Generate SYNTHETIC text-based PDFs for manual scenarios the dataset does not contain, and a SYNTHETIC Track B demo set.

Every page carries the footer line "SYNTHETIC TEST DOCUMENT - not a real trade document". Every company name, number and
amount is invented. These files exist only to show how the pipeline behaves; they are not evidence of real-world accuracy
and must never be counted as Track B (independent) documents.

Scenario PDFs (written to <out>/):
  synth_invoice_manufacturer.pdf          an invoice that also names a MANUFACTURER (supplier vs manufacturer)
  synth_invoice_conflicting_supplier.pdf  an invoice whose SUPPLIER heading names another company than the issuer
  synth_invoice_no_party_headings.pdf     an invoice without BILL TO / SHIP TO (missing explicit party labels)
  synth_invoice_heading_address_one_block.pdf  BILL TO printed directly on top of the address, so PyMuPDF makes ONE block
                                          of heading + name + address (a layout the dataset does not use; see the guide)

Track B demo (--track-b-demo, written to <out>/track_b_demo/): three synthetic PDFs (an invoice, a purchase order, a memo
that is no trade document), a manifest and FILLED demo annotations whose reviewer is "SYNTHETIC-DEMO (no human review)"
and whose set is "synthetic_demo". The Track B runner reports such documents under a "NOT AN INDEPENDENT EVALUATION" banner.

Run (from the project root):
    python ragab_nlp/evaluation/manual_review/make_synthetic_pdfs.py
    python ragab_nlp/evaluation/manual_review/make_synthetic_pdfs.py --track-b-demo
"""
import sys

sys.dont_write_bytecode = True

import argparse
import csv
import hashlib
import json
from pathlib import Path

import pymupdf

PROJECT = Path(__file__).resolve().parents[3]
FOOTER = "SYNTHETIC TEST DOCUMENT - not a real trade document"


class Doc:
    def __init__(self):
        self.doc = pymupdf.open()
        self.page = None
        self.new_page()

    def new_page(self):
        self.page = self.doc.new_page(width=595, height=842)
        self.page.insert_text((40, 815), FOOTER, fontsize=7)

    def lines(self, x, y, lines, size=9):
        """Consecutive lines 11 pt apart: PyMuPDF keeps them in ONE block. Leave >= 12 pt between blocks."""
        for i, text in enumerate(lines):
            self.page.insert_text((x, y + i * (size + 2)), text, fontsize=size)

    def row(self, y, cells, xs, size=9):
        for x, text in zip(xs, cells):
            if text:
                self.page.insert_text((x, y), text, fontsize=size)

    def save(self, path):
        self.doc.save(str(path))
        self.doc.close()
        return path


COLS = [45, 110, 330, 400, 500]


def invoice(path, issuer="Testing Goods Ltd", title="INVOICE", bill_to=True, extra_party=None, heading_on_address=False,
            rows=(("TG-101", "Widget, blue", "2", "$5.00", "$10.00"), ("TG-102", "Bracket set", "4", "$2.50", "$10.00"))):
    d = Doc()
    d.lines(430, 40, [issuer], 10)
    d.lines(430, 60, ["1 Test Road", "10001 Testtown", "Phone: (555) 010-1000", "billing@testing.example"], 8)
    d.lines(60, 150, [title], 24)          # below the address band: a title merged into another block cannot decide the type
    for x, label, value in ((48, "NUMBER", "SYN-INV-0001"), (150, "DATE", "05 Mar 2025"), (250, "PO NUMBER", "SYN-PO-77")):
        d.lines(x, 200, [label], 7)
        d.lines(x, 216, [value], 9)
    if bill_to:
        if heading_on_address:
            d.lines(48, 262, ["BILL TO", "Harbor Retail Group", "77 Pier Road", "20002 Bayview"], 9)
        else:
            d.lines(48, 262, ["BILL TO"], 7)
            d.lines(48, 278, ["Harbor Retail Group", "77 Pier Road", "20002 Bayview"], 9)
    if extra_party:
        d.lines(300, 262, [extra_party[0]], 7)
        d.lines(300, 278, extra_party[1], 9)
    d.row(370, ["Item", "Description", "Qty", "Unit price", "Amount"], COLS, 8)
    y = 392
    for r in rows:
        d.row(y, r, COLS)
        y += 22
    d.lines(400, y + 30, ["Subtotal", "$20.00"], 9)
    d.lines(400, y + 60, ["Total", "$20.00"], 9)
    return d.save(path)


def purchase_order(path):
    d = Doc()
    d.lines(40, 50, ["Orchard Buying Co."], 10)
    d.lines(40, 66, ["5 Orchard Way", "30003 Fruitville", "buying@orchard.example"], 8)
    d.lines(300, 150, ["PURCHASE ORDER"], 20)
    for x, label, value in ((48, "NUMBER", "SYN-PO-0042"), (150, "DATE", "02 Feb 2025"), (250, "DELIVERY DATE", "20 Feb 2025")):
        d.lines(x, 200, [label], 7)
        d.lines(x, 216, [value], 9)
    d.lines(48, 262, ["VENDOR"], 7)
    d.lines(48, 278, ["Valley Parts Inc.", "9 Valley Rd", "40004 Vale"], 9)
    d.lines(300, 262, ["DELIVER TO"], 7)
    d.lines(300, 278, ["Orchard Buying Co.", "Dock 2", "30003 Fruitville"], 9)
    d.row(370, ["Item", "Description", "Qty", "Unit price", "Amount"], COLS, 8)
    d.row(392, ["VP-1", "Valve, steel", "10", "$3.00", "$30.00"], COLS)
    d.lines(400, 450, ["Total", "$30.00"], 9)
    return d.save(path)


def memo(path):
    d = Doc()
    d.lines(48, 80, ["Internal memo"], 18)
    d.lines(48, 120, ["The warehouse will be closed on Friday for inventory.", "Please plan shipments accordingly."], 10)
    return d.save(path)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def track_b_demo(out):
    """Synthetic demo workspace for the Track B runner. The annotations below are written by this script, NOT by a human."""
    ws = out / "track_b_demo"
    (ws / "pdfs").mkdir(parents=True, exist_ok=True)
    (ws / "annotations").mkdir(parents=True, exist_ok=True)
    files = {"TB-DEMO-0001": invoice(ws / "pdfs" / "demo_invoice.pdf"),
             "TB-DEMO-0002": purchase_order(ws / "pdfs" / "demo_purchase_order.pdf"),
             "TB-DEMO-0003": memo(ws / "pdfs" / "demo_memo.pdf")}
    reviewer = "SYNTHETIC-DEMO (no human review)"
    ann = {
        "TB-DEMO-0001": {"true_type": "invoice", "type_evidence": "title INVOICE at the top",
                         "parties": [{"label_text": None, "page": 1, "name_text": "Testing Goods Ltd", "expected_role": "supplier_seller"},
                                     {"label_text": "BILL TO", "page": 1, "name_text": "Harbor Retail Group", "expected_role": "buyer"}],
                         "regions": [{"region_type": "item_table", "page": 1, "bbox": [40, 360, 560, 420], "expected_rows": 2},
                                     {"region_type": "summary", "page": 1, "bbox": [395, 440, 560, 500]}],
                         "labels": [{"text": "BILL TO", "page": 1, "expected_region": "party"},
                                    {"text": "NUMBER", "page": 1, "expected_region": "metadata"},
                                    {"text": "Total", "page": 1, "expected_region": "summary"}], "labels_complete": False},
        "TB-DEMO-0002": {"true_type": "purchase_order", "type_evidence": "title PURCHASE ORDER",
                         "parties": [{"label_text": None, "page": 1, "name_text": "Orchard Buying Co.", "expected_role": "buyer"},
                                     {"label_text": "VENDOR", "page": 1, "name_text": "Valley Parts Inc.", "expected_role": "supplier_seller"},
                                     {"label_text": "DELIVER TO", "page": 1, "name_text": "Orchard Buying Co.", "expected_role": "none"}],
                         "regions": [{"region_type": "item_table", "page": 1, "bbox": [40, 360, 560, 400], "expected_rows": 1}],
                         "labels": [{"text": "VENDOR", "page": 1, "expected_region": "party"}], "labels_complete": False},
        "TB-DEMO-0003": {"true_type": "unknown_type", "type_evidence": "internal memo: not a document type of the registry",
                         "parties": [], "regions": [], "labels": [], "labels_complete": False}}
    rows = []
    for eval_id, path in files.items():
        a = ann[eval_id]
        doc = {"eval_id": eval_id, "file_name": path.name, "sha256": sha(path), "set": "synthetic_demo",
               "review_status": "reviewed", "reviewer": reviewer, "review_date": "2026-11-23",
               "document_type": {"true_type": a["true_type"], "evidence": a["type_evidence"]},
               "parties": a["parties"], "regions": a["regions"], "labels": a["labels"], "labels_complete": a["labels_complete"],
               "ambiguity_notes": "", "source": "generated by make_synthetic_pdfs.py", "notes": "SYNTHETIC DEMO: not a human review"}
        (ws / "annotations" / f"{eval_id}.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
        rows.append({"eval_id": eval_id, "file_name": path.name, "sha256": doc["sha256"], "true_type": a["true_type"],
                     "reviewer": reviewer, "review_date": "2026-11-23", "source": "synthetic (make_synthetic_pdfs.py)",
                     "language": "en", "pages": "1", "set": "synthetic_demo", "notes": "SYNTHETIC DEMO"})
    with open(ws / "manifest.csv", "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return ws


def main():
    parser = argparse.ArgumentParser(description="Generate SYNTHETIC scenario PDFs (and a synthetic Track B demo).")
    parser.add_argument("--out", default=str(PROJECT / "manual_review_output" / "synthetic_pdfs"))
    parser.add_argument("--track-b-demo", action="store_true")
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    made = [invoice(out / "synth_invoice_manufacturer.pdf", extra_party=("MANUFACTURER", ["Forge Works GmbH", "1 Werkstrasse"])),
            invoice(out / "synth_invoice_conflicting_supplier.pdf", extra_party=("SUPPLIER", ["Other Trading Co.", "5 Side Street"])),
            invoice(out / "synth_invoice_no_party_headings.pdf", bill_to=False),
            invoice(out / "synth_invoice_heading_address_one_block.pdf", heading_on_address=True)]
    for p in made:
        print("written", p)
    if args.track_b_demo:
        print("written Track B demo workspace", track_b_demo(out.parent))


if __name__ == "__main__":
    main()
