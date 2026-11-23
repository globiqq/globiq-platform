#!/usr/bin/env python3
"""Static desk-artifact QA only; does NOT render diagrams or validate business policy."""
from pathlib import Path
import json,csv,re
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parent.parent

def loadcsv(rel):
 with (P/rel).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
expected={
 '02_data/DOM_26_RECORD_VS_TRUTH_CROSSWALK.csv':('DOM_ID',26),
 '02_data/SOURCE_CLASS_BOUNDARY_REGISTER.csv':('ID',14),
 '02_data/IR_52_TO_SOURCE_AND_LM_CROSSWALK.csv':('IR_ID',52),
 '03_ai/AO_10_RESEARCH_BOUNDARY_CROSSWALK.csv':('AO_ID',10),
 '04_integrations/IC_26_INTERACTION_BOUNDARY_REGISTER.csv':('IC_ID',26),
 '07_traceability/NT_24_NEGATIVE_CASE_CROSSWALK.csv':('NT_ID',24),
 '07_traceability/ALL_80_BA_REQUIREMENTS_SD05_CROSSWALK.csv':('Requirement_ID',80),
 '07_traceability/HC_12_TO_SD05_MAP.csv':('Handoff_ID',12),
 '06_diagrams/DIAGRAM_REGISTER.csv':('Diagram_ID',8),
 '08_review/FITNESS_TEST_CANDIDATES.csv':('ID',14),
 '08_review/TEN_FAILURE_WALKTHROUGHS.csv':('Scenario_ID',10),
}
checks=[]
for rel,(key,count) in expected.items():
 rows=loadcsv(rel);ids=[r[key] for r in rows]
 assert len(rows)==count,(rel,'count',len(rows),count)
 assert len(ids)==len(set(ids)),(rel,'duplicate IDs')
 checks.append({'check':rel,'result':'PASS','rows':count})
for row in loadcsv('02_data/DOM_26_RECORD_VS_TRUTH_CROSSWALK.csv'):
 assert row['Candidate_Internal_Record_Owner'].startswith('LM-')
for row in loadcsv('07_traceability/ALL_80_BA_REQUIREMENTS_SD05_CROSSWALK.csv'):
 assert row['Original_Build_Authorization']=='NOT AUTHORIZED'
for row in loadcsv('06_diagrams/DIAGRAM_REGISTER.csv'):
 file=P/row['Path']; assert file.exists(),row
 content=file.read_text(encoding='utf-8')
 assert content.strip().startswith('@startuml' if file.suffix=='.puml' else 'flowchart'),str(file)
 if file.suffix=='.puml': assert '@enduml' in content
 checks.append({'check':'diagram-source-'+row['Diagram_ID'],'result':'STATIC_ONLY'})
for schemafile in (P/'05_contracts/schemas').glob('*.schema.json'):
 k=schemafile.name.replace('.schema.json','')
 s=json.loads(schemafile.read_text());Draft202012Validator.check_schema(s)
 val=Draft202012Validator(s,format_checker=None)
 ok=json.loads((P/'05_contracts/examples'/f'{k}.valid.synthetic.json').read_text())
 ko=json.loads((P/'05_contracts/examples'/f'{k}.invalid.synthetic.json').read_text())
 assert val.is_valid(ok),('expected positive failed',k,list(val.iter_errors(ok)))
 assert not val.is_valid(ko),('expected negative passed',k)
 checks.append({'check':'schema-synthetic-'+k,'result':'PASS_VALID_AND_FAIL_INVALID'})
checks.append({'check':'real-AI-evaluations','result':'NOT_EXECUTED'})
checks.append({'check':'end-to-end-integration-tests','result':'NOT_EXECUTED'})
checks.append({'check':'diagram-render-tests','result':'NOT_EXECUTED'})
checks.append({'check':'business-architecture-human-approval','result':'PENDING'})
print(json.dumps({'pass_count':sum(c['result'].startswith('PASS') or c['result']=='STATIC_ONLY' for c in checks),'checks':checks,'scope':'static local files + synthetic JSON schemas ONLY'},indent=2,ensure_ascii=False))
