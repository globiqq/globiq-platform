"""PostgreSQL product cases for the Stage 09 Phase 03 reviewer read routes (and the advisory/Backend separation demonstration).

They extend the accepted O25/O26/O28 scenario (`wp_m3_10.projection_cases.ProjectionCases`): the same disposable PostgreSQL, the same
signed fixture grants, the same recipients (owner, detail reviewer, viewer, admin, foreign organization). The new routes are called
through their real DRF views with the SAME authenticated requests that scenario already uses, because the accepted grants are bound to
each request's session digest (a fresh login would, correctly, be denied).

STATUS: authored for CI; NOT executed in the authoring environment (no Docker/PostgreSQL there). Treat as unverified until the
`product-reviewer-reads-s09` job passes.
"""

import json
from pathlib import Path
import sys
from uuid import uuid4

from django.test import Client

from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
from globiq.capabilities.trade_execution.findings.models import Finding
from globiq.capabilities.trade_execution.reviewer_reads import views
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from wp_m3_10.projection_cases import ProjectionCases

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "packages" / "contracts"))
import stage09_advisory  # noqa: E402

IP03 = REPO / "tests" / "contracts" / "stage09_advisory" / "fixtures" / "ip03.cmp.json"


class ReaderApiCases(ProjectionCases):
    def call(self, view, label, **kwargs):
        response = view.as_view()(self.requests[label], **kwargs)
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

    def test_http_unauthenticated_requests_are_refused_without_data(self):
        client = Client()
        for path in (f"/api/v1/comparison-runs/{self.run_row.pk}/revisions/{self.run_row.revision}/detail",
                     f"/api/v1/comparison-runs/{self.run_row.pk}/revisions/{self.run_row.revision}/lifecycle-summary",
                     f"/api/v1/findings/{self.stored().pk}/revisions/1"):
            response = client.get(path, secure=True)
            self.assertIn(response.status_code, (401, 403), path)
            self.assertNotIn(b"representation", response.content)

    def test_http_methods_other_than_get_are_refused_and_change_nothing(self):
        before = self.everything()
        for method in ("post", "put", "patch", "delete"):
            request = self.requests["owner"]
            original = request.method
            try:
                request.method = method.upper()
                response = views.ComparisonDetailView.as_view()(request, run_id=self.run_row.pk, revision=self.run_row.revision)
                response.render()
                # With real session authentication an unsafe method is refused by CSRF enforcement (403) before method dispatch (405).
                self.assertIn(response.status_code, (403, 405), method)
            finally:
                request.method = original
        self.assertEqual(self.everything(), before)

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
