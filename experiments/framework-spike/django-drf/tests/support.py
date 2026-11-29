"""Test support: a running candidate (real HTTP), separate database connections, and fixture seeding.

Fixture facts are trusted test setup written to the database. Requests carry only
the session cookie, the CSRF token, the target and the review intent.
"""
import http.cookiejar
import json
import secrets
import threading
import time
import urllib.error
import urllib.request

import psycopg
from django.conf import settings
from django.contrib.auth.models import User
from django.test import LiveServerTestCase

from eo_fixtures import load
from reference import models as m

FIXTURES = load()
EVIDENCE = {}          # fixture id -> observed facts, collected for the report
WAIT_SECONDS = 20


def connect():
    """A new autocommit connection, independent of every connection the candidate uses."""
    db = settings.DATABASES['default']
    return psycopg.connect(dbname=db['NAME'], host=db['HOST'], port=db['PORT'], user=db['USER'],
                           autocommit=True, connect_timeout=5)


def rows(sql, params=None):
    with connect() as c:
        return c.execute(sql, params).fetchall()


def execute(sql, params=None):
    with connect() as c:
        c.execute(sql, params)


SNAPSHOT = {
    'reviews': 'SELECT id, document_id, version_id, reviewer_id, person_id, organization_id, field_name, '
               'resolution, evidence_ref, revision FROM reference_reviewevent ORDER BY id',
    'audits': 'SELECT id, organization_ref, actor_id, action, outcome, reason, document_ref, version_ref, '
              'review_id FROM reference_auditevent ORDER BY id',
    'versions': 'SELECT id, document_id, label, field_name, evidence_ref FROM reference_documentversion ORDER BY id',
    'documents': 'SELECT id, organization_id, current_version, review_revision FROM reference_document ORDER BY id',
    'memberships': 'SELECT user_id, organization_id, status FROM reference_membership ORDER BY user_id, organization_id',
}


def snapshot():
    """Persisted state, read after the fact from a separate connection."""
    with connect() as c:
        return {name: c.execute(sql).fetchall() for name, sql in SNAPSHOT.items()}


class Client:
    """A browser-like HTTP client with its own cookie jar."""

    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.token = None

    def request(self, method, path, body=None, headers=None, csrf=True):
        headers = dict(headers or {})
        if body is not None:
            headers['Content-Type'] = 'application/json'
        if csrf and self.token and method != 'GET':
            headers.setdefault('X-CSRFToken', self.token)
        request = urllib.request.Request(self.base + path, method=method, headers=headers,
                                         data=None if body is None else json.dumps(body).encode())
        try:
            with self.opener.open(request, timeout=60) as response:
                return response.status, _json(response.read())
        except urllib.error.HTTPError as error:
            with error:
                return error.code, _json(error.read())

    def fetch_csrf(self):
        status, body = self.request('GET', '/api/csrf')
        assert status == 200, status
        self.token = body['csrfToken']

    def sign_in(self, username, password):
        self.fetch_csrf()
        status, _ = self.request('POST', '/api/session', {'username': username, 'password': password})
        assert status == 200, f'sign-in failed with {status}'
        self.fetch_csrf()                      # the token rotates at login


def _json(raw):
    try:
        return json.loads(raw)
    except ValueError:
        return {'non_json': True}


def review_path(data, action='/review'):
    return (f'/api/orgs/{data["request_org"]}/documents/{data["document"]}'
            f'/versions/{data["requested_version"]}{action}')


def intent(data, **changes):
    body = {'reviewed_field': data['reviewed_field'], 'resolution': data['resolution'],
            'evidence_ref': data['evidence_ref'], 'expected_review_revision': data['expected_review_revision'],
            'expected_maker_revision': data['expected_maker_revision']}
    body.update(changes)
    return body


class CandidateTestCase(LiveServerTestCase):
    """Each test starts from an emptied database and talks to a real threaded server."""

    def setUp(self):
        self.passwords = {}

    # ------------------------------------------------------------ seeding
    def user(self, name, person):
        if name in self.passwords:
            return User.objects.get(username=name)
        password = secrets.token_urlsafe()
        user = User.objects.create_user(username=name, password=password)
        self.passwords[name] = password
        person_row = m.Person.objects.get_or_create(pk=person)[0] if person else None
        m.Account.objects.create(user=user, person=person_row)
        return user

    def seed(self, data):
        """Write the trusted facts of one materialized fixture."""
        orgs = {name: m.Organization.objects.get_or_create(pk=name)[0]
                for name in {'org-a', 'org-b', data['request_org'], data['document_org']}}
        actor = self.user(data['actor'], data['person'])
        if data['operation'] == 'activate_membership':
            wanted = set(data['active_memberships']) | set(data['activate_orgs'])
            for org in sorted(wanted):
                state = m.Membership.ACTIVE if org in data['active_memberships'] else m.Membership.PENDING
                m.Membership.objects.create(user=actor, organization=orgs[org], status=state)
            return actor
        for org in data['active_memberships']:
            m.Membership.objects.create(user=actor, organization=orgs[org], status=m.Membership.ACTIVE)
        request_org = orgs[data['request_org']]
        if data['operational_role']:
            m.OperationalRole.objects.create(user=actor, organization=request_org, role=data['operational_role'])
        if data['admin_grant']:
            m.AdminGrant.objects.create(user=actor, organization=request_org)
        if data['review_right']:
            m.ReviewRight.objects.create(user=actor, organization=request_org, effect=data['review_right'])

        document_org = orgs[data['document_org']]
        document = m.Document.objects.create(pk=data['document'], organization=document_org,
                                             current_version=data['current_version'],
                                             review_revision=data['review_revision'])
        old = m.DocumentVersion.objects.create(document=document, label='v1', field_name=data['reviewed_field'],
                                               evidence_ref='evidence-v1-reference')
        current = m.DocumentVersion.objects.create(document=document, label=data['current_version'],
                                                   field_name=data['reviewed_field'],
                                                   evidence_ref=data['evidence_ref'])
        maker = self.user(data['maker_user'], data['maker_person']) if data['maker_user'] else None
        maker_person = (m.Person.objects.get_or_create(pk=data['maker_person'])[0]
                        if data['maker_person'] else None)
        m.MakerProvenance.objects.create(version=current, maker_user=maker, maker_person=maker_person,
                                         qualification=data['maker_qualification'], revision=data['maker_revision'])
        if data['material_hold']:
            m.Hold.objects.create(document=document, version=current, kind='MATERIAL', active=True)

        historic = self.user('user-historic', 'person-historic')
        review = m.ReviewEvent.objects.create(
            id=data['historical_review'], document=document, version=old, reviewer=historic,
            person_id='person-historic', organization=document_org, field_name=data['reviewed_field'],
            resolution='fictional-ref-01', evidence_ref='evidence-v1-reference', revision=0)
        m.AuditEvent.objects.create(
            id=data['historical_audit'], organization_ref=document_org.pk, actor=historic, action='confirm_review',
            outcome=m.AuditEvent.SUCCESS, document_ref=document.pk, version_ref='v1', review=review)
        return actor

    def apply_before_effect(self, data):
        """Commit the fixture's late changes on a separate connection."""
        changes = data['before_effect']
        actor = User.objects.get(username=data['actor']).pk
        for name, value in changes.items():
            if name == 'active_memberships':
                execute("UPDATE reference_membership SET status = 'ENDED' WHERE user_id = %s "
                        "AND status = 'ACTIVE' AND NOT organization_id = ANY(%s::text[])", (actor, value))
            elif name == 'operational_role':
                execute('UPDATE reference_operationalrole SET role = %s WHERE user_id = %s', (value, actor))
            elif name == 'current_version':
                execute('INSERT INTO reference_documentversion (document_id, label, field_name, evidence_ref) '
                        'VALUES (%s, %s, %s, %s)',
                        (data['document'], value, data['reviewed_field'], f'evidence-{value}-reference'))
                execute('UPDATE reference_document SET current_version = %s WHERE id = %s', (value, data['document']))
            elif name == 'maker_revision':
                execute('UPDATE reference_makerprovenance SET revision = %s WHERE version_id = '
                        '(SELECT id FROM reference_documentversion WHERE document_id = %s AND label = %s)',
                        (value, data['document'], data['requested_version']))
            elif name == 'material_hold':
                execute('INSERT INTO reference_hold (document_id, version_id, kind, active) '
                        'SELECT document_id, id, %s::varchar, %s::boolean FROM reference_documentversion '
                        'WHERE document_id = %s AND label = %s',
                        ('MATERIAL', value, data['document'], data['requested_version']))
            else:
                raise AssertionError(f'unhandled before_effect key {name}')

    # ------------------------------------------------------------ clients and concurrency
    def client_for(self, username=None):
        client = Client(self.live_server_url)
        if username:
            client.sign_in(username, self.passwords[username])
        else:
            client.fetch_csrf()
        return client

    def in_threads(self, *calls):
        """Start each call in its own thread. Returns (threads, results); join before reading results."""
        results = [None] * len(calls)

        def run(index, call):
            try:
                results[index] = call()
            except Exception as error:          # surfaced by the assertion that reads the result
                results[index] = error

        threads = [threading.Thread(target=run, args=(i, call), daemon=True) for i, call in enumerate(calls)]
        for thread in threads:
            thread.start()
        return threads, results

    def join(self, threads):
        for thread in threads:
            thread.join(WAIT_SECONDS)
            self.assertFalse(thread.is_alive(), 'a request did not finish')

    def wait_for_lock_waiters(self, count, wait_event=None):
        """Poll until `count` other backends of this database are blocked on a lock."""
        sql = ("SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() "
               "AND pid <> pg_backend_pid() AND wait_event_type = 'Lock'")
        if wait_event:
            sql += f" AND wait_event = '{wait_event}'"
        deadline = time.monotonic() + WAIT_SECONDS
        seen = 0
        while time.monotonic() < deadline:
            seen = rows(sql)[0][0]
            if seen >= count:
                return seen
            time.sleep(0.05)
        self.fail(f'expected {count} backends waiting on a lock, saw {seen}')

    def trigger(self, name, timing, function_body):
        """Install a test-only trigger on the audit table; it is removed when the test ends."""
        execute(f'CREATE FUNCTION {name}() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN {function_body} END $$')
        execute(f'CREATE {timing} EXECUTE FUNCTION {name}()')
        self.addCleanup(execute, f'DROP FUNCTION IF EXISTS {name}() CASCADE')
