"""O23: exact-link, internal deterministic comparison under current fail-closed guards."""

from hashlib import sha256
import json
from math import isfinite
from struct import unpack
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.db.models import Max
from django.http import HttpRequest
from django.utils import timezone

from ....platform.audit.intents import Intent, canonical_digest
from ....platform.audit.models import CommittedIntent
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import comparison_authority as authority, comparison_projection_authority
from ....platform.authorization import link_authority, scope_review_authority
from ....platform.authorization.review_authority import PersonBinding, Validity
from ....platform.identity.membership.services import Denied
from ..cases.services import UnresolvedIntent
from ..documents.extraction_models import FieldCandidate
from ..documents.models import DocumentVersion
from ..documents.scope_review_models import ScopeReviewCoverage
from ..links import services as link_services
from ..links.models import VersionScopeLink
from .freshness import CURRENT, _assess as _assess_freshness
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
    """Project the historical outcome with O36 freshness derived for the exact persisted run.

    The caller's object is only a selector: the run is re-read under its trusted
    owning scope and revision. This grants no disclosure authority.
    """
    run, freshness = _assess_freshness(organization_id=run.organization_id, case_id=run.case_id,
                                       run_id=run.pk, expected_revision=run.revision)
    return {
        "representation": "DETAILED_COMPARISON",
        "comparison_id": f"cmp-syn-{run.pk}",
        "source_versions": [str(run.invoice_version_id), str(run.packing_version_id)],
        "link_confirmation_id": str(run.link_id),
        "scope": {"lot_ref": run.lot_ref},
        "comparison_outcome": run.comparison_outcome,
        "freshness": freshness,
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


def _s2_authorities(member, link, link_grant, profile):
    # A standalone link row does not prove a committed and audited O22 effect.
    receipts = CommittedIntent.objects.filter(effect_id=link.pk)
    if receipts.count() != 1 or not receipts.filter(
        actor_id=link.actor_id, audit__actor_id=link.actor_id, audit__membership_id=link.membership_id,
        audit__organization_id=link.organization_id, audit__operation=link_authority.OPERATION,
        audit__purpose=link_authority.PURPOSE, audit__resource_id=link.invoice_version_id,
        audit__resource_revision=1, audit__after_revision=link.revision, audit__decision="APPLIED",
    ).exists():
        raise Denied
    scope = authority.Scope(
        member.user_id, link_grant.actor.person_id, link_grant.actor.identity_revision,
        member.pk, member.revision, member.organization_id, link.pk, link.revision,
        profile.mapping_ref, profile.attestation_digest, (link.invoice_version_id, link.packing_version_id),
        (link.invoice_coverage_id, link.packing_coverage_id), PURPOSE, RULE_ID, RULE_VERSION,
    )
    grants = []
    for action, fields in ((authority.EXECUTE, frozenset()), (authority.DISCLOSE, authority.RESULT_FIELDS)):
        grant = authority.qualified_grant(scope, action)
        if (type(grant) is not authority.Grant or type(grant.reference) is not UUID
                or grant.scope != scope or grant.action != action or grant.issuer != authority.ISSUER
                or type(grant.policy_revision) is not int or grant.policy_revision != 1
                or type(grant.fields) is not frozenset or grant.fields != fields
                or type(grant.validity) is not Validity or not grant.validity.current(timezone.now())):
            raise Denied
        grants.append(grant)
    if grants[0].reference == grants[1].reference:
        raise Denied
    return tuple(grants)


def _qualified_context(request, pair, link_id, expected_link_revision, profile):
    member, coverage, grant = link_services._qualified(request, pair, "LINK_READ", profile=profile)
    link = link_services._lookup(member, pair, coverage, profile=profile).filter(pk=link_id).first()
    if link is None or str(link.revision) != expected_link_revision:
        raise Denied
    s2_grants = _s2_authorities(member, link, grant, profile) if profile is link_authority.S2 else ()
    return member, coverage, grant, link, s2_grants


def _intent_payload(membership_revision, coverage, grant, link, profile, s2_grants):
    digest_words = unpack("!8I", sha256((link.invoice_digest + link.packing_digest).encode("ascii")).digest())
    fields = (link.pk, link.invoice_version_id, link.packing_version_id, *digest_words, link.revision,
              coverage[0].pk, coverage[1].pk, grant.reference, grant.validity.revision, membership_revision, 1)
    schema_version = 1
    if s2_grants:
        schema_version = 2
        pins = (profile.mapping_ref, profile.revision, profile.mapping_digest, profile.attestation_ref,
                profile.attestation_digest, RULE_ID, RULE_VERSION,
                *(item for right in s2_grants for item in
                  (str(right.reference), right.validity.revision, right.policy_revision)))
        fields += unpack("!8I", sha256(json.dumps(pins, separators=(",", ":")).encode("ascii")).digest())
    return schema_version, fields


def qualify_finding_run(request, run_id, revision):
    """Qualify the exact committed S2 run inside the Findings transaction."""
    if connection.vendor != "postgresql" or not connection.in_atomic_block:
        raise Unavailable("Owning PostgreSQL transaction required")
    run = ComparisonRun.objects.select_related("link").filter(pk=run_id, revision=revision).first()
    if run is None:
        raise Denied
    pair = link_services.Pair(run.case_id, run.invoice_document_id, run.invoice_version_id,
                              run.packing_document_id, run.packing_version_id)
    profile = link_authority.S2
    member, coverage, grant, link, rights = _qualified_context(request, pair, run.link_id,
                                                               str(run.link_revision), profile)
    if (run.organization_id, run.membership_id, run.membership_revision, run.actor_id) != (
        member.organization_id, member.pk, member.revision, member.user_id,
    ) or (run.rule_id, run.rule_version, run.rule_status, run.lot_ref, run.invoice_version_number,
          run.packing_version_number, run.freshness_at_creation, run.current_reliance) != (
        RULE_ID, RULE_VERSION, RULE_STATUS, profile.relation[1], 1, 1, "CURRENT", "UNKNOWN",
    ):
        raise Denied
    version, fields = _intent_payload(member.revision, coverage, grant, link, profile, rights)
    receipts = list(CommittedIntent.objects.filter(effect_id=run.pk).select_related("audit")[:2])
    if len(receipts) != 1:
        raise Denied
    receipt = receipts[0]
    audit = receipt.audit
    if (receipt.actor_id, receipt.payload_digest, audit.actor_id, audit.membership_id,
        audit.membership_revision, audit.organization_id, audit.operation, audit.purpose,
        audit.resource_id, audit.resource_revision, audit.before_revision, audit.after_revision,
        audit.decision, audit.policy_revision) != (
        member.user_id, canonical_digest(version, fields), member.user_id, member.pk,
        member.revision, member.organization_id, OPERATION, PURPOSE, link.pk, link.revision,
        link.revision, run.revision, "APPLIED", 1,
    ):
        raise Denied
    invoice = _quantity_candidate(link, side="invoice")
    packing = _quantity_candidate(link, side="packing")
    outcome, differences = evaluate_quantity(invoice, packing, invoice_lot=run.lot_ref,
                                             packing_lot=run.lot_ref, requested_lot=run.lot_ref)
    if (outcome, differences) != ("POTENTIAL_DISCREPANCY", [
        {"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"},
    ]) or (run.comparison_outcome, run.differences) != (outcome, differences):
        raise Denied
    return run, member, grant.actor, receipt.pk, (invoice.pk, packing.pk)


def _projection_receipt(*, effect, actor_id, membership_id, membership_revision, operation, purpose,
                        resource_id, resource_revision, effect_revision, payload=None):
    rows = list(CommittedIntent.objects.filter(effect_id=effect.pk).select_related("audit")[:2])
    if len(rows) != 1:
        raise Denied
    receipt = rows[0]
    audit = receipt.audit
    if (receipt.actor_id, audit.actor_id, audit.membership_id, audit.membership_revision, audit.organization_id,
        audit.operation, audit.purpose, audit.resource_id, audit.resource_revision, audit.before_revision,
        audit.after_revision, audit.policy_revision, audit.decision) != (
        actor_id, actor_id, membership_id, membership_revision, effect.organization_id, operation, purpose,
        resource_id, resource_revision, resource_revision, effect_revision, 1, "APPLIED",
    ) or (payload is not None and receipt.payload_digest != payload):
        raise Denied
    return audit


def _projection_coverage(link, profile, side, definition, line):
    _, fixture, family, digest = definition
    version = _exact_version(link, side=side)
    candidate = _quantity_candidate(link, side=side)
    coverage = ScopeReviewCoverage.objects.filter(
        pk=getattr(link, f"{side}_coverage_id"), organization_id=link.organization_id, case_id=link.case_id,
        document_id=version.document_id, version_id=version.pk, attempt_id=candidate.attempt_id,
    ).first()
    if (coverage is None or (version.fixture_id, version.document.family, version.digest, version.number)
            != (fixture, family, digest, 1)
            or DocumentVersion.objects.filter(document_id=version.document_id, number__gt=version.number).exists()
            or (coverage.family, coverage.source_digest, coverage.line, coverage.attestation_ref,
                coverage.attestation_digest, coverage.mapping_digest, coverage.mapping_revision,
                coverage.evidence_digest, coverage.result_digest, coverage.attempt_revision, coverage.profile,
                coverage.actor_id, coverage.membership_id)
            != (family, digest, line, profile.attestation_ref, profile.attestation_digest, profile.mapping_digest,
                profile.revision, profile.evidence_digest, candidate.attempt.result_digest,
                candidate.attempt.revision, candidate.attempt.profile, link.actor_id, link.membership_id)
            or not coverage.effective_at <= timezone.now() < coverage.expires_at):
        raise Denied
    fields = {item.field_key: item for item in coverage.scopereviewfielddecision_set.all()}
    if (set(fields) != set(scope_review_authority.FIELDS)
            or any(item.selector != f"/fields/{key}" or item.evidence_revision != 1
                   for key, item in fields.items())
            or fields["quantity"].candidate_id != candidate.pk
            or fields["quantity"].confirmed_value != candidate.normalized_value
            or fields["uom"].confirmed_value != candidate.uom):
        raise Denied
    _projection_receipt(effect=coverage, actor_id=coverage.actor_id, membership_id=coverage.membership_id,
                        membership_revision=coverage.membership_revision, operation=scope_review_authority.OPERATION,
                        purpose=scope_review_authority.PURPOSE, resource_id=version.pk, resource_revision=1,
                        effect_revision=1)
    return coverage, candidate


def qualify_projection_run(run):
    """Check committed S2 provenance without using a recipient as the original actor."""
    if connection.vendor != "postgresql" or not connection.in_atomic_block:
        raise Unavailable("Owning PostgreSQL transaction required")
    link, profile = run.link, link_authority.S2
    if (link.mapping_ref, link.revision, link.attestation_ref, link.attestation_digest, link.issuer) != (
        profile.mapping_ref, profile.revision, profile.attestation_ref, profile.attestation_digest,
        scope_review_authority.ISSUER,
    ) or (run.organization_id, run.case_id, run.link_revision, run.rule_id, run.rule_version, run.rule_status,
          run.lot_ref, run.invoice_version_number, run.packing_version_number, run.freshness_at_creation,
          run.current_reliance) != (
        link.organization_id, link.case_id, link.revision, RULE_ID, RULE_VERSION, RULE_STATUS,
        profile.relation[1], 1, 1, "CURRENT", "UNKNOWN",
    ):
        raise Denied
    evidence = []
    for definition, line in zip(profile.endpoints, profile.relation[2:], strict=True):
        side = definition[0]
        for attr in ("document_id", "version_id", "attempt_id", "digest"):
            if getattr(run, f"{side}_{attr}") != getattr(link, f"{side}_{attr}"):
                raise Denied
        evidence.append(_projection_coverage(link, profile, side, definition, line))
    coverage, candidates = zip(*evidence, strict=True)
    original = comparison_projection_authority.original_execution(run.pk)
    if type(original) is not comparison_projection_authority.OriginalExecution:
        raise Denied
    link_read = original.link_read
    endpoints = (link.invoice_document_id, link.invoice_version_id, link.packing_document_id, link.packing_version_id)
    if (type(link_read) is not link_authority.Grant or type(link_read.actor) is not PersonBinding
            or type(link_read.reference) is not UUID or type(link_read.validity) is not Validity
            or (link_read.actor.actor_id, link_read.actor.membership_id, link_read.actor.membership_revision)
            != (run.actor_id, run.membership_id, run.membership_revision)
            or (link_read.scope, link_read.action, link_read.purpose, link_read.coverage, link_read.relation,
                link_read.mapping_ref, link_read.attestation_digest, link_read.issuer, link_read.fields,
                link_read.policy_revision, link_read.scope_revision)
            != ((run.organization_id, run.case_id, *endpoints), "LINK_READ", link_authority.PURPOSE,
                tuple(c.pk for c in coverage), profile.relation, profile.mapping_ref, profile.attestation_digest,
                scope_review_authority.ISSUER, link_authority.PROJECTION, 1, 1)
            or any((c.reviewer_person_id, c.identity_revision) != (link_read.actor.person_id, link_read.actor.identity_revision)
                   for c in coverage)):
        raise Denied
    _projection_receipt(effect=link, actor_id=link.actor_id, membership_id=link.membership_id,
                        membership_revision=coverage[0].membership_revision, operation=link_authority.OPERATION,
                        purpose=link_authority.PURPOSE, resource_id=link.invoice_version_id,
                        resource_revision=1, effect_revision=link.revision)
    original_scope = authority.Scope(
        run.actor_id, link_read.actor.person_id, link_read.actor.identity_revision, run.membership_id,
        run.membership_revision, run.organization_id, link.pk, link.revision, profile.mapping_ref,
        profile.attestation_digest, (run.invoice_version_id, run.packing_version_id),
        tuple(c.pk for c in coverage), PURPOSE, RULE_ID, RULE_VERSION,
    )
    rights = (original.execute, original.disclose)
    for right, action, fields in zip(rights, (authority.EXECUTE, authority.DISCLOSE),
                                     (frozenset(), authority.RESULT_FIELDS), strict=True):
        if (type(right) is not authority.Grant or type(right.reference) is not UUID or right.scope != original_scope
                or (right.action, right.fields, right.issuer, right.policy_revision)
                != (action, fields, authority.ISSUER, 1) or type(right.validity) is not Validity
                or not right.validity.current(run.recorded_at)):
            raise Denied
    if rights[0].reference == rights[1].reference or not link_read.validity.current(run.recorded_at):
        raise Denied
    schema, fields = _intent_payload(run.membership_revision, coverage, link_read, link, profile, rights)
    _projection_receipt(effect=run, actor_id=run.actor_id, membership_id=run.membership_id,
                        membership_revision=run.membership_revision, operation=OPERATION, purpose=PURPOSE,
                        resource_id=link.pk, resource_revision=link.revision, effect_revision=run.revision,
                        payload=canonical_digest(schema, fields))
    qualified_result = ("POTENTIAL_DISCREPANCY", [
        {"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"},
    ])
    if ((run.comparison_outcome, run.differences) != qualified_result
            or evaluate_quantity(*candidates, invoice_lot=run.lot_ref, packing_lot=run.lot_ref,
                                 requested_lot=run.lot_ref) != qualified_result):
        raise Denied
    # Exact-current scope only: the shared O36 lineage predicate prevents a false CURRENT.
    try:
        _, freshness = _assess_freshness(organization_id=run.organization_id, case_id=run.case_id,
                                         run_id=run.pk, expected_revision=run.revision)
    except Unavailable:
        raise Denied from None
    if freshness != CURRENT:
        raise Denied


def request_comparison(request, *, link_id, key, expected_link_revision,
                       rule_id=RULE_ID, rule_version=RULE_VERSION, reconcile_only=False,
                       mapping_ref=link_authority.MAPPING):
    """Commit one immutable demo comparison with the owning link's rights and O35 guard."""
    _validate(request, link_id, key, expected_link_revision, rule_id, rule_version, reconcile_only)
    profile = link_authority.profile_for(mapping_ref)
    if profile is None:
        raise Denied
    candidate_link = VersionScopeLink.objects.filter(pk=link_id).first()
    if candidate_link is None:
        raise Denied
    pair = link_services.Pair(
        candidate_link.case_id, candidate_link.invoice_document_id, candidate_link.invoice_version_id,
        candidate_link.packing_document_id, candidate_link.packing_version_id,
    )
    try:
        with transaction.atomic(durable=True):
            member, coverage, grant, link, s2_grants = _qualified_context(
                request, pair, link_id, expected_link_revision, profile,
            )

            def requalify():
                current_member, current_coverage, current_grant, current_link, current_s2 = _qualified_context(
                    request, pair, link_id, expected_link_revision, profile,
                )
                if (current_member.pk != member.pk or current_member.revision != member.revision
                        or current_coverage != coverage or current_grant != grant
                        or current_link.pk != link.pk or current_s2 != s2_grants):
                    raise Denied

            def disclose(run):
                if s2_grants:
                    requalify()
                result = project(run)
                if s2_grants and result.keys() != s2_grants[1].fields:
                    raise Denied
                return result

            schema_version, fields = _intent_payload(member.revision, coverage, grant, link, profile, s2_grants)
            intent = Intent.bind(
                key=key, actor_id=member.user_id, membership_id=member.pk, organization_id=member.organization_id,
                operation=OPERATION, purpose=PURPOSE, resource_id=link.pk, resource_revision=link.revision,
                schema_version=schema_version, fields=fields,
            )
            receipt = locked_receipt(intent)
            requalify()
            if receipt is not None:
                existing = ComparisonRun.objects.filter(
                    pk=receipt.effect_id, link_id=link.pk, actor_id=member.user_id,
                    membership_id=member.pk, organization_id=member.organization_id,
                ).first()
                if existing is None:
                    raise Unavailable("Committed comparison receipt is inconsistent")
                return disclose(existing)
            if reconcile_only:
                raise UnresolvedIntent
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                               (f"globiq.comparison.sequence:{link.pk}",))
            if s2_grants:
                requalify()
            invoice_version = _exact_version(link, side="invoice")
            packing_version = _exact_version(link, side="packing")
            invoice_candidate = _quantity_candidate(link, side="invoice")
            packing_candidate = _quantity_candidate(link, side="packing")
            lot_ref = profile.relation[1]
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
            return disclose(run)
    except DatabaseError:
        raise Unavailable("Comparison transaction unavailable") from None
