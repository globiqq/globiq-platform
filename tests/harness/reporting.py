"""Honest test-status recording for the Backend harness (WP-M0-03).

Standard library only. A `HarnessResult` records every test as PASS, FAIL,
ERROR, SKIP, XFAIL or XPASS, and `violations()` applies the negative-test
convention described in tests/harness/README.md:

- a skip must carry a reason code (BLOCKED_ENV, BLOCKED_POLICY or NOT_RUN);
- a test named `test_neg_*` must be classified with @p0 or @p1;
- a P0 test may not be skipped or expected to fail unless it carries a
  @waived("L-NNN") reference to a WAIVED_WITH_AUTHORITY event in the ledger;
- an expected failure that passes (XPASS) is a failure;
- a suite that ran no tests is a failure, never an empty green.
"""
import re
import unittest

SKIP_CODES = ('BLOCKED_ENV', 'BLOCKED_POLICY', 'NOT_RUN')
WAIVER_RE = re.compile(r'^L-\d{3}$')


def p0(fn):
    """Mark a test as a P0 oracle: it may never be skipped or expected to fail."""
    fn.harness_priority = 'P0'
    return fn


def p1(fn):
    fn.harness_priority = 'P1'
    return fn


def waived(ledger_ref):
    """Attach a WAIVED_WITH_AUTHORITY ledger event to a skipped or XFAIL P0 test."""
    def deco(fn):
        fn.harness_waiver = ledger_ref
        return fn
    return deco


def xfail(reason):
    """A strict expected failure: a pass is reported as XPASS and fails the run."""
    def deco(fn):
        fn = unittest.expectedFailure(fn)
        fn.harness_xfail_reason = reason
        return fn
    return deco


def skip(code, why):
    """Skip with a mandatory reason code, for example skip('BLOCKED_ENV', 'no PostgreSQL')."""
    return unittest.skip(f'{code}: {why}')


def _method(test):
    return getattr(test, getattr(test, '_testMethodName', ''), None)


class HarnessResult(unittest.TestResult):
    def __init__(self, suite_name, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.suite_name = suite_name
        self.records = []

    def _record(self, test, result, detail=''):
        fn = _method(test)
        self.records.append({
            'id': test.id(),
            'name': getattr(test, '_testMethodName', test.id()),
            'result': result,
            'priority': getattr(fn, 'harness_priority', ''),
            'waiver': getattr(fn, 'harness_waiver', ''),
            'detail': detail,
        })

    def addSuccess(self, test):
        super().addSuccess(test)
        self._record(test, 'PASS')

    @staticmethod
    def _reason(err):
        """The exception type and the first line of its message, at most 200 characters."""
        exc = err[1]
        first = (str(exc).strip().splitlines() or [''])[0]
        return f'{type(exc).__name__}: {first}'[:200]

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._record(test, 'FAIL', self._reason(err))

    def addError(self, test, err):
        super().addError(test, err)
        self._record(test, 'ERROR', self._reason(err))

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self._record(test, 'SKIP', reason)

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self._record(test, 'XFAIL', getattr(_method(test), 'harness_xfail_reason', ''))

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self._record(test, 'XPASS', 'expected failure passed')

    def addSubTest(self, test, subtest, err):
        # Subtests hide individual results from the report, so they are not allowed.
        super().addSubTest(test, subtest, err)
        self.records.append({'id': subtest.id(), 'name': subtest.id(), 'result': 'ERROR',
                             'priority': '', 'waiver': '',
                             'detail': 'subTest is not allowed; generate one test per case'})

    def violations(self, ledger_text=''):
        """Convention breaches, as a sorted list of strings."""
        out = []
        if not self.records:
            out.append(f'{self.suite_name}: no tests ran (an empty suite is never green)')
        for r in self.records:
            name, res, prio, waiver = r['name'], r['result'], r['priority'], r['waiver']
            if res == 'SKIP' and not r['detail'].startswith(tuple(c + ':' for c in SKIP_CODES)):
                out.append(f'{r["id"]}: skip without a reason code ({"/".join(SKIP_CODES)})')
            if name.startswith('test_neg_') and prio not in ('P0', 'P1'):
                out.append(f'{r["id"]}: negative test has no @p0/@p1 classification')
            if prio == 'P0' and res in ('SKIP', 'XFAIL'):
                if not (WAIVER_RE.match(waiver) and re.search(
                        rf'^\| {waiver} \|.*WAIVED_WITH_AUTHORITY', ledger_text, re.M)):
                    out.append(f'{r["id"]}: P0 test is {res} without a WAIVED_WITH_AUTHORITY ledger event')
            if res == 'XFAIL' and not r['detail']:
                out.append(f'{r["id"]}: expected failure without a documented reason')
        return sorted(out)

    def counts(self):
        c = {k: 0 for k in ('PASS', 'FAIL', 'ERROR', 'SKIP', 'XFAIL', 'XPASS')}
        for r in self.records:
            c[r['result']] += 1
        return c

    def failed(self, ledger_text=''):
        c = self.counts()
        return bool(c['FAIL'] or c['ERROR'] or c['XPASS'] or self.violations(ledger_text))


def run_tests(suite_name, test_suite):
    result = HarnessResult(suite_name)
    test_suite.run(result)
    result.records.sort(key=lambda r: r['id'])
    return result
