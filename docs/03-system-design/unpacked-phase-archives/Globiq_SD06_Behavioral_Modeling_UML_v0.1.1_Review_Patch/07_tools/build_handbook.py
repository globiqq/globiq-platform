#!/usr/bin/env python3
"""Recompile the master handbook using the catalog's per-diagram markdown, in original SD-00 order."""
from pathlib import Path
import csv
r=Path(__file__).resolve().parents[1]
with (r/'02_catalog/SD06_DIAGRAM_CATALOG.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
text='# GLOBIQ — SD-06: Master Diagram Explanation Handbook\n\n**Compiled from canonical 45 explainers. v0.1 — exploratory, not approved for build.**\n'
for item in rows:
 text+='\n\n---\n\n'+(r/item['Detailed_Explanation_Path']).read_text(encoding='utf-8').replace('](../../03_diagrams/','](03_diagrams/')
(r/'DIAGRAM_HANDBOOK_ALL.md').write_text(text,encoding='utf-8')
print('Rebuilt handbook from',len(rows),'canonical explanations')
