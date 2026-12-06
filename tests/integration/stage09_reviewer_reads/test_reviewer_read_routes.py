"""Phase 03 reviewer read routes: view-layer tests that need NO database.

These run under Django's SimpleTestCase, which forbids every database query: any route that touched the database itself would fail here.
They verify the HTTP layer only: method restrictions, selector validation, neutral denial, fail-closed errors, exact output allowlists
and read-only behaviour. The authorization, tenancy, freshness and disclosure logic lives in the existing Backend services and is
exercised against a real PostgreSQL by `tests/integration/postgres/wp_s09_03/` (see its README; it did NOT run in this environment).

Run (needs Django and DRF, see apps/api/requirements.lock):
    PYTHONPATH=apps/api/src python3 -m unittest discover -s tests/integration/stage09_reviewer_reads -v
"""
import ast
import os
import secrets
import sys
import unittest
from pathlib import Path
from unittest import mock
from uuid import UUID, uuid4

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "apps" / "api" / "src"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "globiq.config.settings")
os.environ.setdefault("GLOBIQ_SECRET_KEY", secrets.token_urlsafe(64))
os.environ.setdefault("GLOBIQ_ALLOWED_HOSTS", "testserver")

import django  # noqa: E402

django.setup()

from django.db import DatabaseError  # noqa: E402
from django.test import SimpleTestCase  # noqa: E402
from django.urls import resolve  # noqa: E402

from globiq.capabilities.trade_execution.comparison import projection_queries  # noqa: E402
from globiq.capabilities.trade_execution.documents import provenance  # noqa: E402
from globiq.capabilities.trade_execution.findings import services as finding_services  # noqa: E402
from globiq.capabilities.trade_execution.links import services as link_services  # noqa: E402
from globiq.capabilities.trade_execution.reviewer_reads import projections, views  # noqa: E402
from globiq.platform.audit.services import Unavailable  # noqa: E402
from globiq.platform.identity.authentication import VerifiedSession  # noqa: E402
from globiq.platform.identity.membership.services import Denied  # noqa: E402

RUN, FINDING_ID, CASE, DOC, VER = (str(uuid4()) for _ in range(5))
INV_DOC, INV_VER, PK_DOC, PK_VER = (str(uuid4()) for _ in range(4))
DETAIL_URL = f"/api/v1/comparison-runs/{RUN}/revisions/1/detail"
SUMMARY_URL = f"/api/v1/comparison-runs/{RUN}/revisions/1/lifecycle-summary"
FINDING_URL = f"/api/v1/findings/{FINDING_ID}/revisions/1"
META_URL = f"/api/v1/trade-cases/{CASE}/documents/{DOC}/versions/{VER}/metadata"
LINK_URL = (f"/api/v1/trade-cases/{CASE}/version-scope-links?invoice_document={INV_DOC}&invoice_version={INV_VER}"
            f"&packing_document={PK_DOC}&packing_version={PK_VER}")
ALL_URLS = (DETAIL_URL, SUMMARY_URL, FINDING_URL, META_URL, LINK_URL)

# Exact shapes the existing services return (taken from the accepted O25/O26/O28 oracles and the O22/O31 code).
DETAIL = {
    "representation": "DETAILED_COMPARISON", "comparison_id": f"cmp-syn-{RUN}", "source_versions": [INV_VER, PK_VER],
    "link_confirmation_id": str(uuid4()), "scope": {"lot_ref": "LOT-SYN-A"}, "comparison_outcome": "POTENTIAL_DISCREPANCY",
    "freshness": "CURRENT", "current_reliance": "UNKNOWN",
    "differences": [{"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"}],
}
SUMMARY = {"representation": "LIFECYCLE_SUMMARY", "comparison": {"execution_state": "COMPLETED", "freshness": "CURRENT"}}
FINDING = {"finding_id": UUID(FINDING_ID), "revision": 1, "field": "quantity", "disposition": "OPEN"}
LINK = {"reference": uuid4(), "revision": 1, "disposition": "QUALIFIED"}
META = {"version_id": VER, "document_id": DOC, "provenance_revision": 2, "evidence_availability": "AVAILABLE",
        "observed_at": "2026-12-06T10:00:00+00:00"}


class FakeUser:
    is_authenticated = True
    pk = 1


def patch_services(**overrides):
    """Patch the five existing read services; any service not overridden raises AssertionError if it is ever called."""
    def boom(*a, **k):
        raise AssertionError("a service must not be called")
    table = {
        "detail": (projection_queries, "get_comparison_detail", DETAIL),
        "summary": (projection_queries, "get_comparison_lifecycle_summary", SUMMARY),
        "finding": (finding_services, "get_finding", FINDING),
        "meta": (provenance, "metadata", META),
        "link": (link_services, "read", LINK),
    }
    patchers = {}
    for key, (module, name, default) in table.items():
        value = overrides.get(key, boom)
        patchers[key] = mock.patch.object(module, name, side_effect=value if callable(value) or isinstance(value, Exception) else None,
                                          return_value=None if (callable(value) or isinstance(value, Exception)) else value)
    return patchers


class RouteTestCase(SimpleTestCase):
    def authenticated(self):
        patcher = mock.patch.object(VerifiedSession, "authenticate", return_value=(FakeUser(), None))
        patcher.start()
        self.addCleanup(patcher.stop)

    def use(self, **overrides):
        started = {}
        for key, patcher in patch_services(**overrides).items():
            started[key] = patcher.start()
            self.addCleanup(patcher.stop)
        return started

    def get(self, url, **extra):
        return self.client.get(url, secure=True, **extra)


class RoutingAndMethods(RouteTestCase):
    def test_exactly_five_get_only_routes_are_registered(self):
        expected = {DETAIL_URL: views.ComparisonDetailView, SUMMARY_URL: views.ComparisonSummaryView, FINDING_URL: views.FindingView,
                    META_URL: views.VersionMetadataView, LINK_URL.split("?")[0]: views.LinkStateView}
        for url, view in expected.items():
            self.assertIs(resolve(url).func.cls, view, url)
            self.assertEqual(view.http_method_names, ["get"])
            for method in ("post", "put", "patch", "delete", "head", "options"):
                self.assertFalse(hasattr(view, method) and method in view.http_method_names, (view, method))

    def test_write_and_other_methods_are_rejected_before_any_service_is_called(self):
        self.authenticated()
        started = self.use()
        for url in ALL_URLS:
            for method in ("post", "put", "patch", "delete", "options"):
                response = getattr(self.client, method)(url, secure=True, data="{}", content_type="application/json")
                self.assertEqual(response.status_code, 405, (method, url))
            self.assertEqual(self.client.head(url, secure=True).status_code, 405, url)
        for mocked in started.values():
            mocked.assert_not_called()

    def test_unauthenticated_requests_never_reach_a_service(self):
        started = self.use()
        for url in ALL_URLS:
            response = self.get(url)
            self.assertIn(response.status_code, (401, 403), url)
            self.assertNotIn(b"comparison", response.content.lower())
        for mocked in started.values():
            mocked.assert_not_called()

    def test_path_traversal_and_non_identifiers_do_not_resolve(self):
        self.authenticated()
        self.use()
        for url in ("/api/v1/comparison-runs/../../etc/passwd/revisions/1/detail", f"/api/v1/findings/{FINDING_ID}/revisions/-1",
                    f"/api/v1/findings/not-a-uuid/revisions/1", f"/api/v1/comparison-runs/{RUN}/revisions/x/detail",
                    f"/api/v1/trade-cases/{CASE}/documents/{DOC}/versions/..%2f..%2fsecret/metadata"):
            self.assertEqual(self.get(url).status_code, 404, url)


class SelectorValidation(RouteTestCase):
    def test_query_parameters_are_rejected_on_routes_without_a_query(self):
        self.authenticated()
        started = self.use()
        for url in (DETAIL_URL, SUMMARY_URL, FINDING_URL, META_URL):
            for query in ("?x=1", "?cursor=a", "?path=/etc/passwd", "?limit=1"):
                self.assertEqual(self.get(url + query).status_code, 400, url + query)
        for mocked in started.values():
            mocked.assert_not_called()

    def test_revision_must_be_a_positive_bounded_integer(self):
        self.authenticated()
        started = self.use()
        for revision in ("0", "99999999999999999999"):
            self.assertEqual(self.get(f"/api/v1/findings/{FINDING_ID}/revisions/{revision}").status_code, 400, revision)
            self.assertEqual(self.get(f"/api/v1/comparison-runs/{RUN}/revisions/{revision}/detail").status_code, 400, revision)
        for mocked in started.values():
            mocked.assert_not_called()

    def test_link_route_requires_exactly_four_valid_distinct_identifiers(self):
        self.authenticated()
        started = self.use()
        base = {"invoice_document": INV_DOC, "invoice_version": INV_VER, "packing_document": PK_DOC, "packing_version": PK_VER}
        bad_queries = [
            "", "?invoice_document=" + INV_DOC,
            "?" + "&".join(f"{k}={v}" for k, v in {**base, "extra": "1"}.items()),
            "?" + "&".join(f"{k}={v}" for k, v in {**base, "invoice_version": "not-a-uuid"}.items()),
            "?" + "&".join(f"{k}={v}" for k, v in {**base, "invoice_version": "../../etc/passwd"}.items()),
            "?" + "&".join(f"{k}={v}" for k, v in base.items()) + "&invoice_version=" + INV_VER,
            "?" + "&".join(f"{k}={v}" for k, v in {**base, "packing_document": INV_DOC.upper() + "x"}.items()),
        ]
        for query in bad_queries:
            self.assertEqual(self.get(f"/api/v1/trade-cases/{CASE}/version-scope-links{query}").status_code, 400, query)
        started["link"].assert_not_called()

    def test_link_route_passes_exact_typed_selectors_to_the_existing_service(self):
        self.authenticated()
        started = self.use(link=LINK)
        self.assertEqual(self.get(LINK_URL).status_code, 200)
        (request, pair), kwargs = started["link"].call_args
        self.assertEqual(kwargs, {})
        self.assertEqual(pair, link_services.Pair(UUID(CASE), UUID(INV_DOC), UUID(INV_VER), UUID(PK_DOC), UUID(PK_VER)))
        self.assertTrue(all(type(v) is UUID for v in vars(pair).values()))
        self.assertFalse(hasattr(request, "data"), "the original Django request, not the DRF wrapper, must be passed")


class DenialAndFailureMapping(RouteTestCase):
    def test_every_denial_is_the_same_neutral_404(self):
        """Wrong organization, wrong case, wrong role, wrong version, stale lineage and a missing grant all surface as one Denied."""
        self.authenticated()
        bodies = set()
        for key, url in (("detail", DETAIL_URL), ("summary", SUMMARY_URL), ("finding", FINDING_URL), ("meta", META_URL), ("link", LINK_URL)):
            for cause in ("wrong tenant", "wrong case", "wrong role", "stale or unknown version", "missing grant"):
                self.use(**{key: Denied(cause)})
                response = self.get(url)
                self.assertEqual(response.status_code, 404, (key, cause))
                bodies.add(response.content)
                self.assertNotIn(cause.encode(), response.content)
        self.assertEqual(len(bodies), 1, "a denial must not reveal which route or which reason produced it")

    def test_unavailable_dependencies_are_a_neutral_503(self):
        self.authenticated()
        for exc in (Unavailable("Top-level PostgreSQL transaction required"), DatabaseError("connection refused: host=10.0.0.5")):
            for key, url in (("detail", DETAIL_URL), ("finding", FINDING_URL), ("meta", META_URL), ("link", LINK_URL)):
                self.use(**{key: exc})
                response = self.get(url)
                self.assertEqual(response.status_code, 503, (key, exc))
                self.assertNotIn(b"10.0.0.5", response.content)
                self.assertNotIn(b"PostgreSQL", response.content)

    def test_the_real_services_fail_closed_without_a_postgresql_connection(self):
        """No mocks behind the routes: on this non-PostgreSQL connection every existing service must refuse, so nothing is disclosed."""
        self.authenticated()
        for url in ALL_URLS:
            response = self.get(url)
            self.assertIn(response.status_code, (404, 503), url)
            self.assertNotIn(b"representation", response.content)
            self.assertNotIn(b"comparison_outcome", response.content)


class ExactOutput(RouteTestCase):
    def test_successful_reads_return_exactly_the_allowlisted_fields(self):
        self.authenticated()
        cases = ((DETAIL_URL, "detail", DETAIL, projections.COMPARISON_DETAIL_KEYS), (SUMMARY_URL, "summary", SUMMARY, projections.SUMMARY_KEYS),
                 (FINDING_URL, "finding", FINDING, projections.FINDING_KEYS), (META_URL, "meta", META, projections.METADATA_KEYS),
                 (LINK_URL, "link", LINK, projections.LINK_KEYS))
        for url, key, data, keys in cases:
            self.use(**{key: data})
            response = self.get(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertEqual(set(response.json()), set(keys), url)
            self.assertIn("no-store", response["Cache-Control"])
            self.assertEqual(response["Content-Type"], "application/json")

    def test_the_comparison_detail_is_passed_through_unchanged(self):
        self.authenticated()
        self.use(detail=DETAIL)
        self.assertEqual(self.get(DETAIL_URL).json(), DETAIL)

    def test_an_unexpected_extra_field_is_never_serialized(self):
        self.authenticated()
        leaks = {"detail": {**DETAIL, "audit_payload": {"actor": "x"}}, "summary": {**SUMMARY, "internal_note": "private"},
                 "finding": {**FINDING, "reviewer_notes": "private"}, "meta": {**META, "storage_path": "/srv/private/doc.pdf"},
                 "link": {**LINK, "attestation_digest": "x"}}
        for (key, url) in (("detail", DETAIL_URL), ("summary", SUMMARY_URL), ("finding", FINDING_URL), ("meta", META_URL), ("link", LINK_URL)):
            self.use(**{key: leaks[key]})
            response = self.get(url)
            self.assertEqual(response.status_code, 503, key)
            for secret in (b"audit_payload", b"internal_note", b"reviewer_notes", b"storage_path", b"/srv/private", b"attestation_digest", b"private"):
                self.assertNotIn(secret, response.content)

    def test_a_missing_field_is_rejected_not_filled_in(self):
        self.authenticated()
        for key, url, data in (("detail", DETAIL_URL, DETAIL), ("finding", FINDING_URL, FINDING), ("meta", META_URL, META)):
            partial = dict(data)
            partial.pop(next(iter(partial)))
            self.use(**{key: partial})
            self.assertEqual(self.get(url).status_code, 503, key)

    def test_freshness_reliance_and_outcome_are_never_upgraded(self):
        """A historical outcome is not proof of current safety: anything but CURRENT freshness / UNKNOWN reliance is refused, not relabelled."""
        self.authenticated()
        for field, value in (("freshness", "STALE"), ("freshness", "UNAVAILABLE"), ("freshness", None), ("current_reliance", "VERIFIED_NO_HOLD"),
                             ("current_reliance", "CLEAR"), ("comparison_outcome", "NOT_RUN"), ("comparison_outcome", "MATCH"),
                             ("comparison_outcome", "APPROVED")):
            self.use(detail={**DETAIL, field: value})
            self.assertEqual(self.get(DETAIL_URL).status_code, 503, (field, value))
        self.use(summary={**SUMMARY, "comparison": {"execution_state": "COMPLETED", "freshness": "STALE"}})
        self.assertEqual(self.get(SUMMARY_URL).status_code, 503)
        self.use(summary={**SUMMARY, "comparison": {"execution_state": "RUNNING", "freshness": "CURRENT"}})
        self.assertEqual(self.get(SUMMARY_URL).status_code, 503)

    def test_a_finding_is_never_shown_closed_or_for_another_field(self):
        self.authenticated()
        for patch_ in ({"disposition": "CLOSED_RESOLVED"}, {"disposition": "ACCEPTED"}, {"field": "net_weight"}, {"revision": 0}):
            self.use(finding={**FINDING, **patch_})
            self.assertEqual(self.get(FINDING_URL).status_code, 503, patch_)

    def test_a_link_is_only_ever_qualified(self):
        self.authenticated()
        for disposition in ("APPROVED", "VERIFIED", "PENDING", None):
            self.use(link={**LINK, "disposition": disposition})
            self.assertEqual(self.get(LINK_URL).status_code, 503, disposition)

    def test_metadata_exposes_no_path_bytes_or_locator(self):
        self.authenticated()
        self.use(meta=META)
        body = self.get(META_URL).json()
        for forbidden in ("path", "bytes", "locator", "storage", "digest", "content", "source"):
            self.assertFalse([k for k in body if forbidden in k.lower()], forbidden)


class ReadOnlyBehaviour(RouteTestCase):
    def test_reads_use_no_database_and_call_each_service_exactly_once_with_the_django_request(self):
        """SimpleTestCase forbids queries, so success here also proves the routes themselves never touch the database."""
        self.authenticated()
        for key, url, data in (("detail", DETAIL_URL, DETAIL), ("summary", SUMMARY_URL, SUMMARY), ("finding", FINDING_URL, FINDING),
                               ("meta", META_URL, META), ("link", LINK_URL, LINK)):
            started = self.use(**{key: data})
            self.assertEqual(self.get(url).status_code, 200)
            started[key].assert_called_once()
            for other, mocked in started.items():
                if other != key:
                    mocked.assert_not_called()

    def test_the_detail_route_passes_exact_selectors_only(self):
        self.authenticated()
        started = self.use(detail=DETAIL)
        self.get(DETAIL_URL)
        args, kwargs = started["detail"].call_args
        self.assertEqual(kwargs, {"run_id": UUID(RUN), "expected_revision": 1})
        self.assertEqual(len(args), 1)

    def test_the_module_contains_no_write_audit_or_persistence_calls(self):
        forbidden_names = {"save", "create", "bulk_create", "update", "delete", "record_applied", "get_or_create", "update_or_create",
                           "execute", "write", "open", "commit", "insert"}
        forbidden_imports = {"models", "audit.models", "socket", "requests", "urllib", "subprocess", "os", "pathlib", "shutil"}
        root = REPO / "apps" / "api" / "src" / "globiq" / "capabilities" / "trade_execution" / "reviewer_reads"
        for path in sorted(root.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute):
                    self.assertNotIn(node.attr, forbidden_names, (path.name, node.attr))
                if isinstance(node, ast.Name):
                    self.assertNotIn(node.id, {"record_applied", "Intent"}, path.name)
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    mod = (node.module or "") if isinstance(node, ast.ImportFrom) else ""
                    names = [mod] + [a.name for a in node.names] if isinstance(node, ast.ImportFrom) else [a.name for a in node.names]
                    for name in names:
                        self.assertNotIn(name.split(".")[-1] if name else "", {"models"}, (path.name, name))
                        self.assertNotIn(name, forbidden_imports - {"models"}, (path.name, name))

    def test_no_route_accepts_a_body_or_a_filesystem_path(self):
        self.authenticated()
        started = self.use(detail=DETAIL)
        response = self.client.generic("GET", DETAIL_URL, data='{"path": "/etc/passwd"}', content_type="application/json", secure=True)
        self.assertEqual(response.status_code, 200)   # a GET body is ignored by DRF GET handling; selectors come only from the URL
        args, kwargs = started["detail"].call_args
        self.assertNotIn("/etc/passwd", repr((args[1:], kwargs)))


if __name__ == "__main__":
    unittest.main()
