"""Local synthetic byte-reference authorization demo. NOT private cloud storage."""
from hashlib import sha256
from reference_core import ReferenceCore, Caller, Denied
import pytest

class BlobReference:
    def __init__(self, core):self.core=core; self.data={}
    def store_synthetic(self,doc,data):
        self.core._org_for_doc(doc)
        self.data[doc]=(data,sha256(data).hexdigest())
    def read(self,actor,doc):
        d=self.core._org_for_doc(doc)
        self.core._actor(actor,d['org'],('CONTRIBUTOR','REVIEWER'))
        self.core._right(doc,'read')
        raw,digest=self.data[doc]
        if sha256(raw).hexdigest()!=digest:raise Denied('INTEGRITY_MISMATCH')
        return raw

@pytest.fixture
def s():
    c=ReferenceCore();c.member('a','a','A','CONTRIBUTOR');c.member('b','b','B','CONTRIBUTOR')
    c.case('case-a','A');c.document('d1','case-a','INVOICE','a')
    blob=BlobReference(c);blob.store_synthetic('d1',b'SYNTHETIC_DUMMY_NOT_A_REAL_DOCUMENT')
    return c,blob

def test_local_blob_authorized(s):
    c,b=s;assert b.read(Caller('a'),'d1')==b'SYNTHETIC_DUMMY_NOT_A_REAL_DOCUMENT'

def test_local_blob_cross_tenant_deny(s):
    c,b=s
    with pytest.raises(Denied):b.read(Caller('b'),'d1')

def test_local_blob_revoked_right_deny(s):
    c,b=s;c.db.execute("UPDATE rights SET allowed=0 WHERE doc_id='d1' AND action='read'")
    with pytest.raises(Denied,match='RIGHT_NOT_QUALIFIED'):b.read(Caller('a'),'d1')

def test_local_blob_detects_digest_mismatch(s):
    c,b=s;b.data['d1']=(b'TAMPERED',b.data['d1'][1])
    with pytest.raises(Denied,match='INTEGRITY_MISMATCH'):b.read(Caller('a'),'d1')
