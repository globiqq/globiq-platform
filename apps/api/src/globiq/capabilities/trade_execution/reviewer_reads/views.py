"""Read-only reviewer routes (Stage 09 Phase 03). GET only; no new authority, persistence, audit or write path.

Three routes validate their selectors strictly, call ONE existing authoritative read service with the original Django request, and return
the result through an exact allowlist (`projections`). Two more paths have no approved public contract and always refuse (`UnapprovedReadView`). Authorization, organization and case scope, role, exact-version scope, recipient
disclosure, freshness and reliance guards are all enforced by those existing services and are not re-implemented, widened or bypassed
here. Any denial (unauthenticated session, wrong organization, wrong case, wrong role, unknown or stale selector, missing grant) is the
same neutral 404; an unavailable dependency is 503. A route never names, hints at or confirms the existence of a resource it does not
disclose.
"""

from django.db import DatabaseError
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from ....platform.audit.intents import positive_revision
from ....platform.audit.services import Unavailable
from ....platform.authorization.denial import HIDDEN_RESOURCE, SAFE_OUTAGE
from ....platform.authorization.http import OwnerView, answer
from ....platform.identity.membership.services import Denied
from ..comparison import projection_queries
from ..findings import services as finding_services
from . import projections


@method_decorator(never_cache, name="dispatch")
class ReviewerReadView(OwnerView):
    """GET only. HEAD, OPTIONS and every write method are rejected before any service is called."""

    http_method_names = ["get"]

    def declared(self, exc):
        if isinstance(exc, Denied):
            return answer(HIDDEN_RESOURCE, "Review information unavailable.")
        if isinstance(exc, (Unavailable, DatabaseError)):
            return answer(SAFE_OUTAGE, "Review information temporarily unavailable.")
        return super().declared(exc)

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


class UnapprovedReadView(ReviewerReadView):
    """A registered path whose public read has no approved owner contract.

    A signed-in caller always gets the neutral 404 of a missing item: no selector is parsed, no service is called and
    nothing is looked up, so neither a role nor a grant opens it. The internal owner read keeps its own guards. A route
    may call it again only after its action and data path are approved in the contract.
    """

    def get(self, request, **selectors):
        raise Denied


class VersionMetadataView(UnapprovedReadView):
    """O14 metadata of one exact document version. It needs an EP-09 action mapping and a storage-path decision."""


class LinkStateView(UnapprovedReadView):
    """The state of one exact version link (internally `links.services.read`). No approved action names this read."""
