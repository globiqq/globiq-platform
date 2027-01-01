"""Write, project and verify the authorization evidence of IC-EP04-072 v1.0.0.

`record_*` runs in the transaction of the effect, after the owner's audit and receipt. It takes no
fact from its caller that it can read itself, and every failure must leave that transaction, so an
effect is never kept without its evidence. Workers and services have no place here (US-070).
"""
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import wraps
import logging
from uuid import UUID, uuid4

from django.apps import apps
from django.db import connection

from ..authorization import evidence_reader_authority as readers
from ..authorization.enforcement import CHANGE, OwnerOperation
from ..authorization.registry import ACTIONS, OBLIGATIONS, Gate, audit_required
from ..identity import tenancy
from ..identity.clock import database_now
from ..identity.membership.errors import AuthorityUnavailable, Denied
from ..identity.membership.models import Invitation, MembershipStatus
from .evidence_models import AuthorizationEvidence, MembershipVersion, PolicyVersion, RightsVersion
from .models import CommittedIntent

logger = logging.getLogger(__name__)
PURPOSE = "AUTHORIZATION_EVIDENCE_VERIFICATION"
INVITE = "membership.invite"
# Exact audit intent names. The same effect table can serve different owner operations.
AUDIT_OPERATIONS = {
    "case.create": ("create_trade_case",),
    "document.upload": ("initiate_document_upload",),
    "document.version.commit": ("commit_document_version",),
    "provenance.amendment.submit": ("submit_provenance_claim",),
    "extraction.request": ("request_extraction", "request_queued_extraction"),
    "correction.propose": ("propose_field_correction",),
    "review.field.decide": ("confirm_field_review",),
    "review.link.confirm": ("confirm_version_scope_link",),
    "comparison.request": ("request_demo_comparison",),
    "comparison.recheck": ("request_explicit_recheck",),
}
# The row that is the effect of each operation with a receipt.
EFFECTS = {
    "case.create": "TradeCase", "document.upload": "UploadIntent", "document.version.commit": "DocumentVersion",
    "provenance.amendment.submit": "ProvenanceClaim", "extraction.request": "ExtractionAttempt",
    "correction.propose": "CorrectionProposal", "review.field.decide": "ReviewEvent",
    "review.link.confirm": "VersionScopeLink", "comparison.request": "ComparisonRun",
    "comparison.recheck": "ComparisonRun",
}


@dataclass(frozen=True)
class Right:
    """The owner's own qualified right, as the owner used it."""

    source: str
    reference: str
    revision: int
    effective_from: datetime
    effective_until: datetime

    @classmethod
    def signed(cls, grant):
        """A signed grant row of an owner."""
        return cls(grant._meta.db_table, str(grant.pk), grant.revision, grant.effective_at, grant.expires_at)

    @classmethod
    def fact(cls, source, reference, validity):
        """A decision of an owner's fact source, which keeps no row of its own here."""
        return cls(source, str(reference), validity.revision, validity.effective_at, validity.expires_at)


def policy_terms(action):
    """What the code enforces for one action today: the text of its policy version."""
    basis = "ADMIN_GRANT" if ACTIONS[action].gate is Gate.ADMIN_GRANT else "OPERATIONAL_ROLE"
    duty = OBLIGATIONS[action]
    return duty.operation, basis, duty.purpose.value, basis == "OPERATIONAL_ROLE"


def _window(versions, chosen, moment, order):
    """Does the chosen version cover this moment? Its end is the start of the next one, and does not count."""
    if chosen is None or not chosen.effective_from <= moment:
        return False
    following = versions.filter(**{f"{order}__gt": getattr(chosen, order)}).order_by(order).first()
    return following is None or moment < following.effective_from


def _reported(record):
    """A failure ends the owner's transaction as it is, and its operators learn of it without any content."""

    @wraps(record)
    def kept(*args, **facts):
        try:
            return record(*args, **facts)
        except Exception as error:
            logger.error("Required authorization evidence was not kept: %s", type(error).__name__)
            raise

    return kept


def _record(operation, owner_operation, right, **facts):
    action = operation.action
    if not audit_required(action, owner_operation):
        # No contract, another operation or a held one. The owner's transaction must end.
        raise AuthorityUnavailable("No owner contract requires this evidence")
    if not connection.in_atomic_block:
        raise AuthorityUnavailable("Evidence belongs to the transaction of its effect")
    actor = operation.qualify()  # After every lock of the owner and after its effect.
    moment = actor.checked_at
    policy = PolicyVersion.objects.filter(action=action).order_by("-revision").first()
    basis = operation.basis.value
    if (policy is None or moment < policy.effective_from
            or (policy.owner_operation, policy.authority_basis, policy.purpose, policy.rights_required)
            != policy_terms(action) or policy.authority_basis != basis or policy.rights_required != (right is not None)):
        raise AuthorityUnavailable("The kept policy does not match the enforced one")
    member = MembershipVersion.objects.filter(membership_id=actor.membership_id).order_by("-sequence").first()
    if member is None or moment < member.effective_from or not _same_member(member, actor, basis):
        raise AuthorityUnavailable("The kept membership does not match the current one")
    rights = None
    if right is not None:
        if type(right) is not Right or not right.effective_from <= moment < right.effective_until:
            raise Denied
        rights, _ = RightsVersion.objects.get_or_create(
            source=right.source, source_reference=right.reference, revision=right.revision, action=action,
            resource_id=facts["resource_id"],
            defaults={"organization_id": actor.organization_id, "purpose": policy.purpose,
                      "effective_from": right.effective_from, "effective_until": right.effective_until},
        )
        if (rights.organization_id, rights.purpose, rights.effective_from, rights.effective_until) != (
            actor.organization_id, policy.purpose, right.effective_from, right.effective_until,
        ):
            raise AuthorityUnavailable("The kept right does not match the current one")
    return AuthorizationEvidence.objects.create(
        user_id=actor.user_id, organization_id=actor.organization_id, membership_id=actor.membership_id,
        membership_revision=actor.membership_revision, operational_role=actor.operational_role,
        authority_basis=basis, action=action, purpose=policy.purpose, policy=policy, policy_revision=policy.revision,
        membership_version=member, rights=rights, rights_revision=None if rights is None else rights.revision,
        authorized_at=moment, recorded_at=database_now(), **facts,
    )


def _same_member(version, actor, basis):
    return (
        (version.user_id, version.organization_id, version.membership_id, version.revision, version.role)
        == (actor.user_id, actor.organization_id, actor.membership_id, actor.membership_revision,
            actor.operational_role)
        and version.status == MembershipStatus.ACTIVE and (basis != "ADMIN_GRANT" or version.admin_grant)
    )


@_reported
def record_receipt(request, action, owner_operation, receipt, right):
    """Evidence of an effect that has an audit record and a receipt. Never call it for a replay."""
    if type(receipt) is not CommittedIntent or type(right) is not Right:
        raise AuthorityUnavailable("A receipt and a right are required")
    audit = receipt.audit
    if audit.operation not in AUDIT_OPERATIONS.get(action, ()) or receipt.actor_id != audit.actor_id:
        raise AuthorityUnavailable("The receipt is not for this owner operation")
    operation = OwnerOperation(request, action, CHANGE)
    evidence = _record(
        operation, owner_operation, right, correlation_id=audit.correlation_id, audit=audit,
        resource_id=audit.resource_id, resource_revision=audit.resource_revision,
        before_revision=audit.before_revision, after_revision=audit.after_revision, effect_id=receipt.effect_id,
    )
    if (evidence.user_id, evidence.membership_id, evidence.organization_id, evidence.membership_revision) != (
        audit.actor_id, audit.membership_id, audit.organization_id, audit.membership_revision,
    ):
        raise Denied
    return evidence


@_reported
def record_membership(operation, owner_operation, event, target, *, before, after):
    """Evidence of a membership command, which has an event and no receipt.

    The effect of an invitation is the invitation. The effect of a change is the new kept version of the
    target, which the database wrote together with the change.
    """
    if operation.action == INVITE:
        effect = target.pk
    else:
        version = MembershipVersion.objects.filter(membership_id=target.pk).order_by("-sequence").first()
        if version is None or (version.revision, version.role, version.status) != (
            target.revision, target.role, target.status,
        ):
            raise AuthorityUnavailable("The change was not kept")
        effect = version.pk
    evidence = _record(
        operation, owner_operation, None, correlation_id=uuid4(), event=event, resource_id=target.pk,
        resource_revision=before, before_revision=before, after_revision=after, effect_id=effect,
    )
    if (evidence.user_id, evidence.organization_id) != (event.actor_id, event.organization_id):
        raise Denied
    return evidence


def _instant(value):
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def projection(row):
    """The approved shape. Each field is named here, so nothing else can leave."""
    return {
        "evidenceId": str(row.pk), "correlationId": str(row.correlation_id),
        "actor": {
            "kind": "HUMAN", "userId": row.user_id, "organizationId": str(row.organization_id),
            "membershipId": str(row.membership_id), "membershipRevision": row.membership_revision,
            "operationalRole": row.operational_role, "authorityBasis": row.authority_basis,
        },
        "action": row.action, "purpose": row.purpose,
        "subject": {
            "resourceId": str(row.resource_id), "resourceRevision": row.resource_revision,
            "beforeRevision": row.before_revision, "afterRevision": row.after_revision, "effectId": str(row.effect_id),
        },
        "policySnapshotId": str(row.policy_id), "policyRevision": row.policy_revision,
        "membershipSnapshotId": str(row.membership_version_id),
        "rightsEvidence": {"state": "NOT_APPLICABLE"} if row.rights_id is None else {
            "state": "QUALIFIED", "referenceId": str(row.rights_id), "revision": row.rights_revision},
        "authorizationOutcome": row.authorization_outcome, "effectOutcome": row.effect_outcome,
        "authorizedAt": _instant(row.authorized_at), "recordedAt": _instant(row.recorded_at),
    }


def _policy_covers(row):
    policy = row.policy
    return (
        audit_required(row.action, policy.owner_operation)
        and (policy.action, policy.revision, policy.authority_basis, policy.purpose, policy.rights_required)
        == (row.action, row.policy_revision, row.authority_basis, row.purpose, row.rights_id is not None)
        and _window(PolicyVersion.objects.filter(action=row.action), policy, row.authorized_at, "revision")
    )


def _membership_covers(row):
    version = row.membership_version
    return (
        (version.user_id, version.organization_id, version.membership_id, version.revision, version.role)
        == (row.user_id, row.organization_id, row.membership_id, row.membership_revision, row.operational_role)
        and version.status == MembershipStatus.ACTIVE
        and (row.authority_basis != "ADMIN_GRANT" or version.admin_grant)
        and _window(MembershipVersion.objects.filter(membership_id=row.membership_id), version,
                    row.authorized_at, "sequence")
    )


def _rights_cover(row):
    rights = row.rights
    return rights is None or (
        (rights.organization_id, rights.resource_id, rights.action, rights.purpose, rights.revision)
        == (row.organization_id, row.resource_id, row.action, row.purpose, row.rights_revision)
        and rights.effective_from <= row.authorized_at < rights.effective_until
    )


def _receipt_matches(row):
    receipts = list(CommittedIntent.objects.select_related("audit").filter(audit_id=row.audit_id)[:2])
    if len(receipts) != 1 or row.action not in EFFECTS:
        return False
    audit = receipts[0].audit
    if audit.operation not in AUDIT_OPERATIONS.get(row.action, ()):
        return False
    return (
        (audit.actor_id, audit.organization_id, audit.membership_id, audit.membership_revision, audit.correlation_id,
         audit.resource_id, audit.resource_revision, audit.before_revision, audit.after_revision, audit.decision,
         receipts[0].actor_id, receipts[0].effect_id)
        == (row.user_id, row.organization_id, row.membership_id, row.membership_revision, row.correlation_id,
            row.resource_id, row.resource_revision, row.before_revision, row.after_revision, "APPLIED",
            row.user_id, row.effect_id)
        and apps.get_model("identity", EFFECTS[row.action]).objects.filter(
            pk=row.effect_id, organization_id=row.organization_id).exists()
    )


def _event_matches(row):
    event = row.event
    if (event.organization_id, event.actor_id, event.target) != (row.organization_id, row.user_id, row.resource_id):
        return False
    if row.action == INVITE:
        return (event.action, row.effect_id) == ("INVITE", row.resource_id) and Invitation.objects.filter(
            pk=row.effect_id, organization_id=row.organization_id).exists()
    version = MembershipVersion.objects.filter(pk=row.effect_id).first()
    return version is not None and event.action == {
        "membership.role.change": "ROLE_CHANGE", "membership.suspend": "SUSPEND", "membership.remove": "REMOVE",
    }.get(row.action) and (
        version.membership_id, version.organization_id, version.revision,
        {"status": version.status, "role": version.role, "revision": version.revision},
        event.before.get("revision"),
    ) == (row.resource_id, row.organization_id, row.after_revision, event.after, row.before_revision)


def consistent(row):
    """Do the effect, the owner's record and the versions of that moment still say the same?"""
    return bool(_policy_covers(row) and _membership_covers(row) and _rights_cover(row)
                and (_receipt_matches(row) if row.audit_id is not None else _event_matches(row)))


def verify(request, *, evidence_id, reader_organization_id, purpose):
    """VERIFIED only for a reader with a current scope for this record. The answer gives nobody a right.

    A missing scope, a record of another company and a record that does not exist are one bare DENY.
    """
    if type(evidence_id) is not UUID or type(reader_organization_id) is not UUID or purpose != PURPOSE:
        raise TypeError("A verification question of IC-EP04-072 is required")
    refused = {"outcome": "DENY"}
    scope = readers.current_scope(request, evidence_id, reader_organization_id, purpose)
    if type(scope) is not readers.ReaderScope or (scope.evidence_id, scope.organization_id, scope.purpose) != (
        evidence_id, reader_organization_id, purpose,
    ):
        return refused
    with tenancy.in_transaction():
        tenancy.enter(scope.organization_id, tenancy.Basis.EVIDENCE_READER)
        row = AuthorizationEvidence.objects.select_related("policy", "membership_version", "rights", "event").filter(
            pk=evidence_id, organization_id=scope.organization_id,
        ).first()
        matches = row is not None and consistent(row)
    if row is None:
        return refused
    if not matches:
        # For its owner. The row stays as it is, and the reader learns nothing more.
        logger.error("Authorization evidence does not match its effect: %s", evidence_id)
        return {"outcome": "UNKNOWN"}
    if readers.current_scope(request, evidence_id, reader_organization_id, purpose) != scope:
        return refused
    return {"outcome": "VERIFIED", "evidenceId": str(evidence_id)}
