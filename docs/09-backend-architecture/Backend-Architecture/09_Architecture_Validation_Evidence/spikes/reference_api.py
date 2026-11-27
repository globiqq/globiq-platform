"""FastAPI *illustrative* contract smoke prototype. No Globiq code imported."""
from fastapi import FastAPI,Header,HTTPException
from pydantic import BaseModel
from reference_core import ReferenceCore,Caller,Denied,Conflict

app=FastAPI(title='Globiq Synthetic Reference Only - NOT PRODUCT API')
core=ReferenceCore()
core.member('maker','A','org1','CONTRIBUTOR')
core.member('reviewer','R','org1','REVIEWER')
core.member('viewer','V','org1','VIEWER')
core.member('other','X','org2','VIEWER')
core.case('c1','org1');core.case('c2','org2')
core.document('inv1','c1','INVOICE','A')
core.document('pack1','c1','PACKING','A')
core.review(Caller('reviewer'),'inv1','r-inv',1)
core.review(Caller('reviewer'),'pack1','r-pack',1)
core.link(Caller('reviewer'),'l1','inv1','pack1','LOT-A')
core.compare(Caller('maker'),'l1','demo-key',{},'comp1')

class ReviewRequest(BaseModel):
    document_version_id:str
    review_id:str
    expected_provenance_revision:int

@app.post('/reference/review')
def review(req:ReviewRequest,x_user:str=Header(default='')):
    try:return {'review_id':core.review(Caller(x_user),req.document_version_id,req.review_id,req.expected_provenance_revision)}
    except Denied:raise HTTPException(403,detail='NOT_ELIGIBLE')
    except Conflict:raise HTTPException(409,detail='STATE_CONFLICT')

@app.get('/reference/comparisons/{comparison_id}/summary')
def summary(comparison_id:str,x_user:str=Header(default='')):
    try:return core.viewer(Caller(x_user),comparison_id)
    except Denied:raise HTTPException(404,detail='NOT_AVAILABLE')

@app.get('/reference/comparisons/{comparison_id}/detail')
def detail(comparison_id:str,x_user:str=Header(default='')):
    try:return core.detail(Caller(x_user),comparison_id)
    except Denied:raise HTTPException(404,detail='NOT_AVAILABLE')
