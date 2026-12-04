"""Render real text-based dataset PDFs with Understanding's REGIONS drawn on top, for MANUAL review (OI-22 / Phase 3).

Not an automated test: a person looks at the PNG files and writes the findings down
(evaluation/results/manual_review_regions_parties.md).

  colours : green = item-table header, light green = item row (numbered), cyan = detail line of a row,
            blue = party heading -> its linked block (line drawn between them), red = issuer candidate,
            orange = summary, violet = notes/signature section, grey = metadata, black thin = unassigned,
            magenta = page furniture (footer, page marker, repeated)
  text    : row numbers, party heading id and role, issuer outcome

Documents come from the Reading cache and their PDFs from the Intake folder in the OS temp folder; nothing is downloaded.

Run (from the project root):
    python ragab_nlp/evaluation/region_review_render.py --out-dir <folder for the PNG files> [--stems a,b,c]
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import tempfile
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "understanding"))
import pipeline  # noqa: E402

CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_eval_cache"
PDFS = Path(tempfile.gettempdir()) / "ragab_nlp_intake"
DEFAULT = ["test__invoice__4459", "validation__invoice__0", "test__purchase_order__0", "train__purchase_order__1153",
           "test__packing_slip__4995", "train__packing_slip__10512", "test__shipping_order__4403", "train__shipping_order__14072",
           "test__credit_note__4412", "test__goods_received_note__0", "train__packing_slip__23365", "validation__credit_note__0"]
C = {"header": (0.0, 0.55, 0.0), "row": (0.45, 0.85, 0.3), "detail": (0.0, 0.75, 0.85), "party": (0.1, 0.2, 0.95),
     "issuer": (0.9, 0.05, 0.05), "summary": (0.95, 0.5, 0.0), "section": (0.6, 0.2, 0.8), "metadata": (0.5, 0.5, 0.5),
     "unassigned": (0.0, 0.0, 0.0), "page_furniture": (0.9, 0.1, 0.8)}


def render(stem, out_dir, config):
    reading = json.loads((CACHE / f"{stem}.json").read_text(encoding="utf-8"))
    pdf = PDFS / f"{reading['document_id']}.pdf"
    if not pdf.exists():
        return [f"{stem}: PDF not in the Intake folder"]
    u = pipeline.understand(reading, config)
    roles = {c["region_id"]: role for role, r in u["parties"]["roles"].items() for c in r["candidates"]}
    notes = [f"{stem}: type={u['type_resolution']['detected_type']} issuer={u['parties']['issuer']['outcome']} "
             f"tables={[(t['table_id'], t['row_count'], t['end']['reason']) for t in u['item_tables']]}"]
    with pymupdf.open(pdf) as doc:
        for upage in u["pages"]:
            page = doc[upage["page_number"] - 1]
            blocks = {b["order"]: b for b in reading["pages"][upage["page_number"] - 1]["blocks"]}
            for e in upage["zones"]:
                reg = e["region"]
                kind = reg["type"]
                colour = C.get(reg.get("part") if kind == "item_table" else kind, C["unassigned"])
                rect = pymupdf.Rect(blocks[e["block_order"]]["bbox"])
                page.draw_rect(rect, color=colour, width=0.4 if kind == "unassigned" else 1.2)
                if kind == "item_table" and reg.get("part") == "row":
                    page.insert_text((rect.x0 - 9, rect.y0 + 7), str(reg["row_index"] + 1), fontsize=6, color=colour)
                if kind == "issuer":
                    page.insert_text((rect.x0, rect.y0 - 1), f"issuer:{reg['outcome']}", fontsize=5, color=colour)
            for r in u["parties"]["regions"]:
                if r["page_number"] != upage["page_number"]:
                    continue
                lab = pymupdf.Rect(r["label_bbox"])
                page.insert_text((lab.x0, lab.y0 - 1), f"{r['label_id']}->{roles.get(r['region_id'], r['semantic'])}", fontsize=5, color=C["party"])
                if r["value"]:
                    val = pymupdf.Rect(r["value"]["bbox"])
                    page.draw_line(lab.bl, val.tl, color=C["party"], width=0.8)
            page.get_pixmap(dpi=110).save(str(Path(out_dir) / f"{stem}_p{upage['page_number']}.png"))
    return notes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--stems")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    Path(args.out_dir).mkdir(parents=True, exist_ok=True)
    config = pipeline.load_config(type_method="rules_baseline")
    for stem in (args.stems.split(",") if args.stems else DEFAULT):
        for line in render(stem, args.out_dir, config):
            print(line)


if __name__ == "__main__":
    main()
