"""EO-01 to EO-15 (frozen, WP-M1-01) against the running candidate and real PostgreSQL.

Each negative asserts the specific persisted denial reason, so it cannot pass for
an unrelated failure, and that no review, state change or success audit appeared.
"""
from eo_fixtures import digest

from .support import (EVIDENCE, FIXTURES, CandidateTestCase, connect, execute, intent, review_path, rows,
                      snapshot)


class OracleTests(CandidateTestCase):

    def load(self, fixture_id):
        data, listed = FIXTURES[fixture_id]
        self.assertEqual(digest(fixture_id, data), listed)
        self.seed(data)
        return data

    def note(self, fixture_id, **observed):
        EVIDENCE[fixture_id] = {'digest': FIXTURES[fixture_id][1], **observed}

    def attempt(self, data, expected_view=200):
        """Present, apply the late changes, then send the review intent. Returns (before, status, body, after)."""
        client = self.client_for(data['actor'])
        view_status, view = client.request('GET', review_path(data, ''))
        self.assertEqual(view_status, expected_view, view)
        self.apply_before_effect(data)
        before = snapshot()
        status, body = client.request('POST', review_path(data), intent(data))
        return before, status, body, snapshot()

    def assert_blocked(self, fixture_id, reason, http=403, view=200):
        data = self.load(fixture_id)
        before, status, body, after = self.attempt(data, expected_view=view)
        self.assertEqual(status, http, body)
        for name in ('reviews', 'versions', 'documents', 'memberships'):
            self.assertEqual(after[name], before[name], f'{name} changed on a blocked review')
        added = [row for row in after['audits'] if row not in before['audits']]
        self.assertTrue(set(before['audits']) <= set(after['audits']), 'existing audit history changed')
        self.assertEqual([(row[4], row[5], row[8]) for row in added], [('DENIED', reason, None)])
        self.note(fixture_id, http=status, response=body, denial_audit_reason=reason, new_reviews=0,
                  new_success_audits=0)
        return data, body

    def test_eo_01(self):
        data = self.load('EO-01')
        before, status, body, after = self.attempt(data)
        self.assertEqual(status, 201, body)
        new_reviews = [row for row in after['reviews'] if row not in before['reviews']]
        new_audits = [row for row in after['audits'] if row not in before['audits']]
        self.assertEqual((len(new_reviews), len(new_audits)), (1, 1))
        actor, version = rows('SELECT u.id, v.id FROM auth_user u, reference_documentversion v '
                              "WHERE u.username = %s AND v.document_id = %s AND v.label = 'v2'",
                              (data['actor'], data['document']))[0]
        review_id = body['review_id']
        self.assertEqual(new_reviews[0], (review_id, data['document'], version, actor, data['person'],
                                          data['request_org'], data['reviewed_field'], data['resolution'],
                                          data['evidence_ref'], 1))
        self.assertEqual(new_audits[0][1:], (data['request_org'], actor, 'confirm_review', 'SUCCESS', '',
                                             data['document'], 'v2', review_id))
        self.assertTrue(set(before['reviews']) <= set(after['reviews']))       # review-v1 preserved
        self.assertTrue(set(before['audits']) <= set(after['audits']))         # audit-v1 preserved
        self.assertEqual(after['versions'], before['versions'])
        self.assertEqual({row[0] for row in before['reviews']}, {'review-v1'})
        # Both rows were written by one database transaction.
        same = rows('SELECT r.xmin::text = a.xmin::text FROM reference_reviewevent r '
                    'JOIN reference_auditevent a ON a.review_id = r.id WHERE r.id = %s', (review_id,))
        self.assertEqual(same, [(True,)])
        self.note('EO-01', http=status, new_reviews=1, new_success_audits=1, same_transaction=True,
                  history_preserved=True)

    def test_eo_02(self):
        data = self.load('EO-02')
        client = self.client_for(data['actor'])
        before = snapshot()
        status, body = client.request('POST', '/api/orgs/org-b/membership/activation', {})
        after = snapshot()
        self.assertEqual((status, body.get('reason')), (403, 'ALREADY_ACTIVE'), body)
        self.assertEqual(after['memberships'], before['memberships'])
        active = [row[1] for row in after['memberships'] if row[2] == 'ACTIVE']
        self.assertEqual(active, data['target_memberships'])
        self.assertEqual([(row[1], row[3], row[4], row[5]) for row in after['audits']],
                         [('org-b', 'activate_membership', 'DENIED', 'ALREADY_ACTIVE')])
        self.note('EO-02', http=status, active_memberships=active, decision_audits=1)

    def test_eo_03(self):
        data = self.load('EO-03')
        self.assertEqual([row for row in snapshot()['memberships'] if row[2] == 'ACTIVE'], [])
        clients = [self.client_for(data['actor']) for _ in data['activate_orgs']]
        calls = [lambda c=c, o=o: c.request('POST', f'/api/orgs/{o}/membership/activation', {})
                 for c, o in zip(clients, data['activate_orgs'])]
        # Hold the target user's anchor so that both attempts are in flight at the same time.
        with connect() as gate:
            gate.execute('BEGIN')
            gate.execute('SELECT 1 FROM reference_account a JOIN auth_user u ON u.id = a.user_id '
                         'WHERE u.username = %s FOR UPDATE OF a', (data['actor'],))
            threads, results = self.in_threads(*calls)
            waiting = self.wait_for_lock_waiters(2)
            gate.execute('COMMIT')
        self.join(threads)
        statuses = sorted(result[0] for result in results)
        self.assertEqual(statuses, [201, 403], results)
        after = snapshot()
        active = [row[1] for row in after['memberships'] if row[2] == 'ACTIVE']
        self.assertEqual(len(active), 1, after['memberships'])
        audits = sorted((row[4], row[5], row[1]) for row in after['audits'])
        loser = next(o for o in data['activate_orgs'] if o != active[0])
        self.assertEqual(audits, [('DENIED', 'ALREADY_ACTIVE', loser), ('SUCCESS', '', active[0])])
        self.note('EO-03', concurrent_waiters=waiting, http=statuses, active_memberships=active, decision_audits=2)

    def test_eo_04(self):
        self.assert_blocked('EO-04', 'NO_ACTIVE_MEMBERSHIP', http=404)

    def test_eo_05(self):
        data, body = self.assert_blocked('EO-05', 'NOT_FOUND', http=404, view=404)
        self.assertEqual(body, {'outcome': 'NOT_FOUND'})
        view = self.client_for(data['actor']).request('GET', review_path(data, ''))
        self.assertEqual(view, (404, {'outcome': 'NOT_FOUND'}))

    def test_eo_06(self):
        self.assert_blocked('EO-06', 'ROLE_NOT_REVIEWER', view=404)

    def test_eo_07(self):
        self.assert_blocked('EO-07', 'ROLE_NOT_REVIEWER')

    def test_eo_08(self):
        self.assert_blocked('EO-08', 'MAKER_CHECKER')

    def test_eo_09(self):
        data, _ = self.assert_blocked('EO-09', 'MAKER_CHECKER')
        accounts = rows('SELECT count(*), count(DISTINCT person_id) FROM reference_account a '
                        "JOIN auth_user u ON u.id = a.user_id WHERE u.username IN (%s, %s)",
                        (data['actor'], data['maker_user']))
        self.assertEqual(accounts, [(2, 1)], 'the case needs two accounts of one human')

    def test_eo_10(self):
        self.assert_blocked('EO-10', 'MAKER_UNRESOLVED')

    def test_eo_11(self):
        data, _ = self.assert_blocked('EO-11', 'STALE_VERSION')
        copied = rows('SELECT count(*) FROM reference_reviewevent r JOIN reference_documentversion v '
                      'ON v.id = r.version_id WHERE v.label IN (%s, %s)', ('v2', 'v3'))
        self.assertEqual(copied, [(0,)], 'nothing may be retargeted or copied to v3')

    def test_eo_12(self):
        self.assert_blocked('EO-12', 'NO_REVIEW_RIGHT')

    def test_eo_13(self):
        data, _ = self.assert_blocked('EO-13', 'HELD')
        state = rows('SELECT h.active, p.revision FROM reference_hold h JOIN reference_makerprovenance p '
                     'ON p.version_id = h.version_id')
        self.assertEqual(state, [(True, data['before_effect']['maker_revision'])], 'the hold must remain')

    def fault(self, fixture_id, timing, condition):
        """EO-14/15: a real database failure. A sequence (not rolled back) proves how far the write got."""
        data = self.load(fixture_id)
        execute('CREATE SEQUENCE wpm102_probe')
        self.addCleanup(execute, 'DROP SEQUENCE IF EXISTS wpm102_probe')
        client = self.client_for(data['actor'])
        self.assertEqual(client.request('GET', review_path(data, ''))[0], 200)
        self.trigger('wpm102_fault', timing,
                     f"IF NEW.outcome = 'SUCCESS' THEN IF {condition} THEN PERFORM nextval('wpm102_probe'); "
                     f"END IF; RAISE EXCEPTION 'injected {data['fault']}'; END IF; RETURN NEW;")
        before = snapshot()
        status, body = client.request('POST', review_path(data), intent(data))
        after = snapshot()
        self.assertEqual((status, body), (503, {'outcome': 'NOT_COMMITTED'}))
        self.assertEqual(after, before, 'a failed transaction must leave no trace')
        reached = rows('SELECT is_called FROM wpm102_probe')[0][0]
        self.assertTrue(reached, 'the writes were not staged before the fault')
        self.note(fixture_id, http=status, response=body, fault_reached_after_staging=reached, new_reviews=0,
                  new_success_audits=0)

    def test_eo_14(self):
        self.fault('EO-14', 'TRIGGER wpm102_audit_fault BEFORE INSERT ON reference_auditevent FOR EACH ROW',
                   'EXISTS (SELECT 1 FROM reference_reviewevent WHERE id = NEW.review_id)')

    def test_eo_15(self):
        # Deferred to commit time: the abort happens after both writes are staged.
        self.fault('EO-15', 'CONSTRAINT TRIGGER wpm102_commit_abort AFTER INSERT ON reference_auditevent '
                            'DEFERRABLE INITIALLY DEFERRED FOR EACH ROW',
                   'EXISTS (SELECT 1 FROM reference_auditevent a JOIN reference_reviewevent r '
                   'ON r.id = a.review_id WHERE a.id = NEW.id)')
