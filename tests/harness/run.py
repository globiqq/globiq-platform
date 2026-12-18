#!/usr/bin/env python3
"""Backend test and contract harness (WP-M0-03): the single entry point.

    python3 tests/harness/run.py [--json PATH] [--verbose]

Runs the harness self-tests and the contract suite, and reports the product
suite honestly as NOT_RUN. Exit codes:
    0  every executed suite passed, with no convention violation
    1  a test failed, errored, unexpectedly passed, or broke the convention
    2  BLOCKED_ENV: a required dependency is missing, so a suite could not run

A green run is EXECUTED_REFERENCE_ONLY evidence. It is never a product pass.
"""
import argparse
import importlib
import importlib.metadata
import json
import os
import platform
import sys
import unittest
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import product_status  # noqa: E402
import reporting  # noqa: E402
import sources  # noqa: E402

# Every package in requirements.lock. typing-extensions is pinned for Python < 3.13 only.
DEPENDENCIES = ('jsonschema', 'referencing', 'jsonschema-specifications', 'attrs', 'rpds-py',
                'typing-extensions')
CONDITIONAL = {'typing-extensions': (3, 13)}   # package: first Python version that does not need it


def run_module(suite_name, module_name, needs=()):
    """Run one test module as a suite; a missing dependency makes it BLOCKED_ENV."""
    for dep in needs:
        try:
            importlib.import_module(dep)
        except ImportError as e:
            return {'suite': suite_name, 'state': 'BLOCKED_ENV', 'evidence_class': 'BLOCKED_ENV',
                    'detail': f'missing dependency: {e.name or dep}; install tests/harness/requirements.lock',
                    'counts': {}, 'violations': [], 'tests': []}
    try:
        module = importlib.import_module(module_name)
    except Exception as e:  # an import-time failure is a failure, never a skip
        return {'suite': suite_name, 'state': 'FAILED', 'evidence_class': 'FAILED',
                'detail': f'cannot load {module_name}: {type(e).__name__}: {e}',
                'counts': {}, 'violations': [], 'tests': []}
    tests = unittest.defaultTestLoader.loadTestsFromModule(module)
    result = reporting.run_tests(suite_name, tests)
    violations = result.violations(sources.ledger_text())
    failed = result.failed(sources.ledger_text())
    return {'suite': suite_name,
            'state': 'FAILED' if failed else 'EXECUTED_REFERENCE_ONLY',
            'evidence_class': 'FAILED' if failed else 'EXECUTED_REFERENCE_ONLY',
            'detail': '', 'counts': result.counts(), 'violations': violations,
            'tests': result.records}


def product_suite():
    summary, violations = product_status.status()
    return {'suite': 'product', 'state': 'FAILED' if violations else 'NOT_RUN',
            'evidence_class': summary['evidence_class'], 'detail': f'runner {summary["runner"]}',
            'counts': {'DESIGNED_NOT_RUN': summary['planned_tests']}, 'violations': violations,
            'product': summary, 'tests': []}


def overall(suites):
    """(label, exit code). The label never claims a bare PASS."""
    states = [x['state'] for x in suites]
    if 'FAILED' in states:
        return 'FAILED', 1
    if 'BLOCKED_ENV' in states:
        return 'BLOCKED_ENV', 2
    if any(x['suite'] == 'product' and x['state'] != 'NOT_RUN' for x in suites):
        return 'FAILED', 1   # this harness version can only report product NOT_RUN
    return 'REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN', 0


def describe(x):
    c = x['counts']
    if x['suite'] == 'product':
        return f'{x["state"]} ({c.get("DESIGNED_NOT_RUN", 0)} planned tests DESIGNED_NOT_RUN; {x["detail"]})'
    if not c:
        return f'{x["state"]} ({x["detail"]})'
    parts = ' / '.join(f'{v} {k}' for k, v in c.items() if v)
    return f'{x["state"]}: {parts}'


def metadata():
    deps = {}
    for d in DEPENDENCIES:
        try:
            deps[d] = importlib.metadata.version(d)
        except importlib.metadata.PackageNotFoundError:
            floor = CONDITIONAL.get(d)
            deps[d] = (f'NOT_REQUIRED (Python >= {floor[0]}.{floor[1]})'
                       if floor and sys.version_info[:2] >= floor else 'NOT_INSTALLED')
    return {
        'utc': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'commit': sources.git('rev-parse', 'HEAD') or 'UNKNOWN',
        'worktree_dirty': bool(sources.git('status', '--porcelain', '--untracked-files=no')),
        'python': platform.python_version(),
        'platform': platform.platform(),
        'dependencies': deps,
        'ci': bool(os.environ.get('GITHUB_ACTIONS')),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--json', help='write the full report to this path')
    ap.add_argument('--verbose', action='store_true', help='list every test, not only non-passing ones')
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')

    suites = [
        run_module('harness-selftest', 'test_harness'),
        run_module('contract', 'test_contracts', needs=('jsonschema', 'referencing')),
        run_module('fixtures', 'test_fixtures', needs=('jsonschema', 'referencing')),
        run_module('extraction-interface', 'test_extraction_interface'),
        run_module('extraction-result', 'test_extraction_result', needs=('jsonschema', 'referencing')),
        run_module('extraction-scorer', 'test_extraction_scorer', needs=('jsonschema', 'referencing')),
        run_module('extraction-result-backend', 'test_extraction_result_backend', needs=('jsonschema', 'referencing')),
        run_module('extraction-result-backend-mutants', 'test_extraction_result_backend_mutants',
                   needs=('jsonschema', 'referencing')),
        run_module('environment', 'test_environment'),
        product_suite(),
    ]
    label, code = overall(suites)
    meta = metadata()
    digest = sources.fixture_digest()
    results = {'overall': label, 'exit_code': code, 'fixture_digest': digest, 'suites': suites}

    lines = [f'Backend harness (WP-M0-03) at {meta["commit"][:12]}'
             f'{" (uncommitted changes in tracked files)" if meta["worktree_dirty"] else ""}, {meta["utc"]}',
             f'Python {meta["python"]} on {meta["platform"]}; '
             + ', '.join(f'{k} {v}' for k, v in meta['dependencies'].items()),
             f'Fixture digest (FIXTURES.csv): {digest}', '']
    for x in suites:
        lines.append(f'{x["suite"]:<17} {describe(x)}')
        for t in x['tests']:
            if args.verbose or t['result'] != 'PASS':
                lines.append(f'    {t["result"]:<5} {t["priority"] or "--":<3} {t["id"]}'
                             f'{" — " + t["detail"] if t["detail"] else ""}')
        for v in x['violations']:
            lines.append(f'    VIOLATION {v}')
    lines += ['', f'OVERALL: {label} (exit {code})',
              'Evidence class: EXECUTED_REFERENCE_ONLY at most. This is not a product, security or release pass.']
    print('\n'.join(lines))

    if args.json:
        with open(args.json, 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'report_version': 1, 'metadata': meta, 'results': results}, f, indent=2, sort_keys=True)
            f.write('\n')
    summary_path = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary_path:
        with open(summary_path, 'a', encoding='utf-8') as f:
            f.write('## Backend harness (WP-M0-03)\n\n| Suite | Status |\n| --- | --- |\n')
            for x in suites:
                f.write(f'| `{x["suite"]}` | {describe(x)} |\n')
            f.write(f'\n**Overall:** `{label}` (exit {code}). Static reference checks only; '
                    'product tests are NOT_RUN until a Backend product exists.\n')
    sources.index().close()
    return code


if __name__ == '__main__':
    sys.exit(main())
