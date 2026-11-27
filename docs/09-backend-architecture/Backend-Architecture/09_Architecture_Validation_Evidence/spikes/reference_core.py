"""SYNTHETIC REFERENCE EXPERIMENT ONLY; not Globiq production code.

Tiny SQLite-backed bounded-domain model for exercising selected P0 security
and consistency *oracles*. Deliberately not PostgreSQL, Django, or production
trade semantics. Never feed it real customer material.
"""
from __future__ import annotations
from dataclasses import dataclass
import json
import sqlite3
import threading
from hashlib import sha256
from typing import Optional


class Denied(Exception):
    pass


class Conflict(Exception):
    pass


@dataclass(frozen=True)
class Caller:
    user_id: str


class ReferenceCore:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.db.executescript("""
          PRAGMA foreign_keys=ON;
          CREATE TABLE IF NOT EXISTS members(user_id TEXT PRIMARY KEY, person_id TEXT NOT NULL,
            org TEXT NOT NULL, role TEXT NOT NULL, active INTEGER NOT NULL);
          CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY, org TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS docs(id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases(id),
            kind TEXT NOT NULL, version INTEGER NOT NULL, maker_person TEXT NOT NULL,
            provenance_revision INTEGER NOT NULL DEFAULT 1, current INTEGER NOT NULL DEFAULT 1);
          CREATE TABLE IF NOT EXISTS rights(doc_id TEXT NOT NULL REFERENCES docs(id), action TEXT NOT NULL,
            allowed INTEGER NOT NULL, PRIMARY KEY(doc_id,action));
          CREATE TABLE IF NOT EXISTS reviews(id TEXT PRIMARY KEY, doc_id TEXT NOT NULL REFERENCES docs(id),
            reviewer_person TEXT NOT NULL, provenance_revision INTEGER NOT NULL);
          CREATE TABLE IF NOT EXISTS links(id TEXT PRIMARY KEY, invoice TEXT NOT NULL REFERENCES docs(id),
            packing TEXT NOT NULL REFERENCES docs(id), scope TEXT NOT NULL,
            confirmer_person TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS holds(id TEXT PRIMARY KEY, doc_id TEXT NOT NULL REFERENCES docs(id), active INTEGER NOT NULL);
          CREATE TABLE IF NOT EXISTS comparisons(id TEXT PRIMARY KEY, link_id TEXT NOT NULL REFERENCES links(id),
            outcome TEXT NOT NULL, freshness TEXT NOT NULL DEFAULT 'CURRENT',
            requester TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS intents(org TEXT NOT NULL, actor TEXT NOT NULL, key TEXT NOT NULL,
            payload_digest TEXT NOT NULL, result_id TEXT NOT NULL,
            PRIMARY KEY(org,actor,key));
          CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, doc_id TEXT NOT NULL REFERENCES docs(id),
            state TEXT NOT NULL, attempt INTEGER NOT NULL DEFAULT 0,
            input_digest TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS candidates(id TEXT PRIMARY KEY, doc_id TEXT NOT NULL REFERENCES docs(id),
            job_id TEXT NOT NULL REFERENCES jobs(id), evidence_state TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY AUTOINCREMENT, event TEXT NOT NULL,
            actor TEXT NOT NULL, ref TEXT NOT NULL);
        """)

    def _actor(self, actor, org, roles):
        m = self.db.execute("SELECT * FROM members WHERE user_id=?", (actor.user_id,)).fetchone()
        if not m or not m['active'] or m['org'] != org or m['role'] not in roles:
            raise Denied("NOT_ELIGIBLE")
        return m

    def _org_for_doc(self, doc):
        d = self.db.execute("SELECT docs.*,cases.org FROM docs JOIN cases ON cases.id=docs.case_id WHERE docs.id=?",(doc,)).fetchone()
        if not d: raise Denied("RESOURCE_NOT_VISIBLE")
        return d

    def _right(self, doc, action):
        r=self.db.execute("SELECT allowed FROM rights WHERE doc_id=? AND action=?", (doc,action)).fetchone()
        if not r or not r['allowed']: raise Denied("RIGHT_NOT_QUALIFIED")

    def _hold(self, doc):
        if self.db.execute("SELECT 1 FROM holds WHERE doc_id=? AND active=1 LIMIT 1",(doc,)).fetchone():
            raise Denied("QUALIFICATION_HELD")

    def member(self, user, person, org, role="REVIEWER", active=True):
        self.db.execute("INSERT INTO members VALUES(?,?,?,?,?)",(user,person,org,role,int(active)))

    def case(self, case_id, org):
        self.db.execute("INSERT INTO cases VALUES(?,?)",(case_id,org))

    def document(self, doc, case, kind, maker, version=1, revision=1):
        self.db.execute("INSERT INTO docs(id,case_id,kind,version,maker_person,provenance_revision) VALUES(?,?,?,?,?,?)",(doc,case,kind,version,maker,revision))
        for a in ("review","link","compare","read"):
            self.db.execute("INSERT INTO rights VALUES(?,?,1)",(doc,a))

    def review(self, actor: Caller, doc: str, review_id: str, expected_provenance_revision: int):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                d=self._org_for_doc(doc);m=self._actor(actor,d['org'],('REVIEWER',))
                self._right(doc,"review"); self._hold(doc)
                if m['person_id']==d['maker_person']:raise Denied("MAKER_CHECKER")
                if d['provenance_revision']!=expected_provenance_revision:raise Conflict("PROVENANCE_REVISION")
                self.db.execute("INSERT INTO reviews VALUES(?,?,?,?)",(review_id,doc,m['person_id'],expected_provenance_revision))
                self.db.execute("INSERT INTO audit(event,actor,ref) VALUES('REVIEW',?,?)",(actor.user_id,review_id))
                self.db.execute("COMMIT")
                return review_id
            except Exception:
                self.db.execute("ROLLBACK");raise

    def link(self, actor: Caller, link_id: str, invoice: str, packing: str, scope: str):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                a,b=self._org_for_doc(invoice),self._org_for_doc(packing)
                if a['org']!=b['org'] or a['case_id']!=b['case_id']:raise Denied("CROSS_CASE")
                m=self._actor(actor,a['org'],('REVIEWER',))
                for d in (a,b):
                    self._right(d['id'],"link");self._hold(d['id'])
                    if m['person_id']==d['maker_person']:raise Denied("MAKER_CHECKER")
                    if not d['current']:raise Denied("NON_CURRENT_VERSION")
                    if not self.db.execute("SELECT 1 FROM reviews WHERE doc_id=? AND provenance_revision=?",(d['id'],d['provenance_revision'])).fetchone():raise Denied("REVIEW_REQUIRED")
                if not scope:raise Conflict("SCOPE_REQUIRED")
                self.db.execute("INSERT INTO links VALUES(?,?,?,?,?)",(link_id,invoice,packing,scope,m['person_id']))
                self.db.execute("INSERT INTO audit(event,actor,ref) VALUES('LINK',?,?)",(actor.user_id,link_id))
                self.db.execute("COMMIT");return link_id
            except Exception:
                self.db.execute("ROLLBACK");raise

    def compare(self, actor: Caller, link: str, key: str, payload: dict, result_id: str):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                l=self.db.execute("SELECT * FROM links WHERE id=?",(link,)).fetchone()
                if not l:raise Denied("LINK_UNAVAILABLE")
                a,b=self._org_for_doc(l['invoice']),self._org_for_doc(l['packing'])
                m=self._actor(actor,a['org'],('CONTRIBUTOR','REVIEWER'))
                canonical=json.dumps({"link":link,"payload":payload},sort_keys=True,separators=(',',':'))
                digest=sha256(canonical.encode()).hexdigest()
                for d in (a,b):
                    self._right(d['id'],"compare");self._hold(d['id'])
                    if not d['current']:raise Denied("NON_CURRENT_LINK_VERSION")
                    if l['confirmer_person']==d['maker_person']:raise Denied("LINK_CONFIRMER_NOW_MAKER")
                    if not self.db.execute("SELECT 1 FROM reviews WHERE doc_id=? AND provenance_revision=?",(d['id'],d['provenance_revision'])).fetchone():raise Denied("REVIEW_REQUIRED")
                prev=self.db.execute("SELECT * FROM intents WHERE org=? AND actor=? AND key=?",(a['org'],actor.user_id,key)).fetchone()
                if prev:
                    if prev['payload_digest']!=digest:raise Conflict("IDEMPOTENCY_KEY_REUSE")
                    self.db.execute("COMMIT");return prev['result_id']
                self.db.execute("INSERT INTO comparisons(id,link_id,outcome,requester) VALUES(?,?,'POTENTIAL_DISCREPANCY',?)",(result_id,link,actor.user_id))
                self.db.execute("INSERT INTO intents VALUES(?,?,?,?,?)",(a['org'],actor.user_id,key,digest,result_id))
                self.db.execute("INSERT INTO audit(event,actor,ref) VALUES('COMPARE',?,?)",(actor.user_id,result_id))
                self.db.execute("COMMIT");return result_id
            except Exception:
                self.db.execute("ROLLBACK");raise

    def hold(self, doc: str, hold_id: str):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                self._org_for_doc(doc)
                self.db.execute("INSERT INTO holds VALUES(?,?,1)",(hold_id,doc))
                self.db.execute("INSERT INTO audit(event,actor,ref) VALUES('HOLD','SYSTEM_REFERENCE',?)",(hold_id,))
                self.db.execute("COMMIT")
            except Exception:
                self.db.execute("ROLLBACK");raise

    def viewer(self, actor: Caller, comparison: str):
        c=self.db.execute("SELECT comparisons.*,cases.org FROM comparisons JOIN links ON links.id=comparisons.link_id JOIN docs ON docs.id=links.invoice JOIN cases ON cases.id=docs.case_id WHERE comparisons.id=?",(comparison,)).fetchone()
        if not c:raise Denied("NOT_VISIBLE")
        self._actor(actor,c['org'],('VIEWER','CONTRIBUTOR','REVIEWER'))
        return {"representation":"LIFECYCLE_SUMMARY","comparison":{"execution_state":"COMPLETED","freshness":c['freshness']}}

    def detail(self, actor: Caller, comparison: str):
        c=self.db.execute("SELECT comparisons.*,cases.org FROM comparisons JOIN links ON links.id=comparisons.link_id JOIN docs ON docs.id=links.invoice JOIN cases ON cases.id=docs.case_id WHERE comparisons.id=?",(comparison,)).fetchone()
        if not c:raise Denied("NOT_VISIBLE")
        self._actor(actor,c['org'],('CONTRIBUTOR','REVIEWER'))
        return {"comparison_id":comparison,"comparison_outcome":c['outcome']}

    def new_version(self, old: str, new: str, maker: str):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                d=self._org_for_doc(old)
                self.db.execute("UPDATE docs SET current=0 WHERE id=?",(old,))
                self.db.execute("INSERT INTO docs(id,case_id,kind,version,maker_person,provenance_revision) VALUES(?,?,?,?,?,1)",(new,d['case_id'],d['kind'],d['version']+1,maker))
                for a in ('review','link','compare','read'): self.db.execute("INSERT INTO rights VALUES(?,?,1)",(new,a))
                self.db.execute("UPDATE comparisons SET freshness='STALE' WHERE link_id IN (SELECT id FROM links WHERE invoice=? OR packing=?)",(old,old))
                self.db.execute("INSERT INTO audit(event,actor,ref) VALUES('VERSION_CREATED','SYSTEM_REFERENCE',?)",(new,))
                self.db.execute("COMMIT")
            except Exception:
                self.db.execute("ROLLBACK");raise

    def add_job(self, doc: str, job: str, digest: str):
        self._org_for_doc(doc)
        self.db.execute("INSERT INTO jobs(id,doc_id,state,input_digest) VALUES(?,?,'PENDING',?)",(job,doc,digest))

    def claim_job(self, job):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                r=self.db.execute("SELECT * FROM jobs WHERE id=?",(job,)).fetchone()
                if not r:raise Conflict("MISSING_JOB")
                if r['state']=='DONE':
                    self.db.execute("COMMIT");return False
                self.db.execute("UPDATE jobs SET state='RUNNING',attempt=attempt+1 WHERE id=?",(job,))
                self.db.execute("COMMIT");return True
            except Exception:
                self.db.execute("ROLLBACK");raise

    def worker_result(self, job, candidate, evidence_state, doc, digest):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                j=self.db.execute("SELECT * FROM jobs WHERE id=?",(job,)).fetchone()
                if not j or j['doc_id']!=doc or j['input_digest']!=digest:raise Denied("WRONG_JOB_VERSION_OR_DIGEST")
                self._org_for_doc(doc)
                if j['state']=='DONE':
                    self.db.execute("COMMIT");return False
                if j['state']!='RUNNING':raise Conflict("WRONG_JOB_STATE")
                self.db.execute("INSERT INTO candidates VALUES(?,?,?,?)",(candidate,doc,job,evidence_state))
                self.db.execute("UPDATE jobs SET state='DONE' WHERE id=?",(job,))
                self.db.execute("INSERT INTO audit(event,actor,ref) VALUES('CANDIDATE','AI_REFERENCE',?)",(candidate,))
                self.db.execute("COMMIT");return True
            except Exception:
                self.db.execute("ROLLBACK");raise

    def count(self, table):
        if table not in {'reviews','links','comparisons','holds','candidates','audit','intents'}:raise ValueError
        return self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
