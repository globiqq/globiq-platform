"""Recipient-authorized O25/O26 reads of the bounded synthetic comparison."""

import logging
from uuid import UUID

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest

from ....platform.identity.membership.errors import AuthorityUnavailable, private_lookup
from ....platform.audit.intents import positive_revision
from ....platform.audit.services import Unavailable
from ....platform.authorization import comparison_projection_authority as authority, link_authority
from ....platform.authorization.enforcement import READ
from ....platform.decision_qualification import services as reliance
from ....platform.identity.membership.services import Denied
from ....platform.identity.services import resolve, session_digest
from ..cases.services import locked_member
from . import recipient_dtos
from .models import ComparisonRun


logger = logging.getLogger(__name__)
REGISTERED = {authority.DETAIL: "comparison.detail.read", authority.SUMMARY: "comparison.lifecycle.read"}


def qualified_recipient(request, run_id, expected_revision, action):
    """Resolve the locked recipient and exact run. All inputs are selectors."""
    if (not isinstance(request, HttpRequest) or not hasattr(request, "session") or not hasattr(request, "user")
            or not connection.in_atomic_block or type(action) is not str or action not in authority.POLICY
            or type(run_id) is not UUID or not positive_revision(expected_revision)):
        raise Denied
    try:
        member = locked_member(request, authority.POLICY[action][0], REGISTERED[action], READ)
        current = resolve(request)
    except DatabaseError:
        raise AuthorityUnavailable from None  # Known before any run is looked up, so it says nothing about one.
    if current is None:
        raise Denied
    actor = current[1]
    if actor.user_id != member.user_id or actor.person_evidence != "QUALIFIED" or type(actor.person_id) is not UUID:
        raise Denied
    with private_lookup():
        run = ComparisonRun.objects.select_related("link").filter(
            organization_id=member.organization_id, pk=run_id, revision=expected_revision,
            link__mapping_ref=link_authority.S2.mapping_ref,
        ).first()
        if run is None:
            raise Denied
        scope = authority.Scope(
            actor.user_id, actor.person_id, session_digest(request), member.pk, member.revision, member.role,
            member.organization_id, run.case_id, run.pk, run.revision, run.link_id, run.link_revision,
            run.link.mapping_ref, run.link.attestation_digest,
            ((run.invoice_document_id, run.invoice_version_id, run.invoice_digest),
             (run.packing_document_id, run.packing_version_id, run.packing_digest)),
            authority.PURPOSE,
        )
        return run, member, authority.require_grant(scope, action)


def _read(request, *, run_id, expected_revision, action):
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Denied
    try:
        with transaction.atomic(durable=True):
            _, _, grant = qualified_recipient(request, run_id, expected_revision, action)
            with private_lookup():  # The run was found. An outage must now look like a missing run.
                reliance.require_comparison_disclosure_clearance(
                    request, run_id=run_id, expected_revision=expected_revision, action=action,
                )
                run, _, current = qualified_recipient(request, run_id, expected_revision, action)
            if current != grant:
                raise Denied
            result = (recipient_dtos.detail(run) if action == authority.DETAIL
                      else recipient_dtos.lifecycle_summary())
    except AuthorityUnavailable:
        raise
    except DatabaseError:
        # Selector-dependent failures have already become Denied inside private_lookup.
        # A failure opening or committing the transaction is an independent outage.
        raise Unavailable("Comparison read transaction unavailable") from None
    except Unavailable:
        raise Denied from None
    # Access metadata carries only the fixed operation. The DTO and authorization
    # decisions (including denials and hold details) are never logged here.
    logger.info("Synthetic comparison projection disclosed: %s", action)
    return result


def get_comparison_detail(request, *, run_id, expected_revision):
    return _read(request, run_id=run_id, expected_revision=expected_revision, action=authority.DETAIL)


def get_comparison_lifecycle_summary(request, *, run_id, expected_revision):
    return _read(request, run_id=run_id, expected_revision=expected_revision, action=authority.SUMMARY)
