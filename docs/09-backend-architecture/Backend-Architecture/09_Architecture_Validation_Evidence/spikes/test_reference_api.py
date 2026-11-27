"""Smoke check on a freshly authored FastAPI reference, NOT Django/FastAPI A/B test."""
from fastapi.testclient import TestClient
from reference_api import app
client=TestClient(app)

def test_viewer_reference_shape():
    r=client.get('/reference/comparisons/comp1/summary',headers={'x-user':'viewer'})
    assert r.status_code==200 and set(r.json()['comparison'])=={'execution_state','freshness'}

def test_cross_tenant_guess_does_not_expose_comparison():
    r=client.get('/reference/comparisons/comp1/summary',headers={'x-user':'other'})
    assert r.status_code==404 and 'POTENTIAL_DISCREPANCY' not in r.text

def test_viewer_detail_not_found_projection():
    r=client.get('/reference/comparisons/comp1/detail',headers={'x-user':'viewer'})
    assert r.status_code==404

def test_maker_review_denied():
    r=client.post('/reference/review',json={'document_version_id':'inv1','review_id':'hacker','expected_provenance_revision':1},headers={'x-user':'maker'})
    assert r.status_code==403
