#!/usr/bin/env python3
"""Structural source validation only. NOT runtime security, rendering or compliance."""
from pathlib import Path
import csv,json,sys
r=Path(__file__).resolve().parents[1]

def rows(rel):
 with (r/rel).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
t=rows('02_threat_model/THREAT_SCENARIOS_24.csv')
a=rows('02_threat_model/ASSET_AND_TRUST_REGISTER.csv')
c=rows('03_security_controls/CONTROL_SEAMS_12.csv')
v=rows('06_verification/SECURITY_NEGATIVE_TEST_PLAN_24.csv')
q=rows('04_quality_and_reliability/QUALITY_FITNESS_CANDIDATES_14.csv')
e=[]
for key,l,expected in [('threats',t,24),('assets',a,10),('controls',c,12),('tests',v,24),('quality',q,14)]:
 if len(l)!=expected:e.append((key,len(l),expected))
ids={x['Threat_ID'] for x in t}
for x in v:
 if x['Threat_ID'] not in ids:e.append('Unknown threat '+x['Threat_ID'])
for i in range(1,6):
 id=f'SD07-FL-{i:02d}'
 for suff in ['.mmd','_EXPLAINER.md']:
  if not (r/'05_diagrams'/(id+suff)).exists():e.append('Missing '+id+suff)
assert not e,e
print('SD07 static integrity: PASS 24 threats, 10 assets, 12 controls, 24 tests, 14 quality candidates, 5 diagram-explainer pairs; renderer and execution NOT RUN')
