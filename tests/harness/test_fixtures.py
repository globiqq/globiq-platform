"""Fixtures suite (WP-M0-04): synthetic Invoice / Packing List fixtures and demo-rule oracles.

Evidence class EXECUTED_REFERENCE_ONLY. Everything here is test-only:
- the fixtures are hand-authored, fictional and qualified for Backend tests and
  interface checks only (ledger L-018);
- expected extractions are fixture expectations, not real extraction evidence;
- comparison expectations come from the demo rule in oracles.py, which is
  NOT_QUALIFIED_FOR_TRADE; no human review or link confirmation exists, so
  current_reliance is always UNKNOWN;
- the catalog source is NOT_QUALIFIED (ledger L-019).
"""
import json
import posixpath
import re
import unittest

import oracles
import sources as s
import test_contracts as tc
from reporting import p0, p1

KEYS = ('supplier_name', 'buyer_name', 'invoice_number', 'po_number', 'total_value', 'currency',
        'incoterms', 'item_description', 'quantity', 'uom', 'net_weight', 'gross_weight')
PL_NOT_APPLICABLE = {'total_value', 'currency', 'incoterms'}
PROFILE = {'COMMERCIAL_INVOICE': 'profile-syn-inv-r1', 'PACKING_LIST': 'profile-syn-pl-r1'}
NO_PDF = 'FICTIONAL_FIXTURE_NO_SOURCE_PDF'
NULL_STATES = ('MISSING', 'UNAVAILABLE', 'NOT_APPLICABLE')
OUTCOMES = ('NOT_RUN', 'INCONCLUSIVE', 'MATCHED', 'POTENTIAL_DISCREPANCY')   # Stage 6 enum
FORBIDDEN_CLAIM = re.compile(r'\b(verified|certified|approved|authenticated|confirmed|qualified for trade)\b', re.I)
DEMO_RULE = {'rule_id': oracles.RULE_ID, 'rule_version': oracles.RULE_VERSION,
             'rule_status': 'DEMO_TEST_ONLY_NOT_QUALIFIED_FOR_TRADE', 'review_status': 'NOT_PERFORMED',
             'link_status': 'NOT_CONFIRMED', 'extraction_basis': 'FIXTURE_EXPECTATION_NOT_REAL_EXTRACTION'}

INVENTORY = s.read_csv(s.INVOICE_PL_INVENTORY)
FILE_ROWS = [r for r in INVENTORY if r['kind'] != 'CATALOG_SOURCE']
CATALOG_ROWS = [r for r in INVENTORY if r['kind'] == 'CATALOG_SOURCE']
DOC_IDS = sorted(posixpath.basename(p)[:-len('.content.json')]
                 for p in s.listdir(s.INVOICE_PL, '.content.json'))
CONTENT = {d: s.load_json(f'{s.INVOICE_PL}/{d}.content.json') for d in DOC_IDS}
EXPECTED = {d: s.load_json(f'{s.INVOICE_PL}/{d}.expected_extraction.json') for d in DOC_IDS}
SCENARIOS = s.load_json(f'{s.INVOICE_PL}/scenarios.json')
BY_ID = {x['id']: x for x in SCENARIOS['scenarios']}


def ledger_row(ref):
    m = re.search(rf'^\| {re.escape(ref)} \|.*$', s.ledger_text(), re.M)
    return m.group(0) if m else ''


def run_oracle(sc):
    i, p = sc['invoice'], sc['packing_list']
    return oracles.compare(sc.get('prior_scenario', sc['id']), CONTENT[i], EXPECTED[i], CONTENT[p], EXPECTED[p],
                           sc['expected']['scope']['lot_ref'])


class Inventory(unittest.TestCase):
    def test_inventory_covers_exactly_the_fixture_files(self):
        on_disk = set(s.listdir(s.INVOICE_PL, '.json'))
        self.assertEqual({r['path'] for r in FILE_ROWS}, on_disk)
        self.assertEqual(len(FILE_ROWS), len(on_disk), 'duplicate inventory rows')

    def test_inventory_digests_match(self):
        self.assertEqual([r['path'] for r in FILE_ROWS if s.sha256(r['path']) != r['sha256']], [],
                         'fixture changed since qualification; re-qualify under a new ledger event')

    def test_inventory_rows_record_family_and_version(self):
        for r in FILE_ROWS:
            if r['kind'] in ('DOCUMENT_CONTENT_MODEL', 'EXPECTED_EXTRACTION'):
                c = CONTENT[r['fixture_id'].rsplit('-', 1)[0]]
                self.assertEqual((r['family'], r['family_profile_revision'], r['document_version_id'], r['version']),
                                 (c['document_type'], c['family_profile_revision'], c['document_version_id'],
                                  str(c['version'])), r['path'])

    @p0
    def test_neg_qualified_rows_need_a_qualifying_ledger_event(self):
        for r in FILE_ROWS:
            self.assertEqual((r['origin_label'], r['rights_status'], r['permitted_operations'], r['ledger_ref']),
                             ('SYNTHETIC_HAND_AUTHORED', 'QUALIFIED_FOR_SCOPE', 'BACKEND_TEST_AND_INTERFACE_ONLY',
                              'L-018'), r['path'])
        self.assertIn('QUALIFIED_FOR_SCOPE', ledger_row('L-018'))

    @p0
    def test_neg_catalog_source_stays_not_qualified(self):
        self.assertEqual(len(CATALOG_ROWS), 1)
        r = CATALOG_ROWS[0]
        self.assertEqual((r['rights_status'], r['permitted_operations'], r['origin_label']),
                         ('NOT_QUALIFIED', 'NONE_BLOCKED_POLICY', 'NONE'))
        self.assertEqual((r['path'], r['sha256'], r['family'], r['document_version_id']), ('', '', '', ''),
                         'a catalog row must not claim a dataset or file')
        self.assertIn('NOT_QUALIFIED', ledger_row(r['ledger_ref']))


class Documents(unittest.TestCase):
    """Generated below: shape, schema, consistency and evidence checks for every document version."""


def _add_document_tests(d):
    def content_shape(self):
        c = CONTENT[d]
        self.assertIs(c['is_synthetic'], True)
        self.assertTrue(c['label'].startswith('DEMO:'))
        self.assertEqual(c['source_file'], 'NONE_NO_PDF_OR_IMAGE')
        self.assertEqual(c['family_profile_revision'], PROFILE[c['document_type']])
        self.assertEqual(c['fixture_id'], d)
        self.assertIsInstance(c['version'], int)
        self.assertEqual(tuple(c['fields']), KEYS)

    def expected_validates(self):
        e = EXPECTED[d]
        tc.validator('extraction_result').validate(e)
        self.assertEqual(e['document_version_id'], CONTENT[d]['document_version_id'])
        self.assertEqual(e['pipeline_version'], 'none-fixture-expectation-v0')
        self.assertEqual([c['field_key'] for c in e['field_candidates']], list(KEYS))

    def expected_matches_content(self):
        fields = CONTENT[d]['fields']
        for c in EXPECTED[d]['field_candidates']:
            truth = fields[c['field_key']]
            if c['value_state'] == 'UNAVAILABLE':
                continue   # extraction unavailable is its own state; value checks below
            self.assertEqual((c['value_state'], c['raw_value'], c['normalized_value'], c['uom']),
                             (truth['state'], truth['raw_value'], truth['normalized_value'], truth['uom']),
                             c['field_key'])

    def applicability(self):
        for k, f in CONTENT[d]['fields'].items():
            is_na = CONTENT[d]['document_type'] == 'PACKING_LIST' and k in PL_NOT_APPLICABLE
            self.assertEqual(f['state'] == 'NOT_APPLICABLE', is_na, k)

    @p0
    def neg_no_invented_locator(self):
        for c in EXPECTED[d]['field_candidates']:
            self.assertEqual(c['evidence'], {'status': 'UNAVAILABLE', 'reason': NO_PDF, 'page': None, 'snippet': None},
                             c['field_key'])

    @p0
    def neg_value_state_semantics(self):
        for c in EXPECTED[d]['field_candidates'] + [dict(v, field_key=k, value_state=v['state'])
                                                     for k, v in CONTENT[d]['fields'].items()]:
            st = c['value_state']
            if st == 'PRESENT':
                self.assertIsNotNone(c['raw_value'], c['field_key'])
            elif st in NULL_STATES:
                self.assertEqual((c['raw_value'], c['normalized_value'], c['uom']), (None, None, None), c['field_key'])
            elif st == 'AMBIGUOUS':
                self.assertIsNone(c['normalized_value'], c['field_key'])
            else:
                self.fail(f'unknown value_state {st}')

    for name, fn in (('content_model_shape', content_shape), ('expected_extraction_validates', expected_validates),
                     ('expected_extraction_matches_content', expected_matches_content),
                     ('field_applicability_by_family', applicability)):
        setattr(Documents, f'test_{d.replace("-", "_").lower()}_{name}', fn)
    setattr(Documents, f'test_neg_{d.replace("-", "_").lower()}_no_invented_evidence_locator', neg_no_invented_locator)
    setattr(Documents, f'test_neg_{d.replace("-", "_").lower()}_value_state_semantics', neg_value_state_semantics)


for _d in DOC_IDS:
    _add_document_tests(_d)


class Provenance(unittest.TestCase):
    def test_nine_document_versions_in_both_families(self):
        self.assertEqual(len(DOC_IDS), 9)
        self.assertEqual({c['document_type'] for c in CONTENT.values()}, set(PROFILE))
        self.assertEqual(sorted(posixpath.basename(p) for p in s.listdir(s.INVOICE_PL, '.expected_extraction.json')),
                         [f'{d}.expected_extraction.json' for d in DOC_IDS])

    def test_version_chain(self):
        v2 = CONTENT['IV-02']
        self.assertEqual((v2['version'], v2['supersedes_document_version_id']),
                         (2, CONTENT['IV-01']['document_version_id']))
        self.assertEqual([d for d, c in CONTENT.items() if c['supersedes_document_version_id']], ['IV-02'])
        self.assertEqual(len({c['document_version_id'] for c in CONTENT.values()}), len(CONTENT))

    @p0
    def test_neg_parties_are_marked_fictional(self):
        for d, c in CONTENT.items():
            for k in ('supplier_name', 'buyer_name'):
                self.assertTrue(c['fields'][k]['raw_value'].endswith('(fictional)'), f'{d} {k}')

    @p0
    def test_neg_no_verification_or_approval_claim_in_fixture_values(self):
        texts = [json.dumps(c['fields']) for c in CONTENT.values()]
        texts += [json.dumps(e) for e in EXPECTED.values()]
        hits = [m.group(0) for t in texts for m in FORBIDDEN_CLAIM.finditer(t)]
        self.assertEqual(hits, [])
        self.assertFalse(any('verified_supplier' in t for t in texts))

    def test_extraction_unavailable_is_distinct_from_missing(self):
        gw = oracles.candidate(EXPECTED['PV-05'], 'gross_weight')
        self.assertEqual((gw['value_state'], CONTENT['PV-05']['fields']['gross_weight']['state']),
                         ('UNAVAILABLE', 'PRESENT'))


class Scenarios(unittest.TestCase):
    def test_five_scenarios_with_sources(self):
        self.assertEqual(sorted(BY_ID), ['S1', 'S2', 'S3', 'S4', 'S5'])
        self.assertTrue(all(x['source_ref'] for x in BY_ID.values()))
        self.assertTrue(SCENARIOS['label'].startswith('DEMO:'))

    def test_expected_details_validate_against_stage6(self):
        for sc in BY_ID.values():
            tc.validator('comparison_detail').validate(sc['expected'])

    def test_oracle_reproduces_expected_outcomes(self):
        for sid in ('S1', 'S2', 'S4', 'S5'):
            self.assertEqual(run_oracle(BY_ID[sid]), BY_ID[sid]['expected'], sid)

    def test_new_version_makes_prior_comparison_stale_without_rerun(self):
        s3 = BY_ID['S3']
        self.assertEqual((s3['prior_scenario'], s3['superseded_by'], s3['auto_rerun']), ('S1', 'IV-02', False))
        stale = oracles.apply_supersession(run_oracle(s3), [CONTENT[s3['superseded_by']]['supersedes_document_version_id']])
        self.assertEqual(stale, s3['expected'])

    @p0
    def test_neg_supersession_changes_freshness_only(self):
        before = BY_ID['S1']['expected']
        after = oracles.apply_supersession(before, [CONTENT['IV-01']['document_version_id']])
        self.assertEqual({k for k in before if before[k] != after[k]}, {'freshness'})
        self.assertEqual((after['comparison_outcome'], after['current_reliance']), ('MATCHED', 'UNKNOWN'))

    @p0
    def test_neg_every_scenario_is_demo_test_only(self):
        for sc in BY_ID.values():
            self.assertEqual({k: sc[k] for k in DEMO_RULE}, DEMO_RULE, sc['id'])
            self.assertTrue(sc['expected']['link_confirmation_id'].endswith('-not-confirmed'), sc['id'])

    @p0
    def test_neg_reliance_never_qualified_without_review(self):
        self.assertEqual({sc['expected']['current_reliance'] for sc in BY_ID.values()}, {'UNKNOWN'})

    @p0
    def test_neg_open_is_never_a_comparison_outcome(self):
        outcomes = {sc['expected']['comparison_outcome'] for sc in BY_ID.values()}
        self.assertTrue(outcomes <= set(OUTCOMES), outcomes)
        e = json.loads(json.dumps(BY_ID['S4']['expected']))
        e['comparison_outcome'] = 'OPEN'
        self.assertFalse(tc.validator('comparison_detail').is_valid(e))

    @p0
    def test_neg_ineligible_or_unconvertible_inputs_never_match_or_differ(self):
        for sid, expected in (('S4', 'INCONCLUSIVE'), ('S5', 'NOT_RUN')):
            out = run_oracle(BY_ID[sid])
            self.assertEqual((out['comparison_outcome'], out['differences']), (expected, []), sid)

    @p1
    def test_neg_lot_mismatch_is_not_run(self):
        sc = BY_ID['S1']
        out = oracles.compare('X', CONTENT['IV-01'], EXPECTED['IV-01'], CONTENT['PV-01'], EXPECTED['PV-01'], 'LOT-SYN-B')
        self.assertEqual(out['comparison_outcome'], 'NOT_RUN', sc['id'])
