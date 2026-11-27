#!/usr/bin/env python3
"""Stage10 package structural QA only; never a product architecture test."""
from pathlib import Path
import csv, io, sys, hashlib
base=Path(__file__).resolve().parent.parent

def rows(name):
    with (base/name).open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def unique(items,key):
    keys=[x[key] for x in items]
    assert len(keys)==len(set(keys)),(key,'duplicate')

assert len(rows('registers/ADR_SOURCE_CROSSWALK.csv'))==16
assert len(rows('registers/CANONICAL_ADR_REGISTER.csv'))==11
assert len(rows('registers/STAGE6_OPERATION_BASELINE.csv'))==41
assert len(rows('registers/STAGE4_INVARIANT_GATE.csv'))==32
assert len(rows('registers/STAGE5_MODULE_BASELINE.csv'))==12
assert len(rows('registers/STAGE5_SEAM_BASELINE.csv'))==16
assert len(rows('registers/STAGE7_DRIVER_TRACE.csv'))==16
assert len(rows('registers/STAGE8_PRODUCT_TEST_GATE.csv'))==80
assert len(rows('registers/STAGE9_SPIKE_ACCEPTANCE_REGISTER.csv'))==9
assert len(rows('registers/STAGE9_RISK_DISPOSITION.csv'))==14
assert len(rows('registers/OPEN_GATE_AND_ESCALATION_REGISTER.csv'))==12
assert len(rows('registers/STAGE9_QUALITY_GATE_REGISTER.csv'))==14
assert len([r for r in rows('registers/FOUNDER_POLICY_DECISION_PRESERVATION.csv') if r['upstream_status']=='ACCEPTED'])==30
assert all(r['stage10_status']=='CONDITIONAL_NOT_ACCEPTED' for r in rows('registers/ADR_SOURCE_CROSSWALK.csv'))
assert all(r['approved_at']=='' for r in rows('registers/CANONICAL_ADR_REGISTER.csv'))
assert all(r['stage10_product_status']=='NOT_EXECUTED_ON_GLOBIQ_BACKEND' for r in rows('registers/STAGE8_PRODUCT_TEST_GATE.csv'))
assert all(r['validated_exit']=='NO' for r in rows('registers/STAGE9_SPIKE_ACCEPTANCE_REGISTER.csv'))
for r in rows('registers/CANONICAL_ADR_REGISTER.csv'):
    assert r['status'] in ['RECOMMENDED_UNVALIDATED','DEFERRED_TECH_SELECTION','RECOMMENDED_POLICY_GATED','RECOMMENDED_SCOPE_GATED']
    assert (base/'adrs'/f"{r['id']}.md").is_file()
unique(rows('registers/CANONICAL_ADR_REGISTER.csv'),'id')
unique(rows('registers/ADR_SOURCE_CROSSWALK.csv'),'source_adr')
unique(rows('registers/STAGE6_OPERATION_BASELINE.csv'),'operation_id')
unique(rows('registers/STAGE4_INVARIANT_GATE.csv'),'invariant_id')
unique(rows('registers/STAGE8_PRODUCT_TEST_GATE.csv'),'test_id')
ids={r['id'] for r in rows('registers/CANONICAL_ADR_REGISTER.csv')}
assert all(set(r['stage10_canonical'].split(';'))<=ids for r in rows('registers/ADR_SOURCE_CROSSWALK.csv'))
assert all((base/x).exists() for x in ['evidence/STAGE9_ORIGINAL_PYTEST_RUN.log','evidence/STAGE9_ORIGINAL_SPIKE_VERDICTS.csv'])
assert '72 passed, 1 xfailed' in (base/'evidence/STAGE9_ORIGINAL_PYTEST_RUN.log').read_text()
print('STAGE10 STATIC PACKAGE QA PASS: counts/uniqueness/provenance/status guards/ADRs/evidence source check')
print('WARNING: This does NOT execute product-level tests, product DB, framework A/B, recovery or security acceptance.')
