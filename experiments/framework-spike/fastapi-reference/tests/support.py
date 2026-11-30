"""Test support: a running Uvicorn candidate (real HTTP), separate database connections, and seeding.

Fixture facts are trusted test setup written to the database. Requests carry only
the session cookie, the CSRF token, the target and the review intent.
"""
import atexit
import http.cookiejar
import json
import os
import secrets
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

import psycopg
from eo_fixtures import load
from sqlalchemy import func, select

from reference_app import db, security
from reference_app import models as m

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURES = load()
EVIDENCE = {}          # fixture id -> observed facts, collected for the report
WAIT_SECONDS = 20
_SERVER = {}


def server():
    """Start the candidate once per run, in its own process. Returns {'base', 'log'}."""
    if _SERVER:
        return _SERVER
    log = tempfile.NamedTemporaryFile(prefix='wpm103-server-', suffix='.log', delete=False)
    process = subprocess.Popen([sys.executable, '-m', 'reference_app.serve'], cwd=HERE, stdout=log,
                               stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUNBUFFERED='1'))
    _SERVER.update(process=process, log=log.name)
    deadline = time.monotonic() + WAIT_SECONDS
    port = None
    while time.monotonic() < deadline and process.poll() is None:
        if port is None:
            for line in server_log().splitlines():
                if line.startswith('LISTENING '):
                    port = int(line.split()[1])
        if port is not None:
            try:
                urllib.request.urlopen(f'http://127.0.0.1:{port}/docs', timeout=2)
            except urllib.error.HTTPError:
                _SERVER['base'] = f'http://127.0.0.1:{port}'
                return _SERVER
            except OSError:
                pass
        time.sleep(0.05)
    output = server_log()[-2000:]
    stop_server()
    raise RuntimeError(f'the candidate server did not start:\n{output}')


def server_log():
    with open(_SERVER['log'], encoding='utf-8', errors='replace') as f:
        return f.read()


def stop_server():
    if not _SERVER:
        return
    process = _SERVER['process']
    process.terminate()
    try:
        process.wait(10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(10)
    try:
        os.unlink(_SERVER['log'])
    except OSError:
        pass
    _SERVER.clear()


atexit.register(stop_server)


def connect():
    """A new autocommit connection, independent of every connection the candidate uses."""
    return psycopg.connect(**db.settings(), autocommit=True, connect_timeout=5)


def rows(sql, params=None):
    with connect() as c:
        return c.execute(sql, params).fetchall()


def execute(sql, params=None):
    with connect() as c:
        c.execute(sql, params)


SNAPSHOT = {
    'reviews': 'SELECT id, document_id, version_id, reviewer_id, person_id, organization_id, field_name, '
               'resolution, evidence_ref, revision FROM ref_review_event ORDER BY id',
    'audits': 'SELECT id, organization_ref, actor_id, action, outcome, reason, document_ref, version_ref, '
              'review_id FROM ref_audit_event ORDER BY id',
    'versions': 'SELECT id, document_id, label, field_name, evidence_ref FROM ref_document_version ORDER BY id',
    'documents': 'SELECT id, organization_id, current_version, review_revision FROM ref_document ORDER BY id',
    'memberships': 'SELECT user_id, organization_id, status FROM ref_membership ORDER BY user_id, organization_id',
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
        self.last_headers = None

    def request(self, method, path, body=None, headers=None, csrf=True, raw=None):
        headers = dict(headers or {})
        data = raw if raw is not None else None if body is None else json.dumps(body).encode()
        if data is not None:
            headers.setdefault('Content-Type', 'application/json')
        if csrf and self.token and method != 'GET':
            headers.setdefault('X-CSRF-Token', self.token)
        request = urllib.request.Request(self.base + path, method=method, headers=headers, data=data)
        try:
            with self.opener.open(request, timeout=60) as response:
                self.last_headers = response.headers
                return response.status, _json(response.read())
        except urllib.error.HTTPError as error:
            with error:
                self.last_headers = error.headers
                return error.code, _json(error.read())

    def cookie(self):
        return next((c.value for c in self.jar if c.name == security.COOKIE), None)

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
        return {'non_json': raw.decode('utf-8', 'replace')[:500]}


def review_path(data, action='/review'):
    return (f'/api/orgs/{data["request_org"]}/documents/{data["document"]}'
            f'/versions/{data["requested_version"]}{action}')


def intent(data, **changes):
    body = {'reviewed_field': data['reviewed_field'], 'resolution': data['resolution'],
            'evidence_ref': data['evidence_ref'], 'expected_review_revision': data['expected_review_revision'],
            'expected_maker_revision': data['expected_maker_revision']}
    body.update(changes)
    return body


class CandidateTestCase(unittest.TestCase):
    """Each test starts from an emptied database and talks to the running server."""

    @classmethod
    def setUpClass(cls):
        cls.base_url = server()['base']
        cls.engine = db.make_engine()
        cls.sessions = db.make_sessions(cls.engine)

    @classmethod
    def tearDownClass(cls):
        cls.engine.dispose()

    def setUp(self):
        self.passwords = {}
        tables = ', '.join(m.Base.metadata.tables)
        with connect() as c:
            c.execute("SET lock_timeout = '10s'")
            c.execute(f'TRUNCATE {tables} RESTART IDENTITY CASCADE')

    # ------------------------------------------------------------ seeding
    def add(self, session, row):
        session.add(row)
        session.flush()                        # rows are inserted in the order given
        return row

    def user(self, session, name, person):
        found = session.scalar(select(m.User).where(m.User.username == name))
        if found:
            return found
        self.passwords[name] = secrets.token_urlsafe()
        user = self.add(session, m.User(username=name, password_hash=security.hash_password(self.passwords[name])))
        if person and not session.get(m.Person, person):
            self.add(session, m.Person(id=person))
        self.add(session, m.Account(user_id=user.id, person_id=person))
        return user

    def seed(self, data):
        """Write the trusted facts of one materialized fixture."""
        with self.sessions.begin() as s:
            for org in sorted({'org-a', 'org-b', data['request_org'], data['document_org']}):
                self.add(s, m.Organization(id=org))
            actor = self.user(s, data['actor'], data['person'])
            if data['operation'] == 'activate_membership':
                for org in sorted(set(data['active_memberships']) | set(data['activate_orgs'])):
                    state = m.ACTIVE if org in data['active_memberships'] else m.PENDING
                    self.add(s, m.Membership(user_id=actor.id, organization_id=org, status=state))
                return
            for org in data['active_memberships']:
                self.add(s, m.Membership(user_id=actor.id, organization_id=org, status=m.ACTIVE))
            request_org = data['request_org']
            if data['operational_role']:
                self.add(s, m.OperationalRole(user_id=actor.id, organization_id=request_org,
                                              role=data['operational_role']))
            if data['admin_grant']:
                self.add(s, m.AdminGrant(user_id=actor.id, organization_id=request_org))
            if data['review_right']:
                self.add(s, m.ReviewRight(user_id=actor.id, organization_id=request_org, effect=data['review_right']))

            document_org = data['document_org']
            self.add(s, m.Document(id=data['document'], organization_id=document_org,
                                   current_version=data['current_version'], review_revision=data['review_revision']))
            old = self.add(s, m.DocumentVersion(document_id=data['document'], label='v1',
                                                field_name=data['reviewed_field'],
                                                evidence_ref='evidence-v1-reference'))
            current = self.add(s, m.DocumentVersion(document_id=data['document'], label=data['current_version'],
                                                    field_name=data['reviewed_field'],
                                                    evidence_ref=data['evidence_ref']))
            maker = self.user(s, data['maker_user'], data['maker_person']) if data['maker_user'] else None
            if data['maker_person'] and not s.get(m.Person, data['maker_person']):
                self.add(s, m.Person(id=data['maker_person']))
            self.add(s, m.MakerProvenance(version_id=current.id, maker_user_id=maker.id if maker else None,
                                          maker_person_id=data['maker_person'],
                                          qualification=data['maker_qualification'], revision=data['maker_revision']))
            if data['material_hold']:
                self.add(s, m.Hold(document_id=data['document'], version_id=current.id, kind='MATERIAL', active=True))

            historic = self.user(s, 'user-historic', 'person-historic')
            self.add(s, m.ReviewEvent(
                id=data['historical_review'], document_id=data['document'], version_id=old.id,
                reviewer_id=historic.id, person_id='person-historic', organization_id=document_org,
                field_name=data['reviewed_field'], resolution='fictional-ref-01',
                evidence_ref='evidence-v1-reference', revision=0))
            self.add(s, m.AuditEvent(
                id=data['historical_audit'], organization_ref=document_org, actor_id=historic.id,
                action='confirm_review', outcome=m.SUCCESS, document_ref=data['document'], version_ref='v1',
                review_id=data['historical_review']))

    def apply_before_effect(self, data):
        """Commit the fixture's late changes on a separate connection."""
        actor = rows('SELECT id FROM ref_user WHERE username = %s', (data['actor'],))[0][0]
        for name, value in data['before_effect'].items():
            if name == 'active_memberships':
                execute("UPDATE ref_membership SET status = 'ENDED' WHERE user_id = %s "
                        "AND status = 'ACTIVE' AND NOT organization_id = ANY(%s::text[])", (actor, value))
            elif name == 'operational_role':
                execute('UPDATE ref_operational_role SET role = %s WHERE user_id = %s', (value, actor))
            elif name == 'current_version':
                execute('INSERT INTO ref_document_version (document_id, label, field_name, evidence_ref) '
                        'VALUES (%s, %s, %s, %s)',
                        (data['document'], value, data['reviewed_field'], f'evidence-{value}-reference'))
                execute('UPDATE ref_document SET current_version = %s WHERE id = %s', (value, data['document']))
            elif name == 'maker_revision':
                execute('UPDATE ref_maker_provenance SET revision = %s WHERE version_id = '
                        '(SELECT id FROM ref_document_version WHERE document_id = %s AND label = %s)',
                        (value, data['document'], data['requested_version']))
            elif name == 'material_hold':
                execute('INSERT INTO ref_hold (document_id, version_id, kind, active) '
                        'SELECT document_id, id, %s::varchar, %s::boolean FROM ref_document_version '
                        'WHERE document_id = %s AND label = %s',
                        ('MATERIAL', value, data['document'], data['requested_version']))
            else:
                raise AssertionError(f'unhandled before_effect key {name}')

    def expire_sessions(self):
        with self.sessions.begin() as s:
            for row in s.scalars(select(m.LoginSession)):
                row.expires_at = func.now() - security.LIFETIME

    # ------------------------------------------------------------ clients and concurrency
    def client_for(self, username=None):
        client = Client(self.base_url)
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
        """Install a test-only trigger; it is removed when the test ends."""
        execute(f'CREATE FUNCTION {name}() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN {function_body} END $$')
        execute(f'CREATE {timing} EXECUTE FUNCTION {name}()')
        self.addCleanup(execute, f'DROP FUNCTION IF EXISTS {name}() CASCADE')
