#!/usr/bin/env python3
"""Reproducible Backend dev environment (WP-M0-05). Standard library only.

    python3 scripts/dev/devenv.py bootstrap
    python3 scripts/dev/devenv.py smoke [--with-db]
    python3 scripts/dev/devenv.py testdb {lifecycle,up,smoke,down} [--run-id ID]
    python3 scripts/dev/devenv.py teardown [--yes]
    python3 scripts/dev/devenv.py check-config [--config PATH]

Exit codes: 0 passed, 1 FAILED (or a refused unsafe input), 2 BLOCKED_ENV
(a required tool or server is missing). BLOCKED_ENV is never a pass.

Framework-agnostic: no application, schema or migration is involved. The
test database is disposable, local-only and password-less; it proves the
lifecycle (create, smoke, drop) only, never product or PostgreSQL behaviour
evidence (WP-M2-01). Real `.env` files are never read.
"""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SUPPORTED_PYTHON = ((3, 12), (3, 13))          # inclusive range of (major, minor)
CONFIG_EXAMPLE = 'infra/local/synthetic.env.example'
LOCK = 'tests/harness/requirements.lock'
DOCS_CHECKS = ('check_source_inventory', 'check_embedded_manifests', 'check_source_pins',
               'check_links', 'check_secrets', 'check_files')
OK, FAILED, BLOCKED = 0, 1, 2

# Every allowed key, with its validator. Anything else is refused.
ALLOWED = {
    'GLOBIQ_ENV': re.compile(r'(local|ci)-synthetic'),
    'GLOBIQ_DATA_MODE': re.compile(r'SYNTHETIC_ONLY'),
    'GLOBIQ_EXTERNAL_EGRESS': re.compile(r'DISABLED'),
    'GLOBIQ_DEFAULT_TENANT_ACCESS': re.compile(r'DENY'),
    'GLOBIQ_TEST_DB_HOST': re.compile(r'127\.0\.0\.1|localhost'),
    'GLOBIQ_TEST_DB_PORT': lambda v: v.isdigit() and 1024 <= int(v) <= 65535,
    'GLOBIQ_TEST_DB_USER': re.compile(r'[a-z_][a-z0-9_]{0,30}'),
    'GLOBIQ_TEST_DB_PREFIX': re.compile(r'globiq_test_'),
}
SECRET_KEY = re.compile(r'PASS|SECRET|TOKEN|KEY|CREDENTIAL|AUTH|DSN|URL', re.I)
SECRET_VALUE = re.compile(r'://[^/\s]*@|-----BEGIN|\b(sk|pk|ghp|gho|xox[abp])[-_][A-Za-z0-9]{8,}', re.I)
PRODUCTION = re.compile(r'prod|live|real|customer', re.I)
DB_NAME = re.compile(r'globiq_test_[a-z0-9_]{1,40}')


def repo_root():
    out = subprocess.run(['git', '-C', HERE, 'rev-parse', '--show-toplevel'], capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else os.path.abspath(os.path.join(HERE, '..', '..'))


ROOT = repo_root()


# ---------------------------------------------------------------- configuration

def parse_config(text):
    """KEY=VALUE lines; blank lines and # comments ignored. Returns (dict, errors)."""
    cfg, errors = {}, []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if '=' not in line or line.startswith('export '):
            errors.append(f'line {n}: expected KEY=VALUE')
            continue
        key, value = (x.strip() for x in line.split('=', 1))
        if key in cfg:
            errors.append(f'line {n}: duplicate key {key}')
        cfg[key] = value
    return cfg, errors


def validate_config(cfg):
    """Errors for anything that is not an exact, safe synthetic setting."""
    errors = []
    for key, value in cfg.items():
        if key not in ALLOWED:
            kind = 'secret-like key' if SECRET_KEY.search(key) else 'unknown key'
            errors.append(f'{key}: {kind} is not allowed')
            continue
        if SECRET_VALUE.search(value):
            errors.append(f'{key}: value looks like a credential or a URL with userinfo')
        elif key != 'GLOBIQ_TEST_DB_PREFIX' and PRODUCTION.search(value):
            errors.append(f'{key}: production or real-data marker is not allowed')
        elif not (ALLOWED[key].fullmatch(value) if hasattr(ALLOWED[key], 'fullmatch') else ALLOWED[key](value)):
            errors.append(f'{key}: value {value!r} is not allowed')
    for key in ALLOWED:
        if key not in cfg:
            errors.append(f'{key}: missing')
    return sorted(errors)


def load_config(path=None, environ=None):
    """The example (or given) file, with GLOBIQ_* environment overrides, all validated together."""
    path = path or os.path.join(ROOT, CONFIG_EXAMPLE)
    if os.path.basename(path) == '.env' or os.path.basename(path).startswith('.env.'):
        return {}, [f'{path}: real .env files are never read by this tool']
    with open(path, encoding='utf-8') as f:
        cfg, errors = parse_config(f.read())
    for key, value in (os.environ if environ is None else environ).items():
        if key.startswith('GLOBIQ_'):
            cfg[key] = value
    return cfg, sorted(errors + validate_config(cfg))


def config_digest(cfg):
    return hashlib.sha256(''.join(f'{k}={cfg[k]}\n' for k in sorted(cfg)).encode()).hexdigest()


# ---------------------------------------------------------------- bootstrap

def python_supported(version):
    return SUPPORTED_PYTHON[0] <= tuple(version[:2]) <= SUPPORTED_PYTHON[1]


def venv_python(root=ROOT):
    sub = ('Scripts', 'python.exe') if os.name == 'nt' else ('bin', 'python')
    return os.path.join(root, '.venv', *sub)


def tool_version(argv):
    try:
        out = subprocess.run(argv, capture_output=True, text=True, timeout=30)
        return (out.stdout or out.stderr).strip().splitlines()[0] if out.returncode == 0 else 'UNAVAILABLE'
    except (OSError, subprocess.SubprocessError, IndexError):
        return 'UNAVAILABLE'


def cmd_bootstrap(args):
    if not python_supported(sys.version_info):
        print(f'FAILED: Python {platform.python_version()} is outside the supported range '
              f'{SUPPORTED_PYTHON[0][0]}.{SUPPORTED_PYTHON[0][1]}-{SUPPORTED_PYTHON[1][0]}.{SUPPORTED_PYTHON[1][1]}')
        return FAILED
    if not shutil.which('git'):
        print('BLOCKED_ENV: git is not installed')
        return BLOCKED
    cfg, errors = load_config(args.config)
    if errors:
        print('FAILED: synthetic configuration rejected:\n  ' + '\n  '.join(errors))
        return FAILED
    py = venv_python()
    if not os.path.exists(py):
        if subprocess.run([sys.executable, '-m', 'venv', os.path.join(ROOT, '.venv')]).returncode:
            print('BLOCKED_ENV: could not create .venv')
            return BLOCKED
    pip = subprocess.run([py, '-m', 'pip', 'install', '--disable-pip-version-check', '--no-input', '-q',
                          '--require-hashes', '--no-deps', '--only-binary', ':all:',
                          '-r', os.path.join(ROOT, LOCK)])
    if pip.returncode:
        print('BLOCKED_ENV: pinned dependencies could not be installed (network or index unavailable?)')
        return BLOCKED
    deps = subprocess.run([py, '-c', 'import importlib.metadata as m, json; '
                           'print(json.dumps({d.metadata["Name"].lower(): d.version for d in m.distributions()}))'],
                          capture_output=True, text=True)
    with open(os.path.join(ROOT, LOCK), 'rb') as f:
        lock_sha = hashlib.sha256(f.read().replace(b'\r\n', b'\n')).hexdigest()
    report = {
        'utc': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'commit': tool_version(['git', '-C', ROOT, 'rev-parse', 'HEAD']),
        'platform': platform.platform(),
        'bootstrap_python': platform.python_version(),
        'venv_python': tool_version([py, '-c', 'import platform; print(platform.python_version())']),
        'pip': ' '.join(tool_version([py, '-m', 'pip', '--version']).split()[:2]),   # version only, no local path
        'git': tool_version(['git', '--version']),
        'psql': tool_version(['psql', '--version']),
        'dependencies': json.loads(deps.stdout) if deps.returncode == 0 else 'UNAVAILABLE',
        'requirements_lock_sha256': lock_sha,
        'config_sha256': config_digest(cfg),
        'config_source': os.path.relpath(args.config, ROOT) if args.config else CONFIG_EXAMPLE,
    }
    os.makedirs(os.path.join(ROOT, '.devenv'), exist_ok=True)
    with open(os.path.join(ROOT, '.devenv', 'environment.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write('\n')
    print(json.dumps(report, indent=2, sort_keys=True))
    print('\nBOOTSTRAP: OK (versions recorded in .devenv/environment.json)')
    return OK


# ---------------------------------------------------------------- test database

def db_name(cfg, run_id):
    name = cfg['GLOBIQ_TEST_DB_PREFIX'] + re.sub(r'[^a-z0-9_]', '_', str(run_id).lower())[:40]
    if not DB_NAME.fullmatch(name):
        raise ValueError(f'refusing database name {name!r}')
    return name


def psql(cfg, database, sql):
    return ['psql', '-X', '-q', '-A', '-t', '-v', 'ON_ERROR_STOP=1', '-h', cfg['GLOBIQ_TEST_DB_HOST'],
            '-p', cfg['GLOBIQ_TEST_DB_PORT'], '-U', cfg['GLOBIQ_TEST_DB_USER'], '-d', database, '-c', sql]


def testdb_plan(cfg, name, action='lifecycle'):
    """(label, argv, expected stdout or None) in execution order. The name is re-checked here."""
    if not DB_NAME.fullmatch(name):
        raise ValueError(f'refusing database name {name!r}')
    ready = ('ready', ['pg_isready', '-h', cfg['GLOBIQ_TEST_DB_HOST'], '-p', cfg['GLOBIQ_TEST_DB_PORT'], '-t', '30'], None)
    up = [('create', psql(cfg, 'postgres', f'CREATE DATABASE "{name}"'), None)]
    smoke = [
        ('server version', psql(cfg, name, "SELECT current_setting('server_version')"), None),
        ('no user tables', psql(cfg, name, "SELECT count(*) FROM pg_catalog.pg_tables "
                                           "WHERE schemaname NOT IN ('pg_catalog','information_schema')"), '0'),
        ('synthetic round trip', psql(cfg, name, "CREATE TEMP TABLE smoke (id int, label text); "
                                                 "INSERT INTO smoke VALUES (1, 'synthetic-smoke'); "
                                                 "SELECT label FROM smoke"), 'synthetic-smoke'),
    ]
    down = [('drop', psql(cfg, 'postgres', f'DROP DATABASE IF EXISTS "{name}"'), None),
            ('verify dropped', psql(cfg, 'postgres', f"SELECT count(*) FROM pg_database WHERE datname = '{name}'"), '0')]
    return [ready] + {'lifecycle': up + smoke + down, 'up': up, 'smoke': smoke, 'down': down}[action]


def safe_env():
    """The caller's environment without any PG* connection settings (no password can leak in)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith('PG')}
    env['PGCONNECT_TIMEOUT'] = '5'
    return env


def run_testdb(cfg, name, action='lifecycle', which=shutil.which, runner=subprocess.run):
    """Returns (exit code, rows). Missing tools or server: BLOCKED_ENV. Always drops after a create."""
    missing = [t for t in ('psql', 'pg_isready') if not which(t)]
    if missing:
        return BLOCKED, [('tools', 'BLOCKED_ENV', f'not installed: {", ".join(missing)}')]
    rows, created, code = [], False, OK
    plan = testdb_plan(cfg, name, action)
    cleanup = testdb_plan(cfg, name, 'down')[1:] if action == 'lifecycle' else []
    for i, (label, argv, expected) in enumerate(plan):
        out = runner(argv, capture_output=True, text=True, env=safe_env(), timeout=120)
        value = (out.stdout or '').strip()
        if out.returncode:
            state = 'BLOCKED_ENV' if label == 'ready' else 'FAILED'
            lines = (out.stderr or out.stdout or '').strip().splitlines()
            rows.append((label, state, lines[-1][:200] if lines else f'exit {out.returncode}'))
            code = BLOCKED if label == 'ready' else FAILED
            break
        if expected is not None and value != expected:
            rows.append((label, 'FAILED', f'expected {expected!r}, got {value!r}'))
            code = FAILED
            break
        rows.append((label, 'PASS', value))
        created = created or label == 'create'
        if label == 'drop':
            created = False
    if created and cleanup:        # a step failed after create: still drop the database
        for label, argv, _ in cleanup:
            out = runner(argv, capture_output=True, text=True, env=safe_env(), timeout=120)
            rows.append((f'cleanup {label}', 'PASS' if out.returncode == 0 else 'FAILED', (out.stdout or '').strip()))
    return code, rows


def cmd_testdb(args):
    cfg, errors = load_config(args.config)
    if errors:
        print('FAILED: synthetic configuration rejected:\n  ' + '\n  '.join(errors))
        return FAILED
    try:
        name = db_name(cfg, args.run_id)
    except ValueError as e:
        print(f'FAILED: {e}')
        return FAILED
    code, rows = run_testdb(cfg, name, args.action)
    label = {OK: 'TEST_DB_LIFECYCLE_PASSED (disposable, no schema; not product or PostgreSQL evidence)',
             FAILED: 'FAILED', BLOCKED: 'BLOCKED_ENV (no PostgreSQL client or server; this is not a pass)'}[code]
    print(f'Test database {name} on {cfg["GLOBIQ_TEST_DB_HOST"]}:{cfg["GLOBIQ_TEST_DB_PORT"]}, action {args.action}')
    for step, state, detail in rows:
        print(f'  {state:<11} {step}{": " + str(detail) if detail != "" else ""}')
    print(f'\nTESTDB: {label} (exit {code})')
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as f:
            f.write(f'## Test database lifecycle (WP-M0-05)\n\n`{name}`, action `{args.action}`\n\n'
                    '| Step | State | Detail |\n| --- | --- | --- |\n')
            for step, state, detail in rows:
                f.write(f'| {step} | {state} | {str(detail)[:80]} |\n')
            f.write(f'\n**Result:** {label}\n')
    return code


# ---------------------------------------------------------------- teardown

def teardown_candidates(root=ROOT):
    paths = [os.path.join(root, '.venv'), os.path.join(root, '.devenv')]
    for top in ('tests', 'scripts'):
        for dirpath, dirnames, _ in os.walk(os.path.join(root, top)):
            if '__pycache__' in dirnames:
                paths.append(os.path.join(dirpath, '__pycache__'))
    return [p for p in paths if os.path.lexists(p)]


def plan_teardown(root=ROOT, targets=None):
    """(to_delete, refused) — only existing, git-ignored, untracked paths inside the repo, never symlinks."""
    root_real = os.path.realpath(root)
    delete, refused = [], []
    for p in (teardown_candidates(root) if targets is None else targets):
        absolute = os.path.abspath(os.path.join(root, p))
        rel = os.path.relpath(absolute, root)
        if os.path.islink(absolute):
            refused.append((rel, 'symlink'))
        elif os.path.commonpath([root_real, os.path.realpath(absolute)]) != root_real or rel.startswith('..'):
            refused.append((rel, 'outside the repository'))
        elif not os.path.lexists(absolute):
            refused.append((rel, 'does not exist'))
        elif subprocess.run(['git', '-C', root, 'ls-files', '--', rel], capture_output=True, text=True).stdout.strip():
            refused.append((rel, 'contains tracked files'))
        elif subprocess.run(['git', '-C', root, 'check-ignore', '-q', '--', rel]).returncode != 0:
            refused.append((rel, 'not git-ignored'))
        else:
            delete.append(rel)
    return sorted(delete), sorted(refused)


def cmd_teardown(args):
    delete, refused = plan_teardown()
    for rel, why in refused:
        print(f'  REFUSED  {rel} ({why})')
    for rel in delete:
        print(f'  {"DELETE " if args.yes else "WOULD DELETE"}  {rel}')
        if args.yes:
            shutil.rmtree(os.path.join(ROOT, rel))
    print(f'\nTEARDOWN: {"done" if args.yes else "dry run (pass --yes to delete)"}; '
          f'{len(delete)} path(s), {len(refused)} refused')
    return FAILED if refused else OK


# ---------------------------------------------------------------- smoke

def cmd_smoke(args):
    rows = []
    cfg, errors = load_config(args.config)
    rows.append(('synthetic config', FAILED if errors else OK, '; '.join(errors)))
    for check in DOCS_CHECKS:
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'docs_integrity', f'{check}.py')],
                           cwd=ROOT, capture_output=True, text=True)
        rows.append((check, OK if r.returncode == 0 else FAILED, ''))
    py = venv_python()
    if os.path.exists(py):
        r = subprocess.run([py, os.path.join(ROOT, 'tests', 'harness', 'run.py')], cwd=ROOT, capture_output=True,
                           text=True, encoding='utf-8')
        overall = [line for line in r.stdout.splitlines() if line.startswith('OVERALL')]
        rows.append(('backend harness', r.returncode, overall[0] if overall else ''))
    else:
        rows.append(('backend harness', BLOCKED, 'no .venv; run bootstrap first'))
    if args.with_db and not errors:
        code, _ = run_testdb(cfg, db_name(cfg, args.run_id))
        rows.append(('test database lifecycle', code, ''))
    names = {OK: 'OK', FAILED: 'FAILED', BLOCKED: 'BLOCKED_ENV'}
    for name, code, detail in rows:
        print(f'  {names.get(code, "FAILED"):<11} {name}{" — " + detail if detail else ""}')
    codes = {c for _, c, _ in rows}
    final = FAILED if (codes - {OK, BLOCKED}) or FAILED in codes else (BLOCKED if BLOCKED in codes else OK)
    print(f'\nSMOKE: {names[final]} (exit {final}). Reference and environment checks only; not a product pass.')
    return final


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--config', help=f'synthetic config file (default {CONFIG_EXAMPLE}); never a real .env')
    sub = ap.add_subparsers(dest='command', required=True)
    sub.add_parser('bootstrap')
    sub.add_parser('check-config')
    s = sub.add_parser('smoke')
    s.add_argument('--with-db', action='store_true')
    s.add_argument('--run-id', default='local')
    t = sub.add_parser('testdb')
    t.add_argument('action', choices=('lifecycle', 'up', 'smoke', 'down'))
    t.add_argument('--run-id', default='local')
    d = sub.add_parser('teardown')
    d.add_argument('--yes', action='store_true', help='actually delete (default is a dry run)')
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if args.command == 'check-config':
        cfg, errors = load_config(args.config)
        print('\n'.join(errors) or f'config OK (sha256 {config_digest(cfg)})')
        return FAILED if errors else OK
    return {'bootstrap': cmd_bootstrap, 'smoke': cmd_smoke, 'testdb': cmd_testdb, 'teardown': cmd_teardown}[args.command](args)


if __name__ == '__main__':
    sys.exit(main())
