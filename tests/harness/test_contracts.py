"""Contract suite (WP-M0-03): Stage 6 candidate schemas, fixtures and the Stage 11 OpenAPI draft.

Evidence class EXECUTED_REFERENCE_ONLY. These are static checks of candidate,
non-frozen contracts. They are never a product pass: they prove nothing about
authority, tenant isolation, rights, authenticity or a running API.

Oracles are ported from the Stage 9 reference tests
(09_Architecture_Validation_Evidence/spikes/test_contract_artifacts.py) and the
Stage 11 static checks (11_Detailed_Backend_Design/checks/run_checks.py). The
originals are read, never executed. Mutations are generated in code from the
qualified fixtures in FIXTURES.csv (ledger L-015).
"""
import copy
import posixpath
import unittest

import jsonschema
from referencing import Registry, Resource

import sources as s
from reporting import p0, p1, xfail

NAMES = s.contract_names()
SCHEMAS = {n: s.load_json(f'{s.STAGE6}/schemas/{n}.schema.json') for n in NAMES}
QUALIFIED = {r['path'] for r in s.read_csv(s.FIXTURES)}
EXAMPLES = {n: s.load_json(f'{s.STAGE6}/examples/{n}.synthetic.json') for n in NAMES
            if f'{s.STAGE6}/examples/{n}.synthetic.json' in QUALIFIED}
REGISTRY = Registry().with_resources((v['$id'], Resource.from_contents(v)) for v in SCHEMAS.values())
OPENAPI = s.load_json(s.OPENAPI)
OPERATIONS = sorted((path, method, op) for path, route in OPENAPI['paths'].items()
                    for method, op in route.items())
BLOCKED_OPERATIONS = ('O08_', 'O29_', 'O30_', 'O38_')   # Stage 11: blocked actions, no public route
VIEWER_RESTRICTED = ('comparison_outcome', 'finding_count', 'supplier_name',
                     'source_evidence', 'quantity', 'current_reliance')


def validator(name):
    return jsonschema.Draft202012Validator(SCHEMAS[name], registry=REGISTRY)


def example(name):
    return copy.deepcopy(EXAMPLES[name])


class ContractInventory(unittest.TestCase):
    def test_thirteen_schema_example_pairs(self):
        self.assertEqual(len(NAMES), 13)
        self.assertEqual(s.contract_names(), [posixpath.basename(p)[:-len('.synthetic.json')]
                                              for p in s.listdir(f'{s.STAGE6}/examples', '.synthetic.json')])

    def test_fixture_manifest_covers_exactly_the_examples(self):
        self.assertEqual(QUALIFIED, set(s.listdir(f'{s.STAGE6}/examples', '.synthetic.json')))

    def test_fixture_manifest_digests_match(self):
        bad = [r['path'] for r in s.read_csv(s.FIXTURES) if s.sha256(r['path']) != r['sha256']]
        self.assertEqual(bad, [], 'fixture changed since it was qualified; re-qualify under a new ledger event')

    def test_fixture_manifest_scope_and_rights(self):
        for r in s.read_csv(s.FIXTURES):
            self.assertEqual((r['kind'], r['rights_status'], r['ledger_ref']),
                             ('SYNTHETIC_MANUALLY_AUTHORED', 'QUALIFIED_FOR_SCOPE', 'L-015'), r['path'])
            self.assertIn(f'| {r["ledger_ref"]} |', s.ledger_text())

    def test_stage11_copy_is_byte_identical(self):
        for kind, suffix in (('schemas', '.schema.json'), ('examples', '.synthetic.json')):
            ours = [posixpath.basename(p) for p in s.listdir(f'{s.STAGE6}/{kind}', suffix)]
            copy_ = [posixpath.basename(p) for p in s.listdir(f'{s.STAGE11_COPY}/{kind}', suffix)]
            self.assertEqual(ours, copy_)
            for f in ours:
                self.assertEqual(s.sha256(f'{s.STAGE6}/{kind}/{f}'), s.sha256(f'{s.STAGE11_COPY}/{kind}/{f}'), f)


class ContractPairs(unittest.TestCase):
    """Generated below: one schema check, one positive and one unknown-field negative per contract."""


def _add_pair_tests(name):
    def schema_valid(self):
        self.assertEqual(SCHEMAS[name].get('$schema'), 'https://json-schema.org/draft/2020-12/schema')
        jsonschema.Draft202012Validator.check_schema(SCHEMAS[name])

    def example_validates(self):
        validator(name).validate(example(name))

    @p1
    def neg_unknown_property(self):
        e = example(name)
        e['injected_unapproved_attribute'] = 'sensitive'
        self.assertFalse(validator(name).is_valid(e))

    for suffix, fn in (('schema_is_draft_2020_12', schema_valid),
                       ('example_validates', example_validates)):
        setattr(ContractPairs, f'test_{name}_{suffix}', fn)
    setattr(ContractPairs, f'test_neg_{name}_rejects_unknown_property', neg_unknown_property)


for _n in NAMES:
    _add_pair_tests(_n)


class ContractNegatives(unittest.TestCase):
    """P0 oracle classes: Viewer redaction, AI cannot approve, synthetic catalog provenance."""

    def assert_rejected(self, name, mutate):
        base = example(name)
        self.assertTrue(validator(name).is_valid(base), 'positive control must validate first')
        mutate(base)
        self.assertFalse(validator(name).is_valid(base))

    @p0
    def test_neg_ai_result_cannot_add_approved_state(self):
        self.assert_rejected('extraction_result', lambda e: e.__setitem__('approved', True))

    @p0
    def test_neg_catalog_cannot_claim_verified_supplier(self):
        self.assert_rejected('catalog_item', lambda e: e.__setitem__('verified_supplier', True))

    @p0
    def test_neg_catalog_unknown_origin_cannot_name_a_country(self):
        def mutate(e):
            e['origin_data_status'] = 'UNKNOWN'
            e['goods_origin_country'] = 'Egypt'
        self.assert_rejected('catalog_item', mutate)


def _add_viewer_test(field):
    @p0
    def fn(self):
        self.assert_rejected('viewer_lifecycle', lambda e: e['comparison'].__setitem__(field, 'leak'))
    setattr(ContractNegatives, f'test_neg_viewer_rejects_{field}', fn)


for _f in VIEWER_RESTRICTED:
    _add_viewer_test(_f)


class ContractLimitations(unittest.TestCase):
    @p1
    @xfail('LIMITATION: a schema checks shape only; a Maker can send a valid review_confirmation. '
           'Authority is enforced by backend guards, which are product tests (NOT_RUN).')
    def test_limitation_schema_cannot_prove_authorized_approval(self):
        self.assertFalse(validator('review_confirmation').is_valid(example('review_confirmation')))


class OpenApiDraft(unittest.TestCase):
    def test_marked_non_deployable_with_invalid_server(self):
        self.assertEqual(OPENAPI.get('x-status'), 'PROPOSED_NON_DEPLOYABLE')
        self.assertTrue(OPENAPI['servers'] and all(x['url'].endswith('.invalid') for x in OPENAPI['servers']))

    def test_every_operation_requires_auth(self):
        self.assertEqual([op['operationId'] for _, _, op in OPERATIONS if not op.get('security')], [])

    @p0
    def test_neg_no_route_for_blocked_mutations(self):
        self.assertEqual([op['operationId'] for _, _, op in OPERATIONS
                          if op['operationId'].startswith(BLOCKED_OPERATIONS)], [])

    @p0
    def test_neg_no_route_for_ai_human_review(self):
        # O18 (AI writes field candidates) is INTERNAL_ONLY in Stage 11; it must not be public.
        self.assertEqual([op['operationId'] for _, _, op in OPERATIONS
                          if op['operationId'].startswith('O18_')], [])

    def test_operation_ids_unique(self):
        ids = [op['operationId'] for _, _, op in OPERATIONS]
        self.assertEqual(len(ids), len(set(ids)))
