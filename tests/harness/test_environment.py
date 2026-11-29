"""Environment suite (WP-M0-05): dev-environment safety rules, without any database.

Standard library only. Exercises scripts/dev/devenv.py with fake inputs, a
fake process runner and throwaway Git repositories. No PostgreSQL, network or
real .env is used. The real create/smoke/drop lifecycle runs in the CI job
`test-db-lifecycle`; locally it is BLOCKED_ENV until PostgreSQL is installed.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

import sources as s
from reporting import p0, p1

sys.path.insert(0, os.path.join(s.ROOT, 'scripts', 'dev'))
import devenv  # noqa: E402

EXAMPLE = s.read('infra/local/synthetic.env.example').decode('utf-8')


def example():
    cfg, errors = devenv.parse_config(EXAMPLE)
    assert not errors, errors
    return cfg


def errors_with(**overrides):
    cfg = example()
    cfg.update(overrides)
    return devenv.validate_config(cfg)


class Config(unittest.TestCase):
    def test_example_config_is_valid(self):
        self.assertEqual(devenv.validate_config(example()), [])
        self.assertEqual(set(example()), set(devenv.ALLOWED))

    def test_ci_environment_override_is_valid(self):
        path = os.path.join(s.ROOT, devenv.CONFIG_EXAMPLE)
        cfg, errors = devenv.load_config(path, environ={'GLOBIQ_ENV': 'ci-synthetic', 'HOME': '/x'})
        self.assertEqual((errors, cfg['GLOBIQ_ENV']), ([], 'ci-synthetic'))

    @p0
    def test_neg_permissive_tenant_access_rejected(self):
        self.assertTrue(errors_with(GLOBIQ_DEFAULT_TENANT_ACCESS='ALLOW'))

    @p0
    def test_neg_external_egress_rejected(self):
        self.assertTrue(errors_with(GLOBIQ_EXTERNAL_EGRESS='ENABLED'))

    @p0
    def test_neg_non_synthetic_data_mode_rejected(self):
        self.assertTrue(errors_with(GLOBIQ_DATA_MODE='CUSTOMER_DOCUMENTS'))

    @p0
    def test_neg_production_environment_rejected(self):
        for value in ('production', 'prod-synthetic', 'live'):
            self.assertTrue(errors_with(GLOBIQ_ENV=value), value)

    @p0
    def test_neg_secret_like_keys_rejected(self):
        for key in ('GLOBIQ_TEST_DB_PASSWORD', 'DATABASE_URL', 'GLOBIQ_API_TOKEN', 'AWS_SECRET_ACCESS_KEY'):
            errs = errors_with(**{key: 'x'})
            self.assertTrue(any(key in e and 'secret-like' in e for e in errs), (key, errs))

    @p0
    def test_neg_credential_values_rejected(self):
        self.assertTrue(errors_with(GLOBIQ_TEST_DB_HOST='postgres://user:pw@127.0.0.1'))
        # A PEM-style header, assembled at runtime so the repository holds no key-like text.
        self.assertTrue(errors_with(GLOBIQ_TEST_DB_USER='-' * 5 + 'BEGIN ' + 'PRIVATE ' + 'KEY' + '-' * 5))

    @p0
    def test_neg_remote_database_host_rejected(self):
        for host in ('db.example.com', '10.0.0.5', '0.0.0.0'):
            self.assertTrue(errors_with(GLOBIQ_TEST_DB_HOST=host), host)

    @p1
    def test_neg_unknown_duplicate_missing_and_bad_port_rejected(self):
        self.assertTrue(errors_with(GLOBIQ_FEATURE_X='1'))
        self.assertTrue(devenv.parse_config(EXAMPLE + 'GLOBIQ_ENV=local-synthetic\n')[1])
        cfg = example()
        del cfg['GLOBIQ_DEFAULT_TENANT_ACCESS']
        self.assertTrue(devenv.validate_config(cfg))
        self.assertTrue(errors_with(GLOBIQ_TEST_DB_PORT='80'))
        self.assertTrue(errors_with(GLOBIQ_TEST_DB_PREFIX='app_'))

    @p0
    def test_neg_real_env_file_is_never_read(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, '.env')
            with open(path, 'w') as f:
                f.write('GLOBIQ_ENV=local-synthetic\n')
            cfg, errors = devenv.load_config(path, environ={})
            self.assertEqual(cfg, {})
            self.assertTrue(any('never read' in e for e in errors))


class Toolchain(unittest.TestCase):
    def test_supported_python_range(self):
        self.assertEqual([devenv.python_supported(v) for v in ((3, 11), (3, 12), (3, 13), (3, 14))],
                         [False, True, True, False])

    def test_running_python_is_supported(self):
        self.assertTrue(devenv.python_supported(sys.version_info))


def fake_runner(fail_at=None, outputs=None, calls=None):
    outputs = outputs or {}

    def run(argv, **kwargs):
        sql = argv[-1]
        if calls is not None:
            calls.append((argv[0], sql))
        if fail_at and fail_at in sql:
            return types.SimpleNamespace(returncode=1, stdout='', stderr='boom')
        out = next((v for k, v in outputs.items() if k in sql), '')
        return types.SimpleNamespace(returncode=0, stdout=out, stderr='')
    return run


OK_OUTPUTS = {'server_version': '17.11', 'pg_tables': '0', 'synthetic-smoke': 'synthetic-smoke', 'pg_database': '0'}


class TestDatabase(unittest.TestCase):
    def test_lifecycle_plan_order_and_names(self):
        cfg = example()
        name = devenv.db_name(cfg, '12345_1')
        self.assertEqual(name, 'globiq_test_12345_1')
        labels = [label for label, _, _ in devenv.testdb_plan(cfg, name)]
        self.assertEqual(labels, ['ready', 'create', 'server version', 'no user tables', 'synthetic round trip',
                                  'drop', 'verify dropped'])
        for label, argv, _ in devenv.testdb_plan(cfg, name)[1:]:
            self.assertEqual(argv[argv.index('-h') + 1], '127.0.0.1', label)

    def test_fake_lifecycle_passes(self):
        calls = []
        code, rows = devenv.run_testdb(example(), 'globiq_test_x', which=lambda t: t,
                                       runner=fake_runner(outputs=OK_OUTPUTS, calls=calls))
        self.assertEqual((code, [r[1] for r in rows]), (devenv.OK, ['PASS'] * 7))
        self.assertIn('DROP DATABASE IF EXISTS "globiq_test_x"', calls[-2][1])

    @p0
    def test_neg_missing_client_is_blocked_env_not_pass(self):
        code, rows = devenv.run_testdb(example(), 'globiq_test_x', which=lambda t: None, runner=fake_runner())
        self.assertEqual((code, rows[0][1]), (devenv.BLOCKED, 'BLOCKED_ENV'))

    @p0
    def test_neg_unreachable_server_is_blocked_env(self):
        code, rows = devenv.run_testdb(example(), 'globiq_test_x', which=lambda t: t,
                                       runner=lambda argv, **k: types.SimpleNamespace(
                                           returncode=2 if argv[0] == 'pg_isready' else 0, stdout='', stderr='no'))
        self.assertEqual((code, rows[0][:2]), (devenv.BLOCKED, ('ready', 'BLOCKED_ENV')))

    @p0
    def test_neg_failure_after_create_still_drops_database(self):
        calls = []
        code, rows = devenv.run_testdb(example(), 'globiq_test_x', which=lambda t: t,
                                       runner=fake_runner(fail_at='CREATE TEMP TABLE', outputs=OK_OUTPUTS, calls=calls))
        self.assertEqual(code, devenv.FAILED)
        self.assertTrue(any('DROP DATABASE' in sql for _, sql in calls))
        self.assertEqual(rows[-2][0], 'cleanup drop')

    @p0
    def test_neg_unexpected_smoke_result_fails(self):
        out = dict(OK_OUTPUTS, pg_tables='3')
        code, rows = devenv.run_testdb(example(), 'globiq_test_x', which=lambda t: t, runner=fake_runner(outputs=out))
        self.assertEqual(code, devenv.FAILED)
        self.assertIn(('no user tables', 'FAILED'), [r[:2] for r in rows])

    @p0
    def test_neg_non_prefixed_or_unsafe_database_name_refused(self):
        for name in ('postgres', 'globiq_prod', 'globiq_test_x"; DROP DATABASE postgres; --', 'template1'):
            with self.assertRaises(ValueError, msg=name):
                devenv.testdb_plan(example(), name)

    @p0
    def test_neg_no_password_reaches_psql(self):
        old = os.environ.get('PGPASSWORD')
        os.environ['PGPASSWORD'] = 'x'
        try:
            # Boolean only: a failure message must never print the environment.
            self.assertFalse('PGPASSWORD' in devenv.safe_env(), 'PGPASSWORD reached the psql environment')
        finally:
            if old is None:
                del os.environ['PGPASSWORD']
            else:
                os.environ['PGPASSWORD'] = old
        self.assertFalse(any('password' in a.lower() for _, argv, _ in devenv.testdb_plan(example(), 'globiq_test_x')
                             for a in argv))


class Teardown(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='globiq-teardown-')
        subprocess.run(['git', 'init', '-q', self.root], check=True)
        with open(os.path.join(self.root, '.gitignore'), 'w') as f:
            f.write('.venv/\n.devenv/\n__pycache__/\n')
        for d in ('.venv/lib', '.devenv', 'tests/__pycache__', 'kept'):
            os.makedirs(os.path.join(self.root, d))
        for f in ('.venv/lib/x.py', 'kept/source.py', '.devenv/forced.txt'):
            with open(os.path.join(self.root, f), 'w') as fh:
                fh.write('x\n')
        subprocess.run(['git', '-C', self.root, 'add', '.gitignore', 'kept/source.py'], check=True)
        subprocess.run(['git', '-C', self.root, 'add', '-f', '.devenv/forced.txt'], check=True)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_dry_run_lists_only_ignored_untracked_state(self):
        delete, refused = devenv.plan_teardown(self.root)
        self.assertEqual([d.replace(os.sep, '/') for d in delete], ['.venv', 'tests/__pycache__'])
        self.assertEqual(refused, [('.devenv', 'contains tracked files')])
        self.assertTrue(os.path.exists(os.path.join(self.root, '.venv', 'lib', 'x.py')), 'planning deleted something')

    @p0
    def test_neg_tracked_or_unignored_paths_refused(self):
        _, refused = devenv.plan_teardown(self.root, targets=['kept', 'kept/source.py', '.devenv'])
        self.assertEqual({r[0].replace(os.sep, '/') for r in refused}, {'kept', 'kept/source.py', '.devenv'})

    @p0
    def test_neg_paths_outside_repository_refused(self):
        outside = tempfile.mkdtemp(prefix='globiq-outside-')
        try:
            _, refused = devenv.plan_teardown(self.root, targets=[outside, os.path.join('..', 'x')])
            self.assertEqual([r[1] for r in refused], ['outside the repository'] * 2)
        finally:
            shutil.rmtree(outside, ignore_errors=True)

    @p1
    def test_neg_symlinks_refused(self):
        link = os.path.join(self.root, 'tests', 'link')
        try:
            os.symlink(os.path.join(self.root, 'kept'), link, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('BLOCKED_ENV: this OS account cannot create symlinks')
        _, refused = devenv.plan_teardown(self.root, targets=[link])
        self.assertEqual(refused[0][1], 'symlink')
