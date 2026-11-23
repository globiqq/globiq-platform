#!/usr/bin/env python3
"""Validate SD09 delivered package only; not rendering or business approval."""
from pathlib import Path
import csv, hashlib, re, json, sys
root=Path(__file__).resolve().parents[1]
checks=[]
def check(name, condition):
 checks.append((name,bool(condition)))
def readcsv(x):
 with (root/x).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
try:
 fs=readcsv('02_reconciliation/INTEGRATED_AUDIT_FINDINGS.csv')
 req=readcsv('01_evidence_audit/BA80_CROSS_PHASE_TRACEABILITY.csv')
 ds=readcsv('04_diagram_review/45_DIAGRAM_RELEASE_AND_REVIEW_REGISTER.csv')
 controls=readcsv('02_reconciliation/ARCHITECTURAL_INVARIANT_SIGNOFF_MATRIX.csv')
 roles=readcsv('06_engineering_handoff/ROLE_SPECIFIC_HANDOFF_INDEX.csv')
 source=readcsv('01_evidence_audit/UPSTREAM_PACKAGE_INTEGRITY.csv')
 q=readcsv('01_evidence_audit/INDEPENDENT_CHECK_RESULTS.csv')
 check('15 unique findings',len(fs)==15 and len({x['Finding_ID'] for x in fs})==len(fs))
 check('80 unique BA requirement records',len(req)==80 and len({x['Requirement_ID'] for x in req})==80)
 check('BA status retained NOT AUTHORIZED',all(x['BA_Status']=='NOT AUTHORIZED' for x in req))
 check('45 diagram rows',len(ds)==45 and len({x['Diagram_ID'] for x in ds})==45)
 check('no build diagram falsely approved',all(x['Implementation_Approval']=='NO' for x in ds))
 check('12 invariant rows',len(controls)==12)
 check('role coverage',len(roles)>=8)
 check('9 source phase ZIPs enumerated',len(source)==9)
 check('all independent checks recorded as passed',all(x['Outcome']=='PASS' for x in q))
 check('4 paired SD09 Mermaid/explainers',all((root/f'08_diagrams/SD09-FL-{n:02}.mmd').is_file() and (root/f'08_diagrams/SD09-FL-{n:02}_EXPLAINER.md').is_file() for n in range(1,5)))
 check('machine summary NOT AUTHORIZED',json.loads((root/'01_evidence_audit/SD09_MACHINE_SUMMARY.json').read_text())['architecture_build_status']=='NOT AUTHORIZED')
 manifest=root/'10_manifests/SD09_PACKAGE_SHA256.txt'
 if manifest.exists():
  good=True
  for ln in manifest.read_text().splitlines():
   m=re.match(r'^([0-9a-f]{64})\s{2,}(.+)$',ln)
   if not m:continue
   p=root/m[2]
   if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=m[1]:good=False
  check('SHA-256 manifests match',good)
except Exception as ex:
 print('FAIL',repr(ex));sys.exit(1)
for name,ok in checks:print(('PASS' if ok else 'FAIL'),name)
sys.exit(0 if all(ok for _,ok in checks) else 2)
