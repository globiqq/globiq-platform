#!/usr/bin/env python3
"""Run the WP-M1-03 candidate against a disposable PostgreSQL database.

    python run.py [--only TEST_NAME ...] [--json PATH] [--skip-migration-check]

Exit 0: every selected check passed. 1: FAILED. 2: BLOCKED_ENV, never a pass.
Results are candidate reference evidence (EXECUTED_REFERENCE_ONLY), never product evidence.

It connects only when GLOBIQ_ENV=ci-synthetic, because the one authorized database
is the disposable CI service (ledger L-033). It touches databases named
globiq_test_wpm103_* only, and drops only those it created in the same run.
"""
import argparse
import glob
import hashlib
import json
import os
import platform
import re
import secrets
import subprocess
import sys
import unittest
from datetime import datetime, timezone
from importlib.metadata import version

HERE = os.path.dirname(os.path.abspath(__file__))
SPIKE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(SPIKE))
SHARED = os.path.join(SPIKE, 'shared')
for path in (HERE, SHARED, os.path.join(ROOT, 'scripts', 'dev')):
    sys.path.insert(0, path)

import devenv        # noqa: E402  the WP-M0-05 synthetic configuration and its validator
import eo_fixtures   # noqa: E402

OK, FAILED, BLOCKED = 0, 1, 2
LABEL = 'EXECUTED_REFERENCE_ONLY'
POSTGRES_MAJOR = '17'
MAINTENANCE = 'globiq_test_wpm103_maint'          # created by the CI service itself
TEST_DB = re.compile(r'globiq_test_wpm103_[a-z0-9_]{1,40}')
MODULES = ('tests.test_oracles', 'tests.test_p0', 'tests.test_fastapi')
PACKAGES = ('fastapi', 'starlette', 'uvicorn', 'pydantic', 'sqlalchemy', 'alembic', 'psycopg', 'opentelemetry-api')


class Blocked(Exception):
    pass


class Failed(Exception):
    pass


def configuration():
    cfg, errors = devenv.load_config()
    if errors:
        raise Failed('synthetic configuration rejected: ' + '; '.join(errors))
    if cfg['GLOBIQ_ENV'] != 'ci-synthetic':
        raise Blocked('no authorized database here: only the disposable CI service may be used (L-033); '
                      'nothing was contacted')
    return cfg


class Server:
    """Creates and drops only the databases of this run."""

    def __init__(self, cfg):
        try:
            import psycopg
        except ImportError as error:
            raise Blocked(f'missing dependency {error.name}; install requirements.lock')
        for key in [k for k in os.environ if k.startswith('PG')]:     # no inherited host or password
            del os.environ[key]
        self.psycopg = psycopg
        self.cfg = cfg
        self.created = []
        try:
            with self.connect(MAINTENANCE) as c:
                self.version = c.execute("SELECT current_setting('server_version')").fetchone()[0]
        except psycopg.OperationalError as error:
            raise Blocked(f'test database server unavailable: {str(error).splitlines()[0][:160]}')
        if self.version.split('.')[0] != POSTGRES_MAJOR:
            raise Blocked(f'PostgreSQL {POSTGRES_MAJOR} is required, found {self.version}')

    def connect(self, name):
        if not TEST_DB.fullmatch(name):
            raise Failed(f'refusing to connect to {name!r}')
        return self.psycopg.connect(dbname=name, host=self.cfg['GLOBIQ_TEST_DB_HOST'],
                                    port=self.cfg['GLOBIQ_TEST_DB_PORT'], user=self.cfg['GLOBIQ_TEST_DB_USER'],
                                    autocommit=True, connect_timeout=5)

    def create(self, purpose):
        name = f'globiq_test_wpm103_{purpose}_{secrets.token_hex(4)}'
        if not TEST_DB.fullmatch(name):
            raise Failed(f'refusing database name {name!r}')
        with self.connect(MAINTENANCE) as c:
            c.execute(f'CREATE DATABASE "{name}"')       # fails if it already exists
        self.created.append(name)
        return name

    def drop_all(self):
        leftover = []
        with self.connect(MAINTENANCE) as c:
            for name in list(self.created):
                c.execute(f'DROP DATABASE "{name}" WITH (FORCE)')
                if c.execute('SELECT count(*) FROM pg_database WHERE datname = %s', (name,)).fetchone()[0]:
                    leftover.append(name)
                self.created.remove(name)
        if leftover:
            raise Failed(f'databases not dropped: {leftover}')


def candidate_env(cfg, name):
    return dict(os.environ, GLOBIQ_ENV=cfg['GLOBIQ_ENV'], WPM103_DB_NAME=name,
                WPM103_DB_HOST=cfg['GLOBIQ_TEST_DB_HOST'], WPM103_DB_PORT=cfg['GLOBIQ_TEST_DB_PORT'],
                WPM103_DB_USER=cfg['GLOBIQ_TEST_DB_USER'], PYTHONPATH=os.pathsep.join((HERE, SHARED)),
                PYTHONDONTWRITEBYTECODE='1')


def migrate(cfg, name, *args):
    argv = [sys.executable, '-m', 'reference_app.migrate', *args]
    done = subprocess.run(argv, cwd=HERE, env=candidate_env(cfg, name), capture_output=True, text=True, timeout=300)
    if done.returncode:
        raise Failed(f'migrate {" ".join(args)} failed:\n{done.stderr[-2000:]}')


def schema(server, name):
    """(tables, functions, triggers) the migrations created in the public schema."""
    with server.connect(name) as c:
        tables = [r[0] for r in c.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY 1")]
        functions = c.execute("SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace "
                              "WHERE n.nspname = 'public'").fetchone()[0]
        triggers = c.execute('SELECT count(*) FROM pg_trigger WHERE NOT tgisinternal').fetchone()[0]
    return tables, functions, triggers


def migration_check(server, cfg):
    """Apply from empty, compare with the models, roll everything back, apply again."""
    name = server.create('mig')
    if schema(server, name) != ([], 0, 0):
        raise Failed('the migration database was not empty')
    migrate(cfg, name, 'upgrade', 'head')
    migrate(cfg, name, 'drift')
    applied = schema(server, name)
    migrate(cfg, name, 'downgrade', 'base')
    rolled_back = schema(server, name)
    if rolled_back != (['alembic_version'], 0, 0):
        raise Failed(f'rollback left objects behind: {rolled_back}')
    migrate(cfg, name, 'upgrade', 'head')
    reapplied = schema(server, name)
    if reapplied != applied or not applied[1] or not applied[2]:
        raise Failed(f'reapply differs: {applied} then {reapplied}')
    return {'applied': {'tables': len(applied[0]), 'functions': applied[1], 'triggers': applied[2]},
            'matches_models': True, 'after_rollback': rolled_back[0], 'reapplied_identical': True}


class Result(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.outcomes = {}

    def _put(self, test, state, detail=''):
        self.outcomes[test.id().rsplit('.', 1)[-1]] = (state, detail)

    def addSuccess(self, test):
        super().addSuccess(test)
        self._put(test, 'PASS')

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._put(test, 'FAIL', str(err[1]).splitlines()[0][:300] if str(err[1]) else '')

    def addError(self, test, err):
        super().addError(test, err)
        self._put(test, 'ERROR', f'{err[0].__name__}: {err[1]}'[:300])

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self._put(test, 'SKIP', reason)

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self._put(test, 'XFAIL')

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self._put(test, 'XPASS')


def flatten(suite):
    for item in suite:
        yield from flatten(item) if isinstance(item, unittest.TestSuite) else [item]


def comparable(names):
    return {n for n in names if n.startswith(('test_eo_', 'test_p0_'))}


def parity(names):
    """The oracle and P0 test names must be exactly those of the Django candidate (read, never changed)."""
    other = set()
    for path in glob.glob(os.path.join(SPIKE, 'django-drf', 'tests', 'test_*.py')):
        with open(path, encoding='utf-8') as f:
            other |= comparable(re.findall(r'^    def (test_\w+)\(', f.read(), re.M))
    mine = comparable(names)
    if not other or mine != other:
        raise Failed(f'comparable tests differ: missing {sorted(other - mine)}, extra {sorted(mine - other)}')
    return len(mine)


def run_tests(cfg, name, only):
    os.environ.update(candidate_env(cfg, name))
    loader = unittest.defaultTestLoader
    tests = list(flatten(loader.loadTestsFromNames(list(MODULES))))
    names = [t.id().rsplit('.', 1)[-1] for t in tests]
    if only:
        tests = [t for t in tests if t.id().rsplit('.', 1)[-1] in only]
        missing = set(only) - {t.id().rsplit('.', 1)[-1] for t in tests}
        if missing:
            raise Failed(f'unknown test names: {sorted(missing)}')
    else:
        print(f'Parity: {parity(names)} oracle and P0 test names match the Django candidate')
    from tests import support
    try:
        result = unittest.TextTestRunner(resultclass=Result, verbosity=2, stream=sys.stdout).run(
            unittest.TestSuite(tests))
    finally:
        support.stop_server()
    class_errors = [f'{t}: {e.strip().splitlines()[-1]}' for t, e in result.errors
                    if not hasattr(t, '_testMethodName')]
    return len(tests), result.outcomes, class_errors, support.EVIDENCE


def judge(selected, outcomes, class_errors, fixtures, only):
    """Problems that make the run FAILED. A skipped, missing or unrun test is never a pass."""
    problems = [f'{name}: {state} {detail}' for name, (state, detail) in sorted(outcomes.items()) if state != 'PASS']
    problems += [f'suite error: {e}' for e in class_errors]
    if len(outcomes) != selected or not selected:
        problems.append(f'{len(outcomes)} of {selected} selected tests produced a result')
    if not only:
        unrun = [f for f in fixtures if outcomes.get(f'test_{f.lower().replace("-", "_")}', ('NOT_RUN',))[0] != 'PASS']
        if unrun:
            problems.append(f'mandatory oracles without a PASS: {unrun}')
    return problems


def commit():
    done = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'HEAD'], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else 'UNKNOWN'


def file_digest(path):
    """SHA-256 of the committed (LF) content, whatever the checkout's line endings."""
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read().replace(b'\r\n', b'\n')).hexdigest()


def summary_table(report):
    lines = [f'## WP-M1-03 FastAPI candidate: {report["state"]}', '',
             'Candidate reference evidence only. The 103 product tests remain NOT_RUN.', '']
    if report.get('fixtures'):
        lines += ['| Fixture | SHA-256 | Result | Observed |', '| --- | --- | --- | --- |']
        for fixture_id, row in report['fixtures'].items():
            observed = ', '.join(f'{k}={v}' for k, v in row['observed'].items() if k != 'digest')
            lines.append(f'| {fixture_id} | `{row["digest"]}` | {row["result"]} | {observed.replace("|", "/")} |')
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--only', nargs='+', help='run only these test method names')
    parser.add_argument('--json', help='write the report to this path')
    parser.add_argument('--skip-migration-check', action='store_true')
    args = parser.parse_args(argv)
    report = {'wp': 'WP-M1-03', 'candidate': 'FastAPI', 'commit': commit(),
              'branch_head': os.environ.get('WPM103_BRANCH_HEAD') or 'not provided',
              'utc': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
              'python': platform.python_version(), 'command': 'run.py ' + ' '.join(argv or sys.argv[1:]),
              'lock_sha256': file_digest(os.path.join(HERE, 'requirements.lock'))}
    server, code = None, OK
    try:
        fixtures = eo_fixtures.load()
        print(f'Frozen fixtures: {len(fixtures)} digests and expected-outcome rows verified')
        server = Server(configuration())
        report.update({name: version(name) for name in PACKAGES}, postgresql=server.version)
        if not args.skip_migration_check:
            report['migrations'] = migration_check(server, server.cfg)
            print(f'Migrations: apply, roll back, reapply PASS {report["migrations"]}')
        name = server.create('run')
        migrate(server.cfg, name, 'upgrade', 'head')
        report['database'] = name
        selected, outcomes, class_errors, evidence = run_tests(server.cfg, name, args.only)
        problems = judge(selected, outcomes, class_errors, fixtures, args.only)
        report['tests'] = {n: {'result': s, 'detail': d} for n, (s, d) in sorted(outcomes.items())}
        report['fixtures'] = {
            f: {'digest': digest, 'result': outcomes.get(f'test_{f.lower().replace("-", "_")}', ('NOT_RUN',))[0],
                'observed': evidence.get(f, {})}
            for f, (_, digest) in fixtures.items()}
        report['problems'] = problems
        code = FAILED if problems else OK
        report['state'] = 'FAILED' if problems else LABEL
    except Blocked as error:
        code, report['state'], report['problems'] = BLOCKED, 'BLOCKED_ENV', [str(error)]
    except (Failed, eo_fixtures.FrozenFixtureError) as error:
        code, report['state'], report['problems'] = FAILED, 'FAILED', [str(error)]
    finally:
        if server is not None:
            try:
                server.drop_all()
                print('Disposable databases of this run: dropped and verified')
            except Exception as error:        # a leftover database is a failure, never silent
                code, report['state'] = FAILED, 'FAILED'
                report.setdefault('problems', []).append(f'cleanup: {error}')
    for problem in report.get('problems', []):
        print(f'PROBLEM {problem}')
    counts, groups = {}, {}
    for test, row in report.get('tests', {}).items():
        counts[row['result']] = counts.get(row['result'], 0) + 1
        group = {'test_eo': 'oracles', 'test_p0': 'p0', 'test_fx': 'fastapi'}.get(test[:7], 'other')
        bucket = groups.setdefault(group, {})
        bucket[row['result']] = bucket.get(row['result'], 0) + 1
    report['counts'], report['counts_by_group'] = counts, groups
    shown = ('python', *PACKAGES, 'postgresql')
    print(', '.join(f'{k} {report[k]}' for k in shown if k in report))
    print(f'Lock SHA-256 {report["lock_sha256"]}')
    print(f'Checked-out commit {report["commit"]}; branch head {report["branch_head"]}')
    print(f'{report.get("state", "FAILED")}: {counts} {groups} (exit {code})')
    print('Candidate reference evidence only; not a product, security or release pass. Product tests: NOT_RUN.')
    if args.json:
        with open(args.json, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(report, f, indent=2, sort_keys=True, default=str)
            f.write('\n')
    if os.environ.get('GITHUB_STEP_SUMMARY') and not args.only:
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(summary_table(report))
    return code


if __name__ == '__main__':
    sys.exit(main())
