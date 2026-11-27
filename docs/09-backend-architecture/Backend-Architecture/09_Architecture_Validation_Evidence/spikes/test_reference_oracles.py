"""Executable reference-behavior tests; passing proves only THIS illustrative model."""
import sqlite3
import pytest
from reference_core import ReferenceCore,Caller,Denied,Conflict

@pytest.fixture
def x():
    s=ReferenceCore()
    s.member('u-maker','PERSON-A','org-a','CONTRIBUTOR')
    s.member('u-review','PERSON-R','org-a','REVIEWER')
    s.member('u-duplicate','PERSON-A','org-a','REVIEWER')
    s.member('u-view','PERSON-V','org-a','VIEWER')
    s.member('u-admin','PERSON-D','org-a','ADMIN')
    s.member('u-foreign','PERSON-Z','org-b','REVIEWER')
    s.case('case-a','org-a');s.case('case-b','org-b')
    s.document('invoice-v1','case-a','INVOICE','PERSON-A')
    s.document('packing-v1','case-a','PACKING','PERSON-A')
    s.document('invoice-b','case-b','INVOICE','PERSON-Z')
    return s

def seed(s):
    s.review(Caller('u-review'),'invoice-v1','r1',1)
    s.review(Caller('u-review'),'packing-v1','r2',1)
    s.link(Caller('u-review'),'link-1','invoice-v1','packing-v1','LOT-A')

def test_independent_review_succeeds_with_audit(x):
    x.review(Caller('u-review'),'invoice-v1','r1',1)
    assert x.count('reviews')==1 and x.count('audit')==1

def test_exact_maker_cannot_approve(x):
    with pytest.raises(Denied,match='NOT_ELIGIBLE|MAKER_CHECKER'):
        x.review(Caller('u-maker'),'invoice-v1','r1',1)
    assert x.count('reviews')==0

def test_same_person_second_account_cannot_approve(x):
    with pytest.raises(Denied,match='MAKER_CHECKER'):
        x.review(Caller('u-duplicate'),'invoice-v1','r1',1)

def test_cross_tenant_document_is_denied(x):
    with pytest.raises(Denied):x.review(Caller('u-review'),'invoice-b','r1',1)

def test_admin_grant_not_reviewer_role(x):
    with pytest.raises(Denied):x.review(Caller('u-admin'),'invoice-v1','r1',1)

def test_membership_revoked_at_effect_time(x):
    x.db.execute("UPDATE members SET active=0 WHERE user_id='u-review'")
    with pytest.raises(Denied):x.review(Caller('u-review'),'invoice-v1','r1',1)

def test_new_provenance_revision_rejects_stale_confirmation(x):
    x.db.execute("UPDATE docs SET provenance_revision=2 WHERE id='invoice-v1'")
    with pytest.raises(Conflict,match='PROVENANCE_REVISION'):
        x.review(Caller('u-review'),'invoice-v1','r1',1)

def test_denied_review_rolls_back_without_audit(x):
    with pytest.raises(Denied):x.review(Caller('u-duplicate'),'invoice-v1','r1',1)
    assert x.count('reviews')==x.count('audit')==0

def test_link_requires_both_reviews(x):
    x.review(Caller('u-review'),'invoice-v1','r1',1)
    with pytest.raises(Denied,match='REVIEW_REQUIRED'): x.link(Caller('u-review'),'l1','invoice-v1','packing-v1','LOT-A')

def test_link_maker_of_only_packing_denied(x):
    x.db.execute("UPDATE docs SET maker_person='PERSON-R' WHERE id='packing-v1'")
    x.review(Caller('u-review'),'invoice-v1','r1',1)
    with pytest.raises(Denied,match='MAKER_CHECKER'):
        x.link(Caller('u-review'),'l1','invoice-v1','packing-v1','LOT-A')

def test_compare_requires_link_and_explicit_intent(x):
    seed(x)
    cid=x.compare(Caller('u-maker'),'link-1','key-1',{'rule':'quantity-v1'},'comp-1')
    assert cid=='comp-1' and x.count('comparisons')==1 and x.count('audit')==4

def test_same_key_same_payload_has_one_effect(x):
    seed(x)
    a=x.compare(Caller('u-maker'),'link-1','key-1',{'rule':'quantity-v1'},'comp-1')
    b=x.compare(Caller('u-maker'),'link-1','key-1',{'rule':'quantity-v1'},'comp-2')
    assert a==b=='comp-1' and x.count('comparisons')==1

def test_same_key_new_payload_is_conflict(x):
    seed(x)
    x.compare(Caller('u-maker'),'link-1','key-1',{'rule':'quantity-v1'},'comp-1')
    with pytest.raises(Conflict,match='IDEMPOTENCY_KEY_REUSE'):
        x.compare(Caller('u-maker'),'link-1','key-1',{'rule':'quantity-v2'},'comp-2')
    assert x.count('comparisons')==1

def test_viewer_summary_no_outcome_or_fields(x):
    seed(x)
    x.compare(Caller('u-maker'),'link-1','key-1',{'rule':'quantity-v1'},'comp-1')
    summary=x.viewer(Caller('u-view'),'comp-1')
    assert summary=={'representation':'LIFECYCLE_SUMMARY','comparison':{'execution_state':'COMPLETED','freshness':'CURRENT'}}
    with pytest.raises(Denied):x.detail(Caller('u-view'),'comp-1')

def test_admin_only_no_compare_or_detail(x):
    seed(x)
    with pytest.raises(Denied):x.compare(Caller('u-admin'),'link-1','k',{},'c1')

def test_restrict_rights_blocks_review(x):
    x.db.execute("UPDATE rights SET allowed=0 WHERE doc_id='invoice-v1' AND action='review'")
    with pytest.raises(Denied,match='RIGHT_NOT_QUALIFIED'):x.review(Caller('u-review'),'invoice-v1','r1',1)

def test_hold_blocks_review(x):
    x.hold('invoice-v1','hold-1')
    with pytest.raises(Denied,match='QUALIFICATION_HELD'):x.review(Caller('u-review'),'invoice-v1','r1',1)

def test_hold_blocks_dependent_compare_preserves_history(x):
    seed(x)
    x.compare(Caller('u-maker'),'link-1','k1',{},'c1')
    x.hold('invoice-v1','h1')
    with pytest.raises(Denied,match='QUALIFICATION_HELD'):
        x.compare(Caller('u-maker'),'link-1','k2',{},'c2')
    assert x.count('comparisons')==1
    assert x.detail(Caller('u-maker'),'c1')['comparison_outcome']=='POTENTIAL_DISCREPANCY'

def test_new_version_stales_previous_comparison_not_approve_new_version(x):
    seed(x); x.compare(Caller('u-maker'),'link-1','k1',{},'c1')
    x.new_version('invoice-v1','invoice-v2','PERSON-A')
    assert x.viewer(Caller('u-view'),'c1')['comparison']['freshness']=='STALE'
    assert x.db.execute("SELECT COUNT(*) FROM reviews WHERE doc_id='invoice-v2'").fetchone()[0]==0

def test_reference_job_replay_is_not_duplicate_candidate(x):
    x.add_job('invoice-v1','job1','abc123')
    assert x.claim_job('job1')
    assert x.worker_result('job1','cand1','UNAVAILABLE','invoice-v1','abc123')
    assert not x.worker_result('job1','cand2','UNAVAILABLE','invoice-v1','abc123')
    assert x.count('candidates')==1

def test_reference_job_version_digest_guard(x):
    x.add_job('invoice-v1','job1','abc123');x.claim_job('job1')
    with pytest.raises(Denied,match='WRONG_JOB_VERSION_OR_DIGEST'):
        x.worker_result('job1','cand1','AVAILABLE','invoice-v1','tampered')
    assert x.count('candidates')==0

def test_unknown_job_state_not_assumed_success(x):
    x.add_job('invoice-v1','job1','abc123')
    with pytest.raises(Conflict,match='WRONG_JOB_STATE'):
        x.worker_result('job1','cand1','AVAILABLE','invoice-v1','abc123')

def test_pseudo_concurrent_requests_same_key_produce_one_effect(x):
    import concurrent.futures
    seed(x)
    def call(i):return x.compare(Caller('u-maker'),'link-1','k',{'rule':'v1'},f'c{i}')
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        outs=list(pool.map(call,range(5)))
    assert len(set(outs))==1 and x.count('comparisons')==1

def test_old_link_cannot_create_new_current_comparison_after_new_version(x):
    seed(x); x.compare(Caller('u-maker'),'link-1','k1',{},'c1')
    x.new_version('invoice-v1','invoice-v2','PERSON-A')
    with pytest.raises(Denied,match='NON_CURRENT_LINK_VERSION'):
        x.compare(Caller('u-maker'),'link-1','k2',{},'c2')
    assert x.count('comparisons')==1

def test_replayed_intent_does_not_bypass_new_hold(x):
    seed(x);x.compare(Caller('u-maker'),'link-1','k1',{},'c1')
    x.hold('invoice-v1','h1')
    with pytest.raises(Denied,match='QUALIFICATION_HELD'):
        x.compare(Caller('u-maker'),'link-1','k1',{},'c1')

def test_replayed_intent_does_not_bypass_revoked_right(x):
    seed(x);x.compare(Caller('u-maker'),'link-1','k1',{},'c1')
    x.db.execute("UPDATE rights SET allowed=0 WHERE doc_id='invoice-v1' AND action='compare'")
    with pytest.raises(Denied,match='RIGHT_NOT_QUALIFIED'):
        x.compare(Caller('u-maker'),'link-1','k1',{},'c1')

def test_new_maker_provenance_blocks_old_link_confirmer(x):
    seed(x)
    x.db.execute("UPDATE docs SET maker_person='PERSON-R',provenance_revision=2 WHERE id='invoice-v1'")
    with pytest.raises(Denied,match='LINK_CONFIRMER_NOW_MAKER'):
        x.compare(Caller('u-maker'),'link-1','k2',{},'c2')

def test_synthetic_sqlite_restore_preserves_audit_and_version_refs(x,tmp_path):
    # SQLite-to-SQLite demonstration ONLY. Not an actual PostgreSQL/object-store DR drill.
    seed(x)
    x.compare(Caller('u-maker'),'link-1','k1',{},'c1')
    dest=tmp_path/'restore.db'
    with sqlite3.connect(dest) as b:
        x.db.backup(b)
    with sqlite3.connect(dest) as b:
        assert b.execute("SELECT COUNT(*) FROM audit").fetchone()[0]==x.count('audit')
        assert b.execute("SELECT invoice,packing FROM links WHERE id='link-1'").fetchone()==('invoice-v1','packing-v1')
        assert b.execute("SELECT outcome FROM comparisons WHERE id='c1'").fetchone()[0]=='POTENTIAL_DISCREPANCY'

def test_durable_job_survives_reference_process_recreation(tmp_path):
    path=tmp_path/'jobs.sqlite'
    p1=ReferenceCore(str(path));p1.member('maker','A','org1','CONTRIBUTOR')
    p1.case('case1','org1');p1.document('inv1','case1','INVOICE','A')
    p1.add_job('inv1','j1','digest1');assert p1.claim_job('j1')
    p1.db.close()  # emulate process exit after lease was claimed
    p2=ReferenceCore(str(path))
    assert p2.claim_job('j1') # simplistic re-claim; not a real lease/expiry implementation
    assert p2.worker_result('j1','c1','UNAVAILABLE','inv1','digest1')
    assert p2.count('candidates')==1
