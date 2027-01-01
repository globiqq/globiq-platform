"""PostgreSQL product cases for the Stage 09 Phase 03 reviewer read routes (and the advisory/Backend separation demonstration).

They extend the accepted O25/O26/O28 scenario (`wp_m3_10.projection_cases.ProjectionCases`): the same disposable PostgreSQL, the same
signed fixture grants, the same recipients (owner, detail reviewer, viewer, admin, foreign organization). The new routes are called
through their real DRF views. Every HTTP method is sent on its own request object, because a failed unsafe request mutates the
authentication state of the Django request it used (DRF writes AnonymousUser onto the underlying HttpRequest after a CSRF denial).
Each request still carries the SAME qualified session (identical session digest), so the accepted grants still bind.

Oracles, by request class:
A. unauthenticated -> 401; B. authenticated, CSRF missing or invalid, unsafe method -> 403; C. authenticated, valid CSRF -> 405.
Every denial: no protected data, no service execution (spied), no state change.

The link state (O22 read) and the version metadata (O31 read) have no approved public contract, so their routes always answer
the neutral 404 (see `s1_reader_cases.py`, which also exercises the internal reads).
STATUS: authored for CI; NOT executed in the authoring environment (no Docker/PostgreSQL there). Treat as unverified until the
`product-reviewer-reads-s09` job passes.
"""

from django.conf import settings
from django.db import OperationalError
from django.test import Client
from unittest.mock import patch
import json
from uuid import uuid4

from globiq.capabilities.trade_execution.comparison import projection_queries
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
from globiq.capabilities.trade_execution.documents import provenance
from globiq.capabilities.trade_execution.documents.models import DocumentVersion
from globiq.capabilities.trade_execution.findings import services as finding_services
from globiq.capabilities.trade_execution.findings.models import Finding
from globiq.capabilities.trade_execution.reviewer_reads import views
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.identity.membership.errors import AuthorityUnavailable
from globiq.platform.identity.services import session_digest
from wp_m3_10.projection_cases import ProjectionCases
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "packages" / "contracts"))
import stage09_advisory  # noqa: E402

IP03 = REPO / "tests" / "contracts" / "stage09_advisory" / "fixtures" / "ip03.cmp.json"

UNSAFE = ("POST", "PUT", "PATCH", "DELETE")
ALL_NON_GET = (*UNSAFE, "HEAD", "OPTIONS")
# Protected business services that must never execute for a denied request (spied with wraps, behaviour unchanged).
SERVICES = (
    (projection_queries, "get_comparison_detail"),
    (projection_queries, "get_comparison_lifecycle_summary"),
    (finding_services, "get_finding"),
    (provenance, "metadata"),
)


class ReaderApiCases(ProjectionCases):
    def call(self, view, label, **kwargs):
        return self.invoke(view, self.requests[label], **kwargs)

    def invoke(self, view, request, **kwargs):
        response = view.as_view()(request, **kwargs)
        response.render()
        return response

    def detail(self, label, **kwargs):
        args = {"run_id": self.run_row.pk, "revision": self.run_row.revision}
        return self.call(views.ComparisonDetailView, label, **(args | kwargs))

    def summary(self, label, **kwargs):
        args = {"run_id": self.run_row.pk, "revision": self.run_row.revision}
        return self.call(views.ComparisonSummaryView, label, **(args | kwargs))

    def everything(self):
        audits = AuditDecisionRecord.objects.count()
        return (*self.state(), audits, CommittedIntent.objects.count(), ComparisonRun.objects.count(), Finding.objects.count())

    def expected_detail(self):
        run = self.run_row
        return {
            "representation": "DETAILED_COMPARISON", "comparison_id": f"cmp-syn-{run.pk}",
            "source_versions": [str(self.pair.invoice_version), str(self.pair.packing_version)],
            "link_confirmation_id": str(run.link_id), "scope": {"lot_ref": "LOT-SYN-A"},
            "comparison_outcome": "POTENTIAL_DISCREPANCY", "freshness": "CURRENT", "current_reliance": "UNKNOWN",
            "differences": [{"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"}],
        }

    # ----- request construction -------------------------------------------------------------------------------------------

    def fresh_owner(self, method, *, csrf):
        """An INDEPENDENT request object for the same qualified owner session.

        csrf: "missing" (no token), "invalid" (wrong token) or "valid" (cookie and header carry the real token).
        """
        request = self.ex.source.request("owner")  # re-issues GET /auth/session/ on the same logged-in client
        self.assertIsNot(request, self.requests["owner"])
        self.assertEqual(session_digest(request), session_digest(self.requests["owner"]), "qualified session binding must hold")
        request.method = method
        client = self.ex.source.intake.client
        if csrf == "valid":
            token = client.get("/auth/csrf/", secure=True).json()["csrfToken"]
            request.COOKIES[settings.CSRF_COOKIE_NAME] = client.cookies[settings.CSRF_COOKIE_NAME].value
            request.META.update(HTTP_X_CSRFTOKEN=token, HTTP_ORIGIN="https://testserver", HTTP_REFERER="https://testserver/")
        elif csrf == "invalid":
            request.COOKIES[settings.CSRF_COOKIE_NAME] = client.cookies[settings.CSRF_COOKIE_NAME].value
            request.META.update(HTTP_X_CSRFTOKEN="x" * 64, HTTP_ORIGIN="https://testserver", HTTP_REFERER="https://testserver/")
        else:
            self.assertEqual(csrf, "missing")
        return request

    def routes(self):
        """(view, kwargs, unauthenticated path) for every reviewer read route that can be exercised with the scenario's data."""
        run = self.run_row
        version = DocumentVersion.objects.get(pk=self.pair.invoice_version)
        return (
            (views.ComparisonDetailView, {"run_id": run.pk, "revision": run.revision},
             f"/api/v1/comparison-runs/{run.pk}/revisions/{run.revision}/detail"),
            (views.ComparisonSummaryView, {"run_id": run.pk, "revision": run.revision},
             f"/api/v1/comparison-runs/{run.pk}/revisions/{run.revision}/lifecycle-summary"),
            (views.FindingView, {"finding_id": self.stored().pk, "revision": 1},
             f"/api/v1/findings/{self.stored().pk}/revisions/1"),
            (views.VersionMetadataView, {"case_id": version.case_id, "document_id": version.document_id, "version_id": version.pk},
             f"/api/v1/trade-cases/{version.case_id}/documents/{version.document_id}/versions/{version.pk}/metadata"),
        )

    def spies(self):
        return [self.enterContext(patch.object(module, name, wraps=getattr(module, name))) for module, name in SERVICES]

    def assert_no_service_ran(self, spies):
        for spy in spies:
            self.assertEqual(spy.call_count, 0, f"{spy._mock_name or spy} executed for a denied request")

    # ----- accepted behaviour (unchanged oracles) ----------------------------------------------------------------------

    def test_http_detail_and_summary_equal_the_accepted_projection_oracles(self):
        before = self.everything()
        expected_summary = {"representation": "LIFECYCLE_SUMMARY", "comparison": {"execution_state": "COMPLETED", "freshness": "CURRENT"}}
        for label in ("owner", "detail_reviewer"):
            response = self.detail(label)
            self.assertEqual(response.status_code, 200, label)
            self.assertEqual(json.loads(response.content), self.expected_detail(), label)
            self.assertIn("no-store", response["Cache-Control"])
        response = self.summary("viewer")
        self.assertEqual((response.status_code, json.loads(response.content)), (200, expected_summary))
        self.assertEqual(self.everything(), before, "a GET must create no audit event, receipt, run or finding")

    def test_http_denials_are_one_identical_neutral_404(self):
        before = self.everything()
        bodies = set()
        for response in (
            self.detail("viewer"), self.summary("owner"), self.detail("admin"), self.summary("admin"), self.detail("foreign"),
            self.summary("foreign"), self.detail("owner", run_id=uuid4()),
            self.summary("viewer", run_id=uuid4()), self.detail("owner", revision=2), self.summary("viewer", revision=2),
            self.detail("detail_reviewer", revision=9999),
        ):
            self.assertEqual(response.status_code, 404)
            bodies.add(response.content)
        self.assertEqual(len(bodies), 1, "wrong role, wrong tenant, unknown run and wrong revision must be indistinguishable")
        self.assertEqual(self.everything(), before)

    def test_http_unauthenticated_get_requests_are_refused_without_data(self):
        client = Client()
        for _view, _kwargs, path in self.routes():
            with self.subTest(path=path):
                response = client.get(path, secure=True)
                self.assertEqual(response.status_code, 401)
                self.assertNotIn(b"representation", response.content)

    def test_http_outage_after_the_run_was_found_is_the_neutral_404(self):
        """AC-EP04-071-07: a known run and a missing one answer the same bytes. An earlier outage is 503 for both."""
        before = self.everything()
        reads = ((self.detail, "owner"), (self.summary, "viewer"))
        missing = self.detail("owner", run_id=uuid4())
        for failure in (OperationalError("synthetic outage"), AuthorityUnavailable()):
            for module, name in ((projection_queries.authority, "require_grant"),
                                 (projection_queries.reliance, "require_comparison_disclosure_clearance")):
                for read, label in reads:
                    with self.subTest(step=name, read=read.__name__, failure=type(failure).__name__):
                        with patch.object(module, name, side_effect=failure):
                            for run in (self.run_row.pk, uuid4()):
                                response = read(label, run_id=run)
                                self.assertEqual((response.status_code, response.content), (404, missing.content))
            for read, label in reads:
                with patch.object(projection_queries, "locked_member", side_effect=failure):
                    replies = [read(label, run_id=run) for run in (self.run_row.pk, uuid4())]
                self.assertEqual([response.status_code for response in replies], [503, 503])
                self.assertEqual(len({response.content for response in replies}), 1)
        self.assertEqual(self.detail("owner").status_code, 200)
        self.assertEqual(self.everything(), before)

    def test_authorized_comparison_commit_outage_is_503(self):
        from django.db import connection

        for read, label, dto in ((self.detail, "owner", "detail"), (self.summary, "viewer", "lifecycle_summary")):
            with self.subTest(dto=dto):
                self.assertEqual(read(label).status_code, 200)
                with patch.object(projection_queries, "locked_member", side_effect=OperationalError()):
                    outage = read(label)
                self.assertEqual(
                    (outage.status_code, outage.content),
                    (503, b'{"error":{"code":"AUTHORIZATION_UNAVAILABLE","message":"Service unavailable."}}'),
                )
                self.assertIn("no-store", outage["Cache-Control"])
                commit = connection.commit
                built = getattr(projection_queries.recipient_dtos, dto)
                lost = []

                def lose_after_projection():
                    commit()
                    if projected.called and not lost:
                        lost.append(True)
                        raise OperationalError("lost comparison commit acknowledgement")

                with patch.object(projection_queries.recipient_dtos, dto, wraps=built) as projected, \
                        patch.object(connection, "commit", lose_after_projection):
                    response = read(label)
                projected.assert_called_once()
                self.assertEqual(lost, [True])
                # Authorization succeeded. The transaction failure uses the reviewer owner's response.
                self.assertEqual(
                    (response.status_code, response.content),
                    (503, b'{"detail":"Review information temporarily unavailable."}'),
                )
                self.assertIn("no-store", response["Cache-Control"])

    # ----- non-GET: one oracle per authentication class, every method on an independent request ------------------------

    def test_oracle_a_unauthenticated_non_get_is_401_without_data_or_execution(self):
        before = self.everything()
        spies = self.spies()
        client = Client()
        for method in ALL_NON_GET:
            for _view, _kwargs, path in self.routes():
                with self.subTest(method=method, path=path):
                    response = client.generic(method, path, secure=True)
                    self.assertEqual(response.status_code, 401)
                    self.assertNotIn(b"representation", response.content)
                    self.assertEqual(self.everything(), before, "no protected mutation after an unauthenticated request")
        self.assert_no_service_ran(spies)

    def test_oracle_b_authenticated_unsafe_without_valid_csrf_is_403_without_execution(self):
        before = self.everything()
        spies = self.spies()
        for csrf in ("missing", "invalid"):
            for method in UNSAFE:
                for view, kwargs, _path in self.routes():
                    with self.subTest(csrf=csrf, method=method, view=view.__name__):
                        request = self.fresh_owner(method, csrf=csrf)
                        response = self.invoke(view, request, **kwargs)
                        self.assertEqual(response.status_code, 403)
                        self.assertIn(b"CSRF", response.content)
                        self.assertNotIn(b"representation", response.content)
                        self.assertEqual(self.everything(), before, "no protected mutation after a CSRF denial")
        self.assert_no_service_ran(spies)
        # The qualified session itself is unaffected by the denied requests: an independent GET still succeeds.
        self.assertEqual(self.detail("owner").status_code, 200)

    def test_oracle_c_authenticated_valid_csrf_reaches_405_for_every_non_get_method(self):
        before = self.everything()
        spies = self.spies()
        for method in ALL_NON_GET:
            for view, kwargs, _path in self.routes():
                with self.subTest(method=method, view=view.__name__):
                    request = self.fresh_owner(method, csrf="valid")
                    response = self.invoke(view, request, **kwargs)
                    self.assertEqual(response.status_code, 405)
                    self.assertEqual(json.loads(response.content), {"detail": f'Method "{method}" not allowed.'})
                    self.assertNotIn(b"representation", response.content)
                    self.assertEqual(self.everything(), before, "no protected mutation after a method refusal")
        self.assert_no_service_ran(spies)

    # ----- finding read ---------------------------------------------------------------------------------------------------

    def test_http_finding_read_is_open_only_and_role_scoped(self):
        before = self.everything()
        finding = self.stored()
        ok = self.call(views.FindingView, "reviewer", finding_id=finding.pk, revision=1)
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(json.loads(ok.content), {"finding_id": str(finding.pk), "revision": 1, "field": "quantity", "disposition": "OPEN"})
        denied = [self.call(views.FindingView, label, finding_id=finding.pk, revision=1) for label in ("viewer", "foreign", "admin")]
        denied.append(self.call(views.FindingView, "reviewer", finding_id=uuid4(), revision=1))
        denied.append(self.call(views.FindingView, "reviewer", finding_id=finding.pk, revision=2))
        self.assertEqual({r.status_code for r in denied}, {404})
        self.assertEqual(len({r.content for r in denied}), 1)
        self.assertEqual(self.everything(), before)

    # ----- advisory / Backend separation demonstration (unchanged) ----------------------------------------------------

    def test_demonstration_advisory_artifact_is_separate_from_backend_records(self):
        """A real Stage 08 result is validated at the advisory boundary while the Backend answers from its own reviewed data."""
        before = self.everything()
        with open(IP03, encoding="utf-8") as fh:
            cmp_result = json.load(fh)
        adapted = stage09_advisory.adapt(cmp_result)
        self.assertTrue(adapted.valid)
        advisory = adapted.advisory
        backend = json.loads(self.detail("owner").content)

        # Two engines, two vocabularies, two identities: neither is derived from the other.
        self.assertEqual(advisory["source"]["comparison_id"][:4], "cmp_")
        self.assertEqual(backend["comparison_id"][:8], "cmp-syn-")
        mismatch = next(f for f in advisory["findings"] if f["source_outcome"] == "MISMATCH")
        self.assertEqual(mismatch["mappings"]["outcome"]["status"], "UNSUPPORTED")
        self.assertEqual(backend["comparison_outcome"], "POTENTIAL_DISCREPANCY")   # the Backend's own rule on its reviewed values
        # The advisory's documents are NOT the Backend's versions and stay unresolved.
        self.assertEqual({d["backend_binding"]["document_version_id"] for d in advisory["documents"]}, {None})
        self.assertFalse(set(backend["source_versions"]) & {d["source_document_id"] for d in advisory["documents"]})
        # Nothing of the advisory was persisted or read by the Backend.
        self.assertEqual(self.everything(), before)
        blob = json.dumps([list(ComparisonRun.objects.values_list("differences", flat=True)),
                           list(Finding.objects.values_list("field", "disposition"))], default=str)
        self.assertNotIn(advisory["advisory_id"], blob)
        self.assertNotIn(advisory["source"]["comparison_id"], blob)
        self.assertFalse(advisory["authority"]["backend_finding"])
