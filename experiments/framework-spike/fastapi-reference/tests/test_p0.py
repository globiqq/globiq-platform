"""The 19 supplementary P0 negatives, with the same names and assertions as the Django candidate.

Only two HTTP statuses differ, as allowed by L-033 D7: 401 where unauthenticated
requests are refused, and 422 where an invalid body is refused.
"""
import psycopg

from reference_app import models as m

from .support import (FIXTURES, CandidateTestCase, connect, execute, intent, review_path, rows, snapshot)

ACTIVATE = '/api/orgs/org-b/membership/activation'
PAUSE_LOCK = 4103


class P0Tests(CandidateTestCase):

    def base(self, **changes):
        data = {**FIXTURES['EO-01'][0], **changes}
        self.seed(data)
        return data

    def assert_no_write(self, before):
        after = snapshot()
        for name in ('reviews', 'versions', 'documents', 'memberships'):
            self.assertEqual(after[name], before[name], f'{name} changed')
        self.assertEqual([r for r in after['audits'] if r[4] == 'SUCCESS'],
                         [r for r in before['audits'] if r[4] == 'SUCCESS'])

    def assert_reason(self, data, reason, body_changes=None):
        client = self.client_for(data['actor'])
        before = snapshot()
        status, body = client.request('POST', review_path(data), intent(data, **(body_changes or {})))
        self.assertEqual((status, body.get('reason')), (403, reason), body)
        self.assert_no_write(before)

    # ------------------------------------------------------------ identity and request forgery
    def test_p0_unauthenticated_requests_are_refused(self):
        data = self.base()
        client = self.client_for()
        before = snapshot()
        for method, path, body in (('GET', review_path(data, ''), None), ('POST', review_path(data), intent(data)),
                                   ('POST', ACTIVATE, {})):
            status, _ = client.request(method, path, body, headers={'X-User': data['actor']})
            self.assertEqual(status, 401, (method, path))
        self.assertEqual(snapshot(), before)

    def test_p0_csrf_is_required(self):
        data = self.base()
        client = self.client_for(data['actor'])
        before = snapshot()
        self.assertEqual(client.request('POST', review_path(data), intent(data), csrf=False)[0], 403)
        wrong = client.request('POST', review_path(data), intent(data), headers={'X-CSRF-Token': 'A' * 64})
        self.assertEqual(wrong[0], 403)
        self.assertEqual(client.request('POST', ACTIVATE, {}, csrf=False)[0], 403)
        anonymous = self.client_for()
        login = anonymous.request('POST', '/api/session',
                                  {'username': data['actor'], 'password': self.passwords[data['actor']]}, csrf=False)
        self.assertEqual(login[0], 403)
        self.assertEqual(snapshot(), before)
        # Positive control: the same session and body succeed once the token is sent.
        self.assertEqual(client.request('POST', review_path(data), intent(data))[0], 201)

    def test_p0_forged_trust_headers_grant_nothing(self):
        data = self.base(operational_role=None, admin_grant=True)
        client = self.client_for(data['actor'])
        before = snapshot()
        headers = {'X-User': 'user-maker', 'X-Role': 'REVIEWER', 'X-Org': 'org-a', 'X-Tenant': 'org-a',
                   'X-Person': 'person-other', 'X-Review-Right': 'ALLOW'}
        status, body = client.request('POST', review_path(data), intent(data), headers=headers)
        self.assertEqual((status, body.get('reason')), (403, 'ROLE_NOT_REVIEWER'), body)
        self.assert_no_write(before)

    def test_p0_forged_body_fields_are_rejected(self):
        data = self.base()
        client = self.client_for(data['actor'])
        before = snapshot()
        for extra in ({'actor': 'user-maker'}, {'role': 'REVIEWER'}, {'organization': 'org-b'},
                      {'person': 'person-other'}):
            self.assertEqual(client.request('POST', review_path(data), intent(data, **extra))[0], 422, extra)
        self.assertEqual(client.request('POST', ACTIVATE, {'user': 'user-maker'})[0], 422)
        self.assertEqual(snapshot(), before)

    # ------------------------------------------------------------ tenant isolation
    def test_p0_foreign_and_absent_resources_look_identical(self):
        data = self.base(document_org='org-b')
        client = self.client_for(data['actor'])
        targets = [data, {**data, 'document': 'doc-absent'}, {**data, 'request_org': 'org-b'},
                   {**data, 'request_org': 'org-absent'}]
        before = snapshot()
        for target in targets:
            for method, path, body in (('GET', review_path(target, ''), None),
                                       ('POST', review_path(target), intent(target))):
                self.assertEqual(client.request(method, path, body), (404, {'outcome': 'NOT_FOUND'}), path)
        self.assert_no_write(before)

    # ------------------------------------------------------------ further fail-closed facts
    def test_p0_explicit_deny_right(self):
        self.assert_reason(self.base(review_right='DENY'), 'NO_REVIEW_RIGHT')

    def test_p0_contributor_cannot_review(self):
        self.assert_reason(self.base(operational_role='CONTRIBUTOR'), 'ROLE_NOT_REVIEWER')

    def test_p0_unknown_actor_identity(self):
        self.assert_reason(self.base(person=None), 'IDENTITY_UNKNOWN')

    def test_p0_missing_maker_provenance(self):
        data = self.base()
        execute('DELETE FROM ref_maker_provenance')
        self.assert_reason(data, 'MAKER_UNRESOLVED')

    def test_p0_stale_review_revision(self):
        self.assert_reason(self.base(), 'STALE_REVIEW_REVISION', {'expected_review_revision': 7})

    def test_p0_stale_maker_revision(self):
        self.assert_reason(self.base(), 'STALE_MAKER_REVISION', {'expected_maker_revision': 1})

    def test_p0_wrong_evidence_reference(self):
        self.assert_reason(self.base(), 'SUBJECT_MISMATCH', {'evidence_ref': 'evidence-v1-reference'})

    def test_p0_superseded_version_cannot_be_reviewed(self):
        data = self.base()
        self.assert_reason({**data, 'requested_version': 'v1'}, 'STALE_VERSION')

    def test_p0_activation_needs_eligibility(self):
        data = self.base(active_memberships=[])
        client = self.client_for(data['actor'])
        status, body = client.request('POST', ACTIVATE, {})
        self.assertEqual((status, body.get('reason')), (403, 'NOT_ELIGIBLE'))
        self.assertEqual(snapshot()['memberships'], [])

    def test_p0_failed_denial_audit_still_denies(self):
        data = self.base(actor='user-maker', person='person-maker')
        client = self.client_for(data['actor'])
        self.trigger('wpm103_no_audit', 'TRIGGER wpm103_no_audit_t BEFORE INSERT ON ref_audit_event FOR EACH ROW',
                     "RAISE EXCEPTION 'audit unavailable';")
        before = snapshot()
        status, body = client.request('POST', review_path(data), intent(data))
        self.assertEqual((status, body.get('reason')), (403, 'MAKER_CHECKER'))
        self.assertEqual(snapshot(), before)

    # ------------------------------------------------------------ database guarantees
    def test_p0_history_is_immutable(self):
        self.base()
        before = snapshot()
        for sql in ("UPDATE ref_review_event SET resolution = 'x'", 'DELETE FROM ref_review_event',
                    "UPDATE ref_audit_event SET outcome = 'DENIED'", 'DELETE FROM ref_audit_event',
                    "UPDATE ref_document_version SET evidence_ref = 'x'", 'DELETE FROM ref_document_version'):
            with self.assertRaises(psycopg.errors.RaiseException, msg=sql):
                execute(sql)
        self.assertEqual(snapshot(), before)

    def test_p0_database_refuses_second_active_membership(self):
        data = self.base()
        actor = rows('SELECT id FROM ref_user WHERE username = %s', (data['actor'],))[0][0]
        try:
            execute('INSERT INTO ref_membership (user_id, organization_id, status) VALUES (%s, %s, %s)',
                    (actor, 'org-b', m.ACTIVE))
        except psycopg.errors.UniqueViolation:
            pass
        else:
            self.fail('the database accepted a second active membership')
        self.assertEqual([r[1] for r in snapshot()['memberships'] if r[2] == 'ACTIVE'], ['org-a'])

    # ------------------------------------------------------------ concurrency
    def test_p0_concurrent_double_confirmation_commits_once(self):
        data = self.base()
        clients = [self.client_for(data['actor']), self.client_for(data['actor'])]
        calls = [lambda c=c: c.request('POST', review_path(data), intent(data)) for c in clients]
        with connect() as gate:
            gate.execute('BEGIN')
            gate.execute('SELECT 1 FROM ref_document WHERE id = %s FOR UPDATE', (data['document'],))
            threads, results = self.in_threads(*calls)
            self.wait_for_lock_waiters(2)
            gate.execute('COMMIT')
        self.join(threads)
        self.assertEqual(sorted(r[0] for r in results), [201, 403], results)
        self.assertEqual(next(r for r in results if r[0] == 403)[1]['reason'], 'STALE_REVIEW_REVISION')
        self.assertEqual(rows('SELECT count(*) FROM ref_review_event WHERE revision > 0'), [(1,)])
        self.assertEqual(rows("SELECT count(*) FROM ref_audit_event WHERE outcome = 'SUCCESS' "
                              'AND review_id <> %s', (data['historical_review'],)), [(1,)])

    def test_p0_facts_cannot_change_while_a_decision_is_open(self):
        """Pause a decision after its checks and before its first write, then try to change each fact."""
        data = self.base()
        client = self.client_for(data['actor'])
        # Before the review insert nothing has been written yet: only the explicit row locks protect the facts.
        self.trigger('wpm103_pause', 'TRIGGER wpm103_pause_t BEFORE INSERT ON ref_review_event FOR EACH ROW',
                     f'PERFORM pg_advisory_xact_lock({PAUSE_LOCK}); RETURN NEW;')
        writes = {
            'revoke membership': "UPDATE ref_membership SET status = 'ENDED'",
            'replace role': "UPDATE ref_operational_role SET role = 'CONTRIBUTOR'",
            'remove right': 'DELETE FROM ref_review_right',
            'place hold': 'INSERT INTO ref_hold (document_id, version_id, kind, active) '
                          "SELECT document_id, id, 'MATERIAL', true FROM ref_document_version "
                          "WHERE label = 'v2'",
            'change provenance': 'UPDATE ref_maker_provenance SET revision = revision + 1',
        }
        got_through = []
        with connect() as gate:
            gate.execute('SELECT pg_advisory_lock(%s)', (PAUSE_LOCK,))
            threads, results = self.in_threads(lambda: client.request('POST', review_path(data), intent(data)))
            try:
                self.wait_for_lock_waiters(1, wait_event='advisory')
                for name, sql in writes.items():
                    with connect() as writer:
                        writer.execute("SET lock_timeout = '750ms'")
                        try:
                            writer.execute(sql)
                            got_through.append(name)
                        except psycopg.errors.LockNotAvailable:
                            pass
            finally:
                gate.execute('SELECT pg_advisory_unlock(%s)', (PAUSE_LOCK,))
                self.join(threads)
        self.assertEqual(got_through, [], 'these facts changed under an open decision')
        self.assertEqual(results[0][0], 201, results)
        execute(writes['revoke membership'])          # positive control: it applies once the decision is over
        self.assertEqual({r[2] for r in snapshot()['memberships']}, {'ENDED'})
