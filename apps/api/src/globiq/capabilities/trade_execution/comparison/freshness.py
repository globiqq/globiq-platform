"""O36 AssessComparisonFreshness: internal derivation only (BE-M08, seam S16).

Current freshness is derived from the exact committed version histories of both
comparison endpoints. It never rewrites the historical outcome, evidence,
freshness-at-creation or reliance, never re-runs or re-checks a comparison, and
grants no authority: every caller keeps its own read-time access, rights, hold
and audit checks. Unknown or unqualified lineage is Unavailable, never CURRENT.
"""

from uuid import UUID

from django.db import connection

from ....platform.audit.intents import IntentConflict, canonical_digest, positive_revision
from ....platform.audit.models import CommittedIntent
from ....platform.audit.services import Unavailable
from ....platform.authorization import document_authority
from ....platform.identity.membership.services import Denied, locked_org
from ..documents.models import Document, DocumentVersion, Family
from ..documents.services import COMMIT_OPERATION, commit_fields
from ..documents.staging import intake_fixture, lineage_qualified
from .models import ComparisonRun

CURRENT, STALE = "CURRENT", "STALE"
_SIDES = (("invoice", Family.INVOICE), ("packing", Family.PACKING))


def _unknown():
    return Unavailable("Comparison dependency lineage unavailable")


def _committed(version, document, predecessor_id):
    """Qualify one immutable committed version from its own historical evidence.

    Historical attribution is checked against the stored commit facts only; the
    original maker need not hold current operational authority.
    """
    fixture = intake_fixture(version.fixture_id)
    intent = version.intent
    if (fixture is None or not lineage_qualified(predecessor_id, version.fixture_id)
            or (version.organization_id, version.case_id, version.document_id)
            != (document.organization_id, document.case_id, document.pk)
            or (fixture.family, fixture.number, fixture.digest, fixture.byte_count)
            != (document.family, version.number, version.digest, version.byte_count)):
        raise _unknown()
    target = (None, document.pk) if version.number == 1 else (document.pk, intent.new_document_id)
    if ((intent.version_id, intent.organization_id, intent.case_id, intent.family, intent.fixture_id,
         intent.digest, intent.byte_count, intent.expected_version, intent.actor_id, intent.membership_id)
            != (version.pk, version.organization_id, version.case_id, document.family, version.fixture_id,
                version.digest, version.byte_count, version.number - 1, version.maker_actor_id,
                version.maker_membership_id)
            or (intent.document_id, intent.new_document_id) != target):
        raise _unknown()
    receipts = list(CommittedIntent.objects.filter(effect_id=version.pk).select_related("audit")[:2])
    if len(receipts) != 1:
        raise _unknown()
    receipt, audit = receipts[0], receipts[0].audit
    payload = canonical_digest(1, commit_fields(version.case_id, intent.pk, intent.document_id,
                                                version.number, version.digest))
    if ((receipt.actor_id, receipt.effect_id, receipt.payload_digest, audit.actor_id, audit.membership_id,
         audit.membership_revision, audit.organization_id, audit.operation, audit.purpose, audit.resource_id,
         audit.resource_revision, audit.before_revision, audit.after_revision, audit.policy_revision,
         audit.decision)
            != (version.maker_actor_id, version.pk, payload, version.maker_actor_id, version.maker_membership_id,
                intent.membership_revision, version.organization_id, COMMIT_OPERATION, document_authority.PURPOSE,
                version.pk, version.number, version.number, version.number, version.commit_revision, "APPLIED")):
        raise _unknown()


def _endpoint(run, side, family):
    """Return True when a qualified successor exists; raise on any unknown dependency."""
    document_id = getattr(run, f"{side}_document_id")
    version_id = getattr(run, f"{side}_version_id")
    number = getattr(run, f"{side}_version_number")
    digest = getattr(run, f"{side}_digest")
    document = Document.objects.filter(pk=document_id).first()
    if document is None or (document.organization_id, document.case_id, document.family) != (
        run.organization_id, run.case_id, family,
    ):
        raise _unknown()
    history = list(DocumentVersion.objects.select_related("intent").filter(document_id=document_id)
                   .order_by("number"))
    if [version.number for version in history] != list(range(1, len(history) + 1)):
        raise _unknown()
    if not 1 <= number <= len(history) or (history[number - 1].pk, history[number - 1].digest) != (
        version_id, digest,
    ):
        raise _unknown()
    predecessor_id = None
    for version in history:
        _committed(version, document, predecessor_id)
        predecessor_id = version.fixture_id
    return len(history) > number


def _assess(*, organization_id, case_id, run_id, expected_revision):
    if (type(organization_id) is not UUID or type(case_id) is not UUID or type(run_id) is not UUID
            or not positive_revision(expected_revision)):
        raise Denied
    if connection.vendor != "postgresql" or not connection.in_atomic_block or connection.get_autocommit():
        raise Unavailable("Owning PostgreSQL transaction required")
    # Same organization serialization as O12/O13 version allocation and O22/O23,
    # so a successor is observed fully committed with its receipt, or not at all.
    # Callers already holding this lock re-enter it; no new lock domain is added.
    locked_org(organization_id)
    run = ComparisonRun.objects.select_related("link").filter(
        pk=run_id, organization_id=organization_id, case_id=case_id,
    ).first()
    if run is None:
        raise Denied
    if run.revision != expected_revision:
        raise IntentConflict("Stale comparison revision")
    link = run.link
    if ((link.organization_id, link.case_id, link.revision) != (run.organization_id, run.case_id, run.link_revision)
            or any(getattr(link, f"{side}_{attr}") != getattr(run, f"{side}_{attr}")
                   for side, _ in _SIDES for attr in ("document_id", "version_id", "digest", "attempt_id"))
            or (run.freshness_at_creation, run.current_reliance) != (CURRENT, "UNKNOWN")):
        raise _unknown()
    # Evaluate both endpoints completely so an unknown side is never masked by a stale one.
    superseded = [_endpoint(run, side, family) for side, family in _SIDES]
    return run, STALE if any(superseded) else CURRENT


def assess_freshness(*, organization_id, case_id, run_id, expected_revision):
    """Return CURRENT or STALE for the exact persisted run under its trusted owning scope."""
    return _assess(organization_id=organization_id, case_id=case_id, run_id=run_id,
                   expected_revision=expected_revision)[1]
