"""Internal exact-version provenance operations for qualified synthetic fixtures."""

from contextlib import contextmanager
from dataclasses import dataclass
from struct import unpack
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ....platform.audit.intents import Intent, IntentConflict, positive_revision
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import case_authority, document_read_authority, provenance_authority as rights
from ....platform.identity.membership.models import Membership
from ....platform.identity.membership.services import Denied, actor_now
from ..cases.services import UnresolvedIntent, locked_member
from . import storage_lifecycle
from .provenance_models import ProvenanceClaim
from .staging import CustodyUnavailable, verify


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
def _scope(request, case_id, document_id, version_id):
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
            member = locked_member(request, rights.ROLES)
            version = rights.exact_version(organization_id=member.organization_id, case_id=case_id,
                                           document_id=document_id, version_id=version_id)
            yield member, version
    except DatabaseError:
        raise Unavailable("Provenance transaction could not be verified") from None


def _qualify(request, member, version, action, now):
    actor_now(request, member.user_id)
    if version.case_id not in case_authority.read_grants(member, now, case_id=version.case_id):
        raise Denied
    return rights.qualified(member, version, action, now)


def _qualify_observation(request, member, version):
    now = timezone.now()
    metadata = _qualify(request, member, version, rights.METADATA, now)
    if not document_read_authority.enabled():
        raise Denied
    source = document_read_authority.qualified(member, version, now)
    return metadata.pk, source.pk


def metadata(request, *, case_id, document_id, version_id):
    """Return a current, rights-filtered observation without handing off source bytes."""
    with _scope(request, case_id, document_id, version_id) as (member, version):
        decisions = _qualify_observation(request, member, version)
        # This read owns the same user/org lock boundary as M3-03. Reuse its
        # byte verifier, keeping bytes inside custody and avoiding a nested UoW.
        try:
            if storage_lifecycle.is_managed(version.intent):
                storage_lifecycle.read_committed(version)
            else:
                verify(version.fixture_id, version.document.family)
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


def submit(request, *, case_id, document_id, version_id, preparer_membership_id, expected_revision, key,
           reconcile_only=False):
    """Append a claim about a known in-platform preparer. Success carries no protected metadata."""
    if type(preparer_membership_id) is not UUID or not positive_revision(expected_revision):
        raise Denied
    with _scope(request, case_id, document_id, version_id) as (member, version):
        grant = _qualify(request, member, version, rights.SUBMIT, timezone.now())
        preparer = Membership.objects.filter(pk=preparer_membership_id, organization_id=member.organization_id).first()
        if preparer is None:
            raise Denied

        intent = Intent.bind(
            key=key, actor_id=member.user_id, membership_id=member.pk, organization_id=member.organization_id,
            operation="submit_provenance_claim", purpose=rights.PURPOSE, resource_id=version.pk,
            resource_revision=expected_revision, schema_version=1,
            fields=(case_id, document_id, preparer.pk, preparer.user_id, *unpack("!8I", bytes.fromhex(version.digest))),
        )
        receipt = locked_receipt(intent)
        claims = ProvenanceClaim.objects.filter(
            organization_id=member.organization_id, case_id=case_id, document_id=document_id, version_id=version.pk,
        )
        if _qualify(request, member, version, rights.SUBMIT, timezone.now()).pk != grant.pk:
            raise Denied
        if receipt is not None:
            if not claims.filter(
                pk=receipt.effect_id, claimant_actor_id=member.user_id, claimant_membership_id=member.pk,
                preparer_actor_id=preparer.user_id, preparer_membership_id=preparer.pk,
                revision=expected_revision + 1, state=ProvenanceClaim.PENDING,
            ).exists():
                raise Unavailable("Committed provenance claim is inconsistent")
            return
        if reconcile_only:
            raise UnresolvedIntent
        if _history(version).claim_revision != expected_revision:
            raise IntentConflict("Stale provenance revision")
        if claims.filter(claimant_actor_id=member.user_id, preparer_actor_id=preparer.user_id).exists():
            raise IntentConflict("Provenance assertion already submitted")
        now = timezone.now()
        if _qualify(request, member, version, rights.SUBMIT, now).pk != grant.pk:
            raise Denied
        claim = claims.create(
            organization_id=member.organization_id, case_id=case_id, document_id=document_id, version_id=version.pk,
            claimant_actor_id=member.user_id, claimant_membership_id=member.pk,
            preparer_actor_id=preparer.user_id, preparer_membership_id=preparer.pk,
            evidence_grant=grant, revision=expected_revision + 1, recorded_at=now,
        )
        record_applied(intent, AppliedDecision(uuid4(), member.revision, grant.revision, claim.revision, claim.pk))
