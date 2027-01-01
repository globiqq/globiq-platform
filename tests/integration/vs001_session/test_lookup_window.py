"""AC-EP04-071-07 for the exact-version, link and comparison reads, without a database.

Their signed fixtures exist in the hosted suites only. Here the facts are given and one read fails at a time: an
outage before the lookup is an outage, an outage after it is the same refusal as a missing object, and an ended
session stays an ended session. The hosted suite wp_s09_03 repeats the main cases on PostgreSQL.
"""
from contextlib import nullcontext
from datetime import timedelta
from types import SimpleNamespace
import unittest
from unittest import mock
from uuid import uuid4

import test_session_routes  # noqa: F401 - prepares Django.

from django.db import OperationalError  # noqa: E402
from django.http import HttpRequest  # noqa: E402
from django.test import SimpleTestCase, override_settings  # noqa: E402

from globiq.capabilities.trade_execution.comparison import projection_queries  # noqa: E402
from globiq.capabilities.trade_execution.documents import provenance  # noqa: E402
from globiq.capabilities.trade_execution.links import services as links  # noqa: E402
from globiq.platform.identity.membership.errors import AuthorityUnavailable, Denied, SessionEnded  # noqa: E402

POSTGRES = SimpleNamespace(vendor="postgresql", in_atomic_block=False, get_autocommit=lambda: True,
                           cursor=lambda: nullcontext(SimpleNamespace(execute=lambda *_: None,
                                                                      fetchone=lambda: ("read committed",))))
OUTAGES = OperationalError("synthetic outage"), AuthorityUnavailable()


class Window(SimpleTestCase):
    def given(self, module, **facts):
        for name, value in facts.items():
            self.enterContext(mock.patch.object(module, name, value))
        self.enterContext(mock.patch.object(module, "connection", POSTGRES))
        self.enterContext(mock.patch.object(module.transaction, "atomic", lambda **_: nullcontext()))

    def assertHidden(self, run, *steps):
        """Each step runs after the lookup."""
        for module, name in steps:
            for failure in (*OUTAGES, Denied()):
                with self.subTest(step=name, failure=type(failure).__name__):
                    with mock.patch.object(module, name, side_effect=failure), self.assertRaises(Denied) as raised:
                        run()
                    self.assertIs(type(raised.exception), Denied)
            with mock.patch.object(module, name, side_effect=SessionEnded), self.assertRaises(SessionEnded):
                run()

    def assertReported(self, run, *steps):
        """Each step runs before the lookup, so it is an outage for every selector."""
        for module, name in steps:
            for failure in OUTAGES:
                with self.subTest(step=name, failure=type(failure).__name__):
                    with mock.patch.object(module, name, side_effect=failure):
                        with self.assertRaises(Exception) as raised:
                            run()
                    self.assertNotIsInstance(raised.exception, Denied)

    def test_version_metadata_and_claim(self):
        version = SimpleNamespace(pk=uuid4(), document_id=uuid4(), case_id=uuid4(), digest="0" * 64)
        self.given(provenance, locked_member=lambda *_: SimpleNamespace(organization_id=uuid4(), user_id=1, pk=uuid4()),
                   actor_now=lambda *_: None, _verify_source=lambda *_: None,
                   _history=lambda *_: SimpleNamespace(claim_revision=1))
        self.enterContext(mock.patch.object(provenance.rights, "enabled", lambda: True))
        self.enterContext(mock.patch.object(provenance.rights, "exact_version", lambda **_: version))
        self.enterContext(mock.patch.object(provenance.rights, "qualified", lambda *_: SimpleNamespace(pk=1)))
        self.enterContext(mock.patch.object(provenance.document_read_authority, "enabled", lambda: True))
        self.enterContext(mock.patch.object(provenance.document_read_authority, "qualified",
                                            lambda *_: SimpleNamespace(pk=2)))
        self.enterContext(mock.patch.object(provenance.case_authority, "read_grants",
                                            lambda *_, **__: {version.case_id: 1}))
        selectors = dict(case_id=version.case_id, document_id=version.document_id, version_id=version.pk)

        def metadata():
            return provenance.metadata(HttpRequest(), **selectors)

        def claim():
            return provenance.submit(HttpRequest(), **selectors, preparer_membership_id=uuid4(), expected_revision=1,
                                     key=str(uuid4()))

        self.assertEqual(metadata()["evidence_availability"], "AVAILABLE")
        shared = ((provenance.rights, "exact_version"), (provenance, "actor_now"),
                  (provenance.case_authority, "read_grants"), (provenance.rights, "qualified"))
        self.assertHidden(metadata, *shared, (provenance.document_read_authority, "qualified"))
        self.assertHidden(claim, *shared, (provenance.Membership.objects, "filter"))
        for run in (metadata, claim):
            self.assertReported(run, (provenance, "locked_member"))

    @override_settings(SYNTHETIC_ORG_BOOTSTRAP=True)  # The link read is a listed internal operation.
    def test_link_read(self):
        pair = links.Pair(*(uuid4() for _ in range(5)))
        member = SimpleNamespace(organization_id=uuid4(), pk=uuid4(), revision=1, user_id=1)
        facts = links.review.Facts.__new__(links.review.Facts)
        object.__setattr__(facts, "makers", ())
        coverage = SimpleNamespace(pk=uuid4(), effective_at=links.timezone.now(),
                                   expires_at=links.timezone.now() + timedelta(minutes=5))
        found = SimpleNamespace(first=lambda: SimpleNamespace(pk=uuid4(), revision=1))
        self.given(links, _session=lambda _: SimpleNamespace(user_id=1), acting_reviewer=lambda *_: member,
                   users_locked=lambda *_: {1: None}, locked_org=lambda *_: None, _check_holds=lambda *_: None,
                   _coverage=lambda *_: coverage, _grant=lambda *_: None, _lookup=lambda *_, **__: found)
        self.enterContext(mock.patch.object(links.review, "qualified_facts", lambda *_: facts))
        self.enterContext(mock.patch.object(links.CommittedIntent.objects, "filter",
                                            lambda **_: SimpleNamespace(exists=lambda: True)))

        def read():
            return links.read(HttpRequest(), pair)

        self.assertEqual(read()["disposition"], "QUALIFIED")
        self.assertHidden(read, (links.review, "qualified_facts"), (links, "users_locked"), (links, "locked_org"),
                          (links, "_check_holds"), (links, "_coverage"), (links, "_grant"), (links, "_lookup"),
                          (links.CommittedIntent.objects, "filter"))
        self.assertReported(read, (links, "_session"), (links, "acting_reviewer"))

    def test_comparison_projections(self):
        queries, grant = projection_queries, object()
        request = mock.Mock(spec=HttpRequest, session=None, user=None)
        actor = SimpleNamespace(user_id=1, person_evidence="QUALIFIED", person_id=uuid4())
        run = mock.MagicMock()
        rows = SimpleNamespace(filter=lambda **_: SimpleNamespace(first=lambda: run))
        self.given(queries, locked_member=lambda *_: SimpleNamespace(user_id=1, pk=1, revision=1, role="", organization_id=1),
                   resolve=lambda _: (None, actor), session_digest=lambda _: "", recipient_dtos=mock.MagicMock())
        inside = mock.Mock(vendor="postgresql", in_atomic_block=False, get_autocommit=lambda: True)
        self.enterContext(mock.patch.object(queries, "connection", inside))

        class Entered:
            def __enter__(self):
                inside.in_atomic_block = True

            def __exit__(self, *_):
                inside.in_atomic_block = False

        self.enterContext(mock.patch.object(queries.transaction, "atomic", lambda **_: Entered()))
        self.enterContext(mock.patch.object(queries.ComparisonRun.objects, "select_related", lambda _: rows))
        self.enterContext(mock.patch.object(queries.authority, "require_grant", lambda *_: grant))
        self.enterContext(mock.patch.object(queries.reliance, "require_comparison_disclosure_clearance",
                                            lambda *_, **__: None))

        def second(name):
            """The first call answers. The second one runs after the run was found."""
            real, calls = getattr(queries, name), []

            def answer(*args):
                calls.append(name)
                if len(calls) > 1:
                    raise AuthorityUnavailable
                return real(*args)
            return mock.patch.object(queries, name, answer)

        for reader in (queries.get_comparison_detail, queries.get_comparison_lifecycle_summary):
            def read(reader=reader):
                return reader(request, run_id=uuid4(), expected_revision=1)

            read()
            self.assertHidden(read, (queries.ComparisonRun.objects, "select_related"),
                              (queries.authority, "require_grant"),
                              (queries.reliance, "require_comparison_disclosure_clearance"))
            for name in ("locked_member", "resolve"):
                with second(name), self.assertRaises(Denied):
                    read()
            self.assertReported(read, (queries, "locked_member"), (queries, "resolve"))

            # A successful disclosure followed by a failed commit is outside the private lookup.
            class FailedCommit(Entered):
                def __exit__(self, error, *rest):
                    super().__exit__(error, *rest)
                    if error is None:
                        raise OperationalError("lost read acknowledgement")

            with mock.patch.object(queries.transaction, "atomic", return_value=FailedCommit()):
                with self.assertRaises(queries.Unavailable) as reported:
                    read()
                self.assertIsInstance(reported.exception.__context__, OperationalError)


if __name__ == "__main__":
    unittest.main()
