"""FastAPI-specific checks: the handwritten session, CSRF and validation code, and no telemetry or egress."""
import importlib.metadata
import os
import socket
import time
import unittest
from unittest import mock

from reference_app import security, serve
from reference_app.api import NO_TELEMETRY, create_app

from .support import (FIXTURES, WAIT_SECONDS, CandidateTestCase, Client, execute, intent, review_path, rows,
                      server_log, snapshot)

ACTIVATE = '/api/orgs/org-b/membership/activation'
MARKER = 'wpm103-sensitive-marker-7f3a'


class SessionTests(CandidateTestCase):

    def setUp(self):
        super().setUp()
        self.data = FIXTURES['EO-01'][0]
        self.seed(self.data)
        self.actor = self.data['actor']

    def with_cookie(self, value, method='GET', body=None, headers=None):
        """A request from a fresh client that presents exactly this cookie value."""
        path = review_path(self.data, '' if method == 'GET' else '/review')
        headers = {'Cookie': f'{security.COOKIE}={value}', **(headers or {})}
        return Client(self.base_url).request(method, path, body, headers=headers)

    def wait_for_log(self, expected):
        deadline = time.monotonic() + WAIT_SECONDS
        while time.monotonic() < deadline:
            if expected in server_log():
                time.sleep(0.5)                    # let the rest of the traceback arrive
                return server_log()
            time.sleep(0.05)
        self.fail(f'{expected} never reached the server log')

    def test_fx_login_rotates_the_session(self):
        client = self.client_for()
        planted = client.cookie()
        client.sign_in(self.actor, self.passwords[self.actor])
        first = client.cookie()
        self.assertNotEqual(first, planted)
        self.assertEqual(self.with_cookie(planted)[0], 401, 'the pre-login token must not become signed in')
        client.sign_in(self.actor, self.passwords[self.actor])
        self.assertNotEqual(client.cookie(), first)
        self.assertEqual(self.with_cookie(first)[0], 401, 'a replaced token must stop working')
        self.assertEqual(client.request('GET', review_path(self.data, ''))[0], 200)

    def test_fx_only_token_digests_are_stored(self):
        client = self.client_for(self.actor)
        token = client.cookie()
        stored = rows('SELECT token_digest, user_id::text, expires_at::text FROM ref_session')
        everything = repr(stored) + repr(rows('SELECT username, password_hash FROM ref_user'))
        self.assertIn(security.digest(token), everything)
        for secret in (token, client.token, self.passwords[self.actor]):
            self.assertNotIn(secret, everything)

    def test_fx_expired_session_is_refused(self):
        client = self.client_for(self.actor)
        self.assertEqual(client.request('GET', review_path(self.data, ''))[0], 200)
        self.expire_sessions()
        before = snapshot()
        self.assertEqual(client.request('GET', review_path(self.data, '')),
                         (401, {'outcome': 'UNAUTHENTICATED'}))
        self.assertEqual(client.request('POST', review_path(self.data), intent(self.data))[0], 401)
        self.assertEqual(client.request('POST', ACTIVATE, {})[0], 401)
        self.assertEqual(snapshot(), before)

    def test_fx_unknown_or_tampered_token_is_refused(self):
        client = self.client_for(self.actor)
        token = client.cookie()
        flipped = token[:-1] + ('A' if token[-1] != 'A' else 'B')
        before = snapshot()
        for value in (flipped, token[:-1], security.digest(token), 'x' * 43, ''):
            self.assertEqual(self.with_cookie(value)[0], 401, repr(value))
            headers = {'X-CSRF-Token': security.csrf_token(value)}
            self.assertEqual(self.with_cookie(value, 'POST', intent(self.data), headers)[0], 401, repr(value))
        for headers in ({'Authorization': f'Bearer {token}'}, {'X-Session': token}):
            status, _ = Client(self.base_url).request('GET', review_path(self.data, ''), headers=headers)
            self.assertEqual(status, 401, headers)
        self.assertEqual(snapshot(), before)
        self.assertEqual(self.with_cookie(token)[0], 200)          # positive control

    def test_fx_csrf_token_of_another_session_is_refused(self):
        client = self.client_for(self.actor)
        others = [self.client_for(self.data['maker_user']), self.client_for(self.actor), self.client_for()]
        before = snapshot()
        for other in others:
            status, body = client.request('POST', review_path(self.data), intent(self.data),
                                          headers={'X-CSRF-Token': other.token})
            self.assertEqual((status, body.get('reason')), (403, 'CSRF'), body)
        anonymous = self.client_for()
        login = anonymous.request('POST', '/api/session',
                                  {'username': self.actor, 'password': self.passwords[self.actor]},
                                  headers={'X-CSRF-Token': client.token})
        self.assertEqual(login[0], 403)
        self.assertEqual(snapshot(), before)
        self.assertEqual(client.request('POST', review_path(self.data), intent(self.data))[0], 201)

    def test_fx_wrong_credentials_are_refused_alike(self):
        answers = []
        for username, secret in ((self.actor, 'wrong-' + MARKER), ('user-absent', self.passwords[self.actor])):
            client = self.client_for()
            token = client.cookie()
            answers.append(client.request('POST', '/api/session', {'username': username, 'password': secret}))
            self.assertEqual(client.cookie(), token)
            self.assertEqual(self.with_cookie(token)[0], 401)
        self.assertEqual(answers, [(403, {'outcome': 'DENIED'})] * 2)

    def test_fx_validation_errors_do_not_echo_input(self):
        client = self.client_for(self.actor)
        anonymous = self.client_for()
        before = snapshot()
        long_value = MARKER + 'z' * 200
        attempts = [
            (anonymous, '/api/session', {'username': self.actor, 'password': long_value}, None),
            (anonymous, '/api/session', {'username': self.actor, 'password': [MARKER]}, None),
            (anonymous, '/api/session', {MARKER: MARKER}, None),
            (anonymous, '/api/session', None, f'{{"password": "{MARKER}"'.encode()),
            (client, review_path(self.data), intent(self.data, **{MARKER: 1}), None),
            (client, review_path(self.data), intent(self.data, resolution=long_value), None),
            (client, review_path(self.data), intent(self.data, expected_review_revision=MARKER), None),
            (client, review_path(self.data), None, MARKER.encode()),
        ]
        for who, path, body, raw in attempts:
            status, answer = who.request('POST', path, body, raw=raw)
            self.assertEqual(status, 422, (path, answer))
            self.assertNotIn(MARKER, repr(answer))
        # A body that is not UTF-8 is refused by FastAPI itself, before validation, with 400.
        status, answer = client.request('POST', review_path(self.data), raw=b'\x80' + MARKER.encode())
        self.assertEqual(status, 400, answer)
        self.assertNotIn(MARKER, repr(answer))
        self.assertEqual(snapshot(), before)
        self.assertNotIn(MARKER, server_log())

    def test_fx_body_values_are_accepted_as_in_the_django_candidate(self):
        client = self.client_for(self.actor)
        before = snapshot()
        for change in ({'expected_review_revision': False}, {'expected_review_revision': '1.5'},
                       {'expected_review_revision': ''}, {'expected_maker_revision': 1e16},
                       {'resolution': True}, {'resolution': '  '}, {'resolution': 'a\x00b'},
                       {'resolution': '\ud800'}, {'resolution': float('nan')}, {'resolution': 'r' * 129}):
            status, _ = client.request('POST', review_path(self.data), intent(self.data, **change))
            self.assertEqual(status, 422, change)
        for media in ('text/plain', 'application/ld+json', 'application/x-www-form-urlencoded'):
            status, _ = client.request('POST', review_path(self.data), intent(self.data),
                                       headers={'Content-Type': media})
            self.assertEqual(status, 415, media)
        self.assertEqual(client.request('POST', ACTIVATE, raw=b'null')[0], 422)
        self.assertEqual(snapshot(), before)
        # An activation without a body reaches the decision, which refuses a second active membership.
        status, body = client.request('POST', ACTIVATE)
        self.assertEqual((status, body.get('reason')), (403, 'ALREADY_ACTIVE'), body)
        # Numbers as text, text as a number and surrounding whitespace are accepted and normalised.
        status, body = client.request('POST', review_path(self.data), intent(
            self.data, expected_review_revision=' 0 ', expected_maker_revision=2.0, resolution=7,
            evidence_ref=f'  {self.data["evidence_ref"]}  '))
        self.assertEqual(status, 201, body)
        stored = rows('SELECT resolution, evidence_ref, revision FROM ref_review_event WHERE id = %s',
                      (body['review_id'],))
        self.assertEqual(stored, [('7', self.data['evidence_ref'], 1)])

    def test_fx_database_errors_disclose_no_submitted_value(self):
        client = self.client_for()
        token = client.cookie()
        # Make the user lookup itself fail, with the submitted name among its parameters.
        execute('ALTER TABLE ref_user RENAME TO ref_user_hidden')
        self.addCleanup(execute, 'ALTER TABLE ref_user_hidden RENAME TO ref_user')
        status, answer = client.request('POST', '/api/session',
                                        {'username': MARKER, 'password': 'wrong-' + MARKER})
        self.assertGreaterEqual(status, 500, answer)
        self.assertNotIn(MARKER, repr(answer))
        log = self.wait_for_log('ProgrammingError')   # the traceback is written after the response is sent
        self.assertIn('SQL parameters hidden', log)
        self.assertNotIn(MARKER, log)
        self.assertEqual(self.with_cookie(token)[0], 401)

    def test_fx_tokens_and_passwords_are_not_disclosed(self):
        client = Client(self.base_url)
        client.fetch_csrf()
        flags = client.last_headers['Set-Cookie'].lower()
        self.assertIn('httponly', flags)
        self.assertIn('samesite=lax', flags)
        client.sign_in(self.actor, self.passwords[self.actor])
        secrets_in_use = (client.cookie(), self.passwords[self.actor])
        answers = [client.request('GET', review_path(self.data, '')),
                   client.request('POST', review_path(self.data), intent(self.data)),
                   client.request('GET', '/api/csrf')]
        for secret in secrets_in_use:
            self.assertNotIn(secret, repr(answers))
            self.assertNotIn(secret, server_log())
        self.assertNotIn(client.token, server_log())
        self.assertIn('/api/session', server_log(), 'the server log being searched must be the live one')

    def test_fx_interactive_docs_are_disabled(self):
        client = self.client_for(self.actor)
        for path in ('/docs', '/redoc', '/openapi.json'):
            self.assertEqual(client.request('GET', path)[0], 404, path)

    def test_fx_untrusted_host_is_refused(self):
        client = self.client_for(self.actor)
        status, _ = client.request('GET', review_path(self.data, ''), headers={'Host': 'attacker.invalid'})
        self.assertEqual(status, 400)


class NoExportTests(unittest.TestCase):

    def test_fx_only_the_telemetry_api_is_installed(self):
        names = {d.metadata['Name'].lower() for d in importlib.metadata.distributions()}
        self.assertEqual({n for n in names if n.startswith('opentelemetry')}, {'opentelemetry-api'})

    def test_fx_telemetry_stays_disabled_despite_environment(self):
        hostile = {'FASTAPI_OTEL_AUTO_CONFIGURE': 'true', 'OTEL_EXPORTER_OTLP_ENDPOINT': 'http://192.0.2.1:4318'}
        with mock.patch.dict(os.environ, hostile):
            app = create_app(None)
            self.assertEqual({key: app._telemetry[key] for key in NO_TELEMETRY}, NO_TELEMETRY)
            self.assertFalse(app._native_telemetry.enabled())
            environment = dict(os.environ, PGHOST='192.0.2.1')
            serve.scrub(environment)
        self.assertEqual([k for k in environment if k.startswith(serve.SCRUBBED)], ['OTEL_SDK_DISABLED'])

    def test_fx_egress_guard_refuses_non_loopback_connections(self):
        probe = socket.socket()
        self.addCleanup(probe.close)
        for address in (('192.0.2.1', 4318), ('example.invalid', 443)):
            with self.assertRaises(serve.EgressRefused):
                serve.refuse_egress('socket.connect', (probe, address))
        serve.refuse_egress('socket.connect', (probe, ('127.0.0.1', 5432)))
