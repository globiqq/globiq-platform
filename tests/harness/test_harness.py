"""Harness self-tests (WP-M0-03): the honesty rules must reject bad test runs.

Standard library only, so these run even when the contract dependencies are
missing. Each case builds a deliberately bad test class inside the test method
(so the loader never collects it) and checks that the reporter refuses it.
"""
import re
import unittest

import product_status
import reporting
import run
import sources
from reporting import p0, p1, skip, waived, xfail

LEDGER = ('| L-900 | 2026-11-28 | fake waiver | **WAIVED_WITH_AUTHORITY** |\n'
          '| L-902 | 2026-11-28 | fake event that is not a waiver | **GRANTED** |\n')


def outcome(*cases):
    """Run the given TestCase classes and return the HarnessResult."""
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in cases)
    return reporting.run_tests('fake', suite)


class SkipRules(unittest.TestCase):
    @p0
    def test_neg_skip_without_reason_code_is_a_violation(self):
        class Bad(unittest.TestCase):
            @unittest.skip('later')
            def test_x(self):
                pass
        r = outcome(Bad)
        self.assertEqual(r.counts()['SKIP'], 1)
        self.assertTrue(any('skip without a reason code' in v for v in r.violations()))
        self.assertTrue(r.failed())

    def test_skip_with_reason_code_is_allowed(self):
        class Ok(unittest.TestCase):
            @skip('BLOCKED_ENV', 'no PostgreSQL in this environment')
            def test_x(self):
                pass

            def test_y(self):
                pass
        r = outcome(Ok)
        self.assertEqual(r.violations(), [])
        self.assertFalse(r.failed())

    @p0
    def test_neg_p0_skip_needs_an_existing_ledger_waiver(self):
        class Bad(unittest.TestCase):
            @p0
            @skip('BLOCKED_POLICY', 'rights unknown')
            def test_neg_a(self):
                pass

            @p0
            @waived('L-901')
            @skip('BLOCKED_POLICY', 'rights unknown')
            def test_neg_b(self):
                pass

            @p0
            @waived('L-900')
            @skip('BLOCKED_POLICY', 'rights unknown')
            def test_neg_c(self):
                pass

            @p0
            @waived('L-902')
            @skip('BLOCKED_POLICY', 'rights unknown')
            def test_neg_d(self):
                pass
        bad = [v for v in outcome(Bad).violations(LEDGER) if 'WAIVED_WITH_AUTHORITY' in v]
        # a: no waiver; b: event missing; d: event exists but is not a waiver. Only c is allowed.
        self.assertEqual(sorted(v.split(':')[0].rsplit('.', 1)[1] for v in bad),
                         ['test_neg_a', 'test_neg_b', 'test_neg_d'])


class ExpectedFailureRules(unittest.TestCase):
    @p0
    def test_neg_unexpected_pass_fails_the_run(self):
        class Bad(unittest.TestCase):
            @xfail('documented limitation')
            def test_x(self):
                pass
        r = outcome(Bad)
        self.assertEqual(r.counts()['XPASS'], 1)
        self.assertTrue(r.failed())

    @p0
    def test_neg_p0_expected_failure_without_waiver_is_a_violation(self):
        class Bad(unittest.TestCase):
            @p0
            @xfail('known bug')
            def test_neg_x(self):
                self.fail()
        r = outcome(Bad)
        self.assertEqual(r.counts()['XFAIL'], 1)
        self.assertTrue(any('XFAIL without' in v for v in r.violations()))

    @p1
    def test_neg_expected_failure_needs_a_reason(self):
        class Bad(unittest.TestCase):
            @unittest.expectedFailure
            def test_x(self):
                self.fail()
        self.assertTrue(any('without a documented reason' in v for v in outcome(Bad).violations()))


class ClassificationAndShape(unittest.TestCase):
    @p1
    def test_neg_unclassified_negative_test_is_a_violation(self):
        class Bad(unittest.TestCase):
            def test_neg_x(self):
                pass
        self.assertTrue(any('no @p0/@p1' in v for v in outcome(Bad).violations()))

    @p0
    def test_neg_empty_suite_is_never_green(self):
        r = outcome()
        self.assertTrue(r.failed())
        self.assertTrue(any('no tests ran' in v for v in r.violations()))

    @p1
    def test_neg_subtests_are_rejected(self):
        class Bad(unittest.TestCase):
            def test_x(self):
                with self.subTest(case=1):
                    pass
        self.assertTrue(outcome(Bad).failed())

    def test_failures_and_errors_fail_the_run(self):
        class Bad(unittest.TestCase):
            def test_f(self):
                self.fail('boom')

            def test_e(self):
                raise RuntimeError('boom')
        r = outcome(Bad)
        self.assertEqual((r.counts()['FAIL'], r.counts()['ERROR']), (1, 1))
        self.assertTrue(r.failed())

    def test_records_are_sorted(self):
        class Two(unittest.TestCase):
            def test_b(self):
                pass

            def test_a(self):
                pass
        ids = [x['id'] for x in outcome(Two).records]
        self.assertEqual(ids, sorted(ids))


class OverallStatus(unittest.TestCase):
    @p0
    def test_neg_missing_dependency_is_blocked_env_not_pass(self):
        x = run.run_module('contract', 'test_contracts', needs=('globiq_dependency_that_does_not_exist',))
        self.assertEqual((x['state'], x['tests']), ('BLOCKED_ENV', []))
        self.assertEqual(run.overall([x]), ('BLOCKED_ENV', 2))

    @p0
    def test_neg_product_can_never_report_pass(self):
        fake = {'suite': 'product', 'state': 'EXECUTED_REFERENCE_ONLY'}
        self.assertEqual(run.overall([fake])[1], 1)

    def test_failed_wins_over_blocked(self):
        self.assertEqual(run.overall([{'suite': 'a', 'state': 'BLOCKED_ENV'},
                                      {'suite': 'b', 'state': 'FAILED'}]), ('FAILED', 1))

    def test_green_label_never_claims_a_bare_pass(self):
        label, code = run.overall([{'suite': 'contract', 'state': 'EXECUTED_REFERENCE_ONLY'},
                                   {'suite': 'product', 'state': 'NOT_RUN'}])
        self.assertEqual(code, 0)
        self.assertIn('PRODUCT_NOT_RUN', label)
        self.assertNotEqual(label, 'PASS')


class ProductStatus(unittest.TestCase):
    def test_register_reports_all_planned_tests_not_run(self):
        summary, violations = product_status.status()
        self.assertEqual(violations, [])
        self.assertEqual((summary['state'], summary['runner'], summary['planned_tests']),
                         ('NOT_RUN', 'NOT_IMPLEMENTED', 103))

    @p0
    def test_neg_register_claiming_execution_is_a_violation(self):
        rows = [{'test_id': 'S11-X', 'planned_status': 'EXECUTED_PRODUCT',
                 'source_execution_status': 'NOT_RUN_ON_PRODUCT', 'milestone': 'M2', 'priority': 'P0'}]
        self.assertEqual(len(product_status.status(rows)[1]), 1)

    @p0
    def test_neg_registered_command_without_harness_support_is_a_violation(self):
        _, violations = product_status.status(command=['pytest'])
        self.assertTrue(any('product command is registered' in v for v in violations))

    @p1
    def test_neg_empty_register_is_a_violation(self):
        self.assertTrue(product_status.status(rows=[])[1])


class DependencyReport(unittest.TestCase):
    def test_report_lists_every_locked_package(self):
        lock = sources.read('tests/harness/requirements.lock').decode('utf-8')
        locked = sorted(m.group(1).lower() for m in
                        (re.match(r'^([A-Za-z0-9][A-Za-z0-9._-]*)==', line) for line in lock.splitlines()) if m)
        self.assertEqual(sorted(run.DEPENDENCIES), locked)


class Determinism(unittest.TestCase):
    def test_fixture_digest_is_stable(self):
        self.assertEqual(sources.fixture_digest(), sources.fixture_digest())
        self.assertRegex(sources.fixture_digest(), r'^[0-9a-f]{64}$')
