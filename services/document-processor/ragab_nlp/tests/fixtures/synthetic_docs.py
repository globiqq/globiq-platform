"""SYNTHETIC Reading-style documents for Understanding and Extraction tests.

The block geometry imitates layouts SEEN in Reading output of TRAIN dataset documents (single-block item rows with
newline-separated cells, rows split into a left and a right block, indented detail lines, French sidebar layouts, label
and value in one block or in two blocks). Every company name, number, date and amount below is INVENTED; none comes from
a dataset row. Passing tests on these documents shows how the code behaves, not how it performs on real documents.
"""
W, H = 595.0, 842.0


class Page:
    def __init__(self, number=1, status="text_readable", tables=()):
        self.number, self.status, self.blocks, self.tables = number, status, [], [list(t) for t in tables]

    def add(self, x0, y0, x1, y1, *lines):
        self.blocks.append({"order": len(self.blocks), "block_no": len(self.blocks), "type": "text",
                            "bbox": [float(x0), float(y0), float(x1), float(y1)], "text": "\n".join(lines) + "\n"})
        return self

    def table(self, x0, y0, x1, y1, rows=1):
        self.tables.append([x0, y0, x1, y1, rows])
        return self

    def build(self):
        blocks = sorted(self.blocks, key=lambda b: (round(b["bbox"][1], 1), b["bbox"][0]))
        for i, b in enumerate(blocks):
            b["order"] = i
        return {"page_number": self.number, "page_index": self.number - 1, "status": self.status, "needs_ocr": "no",
                "failure": None, "width": W, "height": H, "rotation": 0,
                "text": "".join(b["text"] for b in blocks), "blocks": blocks,
                "tables": [{"index": i, "bbox": t[:4], "row_count": t[4], "col_count": 1, "rows": [],
                            "method": "pymupdf.Page.find_tables"} for i, t in enumerate(self.tables)]}


def reading(*pages, document_id="doc_synthetic", status="completed"):
    built = [p.build() if isinstance(p, Page) else p for p in pages]
    return {"stage": "reading", "status": status, "failure": None, "document_id": document_id,
            "source": {"local_file": "synthetic.pdf"}, "page_count": len(built), "pages": built}


def invoice_modern(with_rows=True, extra_party=None):
    """English invoice: header grid (labels and values in separate blocks), BILL TO, one-block item rows, totals."""
    p = Page(1)
    p.add(470, 30, 556, 41, "Northwind Cycles Ltd")
    p.add(439, 43, 556, 54, "Wheels for every road.")
    p.add(48, 78, 61, 92, "NC")
    p.add(81, 73, 208, 101, "INVOICE")
    p.add(455, 59, 556, 119, "12 Market Street", "10001 Springfield", "USA", "Phone: (555) 010-2000", "billing@northwind.example")
    p.add(490, 135, 556, 145, "EIN 00-1234567")
    for x, label, value in [(48, "NUMBER", "NW-INV-0042"), (134, "DATE", "05 Mar 2025"), (220, "ORDER DATE", "01 Mar 2025"),
                            (307, "ORDER NO.", "SO77881"), (393, "CUSTOMER ID", "CU-0099"), (479, "PO NUMBER", "PO-55120")]:
        p.add(x, 196, x + 50, 204, label)
        p.add(x, 209, x + 50, 219, value)
    p.table(40, 190, 556, 226)
    p.add(49, 257, 77, 265, "BILL TO")
    p.add(49, 269, 142, 329, "Harbor Retail Group", "77 Pier Road", "20002 Bayview", "United States")
    if extra_party:
        p.add(308, 257, 340, 265, extra_party[0])
        p.add(308, 269, 400, 300, *extra_party[1])
    p.add(45, 365, 550, 374, "Item", "Description", "Qty", "Unit price", "Disc.", "Amount")
    p.table(40, 360, 556, 380)
    if with_rows:
        p.add(45, 387, 550, 397, "AB-1001", "Trail Helmet, Red", "2", "$45.00", "–", "$90.00")
        p.add(45, 409, 550, 419, "AB-1002", "Bottle Cage", "10", "$4.50", "–", "$45.00")
        p.add(45, 431, 550, 441, "AB-1003", "Chain Lube 100 ml", "3", "$6.00", "–", "$18.00")
    p.add(40, 490, 104, 498, "PAYMENT TERMS")
    p.add(345, 495, 550, 505, "Subtotal", "$153.00")
    p.add(40, 503, 114, 513, "Net 30 days")
    p.add(345, 516, 550, 526, "Freight", "$12.00")
    p.add(345, 538, 550, 548, "Tax 8%", "$12.24")
    p.add(345, 561, 550, 572, "Total", "$177.24")
    p.add(40, 641, 122, 651, "Authorized signature")
    p.add(40, 809, 556, 818, "Invoice NW-INV-0042", "Page 1 / 1")
    return reading(p, document_id="doc_inv_modern")


def po_sidebar_fr():
    """French purchase order, sidebar layout: 'Label\\nValue' blocks, header split in two blocks, item code wrapped at a hyphen."""
    p = Page(1)
    p.add(22, 54, 42, 68, "LB")
    p.add(193, 47, 498, 76, "BON DE COMMANDE")
    p.add(17, 85, 110, 96, "Lumière Bikes SAS")
    p.add(193, 89, 349, 99, "Numéro", "LB-PO-0310")
    p.add(17, 98, 132, 108, "Des vélos pour tous")
    p.add(193, 105, 349, 115, "Date", "14/02/2025")
    p.add(193, 120, 349, 130, "Date de livraison", "28/02/2025")
    p.add(193, 136, 349, 146, "N° de compte", "ACC-7781")
    p.add(193, 167, 349, 177, "Transporteur", "Rapide Fret 2")
    p.add(17, 113, 123, 192, "8, rue des Lilas", "69001 Lyon", "France", "Tél.: +33 4 00 00 00 00", "achats@lumiere.example")
    p.add(17, 194, 96, 203, "TVA FR00123456789")
    p.add(193, 201, 248, 209, "FOURNISSEUR")
    p.add(384, 201, 477, 209, "ADRESSE DE LIVRAISON")
    p.add(193, 213, 294, 261, "Atelier Dupont SARL", "3 avenue Foch", "75008 Paris", "France")
    p.add(384, 213, 481, 285, "Lumière Bikes SAS", "8, rue des Lilas", "69001 Lyon", "France")
    p.add(462, 312, 550, 321, "Remise", "Montant HT")
    p.add(198, 312, 451, 332, "Réf.", "Désignation", "Qté", "Prix", "unitaire")
    p.add(246, 345, 550, 355, "Pédale route", "40", "12,50 €", "–", "500,00 €")
    p.add(198, 345, 219, 367, "PR-", "T200")
    p.add(246, 377, 550, 387, "Selle confort", "5", "30,00 €", "–", "150,00 €")
    p.add(198, 377, 219, 399, "SC-", "S010")
    p.add(193, 425, 295, 432, "CONDITIONS DE PAIEMENT")
    p.add(409, 429, 550, 439, "Total HT", "650,00 €")
    p.add(193, 437, 240, 447, "45 jours net")
    p.add(409, 451, 550, 461, "Frais de port", "20,00 €")
    p.add(409, 472, 550, 482, "TVA 20 %", "134,00 €")
    p.add(409, 495, 550, 506, "Total TTC", "804,00 €")
    p.add(193, 809, 556, 818, "Bon de commande LB-PO-0310", "Page 1 / 1")
    return reading(p, document_id="doc_po_fr")


def shipping_order_with_details():
    """English shipping order: rows split in a left and a right block, indented detail lines, one row with an EMPTY weight cell."""
    p = Page(1)
    p.add(447, 30, 556, 41, "Polar Freight Goods Inc.")
    p.add(45, 84, 64, 98, "PF")
    p.add(81, 61, 199, 125, "Shipping", "Order")
    p.add(444, 59, 556, 132, "500 North Ave", "60601 Chicago, IL", "USA", "Phone: (555) 010-3000", "ship@polar.example")
    for x, label, value in [(48, "NUMBER", "PF-SO-1200"), (152, "DATE", "02 Apr 2025"), (255, "PICKUP DATE", "03 Apr 2025"),
                            (358, "DELIVER BY", "09 Apr 2025"), (462, "ORDER NO.", "SO12001")]:
        p.add(x, 208, x + 50, 216, label)
        p.add(x, 220, x + 50, 231, value)
    p.add(49, 268, 94, 275, "CONSIGNEE")
    p.add(317, 268, 351, 275, "CARRIER")
    p.add(317, 280, 407, 291, "Blue Line Trucking")
    p.add(49, 280, 126, 328, "Ana Lopez", "4 Calle Mayor", "28001 Madrid", "Spain")
    p.add(45, 363, 550, 372, "Item", "Description", "Qty", "Weight (kg)", "Declared value")
    p.add(45, 383, 197, 393, "TR-0001", "Touring Frame 54")
    p.add(395, 383, 550, 393, "1", "8.40", "$420.00")
    p.add(118, 396, 352, 415, "Steel touring frame with rack mounts", "and mudguard eyelets.")
    p.add(45, 426, 189, 436, "TR-0002", "Rack Bag")
    p.add(395, 426, 550, 436, "1", "$35.00")
    p.add(118, 439, 347, 458, "Waterproof bag for rear racks.")
    p.add(40, 517, 139, 525, "HANDLING INSTRUCTIONS")
    p.add(345, 522, 550, 532, "Packages", "2")
    p.add(40, 529, 275, 539, "Keep dry.")
    p.add(345, 543, 550, 553, "Total weight", "9.10 kg")
    p.add(345, 564, 550, 574, "Declared value", "$455.00")
    p.add(345, 608, 550, 620, "Freight", "$22.50")
    p.add(40, 708, 373, 718, "Shipper signature", "Carrier signature")
    p.add(40, 809, 556, 818, "Shipping Order PF-SO-1200", "Page 1 / 1")
    return reading(p, document_id="doc_so_details")


def grn_modern():
    p = Page(1)
    p.add(46, 55, 68, 71, "QS")
    p.add(197, 47, 554, 76, "GOODS RECEIVED NOTE")
    p.add(197, 81, 333, 91, "Number", "QS-GRN-0777")
    p.add(197, 96, 333, 106, "Date", "03/18/2025")
    p.add(40, 87, 145, 111, "Quarry Sports Ltd", "Built for the climb")
    p.add(197, 112, 333, 122, "Order date", "03/02/2025")
    p.add(197, 127, 333, 137, "PO reference", "PO-QS-0300")
    p.add(197, 143, 333, 153, "Carrier", "Overnight Parcel 9")
    p.add(40, 116, 140, 202, "9 Hill Road", "BS1 0AA Bristol", "United Kingdom", "billing@quarry.example", "VAT GB000000000")
    p.add(40, 224, 77, 232, "SUPPLIER")
    p.add(40, 237, 144, 285, "Orchard Parts Co.", "1 Orchard Way", "90000 Fresno, CA", "United States")
    p.add(45, 311, 550, 320, "Item", "Description", "Ordered", "Received", "Rejected", "Accepted")
    p.add(45, 333, 550, 343, "OP-0010", "Brake Pad Set", "10", "10", "0", "10")
    p.add(45, 355, 550, 365, "OP-0011", "Spoke Key", "4", "3", "1", "2")
    p.add(345, 397, 550, 407, "Total ordered", "14")
    p.add(345, 419, 550, 429, "Total received", "13")
    p.add(40, 564, 363, 589, "Received by", "J. Smith", "Inspected by")
    p.add(40, 809, 556, 818, "Goods Received Note QS-GRN-0777", "Page 1 / 1")
    return reading(p, document_id="doc_grn")


def packing_slip_two_pages():
    """Items continue on page 2 under a REPEATED table header; packages and total weight only on page 2."""
    p1 = Page(1)
    p1.add(46, 55, 68, 71, "MT")
    p1.add(344, 47, 555, 76, "PACKING SLIP")
    p1.add(344, 81, 483, 91, "Number", "MT-PS-0909")
    p1.add(344, 96, 483, 106, "Date", "2025-06-01")
    p1.add(40, 87, 145, 111, "Mountain Trail Co. Ltd", "Gear that lasts")
    p1.add(344, 112, 483, 122, "Order no.", "SO90901")
    p1.add(344, 143, 483, 153, "PO number", "PO-RX-4410")
    p1.add(40, 116, 140, 202, "1 Ridge Lane", "80000 Boulder, CO", "USA", "sales@mtrail.example")
    p1.add(40, 224, 68, 232, "BILL TO")
    p1.add(308, 224, 338, 232, "SHIP TO")
    p1.add(308, 237, 403, 285, "Ridge Outfitters", "Dock 4, 2 Port Rd", "99000 Seaport", "USA")
    p1.add(40, 237, 135, 297, "Ridge Outfitters", "Attn: Accounts", "8 Main St", "99000 Seaport", "USA")
    p1.add(45, 324, 550, 333, "Item", "Description", "Unit", "Ordered", "Shipped")
    y = 345
    for i in range(1, 6):
        p1.add(45, y, 550, y + 10, f"MT-00{i}", f"Climbing Rope {i}0 m", "EA", str(i), str(i))
        y += 22
    p1.add(40, 809, 556, 818, "Packing Slip MT-PS-0909", "Page 1 / 2")
    p2 = Page(2)
    p2.add(46, 55, 68, 71, "MT")
    p2.add(45, 60, 550, 69, "Item", "Description", "Unit", "Ordered", "Shipped")
    p2.add(45, 81, 550, 91, "MT-006", "Carabiner Pack", "EA", "6", "4")
    p2.add(45, 103, 550, 113, "MT-007", "Chalk Bag", "2", "2")          # the Unit cell is EMPTY: no text, no dash
    p2.add(345, 150, 550, 161, "Packages", "3")
    p2.add(345, 172, 550, 182, "Total weight", "18.40 kg")
    p2.add(40, 809, 556, 818, "Packing Slip MT-PS-0909", "Page 2 / 2")
    return reading(p1, p2, document_id="doc_ps_2p")


def two_tables_page():
    """One page with two item tables, each ended by its own summary label."""
    p = Page(1)
    p.add(81, 73, 208, 101, "INVOICE")
    p.add(45, 200, 550, 209, "Item", "Description", "Qty", "Unit price", "Amount")
    p.add(45, 221, 550, 231, "A-1", "Part one", "1", "$1.00", "$1.00")
    p.add(45, 243, 550, 253, "A-2", "Part two", "2", "$2.00", "$4.00")
    p.add(345, 280, 550, 290, "Subtotal", "$5.00")
    p.add(45, 400, 550, 409, "Item", "Description", "Qty", "Unit price", "Amount")
    p.add(45, 421, 550, 431, "B-1", "Service fee", "1", "$9.00", "$9.00")
    p.add(345, 470, 550, 480, "Total", "$14.00")
    return reading(p, document_id="doc_two_tables")


def credit_note_original_invoice():
    p = Page(1)
    p.add(447, 30, 556, 41, "Cedar Supply PLC")
    p.add(81, 61, 161, 125, "Credit", "Note")
    p.add(444, 59, 556, 132, "1 Cedar Row", "LS1 1AA Leeds", "United Kingdom", "accounts@cedar.example")
    for x, label, value in [(48, "NUMBER", "CS-CN-0055"), (177, "DATE", "11 Jan 2025"), (307, "ORIGINAL INVOICE", "CS-INV-0900"),
                            (436, "CUSTOMER ID", "CU-1200")]:
        p.add(x, 208, x + 60, 216, label)
        p.add(x, 220, x + 60, 231, value)
    p.add(49, 268, 77, 275, "BILL TO")
    p.add(49, 280, 161, 340, "Lake Bikes Pty", "2 Shore St", "4000 Brisbane", "Australia")
    p.add(49, 377, 119, 385, "ORIGINAL INVOICE")
    p.add(306, 377, 338, 385, "REASON")
    p.add(49, 390, 105, 400, "CS-INV-0900")
    p.add(306, 390, 398, 400, "Damaged in transit")
    p.add(45, 432, 550, 441, "Item", "Description", "Qty", "Unit price", "Amount")
    p.add(45, 452, 191, 462, "CS-77", "Front Light")
    p.add(349, 452, 550, 462, "1", "$40.00", "$40.00")
    p.add(345, 525, 550, 535, "Subtotal", "$40.00")
    p.add(345, 546, 550, 557, "Tax 8%", "$3.20")
    p.add(345, 569, 550, 581, "Total", "$43.20")
    p.add(40, 809, 556, 818, "Credit Note CS-CN-0055", "Page 1 / 1")
    return reading(p, document_id="doc_cn")
