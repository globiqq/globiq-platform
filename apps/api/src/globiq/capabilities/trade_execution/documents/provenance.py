"""Internal exact-version provenance operations for qualified synthetic fixtures."""

from contextlib import contextmanager
from dataclasses import dataclass
from struct import unpack
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from ....platform.identity.membership.errors import AuthorityUnavailable, private_lookup
from ....platform.audit.intents import Intent, IntentConflict, canonical_digest, positive_revision
from ....platform.audit.models import CommittedIntent
from ....platform.audit.evidence import Right, record_receipt
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import case_authority, document_read_authority, provenance_authority as rights
from ....platform.authorization.enforcement import LINKED_CHANGE, InternalOperation
from ....platform.identity.membership.models import Membership
from ....platform.identity.membership.services import Denied, actor_now
from ..cases.services import UnresolvedIntent, locked_member
from . import storage_lifecycle
from .provenance_models import ProvenanceClaim, ProvenanceGrant
from .staging import CustodyUnavailable, verify


CLAIM_OPERATION = "submit_provenance_claim"
CLAIM_SCHEMA = 1


@dataclass(frozen=True)
class _MakerHistory:
    observed_actor_id: int
    observed_membership_id: UUID
    claim_revision: int
    # No qualified Maker Set is issued by this registry. Observed uploader
    # attribution and pending claims are facts for a future assessment.
    qualified_maker_set_revision: None = None


def _history(version):
    latest = ProvenanceClaim.objects.filter(
        organization_id=version.organization_id, case_id=version.case_id,
        document_id=version.document_id, version_id=version.pk,
    ).order_by("-revision").values_list("revision", flat=True).first()
    return _MakerHistory(version.maker_actor_id, version.maker_membership_id, latest or 1)


@contextmanager
def _scope(request, case_id, document_id, version_id, action, paths=()):
    if (not rights.enabled() or not isinstance(request, HttpRequest)
            or any(type(ref) is not UUID for ref in (case_id, document_id, version_id))):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Unavailable("Top-level PostgreSQL transaction required")
    try:
        with transaction.atomic(durable=True):
            with connection.cursor() as cursor:
                cursor.execute("SHOW transaction_isolation")
                if cursor.fetchone()[0] != "read committed":
                    raise Unavailable("Read committed provenance transaction required")
            member = locked_member(request, rights.ROLES, action, paths)
            with private_lookup():
                version = rights.exact_version(organization_id=member.organization_id, case_id=case_id,
                                               document_id=document_id, version_id=version_id)
            yield member, version
    except AuthorityUnavailable:
        raise
    except DatabaseError:
        raise Unavailable("Provenance transaction could not be verified") from None


def _qualify(request, member, version, action, now):
    actor_now(request, member.user_id)
    if version.case_id not in case_authority.read_grants(member, now, case_id=version.case_id):
        raise Denied
    return rights.qualified(member, version, action, now)


def _verify_source(version):
    """Read and check the exact immutable bytes inside custody. Nothing is handed to the caller."""
    if storage_lifecycle.is_managed(version.intent):
        storage_lifecycle.read_committed(version)
    else:
        verify(version.fixture_id, version.document.family)


def claim_fields(case_id, document_id, preparer_membership_id, preparer_actor_id, digest):
    """The canonical O31 command payload, shared by submission and later receipt qualification."""
    return (case_id, document_id, preparer_membership_id, preparer_actor_id,
            *unpack("!8I", bytes.fromhex(digest)))


def _committed_receipt(version, claim):
    """The one committed command receipt whose attribution and payload match the claim."""
    receipts = list(CommittedIntent.objects.select_related("audit").filter(effect_id=claim.pk)[:2])
    if len(receipts) != 1:
        raise Unavailable("Committed provenance claim is inconsistent")
    receipt = receipts[0]
    audit = receipt.audit
    if ((receipt.actor_id, audit.actor_id, audit.membership_id, audit.organization_id, audit.operation,
         audit.purpose, audit.resource_id, audit.resource_revision, audit.before_revision, audit.after_revision,
         audit.decision, audit.policy_revision) != (
            claim.claimant_actor_id, claim.claimant_actor_id, claim.claimant_membership_id, version.organization_id,
            CLAIM_OPERATION, rights.PURPOSE, version.pk, claim.revision - 1, claim.revision - 1, claim.revision,
            "APPLIED", claim.evidence_grant.revision,
        )
            or not positive_revision(audit.membership_revision)
            # Revisions only advance, so a receipt cannot name one not yet reached.
            or not Membership.objects.filter(
                pk=claim.claimant_membership_id, revision__gte=audit.membership_revision,
            ).exists()
            or receipt.payload_digest != canonical_digest(CLAIM_SCHEMA, claim_fields(
                version.case_id, version.document_id, claim.preparer_membership_id, claim.preparer_actor_id,
                version.digest,
            ))):
        raise Unavailable("Committed provenance claim is inconsistent")
    return receipt


def _qualify_grant(version, claim):
    """The claim's own evidence grant, as it stood when the claim was recorded."""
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


def _qualify_recording_time(claim, audit):
    """Submission writes the audit after its claim and succeeds only if the same grant is then still current."""
    if not claim.recorded_at <= audit.recorded_at < claim.evidence_grant.expires_at:
        raise Unavailable("Provenance claim timing is inconsistent")


def qualified_claim(version, claim):
    """Qualify one stored claim as it was committed and return its receipt.

    Shared by submission reconciliation and the derived signal. It does not
    require the historical grant to be current today, confers no authority and
    says nothing about whether the claim is true. Membership status and role at
    recording time are not stored, so they are not established here. The caller
    holds the organization lock.
    """
    if ((claim.organization_id, claim.case_id, claim.document_id, claim.version_id, claim.state) != (
            version.organization_id, version.case_id, version.document_id, version.pk, ProvenanceClaim.PENDING,
    ) or not all(Membership.objects.filter(
        pk=membership_id, user_id=actor_id, organization_id=version.organization_id,
    ).exists() for actor_id, membership_id in (
        (claim.claimant_actor_id, claim.claimant_membership_id),
        (claim.preparer_actor_id, claim.preparer_membership_id),
    ))):
        raise Unavailable("Committed provenance claim is inconsistent")
    receipt = _committed_receipt(version, claim)
    _qualify_grant(version, claim)
    _qualify_recording_time(claim, receipt.audit)
    return receipt


def _qualify_observation(request, member, version):
    now = timezone.now()
    metadata = _qualify(request, member, version, rights.METADATA, now)
    if not document_read_authority.enabled():
        raise Denied
    source = document_read_authority.qualified(member, version, now)
    return metadata.pk, source.pk


def metadata(request, *, case_id, document_id, version_id):
    """Return a current, rights-filtered observation without handing off source bytes."""
    with _scope(request, case_id, document_id, version_id,
                InternalOperation.VERSION_METADATA) as (member, version):
        with private_lookup():
            decisions = _qualify_observation(request, member, version)
        # This read owns the same user/org lock boundary as M3-03. Reuse its
        # byte verifier, keeping bytes inside custody and avoiding a nested UoW.
        try:
            _verify_source(version)
        except CustodyUnavailable:
            availability = "UNAVAILABLE"
        else:
            availability = "AVAILABLE"
        observed_at = timezone.now()
        history = _history(version)
        if _qualify_observation(request, member, version) != decisions:
            raise Denied
        return {
            "version_id": str(version.pk),
            "document_id": str(version.document_id),
            "provenance_revision": history.claim_revision,
            "evidence_availability": availability,
            "observed_at": observed_at.isoformat(),
        }


def _requalify_submission(request, member, version, grant, preparer):
    """Repeat the whole submission authority decision at the actual current time."""
    current = Membership.objects.filter(
        pk=member.pk, user_id=member.user_id, organization_id=member.organization_id, status="ACTIVE",
        role=member.role, revision=member.revision,
    ).first()
    if current is None or _qualify(request, current, version, rights.SUBMIT, timezone.now()).pk != grant.pk:
        raise Denied
    exact = rights.exact_version(organization_id=member.organization_id, case_id=version.case_id,
                                 document_id=version.document_id, version_id=version.pk)
    if exact.digest != version.digest or not Membership.objects.filter(
        pk=preparer.pk, user_id=preparer.user_id, organization_id=member.organization_id,
    ).exists():
        raise Denied


def submit(request, *, case_id, document_id, version_id, preparer_membership_id, expected_revision, key,
           reconcile_only=False):
    """Append a claim about a known in-platform preparer. Success carries no protected metadata.

    The organization lock taken by `_scope` serializes this command with grant
    provisioning and with every command that reads claim history under the same
    organization, user-then-organization-then-intent order. Expiry still
    advances while waiting, so authority is decided again after each step that
    can block and once more after the mandatory audit and receipt are written.
    A denial or unavailability here never means an earlier claim did not commit.
    """
    if type(preparer_membership_id) is not UUID or not positive_revision(expected_revision):
        raise Denied
    with _scope(request, case_id, document_id, version_id,
                "provenance.amendment.submit", LINKED_CHANGE) as (member, version):
        with private_lookup():
            grant = _qualify(request, member, version, rights.SUBMIT, timezone.now())
            preparer = Membership.objects.filter(
                pk=preparer_membership_id, organization_id=member.organization_id).first()
        if preparer is None:
            raise Denied

        intent = Intent.bind(
            key=key, actor_id=member.user_id, membership_id=member.pk, organization_id=member.organization_id,
            operation=CLAIM_OPERATION, purpose=rights.PURPOSE, resource_id=version.pk,
            resource_revision=expected_revision, schema_version=CLAIM_SCHEMA,
            fields=claim_fields(case_id, document_id, preparer.pk, preparer.user_id, version.digest),
        )
        # Submission and replay both require the exact source to be readable and intact.
        try:
            _verify_source(version)
        except CustodyUnavailable:
            raise Unavailable("Exact source evidence is unavailable") from None
        _requalify_submission(request, member, version, grant, preparer)
        receipt = locked_receipt(intent)
        _requalify_submission(request, member, version, grant, preparer)
        claims = ProvenanceClaim.objects.filter(
            organization_id=member.organization_id, case_id=case_id, document_id=document_id, version_id=version.pk,
        )
        if receipt is not None:
            claim = claims.filter(
                pk=receipt.effect_id, claimant_actor_id=member.user_id, claimant_membership_id=member.pk,
                preparer_actor_id=preparer.user_id, preparer_membership_id=preparer.pk,
                revision=expected_revision + 1, state=ProvenanceClaim.PENDING,
            ).first()
            if claim is None or qualified_claim(version, claim).pk != receipt.pk:
                raise Unavailable("Committed provenance claim is inconsistent")
            return
        if reconcile_only:
            raise UnresolvedIntent
        if _history(version).claim_revision != expected_revision:
            raise IntentConflict("Stale provenance revision")
        if claims.filter(claimant_actor_id=member.user_id, preparer_actor_id=preparer.user_id).exists():
            raise IntentConflict("Provenance assertion already submitted")
        _requalify_submission(request, member, version, grant, preparer)
        claim = claims.create(
            organization_id=member.organization_id, case_id=case_id, document_id=document_id, version_id=version.pk,
            claimant_actor_id=member.user_id, claimant_membership_id=member.pk,
            preparer_actor_id=preparer.user_id, preparer_membership_id=preparer.pk,
            evidence_grant=grant, revision=expected_revision + 1, recorded_at=timezone.now(),
        )
        applied = record_applied(
            intent, AppliedDecision(uuid4(), member.revision, grant.revision, claim.revision, claim.pk))
        record_receipt(request, "provenance.amendment.submit", "O31", applied, Right.signed(grant))
        # A raise here rolls back the claim, its audit and its receipt together.
        _requalify_submission(request, member, version, grant, preparer)
