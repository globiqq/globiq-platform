"""O27 records an internal Finding. Only O28 can disclose its projection."""

from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ....platform.identity.membership.errors import AuthorityUnavailable, private_lookup
from ....platform.audit.intents import Intent, IntentConflict, canonical_digest, positive_revision
from ....platform.audit.models import CommittedIntent
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import finding_authority as authority
from ....platform.authorization.enforcement import READ, OwnerOperation
from ....platform.authorization.link_authority import S2
from ....platform.authorization.review_authority import Validity
from ....platform.identity.membership.services import Denied
from ..cases.services import UnresolvedIntent
from ..comparison.services import qualify_finding_run
from .models import Finding


OPERATION = "record_finding_from_run"
FIELD = "quantity"


def _validate(request, identifier, revision):
    if not isinstance(request, HttpRequest) or type(identifier) is not UUID or not positive_revision(revision):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Unavailable("Top-level PostgreSQL transaction required")


def _qualify(request, run_id, revision, action):
    run, member, actor, receipt_id, candidates = qualify_finding_run(request, run_id, revision)
    scope = authority.Scope(
        member.user_id, actor.person_id, actor.identity_revision, member.pk, member.revision,
        member.organization_id, run.case_id, run.pk, run.revision, run.link_id, run.link_revision,
        S2.mapping_ref, S2.revision, S2.attestation_ref, S2.attestation_digest,
        (run.invoice_version_id, run.packing_version_id), (run.invoice_digest, run.packing_digest),
        (run.link.invoice_coverage_id, run.link.packing_coverage_id), candidates, receipt_id,
        authority.PURPOSE, run.rule_id, run.rule_version, FIELD,
    )
    grant = authority.qualified_grant(scope, action)
    fields = authority.PROJECTION if action == authority.DISCLOSE else frozenset()
    if (type(grant) is not authority.Grant or type(grant.reference) is not UUID or grant.scope != scope
            or grant.action != action or grant.issuer != authority.ISSUER
            or type(grant.policy_revision) is not int or grant.policy_revision != 1
            or type(grant.fields) is not frozenset or grant.fields != fields
            or type(grant.validity) is not Validity or not grant.validity.current(timezone.now())):
        raise Denied
    return grant


def _intent_fields(scope, reference, grant_revision, policy_revision):
    # The audit tuple supplies the remaining actor, tenant, operation and run bindings.
    # The exact link + run + O23 receipt carry the immutable mapping/rule/source snapshot.
    return (scope.person_id, scope.identity_revision, scope.membership_revision, scope.case_id,
            scope.link_id, scope.link_revision, scope.mapping_revision, *scope.version_ids,
            *scope.coverage_ids, *scope.quantity_evidence_ids, scope.comparison_receipt_id,
            1, reference, grant_revision, policy_revision)  # field code 1 is quantity


def _committed_finding(finding, scope):
    receipts = list(CommittedIntent.objects.filter(effect_id=finding.pk).select_related("audit")[:2])
    if len(receipts) != 1:
        raise Denied
    receipt = receipts[0]
    audit = receipt.audit
    if (finding.actor_id, finding.person_id, finding.identity_revision, finding.membership_id,
        finding.membership_revision, finding.run_id, finding.field, finding.disposition) != (
        scope.actor_id, scope.person_id, scope.identity_revision, scope.membership_id,
        scope.membership_revision, scope.run_id, FIELD, "OPEN",
    ) or (receipt.actor_id, audit.actor_id, audit.membership_id, audit.organization_id, audit.operation,
          audit.purpose, audit.resource_id, audit.resource_revision, audit.before_revision,
          audit.after_revision, audit.membership_revision, audit.decision, audit.policy_revision,
          receipt.payload_digest) != (
        finding.actor_id, finding.actor_id, finding.membership_id, scope.organization_id, OPERATION,
        authority.PURPOSE, finding.run_id, scope.run_revision, scope.run_revision,
        finding.revision, finding.membership_revision, "APPLIED", 1,
        canonical_digest(1, _intent_fields(scope, finding.grant_ref, finding.grant_revision, 1)),
    ):
        raise Denied


def record_finding(request, *, run_id, expected_run_revision, key, reconcile_only=False):
    """Commit or reconcile, returning no Finding data on either path."""
    _validate(request, run_id, expected_run_revision)
    if type(reconcile_only) is not bool:
        raise Denied
    try:
        with transaction.atomic(durable=True):
            grant = _qualify(request, run_id, expected_run_revision, authority.EXECUTE)
            scope = grant.scope
            intent = Intent.bind(
                key=key, actor_id=scope.actor_id, organization_id=scope.organization_id,
                membership_id=scope.membership_id, operation=OPERATION, purpose=scope.purpose,
                resource_id=run_id, resource_revision=expected_run_revision, schema_version=1,
                fields=_intent_fields(scope, grant.reference, grant.validity.revision, grant.policy_revision),
            )
            receipt = locked_receipt(intent)
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                               (f"globiq.finding.quantity:{run_id}",))
            if _qualify(request, run_id, expected_run_revision, authority.EXECUTE) != grant:
                raise Denied
            finding = Finding.objects.filter(run_id=run_id, field=FIELD).first()
            if receipt is not None:
                if finding is None or finding.pk != receipt.effect_id:
                    raise Denied
                _committed_finding(finding, scope)
                return
            if reconcile_only:
                raise UnresolvedIntent
            if finding is not None:
                raise IntentConflict("Finding already recorded")
            finding = Finding.objects.create(
                run_id=run_id, actor_id=scope.actor_id, person_id=scope.person_id,
                identity_revision=scope.identity_revision, membership_id=scope.membership_id,
                membership_revision=scope.membership_revision, grant_ref=grant.reference,
                grant_revision=grant.validity.revision,
            )
            record_applied(intent, AppliedDecision(uuid4(), scope.membership_revision,
                                                   grant.policy_revision, finding.revision, finding.pk))
            if _qualify(request, run_id, expected_run_revision, authority.EXECUTE) != grant:
                raise Denied
    except DatabaseError:
        raise Unavailable("Finding transaction unavailable") from None


def get_finding(request, *, finding_id, expected_revision):
    """Project the four approved fields after current independent qualification."""
    _validate(request, finding_id, expected_revision)
    try:
        with transaction.atomic(durable=True):
            reader = OwnerOperation(request, "finding.detail.read", READ).qualify()
            with private_lookup():
                finding = Finding.objects.select_related("run").filter(
                    pk=finding_id, revision=expected_revision, run__organization_id=reader.organization_id,
                ).first()
                if finding is None:
                    raise Denied
                grant = _qualify(request, finding.run_id, finding.run.revision, authority.DISCLOSE)
                _committed_finding(finding, grant.scope)
                # A distinct grant identifier prevents re-labelling creation authority as disclosure.
                if grant.reference == finding.grant_ref:
                    raise Denied
            return {"finding_id": finding.pk, "revision": finding.revision,
                    "field": finding.field, "disposition": finding.disposition}
    except AuthorityUnavailable:
        raise
    except DatabaseError:
        raise Unavailable("Finding transaction unavailable") from None
