from pathlib import Path
import csv,hashlib,json,re,zipfile
root=Path(__file__).resolve().parents[1]
read=lambda p:(root/p).read_text(encoding="utf-8")
with (root/'07_diagrams/DIAGRAM_CATALOG.csv').open(encoding='utf-8-sig',newline='') as f: catalog=list(csv.DictReader(f))
with (root/'08_review/HC_12_OPERABILITY_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='') as f: hc=list(csv.DictReader(f))
with (root/'08_review/QAS_30_OPERABILITY_STUDY_INDEX.csv').open(encoding='utf-8-sig',newline='') as f: qas=list(csv.DictReader(f))
checks={}
checks['diagram_source_explainer_pairs']=len(catalog)==10 and all((root/r['Source_path']).is_file() and (root/r['Explainer_path']).is_file() for r in catalog)
checks['unique_diagram_ids']=len({r['Diagram_ID'] for r in catalog})==len(catalog)
checks['hc_01_through_12']=set(r['HC_ID'] for r in hc)=={f'HC-{i:02d}' for i in range(1,13)}
checks['q as_01_through_30'.replace(' ','')]=set(r['QAS_ID'] for r in qas)=={f'QAS-{i:02d}' for i in range(1,31)}
checks['all_mermaid_have_flowchart']=all('flowchart' in read(r['Source_path']) for r in catalog if r['Type']=='mermaid')
checks['all_plantuml_wrapped']=all('@startuml' in read(r['Source_path']) and '@enduml' in read(r['Source_path']) for r in catalog if r['Type']=='plantuml')
checks['explainer_ids_and_steps']=all(r['Diagram_ID'] in read(r['Explainer_path']) and '**Step 6:**' in read(r['Explainer_path']) for r in catalog)
checks['handbook_complete']=all(r['Diagram_ID'] in read('07_diagrams/DIAGRAM_HANDBOOK_ALL.md') for r in catalog)
checks['all_anchors_not_empty']=all(r['Anchors'] for r in catalog)
checks['rights_timeout_unknown_covered']=all(term in read('03_runtime/SAFE_DEGRADATION_AND_CONSISTENCY.md') for term in ['EFFECT_UNKNOWN','Rights','AI'])
checks['no_lana_b_approval']=all(r['Status']=='CANDIDATE / NOT RENDERED' for r in catalog)
checks['recovery_targets_unset']=all(r['RTO']=='Unset' and r['RPO']=='Unset' for r in csv.DictReader((root/'05_recovery/RECOVERY_OBJECTIVES_AND_DEPENDENCIES.csv').open(encoding='utf-8-sig',newline='')))
fail=[x for x,v in checks.items() if not v]
result={'scope':'Static documentation consistency checks only; not real renderer or runtime tests','checks':checks,'passed':sum(checks.values()),'total':len(checks),'failed':fail,'render_status':'NOT EXECUTED','runtime_fault_tests':'NOT EXECUTED','review_status':'PENDING'}
(root/'09_handoff/STATIC_QA_RESULTS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(0 if not fail else 1)
