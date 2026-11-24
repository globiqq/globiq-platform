#!/usr/bin/env python3
"""Static integrity checks. Does NOT render or approve diagrams."""
from pathlib import Path
import csv,sys,collections,re
r=Path(__file__).resolve().parents[1]
with (r/'02_catalog/SD06_DIAGRAM_CATALOG.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
errs=[]
if len(rows)!=45:errs.append('Expected 45 rows')
ids=[x['Diagram_ID'] for x in rows]
if len(set(ids))!=len(ids):errs.append('Duplicate IDs')
expected={'Sequence':15,'Activity':15,'State':3,'UseCase':2,'Class':1,'SystemFlow':7,'DataFlow':1,'AIFlow':1}
if collections.Counter(x['Type'] for x in rows)!=expected:errs.append('Wrong type counts')
for item in rows:
 id=item['Diagram_ID']
 for k in ['Source_Code_Path','Detailed_Explanation_Path']:
  p=r/item[k]
  if not p.is_file():errs.append(f'Missing {k}: {p}');continue
  body=p.read_text(encoding='utf-8')
  if id not in body:errs.append(f'ID absent from {k}: {id}')
  if k=='Source_Code_Path' and p.suffix=='.puml' and ('@startuml' not in body or '@enduml' not in body):errs.append(f'Puml envelope: {id}')
  if k=='Source_Code_Path' and p.suffix=='.mmd' and not body.startswith('flowchart'):errs.append(f'Mermaid declaration: {id}')
  if k=='Detailed_Explanation_Path':
   for section in ['## 1.','## 4.','## 5.','## 6.','## 8.','## 9.']:
    if section not in body:errs.append(f'Missing section {section} {id}')
   if item['Original_SD00_Source_Anchors'] not in body:errs.append(f'Source anchor mismatch: {id}')
  if (r/item['Source_Code_Path']).suffix == '.mmd' and 'end\n' in body: errs.append(f'Mermaid bare end statement {id}')
print('Static QA:', 'PASS' if not errs else 'FAIL', f'{len(rows)} diagrams',f'{sum(1 for x in rows if (r/x["Detailed_Explanation_Path"]).exists())} explainers')
for err in errs:print('ERROR',err)
sys.exit(bool(errs))
