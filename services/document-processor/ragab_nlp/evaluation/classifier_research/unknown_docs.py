"""AUTHOR-WRITTEN synthetic documents of types the classifier was NOT trained on (open-set evaluation material).

NOT real documents, NOT human-reviewed, and generated from my own idea of what these documents look like: they test whether the
classifier abstains or forces a known class; they say nothing about real Bills of Lading etc. Company names, numbers and dates are invented.

  trade_unknown : proforma invoice, packing list, bill of lading, air waybill, letter of credit, certificate of origin, customs declaration
                  (all are in Globiq's scope but NOT in the trained taxonomy; `packing_list` is deliberately NOT mapped to `packing_slip`)
  non_trade     : meeting minutes, cover letter, job posting, recipe, product brochure, news article, lease agreement, travel itinerary
Each type is produced in English and French variants with different layouts. Reading-style dicts (page text + blocks + boxes).
"""
import sys

sys.dont_write_bytecode = True

import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "fixtures"))
import synthetic_docs as S  # noqa: E402

COMPANIES = ["Oakridge Freight Ltd", "Sunvale Trading SA", "Nordhaven Export AB", "Bluepeak Logistics GmbH", "Marlowe Textiles Inc", "Castellane Import SARL"]
CITIES = ["Rotterdam", "Hamburg", "Antwerp", "Le Havre", "Casablanca", "Singapore", "Mombasa"]
ITEMS_EN = ["Cotton fabric rolls", "Steel brackets", "Ceramic tiles", "Olive oil cartons", "Plastic crates", "Leather gloves"]
ITEMS_FR = ["Rouleaux de tissu coton", "Supports en acier", "Carreaux de ceramique", "Cartons d'huile d'olive", "Caisses en plastique", "Gants en cuir"]

TRADE = {
    "proforma_invoice": {"en": "PROFORMA INVOICE", "fr": "FACTURE PROFORMA",
                         "labels_en": ["Proforma no.", "Date", "Validity", "Incoterms", "Payment terms", "Buyer"], "labels_fr": ["N° proforma", "Date", "Validite", "Incoterms", "Conditions de paiement", "Acheteur"],
                         "cols_en": ["Item", "Description", "Qty", "Unit price", "Amount"], "cols_fr": ["Article", "Designation", "Qte", "Prix unitaire", "Montant"],
                         "note_en": "This proforma invoice is not a request for payment and is issued for customs and credit purposes only.",
                         "note_fr": "Cette facture proforma ne constitue pas une demande de paiement et est emise a des fins douanieres et de credit."},
    "packing_list": {"en": "PACKING LIST", "fr": "LISTE DE COLISAGE",
                     "labels_en": ["Packing list no.", "Date", "Shipper", "Consignee", "Port of loading", "Port of discharge"], "labels_fr": ["N° colisage", "Date", "Expediteur", "Destinataire", "Port de chargement", "Port de dechargement"],
                     "cols_en": ["Pkg no.", "Description", "Quantity", "Net weight kg", "Gross weight kg", "Dimensions"], "cols_fr": ["Colis", "Designation", "Quantite", "Poids net kg", "Poids brut kg", "Dimensions"],
                     "note_en": "Total packages and total weights are shown at the end of this list. Marks and numbers as per bill of lading.",
                     "note_fr": "Le nombre total de colis et les poids totaux figurent a la fin de cette liste. Marques et numeros selon le connaissement."},
    "bill_of_lading": {"en": "BILL OF LADING", "fr": "CONNAISSEMENT",
                       "labels_en": ["B/L number", "Shipper", "Consignee", "Notify party", "Vessel / voyage", "Port of loading", "Port of discharge"], "labels_fr": ["N° connaissement", "Chargeur", "Destinataire", "Partie a notifier", "Navire / voyage", "Port de chargement", "Port de dechargement"],
                       "cols_en": ["Marks and numbers", "Number and kind of packages", "Description of goods", "Gross weight", "Measurement"], "cols_fr": ["Marques et numeros", "Nombre et nature des colis", "Designation des marchandises", "Poids brut", "Volume"],
                       "note_en": "Shipped on board in apparent good order and condition. Freight prepaid. Carrier's terms and conditions on reverse apply. Original bills of lading issued: 3.",
                       "note_fr": "Embarque a bord en apparente bonne condition. Fret paye d'avance. Les conditions du transporteur au verso s'appliquent. Nombre d'originaux emis : 3."},
    "air_waybill": {"en": "AIR WAYBILL", "fr": "LETTRE DE TRANSPORT AERIEN",
                    "labels_en": ["AWB number", "Shipper", "Consignee", "Airport of departure", "Airport of destination", "Flight / date"], "labels_fr": ["N° LTA", "Expediteur", "Destinataire", "Aeroport de depart", "Aeroport de destination", "Vol / date"],
                    "cols_en": ["Pieces", "Gross weight", "Chargeable weight", "Rate", "Nature and quantity of goods"], "cols_fr": ["Colis", "Poids brut", "Poids taxable", "Tarif", "Nature et quantite des marchandises"],
                    "note_en": "Not negotiable. Issued by the carrier or its agent. Handling information: keep dry.", "note_fr": "Non negociable. Emis par le transporteur ou son agent. Instructions : tenir au sec."},
    "letter_of_credit": {"en": "IRREVOCABLE DOCUMENTARY CREDIT", "fr": "CREDIT DOCUMENTAIRE IRREVOCABLE",
                         "labels_en": ["Credit number", "Applicant", "Beneficiary", "Issuing bank", "Expiry date", "Amount"], "labels_fr": ["N° credit", "Donneur d'ordre", "Beneficiaire", "Banque emettrice", "Date d'expiration", "Montant"],
                         "cols_en": [], "cols_fr": [],
                         "note_en": "Documents required: commercial invoice in triplicate, full set of clean on board bills of lading, packing list, certificate of origin. Presentation within 21 days after shipment. This credit is subject to UCP 600.",
                         "note_fr": "Documents requis : facture commerciale en trois exemplaires, jeu complet de connaissements a bord, liste de colisage, certificat d'origine. Presentation sous 21 jours apres l'expedition. Ce credit est soumis aux RUU 600."},
    "certificate_of_origin": {"en": "CERTIFICATE OF ORIGIN", "fr": "CERTIFICAT D'ORIGINE",
                              "labels_en": ["Certificate no.", "Exporter", "Consignee", "Country of origin", "Means of transport", "Remarks"], "labels_fr": ["N° certificat", "Exportateur", "Destinataire", "Pays d'origine", "Moyen de transport", "Observations"],
                              "cols_en": ["Item no.", "Marks and numbers", "Description of goods", "Quantity"], "cols_fr": ["N° article", "Marques et numeros", "Designation des marchandises", "Quantite"],
                              "note_en": "The undersigned hereby certifies that the goods described above originate in the country shown. Certified by the chamber of commerce.",
                              "note_fr": "Le soussigne certifie que les marchandises designees ci-dessus sont originaires du pays indique. Certifie par la chambre de commerce."},
    "customs_declaration": {"en": "CUSTOMS DECLARATION", "fr": "DECLARATION EN DOUANE",
                            "labels_en": ["Declaration no.", "Declarant", "Exporter", "Importer", "Customs office", "Country of destination"], "labels_fr": ["N° declaration", "Declarant", "Exportateur", "Importateur", "Bureau de douane", "Pays de destination"],
                            "cols_en": ["HS code", "Description of goods", "Country of origin", "Net mass", "Customs value"], "cols_fr": ["Code SH", "Designation des marchandises", "Pays d'origine", "Masse nette", "Valeur en douane"],
                            "note_en": "I declare that the particulars given in this declaration are correct and complete. Duties and taxes assessed as shown.",
                            "note_fr": "Je declare que les renseignements fournis dans cette declaration sont exacts et complets. Droits et taxes etablis comme indique."},
}

NON_TRADE = {
    "meeting_minutes": ("MEETING MINUTES", "Attendees: Alice, Bruno, Chen, Dana. Agenda: project status, budget review, next steps. Decisions: the budget is approved; the release is moved to the next quarter. Action items: Bruno to update the roadmap by Friday; Dana to book the review meeting."),
    "cover_letter": ("COVER LETTER", "Dear hiring manager, I am writing to apply for the position of data analyst advertised on your website. I have five years of experience with reporting tools and statistics. I would welcome the opportunity to discuss my application. Yours sincerely, Jordan Lee."),
    "job_posting": ("JOB POSTING", "We are looking for a warehouse supervisor. Responsibilities: managing a team of twelve, planning shifts, ensuring safety rules. Requirements: three years of experience, good communication, forklift licence. We offer a competitive salary, training and health insurance. Apply before the end of the month."),
    "recipe": ("TOMATO SOUP RECIPE", "Ingredients: 1 kg ripe tomatoes, 1 onion, 2 cloves of garlic, olive oil, basil, salt and pepper. Method: chop the onion and garlic and fry gently. Add the tomatoes and simmer for twenty minutes. Blend until smooth and season to taste. Serves four."),
    "product_brochure": ("PRODUCT BROCHURE", "Introducing the new TrailMax mountain bike. Lightweight aluminium frame, 21 gears, hydraulic disc brakes and a one year warranty. Available in three colours. Visit our stores to take a test ride. Specifications are subject to change without notice."),
    "news_article": ("LOCAL NEWS", "The city council voted on Tuesday to extend the tram line to the northern district. The project, expected to take three years, will cost an estimated fifty million. Residents welcomed the decision, although some raised concerns about construction noise."),
    "lease_agreement": ("RESIDENTIAL LEASE AGREEMENT", "This lease is made between the landlord and the tenant for the premises described below. The term is twelve months. The tenant shall pay the monthly rent in advance and keep the premises clean. Either party may terminate the lease with two months written notice."),
    "travel_itinerary": ("TRAVEL ITINERARY", "Day 1: arrival in Lisbon, hotel check-in, evening walk in the old town. Day 2: guided tour of the castle and the museum. Day 3: day trip to the coast, lunch by the sea. Day 4: departure. Hotel and transfers are included."),
}


def _page_from_blocks(blocks, layout):
    p = S.Page(1)
    for (x0, y0, x1, y1, lines) in blocks:
        p.add(x0, y0, x1, y1, *lines)
    return p


def trade_doc(kind, lang, seed):
    rng = random.Random(f"{kind}{lang}{seed}")
    spec = TRADE[kind]
    title, labels, cols = spec[lang], spec[f"labels_{lang}"], spec[f"cols_{lang}"]
    items = ITEMS_EN if lang == "en" else ITEMS_FR
    layout = seed % 3
    comp = rng.choice(COMPANIES)
    blocks = []
    if layout == 0:     # title top-left, company top-right, key/value grid, table, note
        blocks.append((60, 50, 320, 80, [title])); blocks.append((380, 40, 556, 70, [comp, f"{rng.choice(CITIES)}"]))
    elif layout == 1:   # company first, title below
        blocks.append((60, 40, 320, 60, [comp])); blocks.append((60, 90, 420, 125, [title]))
    else:               # centred title, no company block at the top
        blocks.append((150, 45, 450, 85, [title]))
    y = 160
    for i, lab in enumerate(labels):
        x = 60 + (i % 2) * 260
        if i % 2 == 0 and i:
            y += 38
        blocks.append((x, y, x + 200, y + 10, [lab])); blocks.append((x, y + 13, x + 220, y + 25, [f"{rng.choice(['AB','XK','TR','MQ'])}-{rng.randint(1000, 99999)}" if "no" in lab.lower() or "n°" in lab.lower() else rng.choice([comp, rng.choice(CITIES), f"{rng.randint(1, 28)}/{rng.randint(1, 12)}/2025"])]))
    y += 70
    if cols:
        blocks.append((55, y, 556, y + 12, cols)); y += 24
        for _ in range(rng.randint(3, 6)):
            blocks.append((55, y, 556, y + 12, [f"{rng.randint(1, 9)}", rng.choice(items), f"{rng.randint(10, 500)}", f"{rng.randint(10, 900)}.00"])); y += 16
        y += 14
    blocks.append((60, y, 540, y + 40, [spec[f"note_{lang}"]]))
    blocks.append((60, 790, 400, 802, [f"Page 1 / 1"]))
    return S.reading(_page_from_blocks(blocks, layout), document_id=f"unk_{kind}_{lang}_{seed}")


def non_trade_doc(kind, seed):
    rng = random.Random(f"{kind}{seed}")
    title, body = NON_TRADE[kind]
    words = body.split(". ")
    blocks = [(60 if seed % 2 == 0 else 150, 50, 450, 80, [title]), (60, 120, 540, 150, [rng.choice(COMPANIES)])]
    y = 190
    for s in words:
        blocks.append((60, y, 540, y + 24, [s.strip() + "."])); y += 40
    return S.reading(_page_from_blocks(blocks, 0), document_id=f"nt_{kind}_{seed}")


def build(seeds=3):
    docs = []
    for kind in TRADE:
        for lang in ("en", "fr"):
            for s in range(seeds):
                docs.append({"key": f"unk_{kind}_{lang}_{s}", "group": "trade_unknown", "type": kind, "locale": lang, "reading": trade_doc(kind, lang, s)})
    for kind in NON_TRADE:
        for s in range(2):
            docs.append({"key": f"nt_{kind}_{s}", "group": "non_trade", "type": kind, "locale": "en", "reading": non_trade_doc(kind, s)})
    return docs


if __name__ == "__main__":
    ds = build()
    print(len(ds), "documents;", sum(d["group"] == "trade_unknown" for d in ds), "trade-unknown,", sum(d["group"] == "non_trade" for d in ds), "non-trade")
