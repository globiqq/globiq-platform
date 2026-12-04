"""O23: exact-link, internal deterministic comparison under current fail-closed guards."""

from hashlib import sha256
from math import isfinite
from struct import unpack
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.db.models import Max
from django.http import HttpRequest
from django.utils import timezone

from ....platform.audit.intents import Intent
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import link_authority
from ....platform.identity.membership.services import Denied
from ..cases.services import UnresolvedIntent
from ..documents.extraction_models import FieldCandidate
from ..documents.models import DocumentVersion
from ..links import services as link_services
from ..links.models import VersionScopeLink
from .models import ComparisonRun, RULE_ID, RULE_STATUS, RULE_VERSION

OPERATION = "request_demo_comparison"
PURPOSE = "demo_quantity_lot"


def evaluate_quantity(invoice, packing, *, invoice_lot, packing_lot, requested_lot):
    """Apply only the fixed demo rule; absence is NOT_RUN and unknown conversion is INCONCLUSIVE."""
    if (type(requested_lot) is not str or not requested_lot
            or invoice.value_state != "PRESENT" or packing.value_state != "PRESENT"
            or invoice_lot != requested_lot or packing_lot != requested_lot):
        return "NOT_RUN", []
    if (type(invoice.uom) is not str or not invoice.uom or type(packing.uom) is not str
            or not packing.uom or invoice.uom != packing.uom):
        return "INCONCLUSIVE", []
    left, right = invoice.normalized_value, packing.normalized_value
    if (type(left) not in (int, float) or type(right) not in (int, float)
            or type(left) is float and not isfinite(left)
            or type(right) is float and not isfinite(right)):
        return "INCONCLUSIVE", []
    if left == right:
        return "MATCHED", []
    return "POTENTIAL_DISCREPANCY", [{
        "field": "quantity", "invoice_value": left, "packing_list_value": right, "uom": invoice.uom,
    }]


def project(run: ComparisonRun):
    """Project historical outcome and derive freshness from the latest exact document versions."""
    invoice_latest = DocumentVersion.objects.filter(
        organization_id=run.organization_id, case_id=run.case_id, document_id=run.invoice_document_id,
    ).aggregate(value=Max("number"))["value"] or run.invoice_version_number
    packing_latest = DocumentVersion.objects.filter(
        organization_id=run.organization_id, case_id=run.case_id, document_id=run.packing_document_id,
    ).aggregate(value=Max("number"))["value"] or run.packing_version_number
    stale = invoice_latest > run.invoice_version_number or packing_latest > run.packing_version_number
    return {
        "representation": "DETAILED_COMPARISON",
        "comparison_id": f"cmp-syn-{run.pk}",
        "source_versions": [str(run.invoice_version_id), str(run.packing_version_id)],
        "link_confirmation_id": str(run.link_id),
        "scope": {"lot_ref": run.lot_ref},
        "comparison_outcome": run.comparison_outcome,
        "freshness": "STALE" if stale else run.freshness_at_creation,
        "current_reliance": "UNKNOWN",
        "differences": list(run.differences),
    }


def _validate(request, link_id, key, expected_link_revision, rule_id, rule_version, reconcile_only):
    if (not isinstance(request, HttpRequest) or type(link_id) is not UUID
            or type(expected_link_revision) is not str or not expected_link_revision.isdecimal()
            or int(expected_link_revision) < 1 or type(rule_id) is not str or type(rule_version) is not str
            or rule_id != RULE_ID or rule_version != RULE_VERSION or type(reconcile_only) is not bool):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Unavailable("Top-level PostgreSQL transaction required")


def _exact_version(link, *, side):
    if side == "invoice":
        document_id, version_id, digest = link.invoice_document_id, link.invoice_version_id, link.invoice_digest
    else:
        document_id, version_id, digest = link.packing_document_id, link.packing_version_id, link.packing_digest
    version = DocumentVersion.objects.filter(
        organization_id=link.organization_id, case_id=link.case_id, document_id=document_id,
        pk=version_id, digest=digest,
    ).first()
    if version is None:
        raise Denied
    return version


def _quantity_candidate(link, *, side):
    if side == "invoice":
        document_id, version_id, attempt_id = link.invoice_document_id, link.invoice_version_id, link.invoice_attempt_id
        digest = link.invoice_digest
    else:
        document_id, version_id, attempt_id = link.packing_document_id, link.packing_version_id, link.packing_attempt_id
        digest = link.packing_digest
    candidate = FieldCandidate.objects.select_related("attempt").filter(
        organization_id=link.organization_id, case_id=link.case_id, document_id=document_id,
        version_id=version_id, attempt_id=attempt_id, field_key="quantity",
    ).first()
    if candidate is None or candidate.attempt.state != "COMPLETED" or candidate.attempt.digest != digest:
        raise Denied
    return candidate


def request_comparison(request, *, link_id, key, expected_link_revision,
                       rule_id=RULE_ID, rule_version=RULE_VERSION, reconcile_only=False):
    """Commit one immutable demo comparison with the owning link's rights and O35 guard."""
    _validate(request, link_id, key, expected_link_revision, rule_id, rule_version, reconcile_only)
    candidate_link = VersionScopeLink.objects.filter(pk=link_id).first()
    if candidate_link is None:
        raise Denied
    pair = link_services.Pair(
        candidate_link.case_id, candidate_link.invoice_document_id, candidate_link.invoice_version_id,
        candidate_link.packing_document_id, candidate_link.packing_version_id,
    )
    try:
        with transaction.atomic(durable=True):
            member, coverage, grant = link_services._qualified(request, pair, "LINK_READ")
            link = link_services._lookup(member, pair, coverage).filter(pk=link_id).first()
            if link is None or str(link.revision) != expected_link_revision:
                raise Denied
            digest_words = unpack("!8I", sha256((link.invoice_digest + link.packing_digest).encode("ascii")).digest())
            intent = Intent.bind(
                key=key, actor_id=member.user_id, membership_id=member.pk, organization_id=member.organization_id,
                operation=OPERATION, purpose=PURPOSE, resource_id=link.pk, resource_revision=link.revision,
                schema_version=1,
                fields=(link.pk, link.invoice_version_id, link.packing_version_id, *digest_words, link.revision,
                        coverage[0].pk, coverage[1].pk, grant.reference, grant.validity.revision, member.revision, 1),
            )
            receipt = locked_receipt(intent)
            current_member, current_coverage, current_grant = link_services._qualified(request, pair, "LINK_READ")
            if (current_member.pk != member.pk or current_member.revision != member.revision
                    or current_coverage != coverage or current_grant != grant):
                raise Denied
            current_link = link_services._lookup(current_member, pair, current_coverage).filter(pk=link_id).first()
            if current_link is None or current_link.revision != link.revision:
                raise Denied
            if receipt is not None:
                existing = ComparisonRun.objects.filter(
                    pk=receipt.effect_id, link_id=link.pk, actor_id=member.user_id,
                    membership_id=member.pk, organization_id=member.organization_id,
                ).first()
                if existing is None:
                    raise Unavailable("Committed comparison receipt is inconsistent")
                return project(existing)
            if reconcile_only:
                raise UnresolvedIntent
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                               (f"globiq.comparison.sequence:{link.pk}",))
            invoice_version = _exact_version(link, side="invoice")
            packing_version = _exact_version(link, side="packing")
            invoice_candidate = _quantity_candidate(link, side="invoice")
            packing_candidate = _quantity_candidate(link, side="packing")
            lot_ref = link_authority.RELATION[1]
            outcome, differences = evaluate_quantity(
                invoice_candidate, packing_candidate, invoice_lot=lot_ref, packing_lot=lot_ref,
                requested_lot=lot_ref,
            )
            revision = (ComparisonRun.objects.filter(link_id=link.pk).aggregate(value=Max("revision"))["value"] or 0) + 1
            run = ComparisonRun.objects.create(
                link=link, organization_id=member.organization_id, case_id=link.case_id,
                invoice_document_id=link.invoice_document_id, invoice_version_id=link.invoice_version_id,
                invoice_version_number=invoice_version.number, invoice_digest=link.invoice_digest,
                invoice_attempt_id=link.invoice_attempt_id,
                packing_document_id=link.packing_document_id, packing_version_id=link.packing_version_id,
                packing_version_number=packing_version.number, packing_digest=link.packing_digest,
                packing_attempt_id=link.packing_attempt_id, lot_ref=lot_ref,
                rule_id=RULE_ID, rule_version=RULE_VERSION, rule_status=RULE_STATUS,
                comparison_outcome=outcome, freshness_at_creation="CURRENT", current_reliance="UNKNOWN",
                differences=differences, actor_id=member.user_id, membership_id=member.pk,
                membership_revision=member.revision, link_revision=link.revision,
                revision=revision, recorded_at=timezone.now(),
            )
            record_applied(intent, AppliedDecision(uuid4(), member.revision, 1, run.revision, run.pk))
            return project(run)
    except DatabaseError:
        raise Unavailable("Comparison transaction unavailable") from None
