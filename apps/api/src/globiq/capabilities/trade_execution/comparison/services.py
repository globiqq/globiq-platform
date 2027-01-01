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
from ....platform.audit.models import AuditDecisionRecord, CommittedIntent
from ....platform.audit.evidence import Right, record_receipt
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import case_authority, comparison_authority as authority
from ....platform.authorization import comparison_projection_authority
from ....platform.authorization import link_authority, recheck_authority, scope_review_authority
from ....platform.authorization.enforcement import LINKED_CHANGE, InternalOperation, OwnerOperation
from ....platform.authorization.review_authority import PersonBinding, Validity
from ....platform.identity.membership.services import Denied
from ....platform.identity.services import resolve
from ..cases.services import UnresolvedIntent
from ..documents import mock_extractor
from ..documents.extraction import result_payload
from ..documents.extraction_models import PURPOSE as EXTRACTION_PURPOSE, ExtractionAttempt, FieldCandidate
from ..documents.models import DocumentVersion
from ..documents.review import _digest_parts
from ..documents.scope_review_models import ScopeReviewCoverage
from ..links import services as link_services
from ..links.models import VersionScopeLink
from .freshness import CURRENT, _assess as _assess_freshness
from .models import ComparisonRun, RULE_ID, RULE_STATUS, RULE_VERSION

OPERATION = "request_demo_comparison"
ACTION = "comparison.request"
# Every command that creates a ComparisonRun, for the exact-link history guard.
COMMAND_OPERATIONS = ("request_demo_comparison", "request_explicit_recheck")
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


DISCLOSURE_PURPOSE = "demo_result_disclosure"
O23_DISCLOSURE = "disclose_demo_comparison_result"
ACKNOWLEDGEMENT_FIELDS = frozenset({"representation", "disposition"})
ACKNOWLEDGEMENT = {"representation": "COMPARISON_COMMITTED", "disposition": "COMMITTED"}


_QUALIFICATION_ENCODING = "globiq.disclosure.qualification.v1"
_SNAPSHOT_ENCODING = "globiq.disclosure.snapshot.v1"
DISCLOSURE_SCHEMA = 2


def _canonical(document):
    return json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def _words(document):
    return unpack("!8I", sha256(_canonical(document)).digest())


def qualify_disclosure(request, *, member, run, link, profile, grant, result):
    """Independently qualify one protected command response before it is audited.

    The disclosure grant has already been matched to its exact command scope.
    This validates the facts behind it against the current recipient, the exact
    committed sources and the approved representation, and then requires the
    response itself to be exactly what the committed run and the deterministic
    rule support. Anything unknown, additional or stale is denied.
    """
    action = grant.action
    rights = recheck_authority.qualified_disclosure(grant.scope, action)
    current = resolve(request)
    if (type(rights) is not recheck_authority.DisclosureRight or current is None
            or action not in recheck_authority.DISCLOSURE_PURPOSES):
        raise Denied
    actor = current[1]
    if ((rights.grant_reference, rights.action, rights.purpose)
            != (grant.reference, action, recheck_authority.DISCLOSURE_PURPOSES[action])):
        raise Denied
    # The authenticated recipient under its current identity binding.
    if (actor.user_id != member.user_id or actor.person_evidence != "QUALIFIED"
            or type(actor.person_id) is not UUID
            or (rights.recipient_actor_id, rights.recipient_person_id, rights.identity_revision)
            != (actor.user_id, actor.person_id, 1)):
        raise Denied
    if (member.role not in recheck_authority.DISCLOSURE_ROLES[action]
            or (rights.membership_id, rights.membership_revision, rights.role)
            != (member.pk, member.revision, member.role)):
        raise Denied
    if ((rights.organization_id, rights.case_id) != (member.organization_id, link.case_id)
            or rights.case_visibility != recheck_authority.CASE_VISIBILITY
            or link.case_id not in case_authority.read_grants(member, timezone.now(), case_id=link.case_id)):
        raise Denied
    sources = tuple(recheck_authority.SourceRight(
        getattr(link, f"{side}_version_id"), profile.expected_number(side), getattr(link, f"{side}_digest"),
        recheck_authority.SOURCE_FIELDS, recheck_authority.SOURCE_SELECTORS,
    ) for side, *_ in profile.endpoints)
    if rights.sources != sources:
        raise Denied
    if (rights.derivations, rights.prohibited) != (recheck_authority.DERIVATIONS, recheck_authority.PROHIBITED):
        raise Denied
    if (rights.representation != recheck_authority.REPRESENTATION
            or grant.fields != frozenset(name for name, _ in recheck_authority.REPRESENTATION)):
        raise Denied
    if rights.mandatory_audit is not True:
        raise Denied
    if ((rights.rights_revision, rights.scope_revision, rights.policy_revision)
            != (grant.validity.revision, 1, grant.policy_revision)
            or type(rights.validity) is not Validity or rights.validity.revision != rights.rights_revision
            or not rights.validity.current(timezone.now())):
        raise Denied
    lot_ref = profile.relation[1]
    outcome, differences = evaluate_quantity(
        _quantity_candidate(link, side="invoice"), _quantity_candidate(link, side="packing"),
        invoice_lot=lot_ref, packing_lot=lot_ref, requested_lot=lot_ref,
    )
    if ((run.link_id, run.invoice_version_id, run.packing_version_id, run.comparison_outcome, run.differences)
            != (link.pk, link.invoice_version_id, link.packing_version_id, outcome, differences)):
        raise Denied
    snapshot = {
        "representation": "DETAILED_COMPARISON",
        "comparison_id": f"cmp-syn-{run.pk}",
        "source_versions": [str(link.invoice_version_id), str(link.packing_version_id)],
        "link_confirmation_id": str(link.pk),
        "scope": {"lot_ref": lot_ref},
        "comparison_outcome": outcome,
        # Disclosure of stale history is not authorized.
        "freshness": CURRENT,
        "current_reliance": "UNKNOWN",
        "differences": differences,
    }
    if type(result) is not dict or _canonical(result) != _canonical(snapshot):
        raise Denied
    return rights


def disclosure_fields(*, event_id, command_audit_id, member, run, link, grant, rights, operation, result):
    """Ordered, versioned canonical payload of one disclosure event: exactly 32 scalars.

    Sixteen identities and revisions are bound directly. Eight SHA-256 words
    bind the recipient, grant and rights qualification, and eight bind the exact
    response snapshot, including its field names, nesting and freshness.
    """
    qualification = {
        "encoding": _QUALIFICATION_ENCODING,
        "purpose": DISCLOSURE_PURPOSE,
        "operation": operation,
        "grant": {
            "action": grant.action, "issuer": grant.issuer, "fields": sorted(grant.fields),
            "effective_at": grant.validity.effective_at.isoformat(),
            "expires_at": grant.validity.expires_at.isoformat(),
        },
        "rights": {
            "action": rights.action, "purpose": rights.purpose,
            "recipient_actor_id": rights.recipient_actor_id,
            "recipient_person_id": str(rights.recipient_person_id),
            "identity_revision": rights.identity_revision, "membership_id": str(rights.membership_id),
            "membership_revision": rights.membership_revision, "role": str(rights.role),
            "organization_id": str(rights.organization_id), "case_id": str(rights.case_id),
            "case_visibility": rights.case_visibility,
            "sources": [{
                "version_id": str(source.version_id), "version_number": source.version_number,
                "digest": source.digest, "fields": list(source.fields), "selectors": list(source.selectors),
            } for source in rights.sources],
            "derivations": sorted(rights.derivations), "prohibited": sorted(rights.prohibited),
            "representation": [[name, list(nested)] for name, nested in rights.representation],
            "mandatory_audit": rights.mandatory_audit, "rights_revision": rights.rights_revision,
            "scope_revision": rights.scope_revision, "policy_revision": rights.policy_revision,
            "effective_at": rights.validity.effective_at.isoformat(),
            "expires_at": rights.validity.expires_at.isoformat(),
        },
    }
    return (
        event_id, run.pk, run.revision, command_audit_id, member.user_id, member.pk, member.revision,
        member.organization_id, link.case_id, link.pk, link.revision, link.invoice_version_id,
        link.packing_version_id, grant.reference, grant.validity.revision, grant.policy_revision,
        *_words(qualification), *_words({"encoding": _SNAPSHOT_ENCODING, "result": result}),
    )


def record_disclosure(*, member, run, link, grant, rights, operation, command_audit_id, result, qualify):
    """Commit one mandatory audit for this protected response event, then release it.

    Every authorized protected response, including each replay, is its own event
    with its own server-generated event and intent identities, so no earlier
    audit can stand in for it. The event identity is the effect of the audit's
    receipt and its correlation reference: it never collides with a run, link or
    coverage effect, so their single-receipt checks are unaffected, and no
    comparison effect is created in order to audit a disclosure.

    This records the authorized server-side response event. It is not proof of
    delivery to or receipt by a client.
    """
    event_id = uuid4()
    intent = Intent.bind(
        key=str(uuid4()), actor_id=member.user_id, membership_id=member.pk,
        organization_id=member.organization_id, operation=operation, purpose=DISCLOSURE_PURPOSE,
        resource_id=run.pk, resource_revision=run.revision, schema_version=DISCLOSURE_SCHEMA,
        fields=disclosure_fields(
            event_id=event_id, command_audit_id=command_audit_id, member=member, run=run, link=link,
            grant=grant, rights=rights, operation=operation, result=result,
        ),
    )
    if locked_receipt(intent) is not None:
        raise Unavailable("Disclosure event identity is already committed")
    # The disclosure intent lock may block, so nothing earlier is assumed.
    qualify()
    record_applied(intent, AppliedDecision(event_id, member.revision, grant.policy_revision,
                                           run.revision, event_id))
    # Authority must still be current once the audit is established.
    qualify()
    return result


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


def _committed_link_effect(link):
    """A standalone link row does not prove a committed and audited O22 effect."""
    receipts = CommittedIntent.objects.filter(effect_id=link.pk)
    if receipts.count() != 1 or not receipts.filter(
        actor_id=link.actor_id, audit__actor_id=link.actor_id, audit__membership_id=link.membership_id,
        audit__organization_id=link.organization_id, audit__operation=link_authority.OPERATION,
        audit__purpose=link_authority.PURPOSE, audit__resource_id=link.invoice_version_id,
        audit__resource_revision=1, audit__after_revision=link.revision, audit__decision="APPLIED",
    ).exists():
        raise Denied


def _comparison_scope(member, link, link_grant, profile):
    return authority.Scope(
        member.user_id, link_grant.actor.person_id, link_grant.actor.identity_revision,
        member.pk, member.revision, member.organization_id, link.pk, link.revision,
        profile.mapping_ref, profile.attestation_digest, (link.invoice_version_id, link.packing_version_id),
        (link.invoice_coverage_id, link.packing_coverage_id), PURPOSE, RULE_ID, RULE_VERSION,
    )


def _checked_grant(scope, action, fields, *, optional=False, now=None):
    """Qualify one independent grant for this exact scope at the effect boundary.

    An optional grant may be absent, which authorizes the non-disclosing
    acknowledgement only. An absent grant is never a weaker positive.
    """
    grant = authority.qualified_grant(scope, action)
    if grant is None and optional:
        return None
    if (type(grant) is not authority.Grant or type(grant.reference) is not UUID
            or grant.scope != scope or grant.action != action or grant.issuer != authority.ISSUER
            or type(grant.policy_revision) is not int or grant.policy_revision != 1
            or type(grant.fields) is not frozenset or grant.fields != fields
            or type(grant.validity) is not Validity
            or not grant.validity.current(now if now is not None else timezone.now())):
        raise Denied
    return grant


def _s2_authorities(member, link, link_grant, profile):
    _committed_link_effect(link)
    scope = _comparison_scope(member, link, link_grant, profile)
    grants = (_checked_grant(scope, authority.EXECUTE, frozenset()),
              _checked_grant(scope, authority.DISCLOSE, authority.RESULT_FIELDS))
    if grants[0].reference == grants[1].reference:
        raise Denied
    return grants


def _m402_authorities(member, link, link_grant, profile):
    """Independent O23 execution and optional disclosure rights for the original pair.

    Execution alone commits the comparison and returns only the non-disclosing
    acknowledgement. A reference shared between execution and disclosure is
    invalid, so one grant can never stand in for the other.
    """
    _committed_link_effect(link)
    scope = _comparison_scope(member, link, link_grant, profile)
    execute = _checked_grant(scope, authority.EXECUTE, frozenset())
    disclose = _checked_grant(scope, authority.DISCLOSE, authority.RESULT_FIELDS, optional=True)
    if disclose is not None and disclose.reference == execute.reference:
        raise Denied
    return execute, disclose


def _qualified_context(request, pair, link_id, expected_link_revision, profile, registered=None):
    member, coverage, grant = link_services._qualified(request, pair, "LINK_READ", profile=profile,
                                                       registered=registered)
    link = link_services._lookup(member, pair, coverage, profile=profile).filter(pk=link_id).first()
    if link is None or str(link.revision) != expected_link_revision:
        raise Denied
    if profile is link_authority.S2:
        rights = _s2_authorities(member, link, grant, profile)
    elif profile.pair_ref is not None:
        rights = _m402_authorities(member, link, grant, profile)
    else:
        rights = ()
    return member, coverage, grant, link, rights


def _grouped(pins):
    return unpack("!8I", sha256(json.dumps(pins, separators=(",", ":")).encode("ascii")).digest())


def _intent_payload(membership_revision, coverage, grant, link, profile, rights):
    digest_words = unpack("!8I", sha256((link.invoice_digest + link.packing_digest).encode("ascii")).digest())
    fields = (link.pk, link.invoice_version_id, link.packing_version_id, *digest_words, link.revision,
              coverage[0].pk, coverage[1].pk, grant.reference, grant.validity.revision, membership_revision, 1)
    schema_version = 1
    base = (profile.mapping_ref, profile.revision, profile.mapping_digest, profile.attestation_ref,
            profile.attestation_digest, RULE_ID, RULE_VERSION)
    if profile is link_authority.S2:
        schema_version = 2
        fields += _grouped(base + tuple(
            item for right in rights for item in
            (str(right.reference), right.validity.revision, right.policy_revision)))
    elif profile.pair_ref is not None:
        # Immutable execution intent binds the execution grant and every
        # consequential package pin. The optional disclosure grant is mutable
        # authority and is deliberately not part of the execution identity, so
        # revoking disclosure can never duplicate or alter a committed effect.
        schema_version = 3
        execute = rights[0]
        fields += _grouped(base + (
            profile.package, profile.pair_ref, profile.evidence_digest, profile.version_numbers,
            profile.operations, str(execute.reference), execute.validity.revision, execute.policy_revision,
        ))
    return schema_version, fields


def qualify_finding_run(request, run_id, revision):
    """Qualify the exact committed S2 run inside the Findings transaction."""
    if connection.vendor != "postgresql" or not connection.in_atomic_block:
        raise Unavailable("Owning PostgreSQL transaction required")
    run = ComparisonRun.objects.select_related("link").filter(
        pk=run_id, revision=revision, organization_id=OwnerOperation(
            request, InternalOperation.COMPARISON_RUN_QUALIFICATION,
        ).qualify().organization_id,
    ).first()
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


def _exact_extraction(coverage, version):
    """Prove the completed attempt, its result bytes and its own acceptance receipt."""
    selectors = {"organization_id": coverage.organization_id, "case_id": coverage.case_id,
                 "document_id": coverage.document_id, "version_id": coverage.version_id}
    attempt = ExtractionAttempt.objects.select_related("result_grant").filter(
        pk=coverage.attempt_id, **selectors,
    ).first()
    if (attempt is None
            or (attempt.state, attempt.revision, attempt.result_digest, attempt.profile, attempt.pipeline,
                attempt.digest)
            != ("COMPLETED", coverage.attempt_revision, coverage.result_digest, coverage.profile,
                mock_extractor.PIPELINE, version.digest)):
        raise Denied
    rows = {row.field_key: row for row in FieldCandidate.objects.filter(attempt=attempt, **selectors)}
    if set(rows) != set(mock_extractor.FIELD_KEYS):
        raise Denied
    produced = tuple(mock_extractor.Candidate(**{
        name: getattr(rows[key], name) for name in mock_extractor.Candidate.__dataclass_fields__
    }) for key in mock_extractor.FIELD_KEYS)
    if result_payload(produced)[1] != attempt.result_digest:
        raise Denied
    # The attempt also carries its request receipt, so acceptance is selected by operation.
    accepted = list(CommittedIntent.objects.filter(
        effect_id=attempt.pk, audit__operation="accept_local_extraction_result",
    ).select_related("audit")[:2])
    if len(accepted) != 1:
        raise Denied
    receipt, audit = accepted[0], accepted[0].audit
    payload = canonical_digest(1, (version.case_id, version.document_id, version.pk,
                                   *unpack("!8I", bytes.fromhex(version.digest))))
    if ((receipt.actor_id, audit.actor_id, audit.membership_id, audit.organization_id, audit.purpose,
         audit.resource_id, audit.resource_revision, audit.before_revision, audit.after_revision,
         audit.policy_revision, audit.decision, receipt.payload_digest)
            != (attempt.actor_id, attempt.actor_id, attempt.membership_id, attempt.organization_id,
                EXTRACTION_PURPOSE.lower(), attempt.pk, 1, 1, attempt.revision, attempt.result_grant.revision,
                "APPLIED", payload)):
        raise Denied
    return rows


def _exact_coverage_effect(coverage, version):
    """Match every stored field decision to its exact candidate and the review receipt."""
    candidates = _exact_extraction(coverage, version)
    decisions = {item.field_key: item for item in coverage.scopereviewfielddecision_set.all()}
    if set(decisions) != set(scope_review_authority.FIELDS):
        raise Denied
    for field in scope_review_authority.FIELDS:
        decision, candidate = decisions[field], candidates[field]
        if ((decision.organization_id, decision.case_id, decision.document_id, decision.version_id,
             decision.attempt_id, decision.candidate_id, decision.selector, decision.evidence_revision)
                != (coverage.organization_id, coverage.case_id, coverage.document_id, coverage.version_id,
                    coverage.attempt_id, candidate.pk, f"/fields/{field}", coverage.evidence_revision)
                or candidate.value_state != "PRESENT"):
            raise Denied
        if (type(decision.confirmed_value) is not type(candidate.normalized_value)
                or decision.confirmed_value != candidate.normalized_value):
            raise Denied
    if candidates["quantity"].uom != "carton" or candidates["uom"].normalized_value != "carton":
        raise Denied
    # The review intent is fully reconstructable from retained rows.
    fields = (
        coverage.case_id, coverage.document_id, coverage.attempt_id,
        *(decisions[field].candidate_id for field in scope_review_authority.FIELDS),
        coverage.attempt_revision, version.number, coverage.provenance_revision, coverage.dependency_revision,
        coverage.policy_revision, coverage.maker_revision, coverage.rights_revision, coverage.evidence_revision,
        coverage.mapping_revision, coverage.hold_revision, coverage.reviewer_person_id, coverage.identity_revision,
        coverage.membership_revision, coverage.maker_ref, coverage.right_ref,
        *(decisions[field].evidence_ref for field in scope_review_authority.FIELDS),
        *_digest_parts(coverage.source_digest), *_digest_parts(coverage.result_digest),
        *_digest_parts(coverage.attestation_digest), *_digest_parts(coverage.evidence_digest),
    )
    _projection_receipt(effect=coverage, actor_id=coverage.actor_id, membership_id=coverage.membership_id,
                        membership_revision=coverage.membership_revision, operation=scope_review_authority.OPERATION,
                        purpose=scope_review_authority.PURPOSE, resource_id=version.pk, resource_revision=1,
                        effect_revision=1, payload=canonical_digest(1, fields))


def _exact_link_effect(link, coverage, profile):
    """Prove the one committed O22 receipt of an M402 link, including its canonical payload."""
    invoice, packing = coverage
    if ((invoice.reviewer_person_id, invoice.membership_revision, invoice.actor_id, invoice.membership_id)
            != (packing.reviewer_person_id, packing.membership_revision, link.actor_id, link.membership_id)):
        raise Denied
    fields = (
        link.case_id, link.invoice_document_id, link.invoice_version_id, link.packing_document_id,
        link.packing_version_id, invoice.pk, packing.pk, link.right_ref, link.rights_revision,
        invoice.reviewer_person_id, invoice.membership_revision, profile.revision, 1, profile.revision,
        *_digest_parts(link_services._pins(profile)),
    )
    _projection_receipt(effect=link, actor_id=link.actor_id, membership_id=link.membership_id,
                        membership_revision=invoice.membership_revision, operation=link_authority.OPERATION,
                        purpose=link_authority.PURPOSE, resource_id=link.invoice_version_id,
                        resource_revision=1, effect_revision=link.revision, payload=canonical_digest(3, fields))


def _committed_endpoint(link, profile, side, definition, line):
    """Qualify one committed M402 endpoint coverage row and its historical evidence.

    Unlike the S2 projection path this never requires the endpoint to be the
    latest version: the original invoice endpoint is expected to be superseded
    once the approved successor commits, and that supersession is exactly what
    makes the historical run STALE without changing it. Evidence is judged as of
    the recorded effects; current authority is qualified separately.
    """
    _, fixture, family, digest = definition
    number = profile.expected_number(side)
    version = _exact_version(link, side=side)
    candidate = _quantity_candidate(link, side=side)
    coverage = ScopeReviewCoverage.objects.filter(
        pk=getattr(link, f"{side}_coverage_id"), organization_id=link.organization_id, case_id=link.case_id,
        document_id=version.document_id, version_id=version.pk, attempt_id=candidate.attempt_id,
    ).first()
    if (coverage is None or (version.fixture_id, version.document.family, version.digest, version.number)
            != (fixture, family, digest, number)
            or (coverage.family, coverage.source_digest, coverage.line, coverage.attestation_ref,
                coverage.attestation_digest, coverage.mapping_digest, coverage.mapping_revision,
                coverage.evidence_digest, coverage.result_digest, coverage.attempt_revision, coverage.profile,
                coverage.actor_id, coverage.membership_id)
            != (family, digest, line, profile.attestation_ref, profile.attestation_digest, profile.mapping_digest,
                profile.revision, profile.evidence_digest, candidate.attempt.result_digest,
                candidate.attempt.revision, candidate.attempt.profile, link.actor_id, link.membership_id)
            or not all(coverage.effective_at <= moment < coverage.expires_at
                       for moment in (coverage.recorded_at, link.recorded_at))):
        raise Denied
    _exact_coverage_effect(coverage, version)
    return coverage, candidate


def qualify_original_run(run, profile):
    """Reconstruct and verify the committed M402 original comparison.

    Returns the exact historical facts an explicit recheck depends on. Nothing
    here re-runs, rewrites or re-dates the historical comparison, and its
    derived freshness is deliberately not required to be CURRENT: after the
    approved successor commits, the original run is STALE and unchanged.
    """
    if connection.vendor != "postgresql" or not connection.in_atomic_block:
        raise Unavailable("Owning PostgreSQL transaction required")
    link = run.link
    if (link.mapping_ref, link.revision, link.attestation_ref, link.attestation_digest, link.issuer) != (
        profile.mapping_ref, profile.revision, profile.attestation_ref, profile.attestation_digest,
        scope_review_authority.ISSUER,
    ) or (run.organization_id, run.case_id, run.link_revision, run.rule_id, run.rule_version, run.rule_status,
          run.lot_ref, run.invoice_version_number, run.packing_version_number, run.freshness_at_creation,
          run.current_reliance) != (
        link.organization_id, link.case_id, link.revision, RULE_ID, RULE_VERSION, RULE_STATUS,
        profile.relation[1], profile.expected_number("invoice"), profile.expected_number("packing"),
        "CURRENT", "UNKNOWN",
    ):
        raise Denied
    evidence = []
    for definition, line in zip(profile.endpoints, profile.relation[2:], strict=True):
        side = definition[0]
        for attr in ("document_id", "version_id", "attempt_id", "digest"):
            if getattr(run, f"{side}_{attr}") != getattr(link, f"{side}_{attr}"):
                raise Denied
        evidence.append(_committed_endpoint(link, profile, side, definition, line))
    coverage, candidates = zip(*evidence, strict=True)
    if not all(item.effective_at <= run.recorded_at < item.expires_at for item in coverage):
        raise Denied
    _exact_link_effect(link, coverage, profile)
    original = recheck_authority.original_execution(run.pk)
    if type(original) is not recheck_authority.OriginalExecution:
        raise Denied
    link_read = original.link_read
    endpoints = (link.invoice_document_id, link.invoice_version_id,
                 link.packing_document_id, link.packing_version_id)
    if (type(link_read) is not link_authority.Grant or type(link_read.actor) is not PersonBinding
            or type(link_read.reference) is not UUID or type(link_read.validity) is not Validity
            or (link_read.actor.actor_id, link_read.actor.membership_id, link_read.actor.membership_revision)
            != (run.actor_id, run.membership_id, run.membership_revision)
            or (link_read.scope, link_read.action, link_read.purpose, link_read.coverage, link_read.relation,
                link_read.mapping_ref, link_read.attestation_digest, link_read.issuer, link_read.fields,
                link_read.policy_revision, link_read.scope_revision)
            != ((run.organization_id, run.case_id, *endpoints), "LINK_READ", link_authority.PURPOSE,
                tuple(c.pk for c in coverage), profile.relation, profile.mapping_ref,
                profile.attestation_digest, scope_review_authority.ISSUER, link_authority.PROJECTION,
                1, profile.revision)
            or not link_read.validity.current(run.recorded_at)
            or any((c.reviewer_person_id, c.identity_revision)
                   != (link_read.actor.person_id, link_read.actor.identity_revision) for c in coverage)):
        raise Denied
    original_scope = authority.Scope(
        run.actor_id, link_read.actor.person_id, link_read.actor.identity_revision, run.membership_id,
        run.membership_revision, run.organization_id, link.pk, link.revision, profile.mapping_ref,
        profile.attestation_digest, (run.invoice_version_id, run.packing_version_id),
        tuple(c.pk for c in coverage), PURPOSE, RULE_ID, RULE_VERSION,
    )
    execute, disclose = original.execute, original.disclose
    for right, action, fields in ((execute, authority.EXECUTE, frozenset()),
                                  (disclose, authority.DISCLOSE, authority.RESULT_FIELDS)):
        if right is None and action == authority.DISCLOSE:
            # An execute-only original run is authorized; it disclosed nothing.
            continue
        if (type(right) is not authority.Grant or type(right.reference) is not UUID
                or right.scope != original_scope
                or (right.action, right.fields, right.issuer, right.policy_revision)
                != (action, fields, authority.ISSUER, 1)
                or type(right.validity) is not Validity or not right.validity.current(run.recorded_at)):
            raise Denied
    if disclose is not None and disclose.reference == execute.reference:
        raise Denied
    schema, fields = _intent_payload(run.membership_revision, coverage, link_read, link, profile,
                                     (execute, disclose))
    _projection_receipt(effect=run, actor_id=run.actor_id, membership_id=run.membership_id,
                        membership_revision=run.membership_revision, operation=OPERATION, purpose=PURPOSE,
                        resource_id=link.pk, resource_revision=link.revision, effect_revision=run.revision,
                        payload=canonical_digest(schema, fields))
    qualified = ("MATCHED", [])
    if ((run.comparison_outcome, run.differences) != qualified
            or evaluate_quantity(*candidates, invoice_lot=run.lot_ref, packing_lot=run.lot_ref,
                                 requested_lot=run.lot_ref) != qualified):
        raise Denied
    return link, coverage, candidates, link_read


def qualify_command_replay(run, intent, *, member, link, profile):
    """Qualify the committed attribution of one M402 command effect before a replay.

    The receipt lookup proves only that this actor's key was used for the same
    intent. This also proves that the committed run is the very effect that the
    receipt and its mandatory audit attribute to this actor, membership, link and
    revision, and that the stored outcome is what the historical rule produces
    from the exact committed evidence. It is historical attribution only: the
    caller still qualifies current execution and disclosure rights separately,
    and nothing here rewrites, re-dates or re-runs the committed run.
    """
    try:
        if (run.organization_id, run.case_id, run.link_revision, run.membership_revision, run.revision,
                run.rule_id, run.rule_version, run.rule_status, run.lot_ref, run.freshness_at_creation,
                run.current_reliance, run.invoice_version_number, run.packing_version_number) != (
                link.organization_id, link.case_id, link.revision, member.revision, run.revision,
                RULE_ID, RULE_VERSION, RULE_STATUS, profile.relation[1], "CURRENT", "UNKNOWN",
                profile.expected_number("invoice"), profile.expected_number("packing")) or run.revision < 1:
            raise Denied
        for side in ("invoice", "packing"):
            for attr in ("document_id", "version_id", "attempt_id", "digest"):
                if getattr(run, f"{side}_{attr}") != getattr(link, f"{side}_{attr}"):
                    raise Denied
        _projection_receipt(effect=run, actor_id=member.user_id, membership_id=member.pk,
                            membership_revision=run.membership_revision, operation=intent.operation,
                            purpose=intent.purpose, resource_id=link.pk, resource_revision=link.revision,
                            effect_revision=run.revision, payload=intent.payload_digest)
        evidence = [_committed_endpoint(link, profile, definition[0], definition, line)
                    for definition, line in zip(profile.endpoints, profile.relation[2:], strict=True)]
        candidates = tuple(candidate for _, candidate in evidence)
        if (run.comparison_outcome, run.differences) != evaluate_quantity(
                *candidates, invoice_lot=run.lot_ref, packing_lot=run.lot_ref, requested_lot=run.lot_ref):
            raise Denied
    except Denied:
        raise Unavailable("Committed command evidence is inconsistent") from None


def assert_link_history_consistent(link, *, operation, purpose):
    """Refuse a new effect while this exact link's committed command history is inconsistent.

    Call this only while holding the link's comparison sequence lock. Every run
    of the link must have exactly one receipt with its own matching APPLIED audit,
    every command audit and receipt of the link must belong to a run, and
    revisions must be contiguous. Disclosure audits use their own operations and
    are never counted. Nothing is repaired, deleted or rewritten: an
    inconsistent link simply stays unavailable for new effects, and no other link
    is affected.
    """
    try:
        runs = list(ComparisonRun.objects.filter(link_id=link.pk).order_by("revision"))
        receipts = list(CommittedIntent.objects.filter(
            audit__resource_id=link.pk, audit__operation__in=COMMAND_OPERATIONS))
        audits = AuditDecisionRecord.objects.filter(
            resource_id=link.pk, operation__in=COMMAND_OPERATIONS).count()
        if ([run.revision for run in runs] != list(range(1, len(runs) + 1)) or len(receipts) != len(runs)
                or audits != len(receipts)
                or {receipt.effect_id for receipt in receipts} != {run.pk for run in runs}):
            raise Denied
        for run in runs:
            _projection_receipt(effect=run, actor_id=run.actor_id, membership_id=run.membership_id,
                                membership_revision=run.membership_revision, operation=operation,
                                purpose=purpose, resource_id=link.pk, resource_revision=run.link_revision,
                                effect_revision=run.revision)
    except Denied:
        raise Unavailable("Committed command history of this link is inconsistent") from None


def _request_comparison(request, *, link_id, key, expected_link_revision,
                       rule_id=RULE_ID, rule_version=RULE_VERSION, reconcile_only=False,
                       mapping_ref=link_authority.MAPPING, pair_ref=None):
    """Commit one immutable demo comparison with the owning link's rights and O35 guard."""
    _validate(request, link_id, key, expected_link_revision, rule_id, rule_version, reconcile_only)
    profile = link_services._resolve(mapping_ref, pair_ref)
    # O23 is permitted only on a profile that declares it, so the successor pair
    # can never run a comparison through this command.
    if profile is None or not profile.permits(authority.EXECUTE):
        raise Denied
    try:
        with transaction.atomic(durable=True):
            # Resolving the actor uses a transaction-local proof. Keep that read inside
            # O23 so the first COMMIT is the command outcome, including during recovery.
            candidate_link = VersionScopeLink.objects.filter(
                pk=link_id, organization_id=OwnerOperation(request, ACTION, LINKED_CHANGE).qualify().organization_id,
            ).first()
            if candidate_link is None:
                raise Denied
            pair = link_services.Pair(
                candidate_link.case_id, candidate_link.invoice_document_id, candidate_link.invoice_version_id,
                candidate_link.packing_document_id, candidate_link.packing_version_id,
            )
            member, coverage, grant, link, rights = _qualified_context(
                request, pair, link_id, expected_link_revision, profile, ACTION,
            )
            m402 = profile.pair_ref is not None

            def requalify():
                current_member, current_coverage, current_grant, current_link, current = _qualified_context(
                    request, pair, link_id, expected_link_revision, profile, ACTION,
                )
                if (current_member.pk != member.pk or current_member.revision != member.revision
                        or current_coverage != coverage or current_grant != grant
                        or current_link.pk != link.pk or current != rights):
                    raise Denied

            def disclose(run, command_receipt):
                if not rights:
                    requalify()  # Include any wait for the effect or its audit.
                    return project(run)
                requalify()
                if not m402:
                    result = project(run)
                    if result.keys() != rights[1].fields:
                        raise Denied
                    return result
                disclosure = rights[1]
                if disclosure is None:
                    # Execute-only: the committed acknowledgement and nothing
                    # else. No prior or new protected value is returned.
                    return dict(ACKNOWLEDGEMENT)
                result = project(run)

                def qualified():
                    return qualify_disclosure(request, member=member, run=run, link=link, profile=profile,
                                              grant=disclosure, result=result)

                facts = qualified()

                def still_qualified():
                    requalify()
                    if qualified() != facts:
                        raise Denied

                # The mandatory disclosure audit commits before the protected
                # result leaves this transaction.
                return record_disclosure(member=member, run=run, link=link, grant=disclosure, rights=facts,
                                         operation=O23_DISCLOSURE, command_audit_id=command_receipt.audit_id,
                                         result=result, qualify=still_qualified)

            schema_version, fields = _intent_payload(member.revision, coverage, grant, link, profile, rights)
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
                if m402:
                    qualify_command_replay(existing, intent, member=member, link=link, profile=profile)
                return disclose(existing, receipt)
            if reconcile_only:
                raise UnresolvedIntent
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                               (f"globiq.comparison.sequence:{link.pk}",))
            if m402:
                assert_link_history_consistent(link, operation=OPERATION, purpose=PURPOSE)
            requalify()  # S1 also waits for the sequence lock.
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
            committed = record_applied(intent, AppliedDecision(uuid4(), member.revision, 1, run.revision, run.pk))
            # The oldest profile has no comparison right of its own: its link right authorizes the command.
            used = rights[0] if rights else grant
            record_receipt(request, ACTION, "O23", committed,
                           Right.fact("comparison_authority" if rights else "link_authority", used.reference, used.validity))
            return disclose(run, committed)
    except DatabaseError:
        raise Unavailable("Comparison transaction unavailable") from None



def request_comparison(*args, **kwargs):
    """Any database failure, including before the owning transaction starts, is Unavailable."""
    try:
        return _request_comparison(*args, **kwargs)
    except DatabaseError:
        raise Unavailable("Comparison unavailable") from None
