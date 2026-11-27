#!/usr/bin/env python3
"""Offline/std-lib-only STATIC verification of a Globiq Backend Implementation Plan copy.
Does NOT execute backend tests, read credentials, call networks, write GitHub, or authorize work.
"""
from pathlib import Path
import sys,csv,hashlib,collections,heapq
ROOT=Path(__file__).resolve().parent.parent

def r(path):
    with (ROOT/path).open('r',newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ok=[]
    def assert_check(cond,msg):
        if not cond:raise AssertionError(msg)
        ok.append(msg)
    pk=r('02_Work_Breakdown/registers/WORK_PACKAGE_MASTER.csv')
    gov=r('03_Agents_Team_Quality/registers/WP_AGENT_GOVERNANCE_MAP.csv')
    E=r('02_Work_Breakdown/registers/DEPENDENCY_EDGES.csv')
    W={x['wp_id']:x for x in pk}; V={x['wp_id']:x for x in gov}
    assert_check(len(pk)==62 and len(W)==62,'62 source WP IDs unique')
    assert_check(len([x for x in pk if x['milestone']!='G'])==53,'53 executable-path candidate WPs')
    assert_check(len([x for x in pk if x['milestone']=='G'])==9,'9 policy-gated WPs')
    assert_check(set(W)==set(V),'62 WPs mapped to governance')
    assert_check(all(W[k]['owner']==V[k]['source_owner'] and W[k]['reviewer']==V[k]['source_reviewer'] and W[k]['gate_status']==V[k]['source_gate_status'] for k in W),'source ownership/reviewer/status unchanged')
    assert_check(len(E)==134 and len([x for x in E if x['to_dependent_wp'].startswith('WP-G-')])==10,'134 dependencies:124 core +10 gated')
    dep_pairs={(e['from_prerequisite_wp'],e['to_dependent_wp']) for e in E}
    assert_check(len(dep_pairs)==len(E),'unique dependency edges')
    assert_check(all(a in W and b in W and a!=b for a,b in dep_pairs),'dependency IDs valid and no self-edge')
    indeg={k:0 for k in W}; a={k:[] for k in W}
    for frm,to in dep_pairs:a[frm].append(to);indeg[to]+=1
    q=[k for k in W if not indeg[k]];heapq.heapify(q);top=[]
    while q:
        n=heapq.heappop(q);top.append(n)
        for y in sorted(a[n]):
            indeg[y]-=1
            if not indeg[y]:heapq.heappush(q,y)
    assert_check(len(top)==62,'dependency graph acyclic')
    exec_order=r('04_Final_Handoff/registers/EXECUTION_ORDER.csv')
    seen={}
    for x in exec_order:seen[x['wp_id']]=int(x['topological_order'])
    assert_check(len(exec_order)==62 and set(seen)==set(W) and all(seen[x]<seen[y] for x,y in dep_pairs),'execution order is valid topological order')
    for path,count in [('OPERATION_TO_WORK_PACKAGE.csv',41),('INVARIANT_TO_WORK_PACKAGE.csv',32),('MODULE_TO_WORK_PACKAGE.csv',12),('SEAM_TO_WORK_PACKAGE.csv',16),('ADR_TO_WORK_PACKAGE.csv',11),('TEST_TO_WORK_PACKAGE.csv',103)]:
        assert_check(len(r('02_Work_Breakdown/registers/'+path))==count,f'{path} covers {count}')
    assert_check(len(r('03_Agents_Team_Quality/registers/QUALITY_GATE_REGISTER.csv'))==16,'16 quality gate proposals')
    gv=r('03_Agents_Team_Quality/registers/GOVERNANCE_TEST_CASES.csv')
    assert_check(len(gv)==24 and all(x['execution_status']=='DESIGNED_NOT_RUN' for x in gv),'24 future governance cases, NOT RUN')
    tests=r('02_Work_Breakdown/registers/TEST_TO_WORK_PACKAGE.csv')
    assert_check(len({t['test_id'] for t in tests})==103 and all(t['source_execution_status']=='NOT_RUN_ON_PRODUCT' and t['planned_status'] in ('DESIGNED_NOT_RUN','GATED_NEGATIVE_TEST_DESIGNED_NOT_RUN') for t in tests),'103 Stage11 tests NOT RUN (92 planned +11 gated)')
    assert_check(all((ROOT/'04_Final_Handoff'/('policy_gates' if k.startswith('WP-G-') else 'task_packets')/(k+'.md')).exists() for k in W),'all 62 individual planning packets present')
    outcomes=r('04_Final_Handoff/registers/WORK_PACKAGE_ACCEPTANCE_LEDGER.csv')
    assert_check(len(outcomes)==62 and all(x['product_test_status']=='NOT_RUN_ON_PRODUCT' and x['approval']=='PENDING_FOUNDER_REVIEW' for x in outcomes),'no task or product test claimed accepted')
    assert_check(len(r('04_Final_Handoff/registers/FINAL_GATES_AND_APPROVALS.csv'))==17,'17 explicit final approval/no-go gates')
    source=r('00_GOVERNANCE/COPIED_SOURCE_FILE_HASHES.csv')
    assert_check(len(source)==65 and all(digest(ROOT/x['path'])==x['sha256'] for x in source),'65 original stage files retained by SHA256')
    manifest=ROOT/'FILE_MANIFEST_SHA256.csv'
    if manifest.exists():
        refs=r('FILE_MANIFEST_SHA256.csv')
        assert_check(all((ROOT/x['path']).is_file() and digest(ROOT/x['path'])==x['sha256'] for x in refs),'package manifest SHA256 all match')
        actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and p.relative_to(ROOT).as_posix()!='FILE_MANIFEST_SHA256.csv'}
        assert_check(actual=={x['path'] for x in refs},'package manifest lists every real file exactly once')
    print(f'STATIC PLAN QA PASS — {len(ok)} checks. This is NOT backend runtime validation.')
    for s in ok:print('PASS',s)
    return 0
if __name__=='__main__':
    try:sys.exit(main())
    except Exception as e:
        print('STATIC QA FAILED:',str(e),file=sys.stderr)
        sys.exit(1)
