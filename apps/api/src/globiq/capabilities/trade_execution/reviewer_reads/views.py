"""Read-only reviewer routes (Stage 09 Phase 03). GET only; no new authority, persistence, audit or write path.

Each route validates its selectors strictly, calls ONE existing authoritative read service with the original Django request, and returns
the result through an exact allowlist (`projections`). Authorization, organization and case scope, role, exact-version scope, recipient
disclosure, freshness and reliance guards are all enforced by those existing services and are not re-implemented, widened or bypassed
here. Any denial (unauthenticated session, wrong organization, wrong case, wrong role, unknown or stale selector, missing grant) is the
same neutral 404; an unavailable dependency is 503. A route never names, hints at or confirms the existence of a resource it does not
disclose.
"""

from uuid import UUID

from django.db import DatabaseError
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from ....platform.audit.intents import positive_revision
from ....platform.audit.services import Unavailable
from ....platform.identity.membership.services import Denied
from ..comparison import projection_queries
from ..documents import provenance
from ..findings import services as finding_services
from ..links import services as link_services
from . import projections

LINK_QUERY = ("invoice_document", "invoice_version", "packing_document", "packing_version")


@method_decorator(never_cache, name="dispatch")
class ReviewerReadView(APIView):
    """GET only. HEAD, OPTIONS and every write method are rejected before any service is called."""

    http_method_names = ["get"]

    def handle_exception(self, exc):
        if isinstance(exc, Denied):
            return Response({"detail": "Review information unavailable."}, status=404)
        if isinstance(exc, (Unavailable, DatabaseError)):
            return Response({"detail": "Review information temporarily unavailable."}, status=503)
        return super().handle_exception(exc)

    @staticmethod
    def no_query(request):
        if request.query_params:
            raise ValidationError("Invalid review read request.")

    @staticmethod
    def revision(value):
        if not positive_revision(value):
            raise ValidationError("Invalid review read request.")
        return value


class ComparisonDetailView(ReviewerReadView):
    """O25: the recipient-authorized detailed comparison (Backend-owned outcome, freshness CURRENT, reliance UNKNOWN)."""

    def get(self, request, run_id, revision):
        self.no_query(request)
        data = projection_queries.get_comparison_detail(
            request._request, run_id=run_id, expected_revision=self.revision(revision))
        return Response(projections.comparison_detail(data))


class ComparisonSummaryView(ReviewerReadView):
    """O26: the lifecycle-only summary (execution state and freshness; no outcome)."""

    def get(self, request, run_id, revision):
        self.no_query(request)
        data = projection_queries.get_comparison_lifecycle_summary(
            request._request, run_id=run_id, expected_revision=self.revision(revision))
        return Response(projections.comparison_summary(data))


class FindingView(ReviewerReadView):
    """O28: an immutable Finding, four approved fields, always OPEN (disposition is policy-gated)."""

    def get(self, request, finding_id, revision):
        self.no_query(request)
        data = finding_services.get_finding(
            request._request, finding_id=finding_id, expected_revision=self.revision(revision))
        return Response(projections.finding(data))


class VersionMetadataView(ReviewerReadView):
    """O31 read: rights-filtered metadata of one exact document version; never document bytes, paths or evidence locators."""

    def get(self, request, case_id, document_id, version_id):
        self.no_query(request)
        data = provenance.metadata(request._request, case_id=case_id, document_id=document_id, version_id=version_id)
        return Response(projections.version_metadata(data))


class LinkStateView(ReviewerReadView):
    """O22 read: whether the exact invoice/packing version pair has a qualified independent link."""

    def get(self, request, case_id):
        query = request.query_params
        if set(query) != set(LINK_QUERY) or any(len(v) != 1 for _, v in query.lists()):
            raise ValidationError("Invalid review read request.")
        ids = {}
        for key in LINK_QUERY:
            raw = query.get(key)
            if len(raw) != 36:
                raise ValidationError("Invalid review read request.")
            try:
                ids[key] = UUID(raw)
            except ValueError:
                raise ValidationError("Invalid review read request.") from None
        pair = link_services.Pair(case_id, ids["invoice_document"], ids["invoice_version"], ids["packing_document"], ids["packing_version"])
        return Response(projections.link_state(link_services.read(request._request, pair)))
