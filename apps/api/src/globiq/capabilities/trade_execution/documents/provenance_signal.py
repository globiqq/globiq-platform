"""Internal, derived late-provenance risk signal for one exact version (WP-M4-03).

A read over committed evidence. It persists nothing and has no route, DTO or
projection. Holding the locks below is not authority to disclose the result: a
future owning command must authorize any use of it. It decides nothing about
materiality, truth, maker qualification, reviewer conduct, independence, holds
or reliance, and it does not assess dependency coverage.
"""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from django.db import DatabaseError, connection
from django.db.models import Q
from django.utils.crypto import constant_time_compare

from ....platform.audit.models import AuditDecisionRecord
from ....platform.audit.services import Unavailable
from ....platform.authorization import provenance_authority as rights
from ....platform.decision_qualification import services as reliance
from ....platform.identity.membership.models import Membership
from ....platform.identity.membership.services import Denied, locked_org
from ..comparison.models import ComparisonRun
from ..links.models import VersionScopeLink
from .provenance import CLAIM_OPERATION, committed_receipt
from .provenance_models import ProvenanceClaim, ProvenanceGrant
from .review_models import ReviewEvent
from .scope_review_models import ScopeReviewCoverage

# Representation bound. Beyond it the signal is unavailable, never truncated.
LIMIT = 100
PENDING_TRIAGE = "PENDING_TRIAGE"
NOT_ASSESSED = "NOT_ASSESSED"


@dataclass(frozen=True)
class ClaimTrace:
    claim_id: UUID
    revision: int
    receipt_audit_id: UUID
    claimant_actor_id: int
    claimant_membership_id: UUID
    preparer_actor_id: int
    preparer_membership_id: UUID
    recorded_at: datetime


@dataclass(frozen=True)
class ProvenanceSignal:
    organization_id: UUID
    case_id: UUID
    document_id: UUID
    version_id: UUID
    digest: str
    provenance_revision: int
    claims: tuple[ClaimTrace, ...]
    # References that bind this exact version when the signal was derived. They
    # are not a historical dependency snapshot or a complete dependency graph.
    field_review_ids: tuple[UUID, ...]
    scope_coverage_ids: tuple[UUID, ...]
    link_ids: tuple[UUID, ...]
    comparison_run_ids: tuple[UUID, ...]
    triage: str = PENDING_TRIAGE
    dependency_coverage: str = NOT_ASSESSED
    qualified_maker_set_changed: bool = False


def _bounded(queryset):
    rows = list(queryset[:LIMIT + 1])
    if len(rows) > LIMIT:
        raise Unavailable("Provenance evidence exceeds the signal bound")
    return rows


def _selectors(version):
    return {
        "organization_id": version.organization_id, "case_id": version.case_id,
        "document_id": version.document_id, "version_id": version.pk,
    }


def _claims(version):
    # Read by version, then require every scope selector, so a row recorded
    # under another scope is an inconsistency rather than silently omitted.
    claims = _bounded(ProvenanceClaim.objects.select_related("evidence_grant").filter(
        version_id=version.pk,
    ).order_by("revision", "pk"))
    for claim in claims:
        if ((claim.organization_id, claim.case_id, claim.document_id) != (
                version.organization_id, version.case_id, version.document_id,
        ) or claim.state != ProvenanceClaim.PENDING):
            raise Unavailable("Committed provenance claim is inconsistent")
    return claims


def _qualify_revisions(claims):
    if [claim.revision for claim in claims] != list(range(2, len(claims) + 2)):
        raise Unavailable("Provenance revision history is incomplete")


def _qualify_receipts(version, claims):
    """Exactly one committed receipt per claim effect, and no claim audit without one."""
    receipts = {claim.pk: committed_receipt(version, claim).pk for claim in claims}
    audits = set(_bounded(AuditDecisionRecord.objects.filter(
        operation=CLAIM_OPERATION, resource_id=version.pk,
    ).values_list("pk", flat=True)))
    if audits != set(receipts.values()):
        raise Unavailable("Provenance claim audit history is inconsistent")
    return receipts


def _qualify_attribution(version, claim):
    """Qualify the grant as it stood when the claim was recorded, not as it stands now."""
    for actor_id, membership_id in ((claim.claimant_actor_id, claim.claimant_membership_id),
                                    (claim.preparer_actor_id, claim.preparer_membership_id)):
        if not Membership.objects.filter(
            pk=membership_id, user_id=actor_id, organization_id=version.organization_id,
        ).exists():
            raise Unavailable("Provenance claim attribution is inconsistent")
    grant = claim.evidence_grant
    scope = rights._scope(version, claim.claimant_membership_id, rights.SUBMIT)
    if (any(getattr(grant, name) != value for name, value in scope.items())
            or (grant.issuer, grant.evidence, grant.policy_revision, grant.fixture_id, grant.digest) != (
                rights.ISSUER, rights.EVIDENCE, rights.POLICY_REVISION, version.fixture_id, version.digest,
            )
            or grant.role not in rights.ROLES or grant.revoked
            or not grant.effective_at <= claim.recorded_at < grant.expires_at
            or not constant_time_compare(grant.signature, rights._signature(grant))
            # A later decision already in effect would have superseded this one.
            or ProvenanceGrant.objects.filter(
                **scope, revision__gt=grant.revision, effective_at__lte=claim.recorded_at,
            ).exists()):
        raise Unavailable("Provenance claim grant history is inconsistent")


def _references(version):
    def ids(model, *conditions, **filters):
        return tuple(sorted(_bounded(model.objects.filter(*conditions, **filters).values_list("pk", flat=True)),
                            key=str))

    exact = {**_selectors(version), "source_digest": version.digest}
    endpoint = Q()
    for side in ("invoice", "packing"):
        endpoint |= Q(**{f"{side}_document_id": version.document_id, f"{side}_version_id": version.pk,
                         f"{side}_digest": version.digest})
    case = {"organization_id": version.organization_id, "case_id": version.case_id}
    return {
        "field_review_ids": ids(ReviewEvent, **exact),
        "scope_coverage_ids": ids(ScopeReviewCoverage, **exact),
        "link_ids": ids(VersionScopeLink, endpoint, **case),
        "comparison_run_ids": ids(ComparisonRun, endpoint, **case),
    }


def derive(*, organization_id, case_id, document_id, version_id):
    """Return the qualified signal for an exact version, or None when it has no claim.

    The caller owns a read committed PostgreSQL transaction. A caller that also
    needs user locks takes them first: this takes the organization lock and then
    the exact-version lock, and the caller's transaction holds both. None is not
    a finding that the version carries no risk.
    """
    if not rights.enabled() or any(type(ref) is not UUID for ref in (
        organization_id, case_id, document_id, version_id,
    )):
        raise Denied
    if connection.vendor != "postgresql" or not connection.in_atomic_block or connection.get_autocommit():
        raise Unavailable("Owning PostgreSQL transaction required")
    try:
        with connection.cursor() as cursor:
            cursor.execute("SHOW transaction_isolation")
            if cursor.fetchone()[0] != "read committed":
                raise Unavailable("Read committed provenance transaction required")
        locked_org(organization_id)
        reliance._lock_version(organization_id, case_id, document_id, version_id)
        # Re-read after the locks. Identity and digest only: this does not read
        # source bytes and does not attest that they are currently available.
        version = rights.exact_version(organization_id=organization_id, case_id=case_id,
                                       document_id=document_id, version_id=version_id)
        claims = _claims(version)
        _qualify_revisions(claims)
        receipts = _qualify_receipts(version, claims)
        if not claims:
            return None
        for claim in claims:
            _qualify_attribution(version, claim)
        return ProvenanceSignal(
            **_selectors(version), digest=version.digest, provenance_revision=claims[-1].revision,
            claims=tuple(ClaimTrace(
                claim.pk, claim.revision, receipts[claim.pk], claim.claimant_actor_id, claim.claimant_membership_id,
                claim.preparer_actor_id, claim.preparer_membership_id, claim.recorded_at,
            ) for claim in claims),
            **_references(version),
        )
    except DatabaseError:
        raise Unavailable("Provenance signal could not be verified") from None
