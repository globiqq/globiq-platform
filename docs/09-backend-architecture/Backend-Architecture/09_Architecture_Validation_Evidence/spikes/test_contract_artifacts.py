"""EXECUTED against actual Stage6 source contract files, not production APIs."""
from pathlib import Path
import copy
import json
import pytest
import jsonschema
from referencing import Registry, Resource

SRC=Path(__file__).resolve().parents[1]/'inputs'/'stage6'/'contracts'
SCHEMAS={p.name.removesuffix('.schema.json'):json.loads(p.read_text(encoding='utf-8')) for p in (SRC/'schemas').glob('*.schema.json')}
EXAMPLES={p.name.removesuffix('.synthetic.json'):json.loads(p.read_text(encoding='utf-8')) for p in (SRC/'examples').glob('*.synthetic.json')}
REGISTRY=Registry().with_resources([(v["$id"], Resource.from_contents(v)) for v in SCHEMAS.values()])
def validator(name): return jsonschema.Draft202012Validator(SCHEMAS[name],registry=REGISTRY)

@pytest.mark.parametrize('name',sorted(SCHEMAS))
def test_source_schema_and_positive_fixture(name):
    s=SCHEMAS[name]
    jsonschema.Draft202012Validator.check_schema(s)
    validator(name).validate(EXAMPLES[name])

@pytest.mark.parametrize('name',sorted(SCHEMAS))
def test_unexpected_top_level_property_rejected(name):
    e=copy.deepcopy(EXAMPLES[name]);e['injected_unapproved_attribute']='sensitive'
    assert not validator(name).is_valid(e)

@pytest.mark.parametrize('field',('comparison_outcome','finding_count','supplier_name','source_evidence','quantity','current_reliance'))
def test_viewer_rejects_restricted_property(field):
    e=copy.deepcopy(EXAMPLES['viewer_lifecycle']);e['comparison'][field]='leak'
    assert not validator('viewer_lifecycle').is_valid(e)

def test_ai_cannot_add_approved_state():
    e=copy.deepcopy(EXAMPLES['extraction_result']);e['approved']=True
    assert not validator('extraction_result').is_valid(e)

def test_catalog_cannot_claim_verified_supplier():
    e=copy.deepcopy(EXAMPLES['catalog_item']);e['verified_supplier']=True
    assert not validator('catalog_item').is_valid(e)

def test_catalog_unknown_origin_cannot_be_filled():
    e=copy.deepcopy(EXAMPLES['catalog_item']);e['origin_data_status']='UNKNOWN';e['goods_origin_country']='Egypt'
    assert not validator('catalog_item').is_valid(e)

@pytest.mark.xfail(strict=True,reason='Stage6 schema enforces syntax, NOT authoritative permission or trust semantics')
def test_contract_cannot_prove_authorized_approval():
    e=copy.deepcopy(EXAMPLES['review_confirmation'])
    # A syntactically valid request can be made by a Maker; only backend guards can reject it.
    assert not validator('review_confirmation').is_valid(e)
