"""O24 RequestExplicitRecheck: one explicit, independently authorized recheck.

An approved successor version never re-runs a comparison by itself. This
command is the only way a comparison is created for the successor pair, and it
always creates a distinct new immutable run: the historical comparison is never
rewritten, re-dated, re-run or reinterpreted, and its derived freshness stays
STALE.

The requester may be an actual Contributor or an actual Reviewer. Historical
scope review and link confirmation were performed by an independent Reviewer,
and that attribution is proved here from committed rows, receipts and retained
issuer records, so no historical actor has to keep current operational rights
and no identity is ever impersonated.
"""

from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.db.models import Max
from django.http import HttpRequest
from django.utils import timezone

from ....platform.audit.intents import Intent
from ....platform.audit.models import CommittedIntent
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import case_authority, link_authority
from ....platform.authorization import recheck_authority as authority, scope_review_authority
from ....platform.authorization.review_authority import Validity
from ....platform.decision_qualification import services as reliance
from ....platform.identity.membership.services import Denied
from ....platform.identity.services import resolve, session_digest
from ..cases.services import UnresolvedIntent, locked_member
from ..documents.scope_review_models import ScopeReviewCoverage
from ..links.models import VersionScopeLink
from . import services as comparison
from .freshness import CURRENT, _assess as _assess_freshness
from .models import ComparisonRun, RULE_ID, RULE_STATUS, RULE_VERSION

OPERATION = "request_explicit_recheck"
PURPOSE = "demo_explicit_recheck"
DISCLOSURE_OPERATION = "disclose_explicit_recheck_result"
PROFILE = link_authority.M402_RECHECK
PRIOR = link_authority.M402_ORIGINAL


def _validate(request, link_id, key, expected_link_revision, prior_run_id, rule_id, rule_version,
              reconcile_only):
    if (not isinstance(request, HttpRequest) or type(link_id) is not UUID
            or type(prior_run_id) is not UUID or link_id == prior_run_id
            or type(expected_link_revision) is not str or not expected_link_revision.isdecimal()
            or int(expected_link_revision) < 1 or type(rule_id) is not str or type(rule_version) is not str
            or rule_id != RULE_ID or rule_version != RULE_VERSION or type(reconcile_only) is not bool):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Unavailable("Top-level PostgreSQL transaction required")


def _committed_coverage(link, profile):
    """Verify the committed coverage rows of both exact successor endpoints.

    The successor invoice version carries its own independent review: the
    predecessor's coverage is never inherited, converted or reinterpreted, and
    the shared packing coverage qualifies only because it is bound to this same
    package's attestation, mapping, evidence digests and mapping revision.
    """
    rows = []
    for definition, line in zip(profile.endpoints, profile.relation[2:], strict=True):
        side = definition[0]
        _, fixture, family, digest = definition
        coverage = ScopeReviewCoverage.objects.filter(
            pk=getattr(link, f"{side}_coverage_id"), organization_id=link.organization_id,
            case_id=link.case_id, document_id=getattr(link, f"{side}_document_id"),
            version_id=getattr(link, f"{side}_version_id"),
            attempt_id=getattr(link, f"{side}_attempt_id"),
        ).first()
        if (coverage is None
                or (coverage.family, coverage.source_digest, coverage.line, coverage.attestation_ref,
                    coverage.attestation_digest, coverage.mapping_digest, coverage.mapping_revision,
                    coverage.evidence_digest)
                != (family, digest, line, profile.attestation_ref, profile.attestation_digest,
                    profile.mapping_digest, profile.revision, profile.evidence_digest)
                or not coverage.effective_at <= timezone.now() < coverage.expires_at):
            raise Denied
        decisions = {item.field_key: item for item in coverage.scopereviewfielddecision_set.all()}
        if (set(decisions) != set(scope_review_authority.FIELDS)
                or any(item.selector != f"/fields/{field}" or item.evidence_revision != 1
                       for field, item in decisions.items())):
            raise Denied
        if not CommittedIntent.objects.filter(
            effect_id=coverage.pk, actor_id=coverage.actor_id,
            audit__operation=scope_review_authority.OPERATION, audit__purpose=scope_review_authority.PURPOSE,
            audit__organization_id=link.organization_id, audit__membership_id=coverage.membership_id,
            audit__resource_id=coverage.version_id, audit__decision="APPLIED",
        ).exists():
            raise Denied
        rows.append(coverage)
    return tuple(rows)


def _checked_grant(scope, action, fields, *, optional=False):
    """Qualify one independent O24 grant for this exact scope at the boundary."""
    grant = authority.qualified_grant(scope, action)
    if grant is None and optional:
        return None
    if (type(grant) is not authority.Grant or type(grant.reference) is not UUID
            or grant.scope != scope or grant.action != action or grant.issuer != authority.ISSUER
            or type(grant.policy_revision) is not int or grant.policy_revision != 1
            or type(grant.fields) is not frozenset or grant.fields != fields
            or type(grant.validity) is not Validity or not grant.validity.current(timezone.now())):
        raise Denied
    return grant


def qualified_requester(request, link_id, expected_link_revision, prior_run_id, action):
    """Resolve the locked requester, the exact successor link and one O24 grant.

    Every input is a selector. The requester's role is a qualification fact of
    the grant, never a substitute for one, and the dedicated hold-clearance
    boundary calls this same function so a direct invocation cannot bypass
    execution rights.
    """
    if (not isinstance(request, HttpRequest) or not hasattr(request, "session")
            or not hasattr(request, "user") or not connection.in_atomic_block
            or type(action) is not str or action not in (authority.EXECUTE, authority.DISCLOSE)
            or type(link_id) is not UUID or type(prior_run_id) is not UUID
            or type(expected_link_revision) is not str or not expected_link_revision.isdecimal()):
        raise Denied
    profile = PROFILE
    member = locked_member(request, authority.ROLES)
    current = resolve(request)
    if current is None:
        raise Denied
    actor = current[1]
    session_ref = session_digest(request)
    if (actor.user_id != member.user_id or actor.person_evidence != "QUALIFIED"
            or type(actor.person_id) is not UUID or type(session_ref) is not str):
        raise Denied
    link = VersionScopeLink.objects.filter(
        pk=link_id, organization_id=member.organization_id, mapping_ref=profile.mapping_ref,
        revision=profile.revision, attestation_ref=profile.attestation_ref,
        attestation_digest=profile.attestation_digest, issuer=scope_review_authority.ISSUER,
    ).first()
    if link is None or str(link.revision) != expected_link_revision:
        raise Denied
    # A standalone successor link row does not prove a committed and audited O22.
    comparison._committed_link_effect(link)
    # The requester must hold current read authority for this exact case.
    if link.case_id not in case_authority.read_grants(member, timezone.now(), case_id=link.case_id):
        raise Denied
    prior = ComparisonRun.objects.select_related("link").filter(
        pk=prior_run_id, organization_id=member.organization_id, case_id=link.case_id,
        link__mapping_ref=PRIOR.mapping_ref, link__revision=PRIOR.revision,
    ).first()
    if prior is None or prior.link_id == link.pk:
        raise Denied
    # Exact successor lineage: the successor pair must continue the very same
    # invoice document and keep the very same packing version as the prior run.
    if ((prior.invoice_document_id, prior.packing_document_id, prior.packing_version_id)
            != (link.invoice_document_id, link.packing_document_id, link.packing_version_id)):
        raise Denied
    coverage = _committed_coverage(link, profile)
    scope = authority.Scope(
        actor.user_id, actor.person_id, session_ref, member.pk, member.revision, member.role,
        member.organization_id, link.case_id, link.pk, link.revision, profile.pair_ref, PRIOR.pair_ref,
        prior.pk, prior.revision, profile.mapping_ref, profile.attestation_digest,
        (link.invoice_version_id, link.packing_version_id), profile.version_numbers,
        tuple(item.pk for item in coverage), authority.PURPOSE, RULE_ID, RULE_VERSION,
    )
    return member, _checked_grant(scope, action, frozenset() if action == authority.EXECUTE
                                  else authority.RESULT_FIELDS), link, profile


def _authorities(request, link_id, expected_link_revision, prior_run_id):
    """Resolve the independent execution grant and the optional disclosure grant."""
    member, execute, link, profile = qualified_requester(
        request, link_id, expected_link_revision, prior_run_id, authority.EXECUTE,
    )
    disclose = _checked_grant(execute.scope, authority.DISCLOSE, authority.RESULT_FIELDS, optional=True)
    # Execution and disclosure are separate grants; one reference can never
    # serve as both, so a single grant never yields a protected disclosure.
    if disclose is not None and disclose.reference == execute.reference:
        raise Denied
    return member, link, profile, execute, disclose


def _intent_payload(member, link, profile, prior, coverage, execute):
    """Immutable execution intent for one explicit recheck.

    It binds every consequential execution selector and qualified revision
    fact, including the exact prior run. The optional disclosure grant is
    mutable authority and is deliberately excluded, so revoking disclosure can
    never duplicate, alter or re-create a committed effect.
    """
    pins = comparison._grouped((
        profile.package, profile.pair_ref, PRIOR.pair_ref, profile.mapping_ref, profile.revision,
        profile.mapping_digest, profile.attestation_ref, profile.attestation_digest,
        profile.evidence_digest, profile.relation, profile.version_numbers, profile.operations,
        RULE_ID, RULE_VERSION, str(execute.reference), execute.validity.revision, execute.policy_revision,
        link.invoice_digest, link.packing_digest,
    ))
    fields = (link.pk, link.invoice_version_id, link.packing_version_id, link.revision,
              coverage[0].pk, coverage[1].pk, prior.pk, prior.revision, prior.link_id,
              member.revision, 1, *pins)
    return 1, fields


def request_explicit_recheck(request, *, link_id, key, expected_link_revision, prior_run_id,
                             rule_id=RULE_ID, rule_version=RULE_VERSION, reconcile_only=False):
    """Commit one distinct new comparison for the approved successor pair.

    Returns the non-disclosing committed acknowledgement unless a separate
    current result-disclosure grant qualifies, in which case the mandatory
    disclosure audit commits before the protected result is returned.
    """
    _validate(request, link_id, key, expected_link_revision, prior_run_id, rule_id, rule_version,
              reconcile_only)
    try:
        with transaction.atomic(durable=True):
            member, link, profile, execute, disclose = _authorities(
                request, link_id, expected_link_revision, prior_run_id,
            )
            coverage = _committed_coverage(link, profile)
            prior = ComparisonRun.objects.select_related("link").filter(
                pk=execute.scope.prior_run_id, revision=execute.scope.prior_run_revision,
            ).first()
            if prior is None:
                raise Denied
            # Canonical reconstruction of the committed original comparison.
            comparison.qualify_original_run(prior, PRIOR)

            def requalify():
                current_member, current_link, _, current_execute, current_disclose = _authorities(
                    request, link_id, expected_link_revision, prior_run_id,
                )
                if (current_member.pk != member.pk or current_member.revision != member.revision
                        or current_link.pk != link.pk or current_execute != execute
                        or current_disclose != disclose or _committed_coverage(link, profile) != coverage):
                    raise Denied

            reliance.require_recheck_clearance(
                request, link_id=link_id, expected_link_revision=expected_link_revision,
                prior_run_id=prior_run_id, action=authority.EXECUTE,
            )
            schema_version, fields = _intent_payload(member, link, profile, prior, coverage, execute)
            intent = Intent.bind(
                key=key, actor_id=member.user_id, membership_id=member.pk,
                organization_id=member.organization_id, operation=OPERATION, purpose=PURPOSE,
                resource_id=link.pk, resource_revision=link.revision,
                schema_version=schema_version, fields=fields,
            )
            receipt = locked_receipt(intent)
            requalify()

            def respond(run):
                if disclose is None:
                    # Execute-only: the committed acknowledgement and nothing
                    # else. No identifier, outcome, freshness, reliance,
                    # difference, value or count is returned.
                    return dict(authority.ACKNOWLEDGEMENT)
                requalify()
                result = comparison.project(run)
                if result.keys() != disclose.fields:
                    raise Denied
                return comparison.record_disclosure(
                    member=member, run=run, grant=disclose, action=authority.DISCLOSE,
                    operation=DISCLOSURE_OPERATION, key=key, result=result,
                )

            if receipt is not None:
                existing = ComparisonRun.objects.filter(
                    pk=receipt.effect_id, link_id=link.pk, actor_id=member.user_id,
                    membership_id=member.pk, organization_id=member.organization_id,
                ).first()
                if existing is None:
                    raise Unavailable("Committed recheck receipt is inconsistent")
                return respond(existing)
            if reconcile_only:
                raise UnresolvedIntent
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                               (f"globiq.comparison.sequence:{link.pk}",))
            # Requalify after the blocking sequence lock: it may have waited
            # beyond the validity of every decision taken above.
            requalify()
            invoice_version = comparison._exact_version(link, side="invoice")
            packing_version = comparison._exact_version(link, side="packing")
            invoice_candidate = comparison._quantity_candidate(link, side="invoice")
            packing_candidate = comparison._quantity_candidate(link, side="packing")
            if (invoice_version.number, packing_version.number) != profile.version_numbers:
                raise Denied
            lot_ref = profile.relation[1]
            # The outcome is computed by the actual deterministic product rule.
            outcome, differences = comparison.evaluate_quantity(
                invoice_candidate, packing_candidate, invoice_lot=lot_ref, packing_lot=lot_ref,
                requested_lot=lot_ref,
            )
            revision = (ComparisonRun.objects.filter(link_id=link.pk).aggregate(
                value=Max("revision"))["value"] or 0) + 1
            run = ComparisonRun.objects.create(
                link=link, organization_id=member.organization_id, case_id=link.case_id,
                invoice_document_id=link.invoice_document_id, invoice_version_id=link.invoice_version_id,
                invoice_version_number=invoice_version.number, invoice_digest=link.invoice_digest,
                invoice_attempt_id=link.invoice_attempt_id,
                packing_document_id=link.packing_document_id, packing_version_id=link.packing_version_id,
                packing_version_number=packing_version.number, packing_digest=link.packing_digest,
                packing_attempt_id=link.packing_attempt_id, lot_ref=lot_ref,
                rule_id=RULE_ID, rule_version=RULE_VERSION, rule_status=RULE_STATUS,
                comparison_outcome=outcome, freshness_at_creation=CURRENT, current_reliance="UNKNOWN",
                differences=differences, actor_id=member.user_id, membership_id=member.pk,
                membership_revision=member.revision, link_revision=link.revision,
                revision=revision, recorded_at=timezone.now(),
            )
            record_applied(intent, AppliedDecision(uuid4(), member.revision, 1, run.revision, run.pk))
            # Final O36 verification inside the owning transaction: the new run
            # must be derivably CURRENT on its own qualified lineage, or the
            # whole effect rolls back. The accepted implementation is reused
            # with no fallback and no weakening.
            if _assess_freshness(organization_id=run.organization_id, case_id=run.case_id,
                                 run_id=run.pk, expected_revision=run.revision)[1] != CURRENT:
                raise Denied
            # The historical comparison is untouched by this command.
            if ComparisonRun.objects.filter(pk=prior.pk, revision=prior.revision,
                                            comparison_outcome=prior.comparison_outcome,
                                            recorded_at=prior.recorded_at).count() != 1:
                raise Denied
            return respond(run)
    except DatabaseError:
        raise Unavailable("Explicit recheck transaction unavailable") from None
