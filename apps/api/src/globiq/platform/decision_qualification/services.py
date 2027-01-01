"""Internal O35 effect-time evaluation. The protected caller owns the transaction."""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ...capabilities.trade_execution.cases.models import TradeCase
from ...capabilities.trade_execution.cases.services import locked_member
from ...capabilities.trade_execution.documents.models import DocumentVersion
from ...capabilities.trade_execution.documents.provenance_models import ProvenanceClaim
from ..audit.intents import positive_revision
from ..authorization import case_authority
from ..authorization.enforcement import InternalOperation
from ..identity.membership.models import Role
from ..identity.membership.services import Denied, actor_now
from . import authority

TECHNICAL_POLICY_REVISION = 1


class Outcome(StrEnum):
    VERIFIED_NO_HOLD = "VERIFIED_NO_HOLD"
    HELD = "HELD"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Revisions:
    version: int
    provenance: int
    dependency: int
    policy: int


@dataclass(frozen=True)
class Decision:
    outcome: Outcome
    reason: str
    revision: int | None = None


@dataclass(frozen=True)
class _LockedScope:
    version: DocumentVersion
    actor_id: int
    membership_id: UUID
    membership_revision: int
    revisions: Revisions

    def selectors(self):
        return {
            "organization_id": self.version.organization_id, "case_id": self.version.case_id,
            "document_id": self.version.document_id, "version_id": self.version.pk,
        }


def _locked_scope(request, case_id, document_id, version_id):
    if (not isinstance(request, HttpRequest)
            or any(type(ref) is not UUID for ref in (case_id, document_id, version_id))
            or connection.vendor != "postgresql" or not connection.in_atomic_block or connection.get_autocommit()):
        raise Denied
    with connection.cursor() as cursor:
        cursor.execute("SHOW transaction_isolation")
        if cursor.fetchone()[0] != "read committed":
            raise Denied
    # This initial scope is for an eligible Reviewer. Future owning commands
    # must separately establish their operation-specific rights and independence.
    member = locked_member(request, (Role.REVIEWER,), InternalOperation.RELIANCE_QUALIFICATION)
    version = _lock_version(member.organization_id, case_id, document_id, version_id)
    actor_now(request, member.user_id)
    if case_id not in case_authority.read_grants(member, timezone.now(), case_id=case_id):
        raise Denied
    return _version_scope(version, member)


def _lock_version(organization_id, case_id, document_id, version_id):
    version = DocumentVersion.objects.filter(
        organization_id=organization_id, case_id=case_id, document_id=document_id, pk=version_id,
        document__organization_id=organization_id, document__case_id=case_id,
    ).first()
    if version is None:
        raise Denied
    # All fact writers take the same lock after locking the user and org.
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (f"globiq.reliance:{version.pk}",))
    return version


def _version_scope(version, member):
    dependency = TradeCase.objects.filter(pk=version.case_id, organization_id=member.organization_id).values_list(
        "revision", flat=True,
    ).first()
    if dependency is None:
        raise Denied
    provenance = ProvenanceClaim.objects.filter(
        organization_id=member.organization_id, case_id=version.case_id,
        document_id=version.document_id, version_id=version.pk,
    ).order_by("-revision").values_list("revision", flat=True).first()
    return _LockedScope(
        version, member.user_id, member.pk, member.revision,
        Revisions(version.number, provenance or 1, dependency, TECHNICAL_POLICY_REVISION),
    )


def _evaluate_qualified(scope, facts, now):
    """Evaluate a complete exact-scope sequence from an already qualified source."""
    if not facts:
        return Decision(Outcome.UNKNOWN, "coverage_unavailable")
    latest = facts[-1]
    if any(fact.revision != number for number, fact in enumerate(facts, start=1)):
        return Decision(Outcome.UNKNOWN, "incomplete_history")

    def current(fact):
        return (fact.digest == scope.version.digest and Revisions(
            fact.version_number, fact.provenance_revision, fact.dependency_revision, fact.policy_revision,
        ) == scope.revisions and fact.effective_at <= now < fact.expires_at)

    holds = [fact for fact in facts if fact.kind == "HOLD"]
    if any(current(hold) for hold in holds):
        return Decision(Outcome.HELD, "active_scoped_hold", latest.revision)
    # An invalidated or expired hold blocks a later clear pending a qualified
    # resolution. This slice has no resolution operation.
    if holds or latest.kind != "CLEAR" or not latest.complete or not current(latest):
        return Decision(Outcome.UNKNOWN, "coverage_unqualified", latest.revision)
    return Decision(Outcome.VERIFIED_NO_HOLD, "complete_current_coverage", latest.revision)


def evaluate(request, *, case_id, document_id, version_id, expected):
    """Return the live guard status for an exact version under caller-owned locks.

    A previous result is never an input to authorization. Future commands
    must check again at their effect boundary and retain locks through commit.
    """
    if not connection.in_atomic_block:
        return Decision(Outcome.UNKNOWN, "transaction_required")
    try:
        with transaction.atomic():
            scope = _locked_scope(request, case_id, document_id, version_id)
            if (type(expected) is not Revisions
                    or not all(map(positive_revision, (
                        expected.version, expected.provenance, expected.dependency, expected.policy,
                    ))) or expected != scope.revisions):
                return Decision(Outcome.UNKNOWN, "revision_unverified")
            now = timezone.now()
            return _evaluate_qualified(scope, authority.qualified_facts(scope, now), now)
    except (Denied, DatabaseError):
        return Decision(Outcome.UNKNOWN, "scope_unavailable")


def require_recheck_clearance(request, *, link_id, expected_link_revision, prior_run_id, action):
    """Check both exact successor endpoints for an authorized internal O24 only.

    This is a dedicated, narrow boundary. It exists because an O24 requester may
    be a Contributor or a Reviewer, so the Reviewer-only initial scope used by
    `evaluate` cannot qualify it; `evaluate` and `_locked_scope` are unchanged
    and standalone Reviewer-only O35 behaviour is preserved exactly.

    It resolves the actual requester through the dedicated O24 rights source
    here as well, so invoking this path directly cannot bypass execution
    rights. It never manufactures, forges or assumes a positive hold result:
    every endpoint is decided by the same `_evaluate_qualified` predicate over
    the same locked exact scope and the same uncommissioned fact source, and
    any outcome other than a current complete clear denies.
    """
    from ...capabilities.trade_execution.comparison.recheck import qualified_requester
    from ..authorization import recheck_authority

    # Clearance serves the execution of a recheck: a result grant never substitutes.
    if action != recheck_authority.EXECUTE:
        raise Denied
    if (connection.vendor != "postgresql" or not connection.in_atomic_block
            or connection.get_autocommit()):
        raise Denied
    with connection.cursor() as cursor:
        cursor.execute("SHOW transaction_isolation")
        if cursor.fetchone()[0] != "read committed":
            raise Denied
    member, grant, link, profile = qualified_requester(request, link_id, expected_link_revision,
                                                       prior_run_id, action)
    endpoints = sorted(
        ((getattr(link, f"{side}_document_id"), getattr(link, f"{side}_version_id"),
          getattr(link, f"{side}_digest"), profile.expected_number(side))
         for side, *_ in profile.endpoints),
        key=lambda row: row[1],
    )
    versions = [(_lock_version(member.organization_id, link.case_id, document_id, version_id), digest, number)
                for document_id, version_id, digest, number in endpoints]
    # The second exact-version lock may have waited beyond the first decision.
    current_member, current_grant, current_link, _ = qualified_requester(
        request, link_id, expected_link_revision, prior_run_id, action,
    )
    if current_member.pk != member.pk or current_grant != grant or current_link.pk != link.pk:
        raise Denied
    for version, digest, number in versions:
        scope = _version_scope(version, current_member)
        if version.digest != digest or scope.revisions != Revisions(number, 1, 1, TECHNICAL_POLICY_REVISION):
            raise Denied
        now = timezone.now()
        decision = _evaluate_qualified(scope, authority.qualified_facts(scope, now), now)
        if (decision.outcome, decision.revision) != (Outcome.VERIFIED_NO_HOLD, 1):
            raise Denied


def require_comparison_disclosure_clearance(request, *, run_id, expected_revision, action):
    """Check both exact endpoints for an authorized internal O25/O26 read only."""
    from ...capabilities.trade_execution.comparison.projection_queries import qualified_recipient
    from ...capabilities.trade_execution.comparison.services import qualify_projection_run

    if (connection.vendor != "postgresql" or not connection.in_atomic_block
            or connection.get_autocommit()):
        raise Denied
    with connection.cursor() as cursor:
        cursor.execute("SHOW transaction_isolation")
        if cursor.fetchone()[0] != "read committed":
            raise Denied
    # Resolve the actual recipient and invoke the dedicated rights source here
    # as well, so invoking this path directly cannot bypass recipient rights.
    run, member, grant = qualified_recipient(request, run_id, expected_revision, action)
    versions = [
        (_lock_version(member.organization_id, run.case_id, document_id, version_id), digest)
        for document_id, version_id, digest in sorted(grant.scope.sources, key=lambda row: row[1])
    ]
    current_run, current_member, current_grant = qualified_recipient(request, run_id, expected_revision, action)
    if current_run.pk != run.pk or current_member.pk != member.pk or current_grant != grant:
        raise Denied
    qualify_projection_run(current_run)
    for version, digest in versions:
        scope = _version_scope(version, current_member)
        if version.digest != digest or scope.revisions != Revisions(1, 1, 1, TECHNICAL_POLICY_REVISION):
            raise Denied
        now = timezone.now()
        decision = _evaluate_qualified(scope, authority.qualified_facts(scope, now), now)
        if (decision.outcome, decision.revision) != (Outcome.VERIFIED_NO_HOLD, 1):
            raise Denied
