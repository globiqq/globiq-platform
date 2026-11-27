#!/usr/bin/env python3
"""Offline STATIC package QA. No backend or PostgreSQL execution is performed."""
from pathlib import Path
from collections import Counter
import csv, hashlib, json, re, sys, ast
try:
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource
except ImportError:
    print('BLOCKED: jsonschema not installed; static contract validation unavailable')
    sys.exit(2)
root=Path(__file__).resolve().parents[1]
def rows(p):
    with (root/p).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
checks=[]
def check(name,success,detail=''):
    checks.append((name,'PASS' if success else 'FAIL',detail))
    print(('PASS' if success else 'FAIL')+' '+name+(' — '+detail if detail else ''))
    return success
ops=rows('registers/OPERATION_TO_ENDPOINT_AND_GUARD.csv')
invars=rows('registers/INVARIANT_ENFORCEMENT_AND_TESTS.csv')
mods=rows('registers/MODULE_PORTS.csv')
ents=rows('registers/ENTITY_TO_PERSISTENCE.csv')
seams=rows('source_registry/STAGE5_INTERACTION_SEAMS.csv')
adrs=rows('source_registry/CANONICAL_ADR_REGISTER.csv')
checks.append(('RUN_SCOPE','INFO','Static artifacts and source Stage6 schema fixtures ONLY'))
check('41 operations',len(ops)==41 and len({x['id'] for x in ops})==41)
check('32 invariant mappings',len(invars)==32 and len({x['id'] for x in invars})==32)
check('12 module ports',len(mods)==12 and len({x['module_id'] for x in mods})==12)
check('36 entity strategies',len(ents)==36 and len({x['concept'] for x in ents})==36)
check('16 source seams',len(seams)==16 and len({x['id'] for x in seams})==16)
check('11 proposed source ADRs',len(adrs)==11 and not any(x.get('approved_at') or x['status'].startswith('ACCEPTED') for x in adrs))
check('all owners exist',all(x['owner'] in {y['module_id'] for y in mods} for x in ops))
check('seam references valid',all(set(x['seams'].split(',')) <= {y['id'] for y in seams} for x in ops))
blockedids=['O06','O07','O08','O29','O30','O38']
check('blocked actions have no public route',all(not next(x for x in ops if x['id']==oid)['surface_status'].startswith('PUBLIC') for oid in blockedids))
check('no AI human approval route',next(x for x in ops if x['id']=='O18')['surface_status']=='INTERNAL_ONLY')
check('viewer separate GET',next(x for x in ops if x['id']=='O26')['path_candidate'].endswith('lifecycle-summary'))
tests=rows('registers/STAGE11_RUNTIME_TEST_PLAN.csv')
check('runtime test plan complete',len(tests)>=80 and all(x['status']=='NOT_RUN_ON_PRODUCT' for x in tests),str(len(tests))+' tests NOT_RUN')
api=json.loads((root/'proposed_openapi.json').read_text(encoding='utf-8'))
check('OpenAPI non-deployable mark',api['x-status']=='PROPOSED_NON_DEPLOYABLE' and api['servers'][0]['url'].endswith('.invalid'))
check('OpenAPI excludes blocked mutations',not any(z['operationId'].startswith(('O29_','O30_','O08_','O38_')) for route in api['paths'].values() for z in route.values()))
check('OpenAPI auth required on all defined operations',all(x.get('security') for route in api['paths'].values() for x in route.values()))
sdir=root/'source_stage6_contracts'/'schemas';edir=root/'source_stage6_contracts'/'examples'
check('Stage6 schemas count',len(list(sdir.glob('*.json')))==13)
check('Stage6 fixture count',len(list(edir.glob('*.json')))==13)
schema_dicts=[json.loads(p.read_text()) for p in sorted(sdir.glob('*.json'))]
registry=Registry().with_resources((schema['$id'],Resource.from_contents(schema)) for schema in schema_dicts)
valid=0
for p in sorted(sdir.glob('*.json')):
  name=p.name.removesuffix('.schema.json')
  schema=json.loads(p.read_text())
  Draft202012Validator.check_schema(schema)
  fixture=json.loads((edir/(name+'.synthetic.json')).read_text())
  Draft202012Validator(schema,registry=registry).validate(fixture)
  valid+=1
check('source schema example pairs validate',valid==13,str(valid)+' valid pairs')
viewer=json.loads((sdir/'viewer_lifecycle.schema.json').read_text())
vexample=json.loads((edir/'viewer_lifecycle.synthetic.json').read_text())
from copy import deepcopy
bad=deepcopy(vexample);bad['comparison']['comparison_outcome']='MATCHED'
check('viewer outcome field rejects',not Draft202012Validator(viewer,registry=registry).is_valid(bad))
bad=deepcopy(vexample);bad['comparison']['supplier_name']='Fake'
check('viewer supplier field rejects',not Draft202012Validator(viewer,registry=registry).is_valid(bad))
ai_schema=json.loads((sdir/'extraction_result.schema.json').read_text())
ai_example=json.loads((edir/'extraction_result.synthetic.json').read_text())
bad=deepcopy(ai_example);bad['approved']=True
check('AI approval field rejects',not Draft202012Validator(ai_schema,registry=registry).is_valid(bad))
# compare copied fixture sources only via saved upstream Stage6 source hash? local fixture bytes unaffected checked by manifest
sql=(root/'sql/postgresql_candidate_core.sql').read_text()
check('SQL candidate marked not executed',sql.startswith('-- GLOBIQ STAGE11 CONDITIONAL SQL CANDIDATE ONLY'))
check('SQL partial membership index included','uq_one_active_org_per_user' in sql)
check('SQL audit/holds separate','CREATE TABLE decision_audit_records' in sql and 'CREATE TABLE qualification_holds' in sql and 'CREATE TABLE comparison_runs' in sql)
check('SQL script ends at transaction boundary',sql.strip().endswith('COMMIT;'))
# only PY syntax compile, not import/untrusted execution
ast.parse((root/'design/ports_reference.py').read_text())
check('port typing syntax valid',True)
failed=[x for x in checks if x[1]=='FAIL']
print('STATIC_QA_SUMMARY', {'passed':sum(x[1]=='PASS' for x in checks),'failed':len(failed),'scope':'NOT_PRODUCT_RUNTIME_VALIDATION'})
sys.exit(1 if failed else 0)
