"""Own O12/O13 effects. Fixture custody is external to the database commit."""

from struct import unpack
from uuid import uuid4

from django.db import transaction
from django.utils import timezone

from ....platform.audit.intents import Intent, IntentConflict
from ....platform.audit.evidence import Right, record_receipt
from ....platform.audit.services import AppliedDecision, locked_create_receipt, locked_receipt, record_applied
from ....platform.authorization import case_authority, document_authority as rights
from ....platform.authorization.enforcement import LINKED_CHANGE
from ....platform.identity.membership.errors import private_lookup
from ....platform.identity.membership.models import Role
from ....platform.identity.membership.services import Denied, actor_now
from ..cases.models import TradeCase
from ..cases.services import UnresolvedIntent, locked_member
from . import storage_lifecycle
from .models import Document, DocumentVersion, UploadIntent
from .staging import SUCCESSORS, CustodyUnavailable, intake_fixture, lineage_qualified, verify_intake

def _context(request, case_id):
    if not rights.enabled():
        raise Denied
    member = locked_member(request, (Role.CONTRIBUTOR,), "document.upload", LINKED_CHANGE)
    case = _case(member, case_id)
    return member, case


def _case(member, case_id):
    with private_lookup():
        case = TradeCase.objects.filter(pk=case_id, organization_id=member.organization_id).first()
    if case is None:
        raise Denied
    return case


def _qualify(request, member, case, fixture_id, *, commit):
    actor_now(request, member.user_id)
    now = timezone.now()
    case_revision = case_authority.read_grants(member, now, case_id=case.pk).get(case.pk)
    if case_revision is None:
        raise Denied
    actions = (rights.UPLOAD, rights.STORE, rights.COMMIT) if commit else (rights.UPLOAD, rights.STORE)
    return case_revision, tuple(rights.qualified(member, case, fixture_id, action, now) for action in actions)


def _target(case, document_id, expected_version, family, fixture_id):
    if document_id is None:
        return None
    with private_lookup():
        document = Document.objects.filter(
            pk=document_id, organization_id=case.organization_id, case_id=case.pk, family=family,
        ).first()
    if document is None:
        raise Denied
    with private_lookup():
        latest = DocumentVersion.objects.filter(document=document).order_by("-number").first()
    if latest is None or latest.number != expected_version:
        raise IntentConflict("Stale document")
    # The exact current predecessor must be the approved synthetic predecessor.
    predecessor = intake_fixture(latest.fixture_id)
    if (predecessor is None or not lineage_qualified(latest.fixture_id, fixture_id)
            or (latest.organization_id, latest.case_id, latest.digest, latest.byte_count)
            != (case.organization_id, case.pk, predecessor.digest, predecessor.byte_count)):
        raise Denied
    return document


def _family_and_revision(fixture_id, family, expected):
    fixture = intake_fixture(fixture_id)
    if fixture is None or fixture.family != family or fixture.number != expected + 1:
        raise Denied
    if expected and fixture_id not in SUCCESSORS:
        raise Denied
    return fixture


COMMIT_OPERATION = "commit_document_version"


def commit_fields(case_id, upload_id, document_id, number, digest):
    """The exact O13 commit intent field order, shared with lineage qualification."""
    return (case_id, upload_id, document_id, number, *_source_words(digest))


def _bind(member, operation, resource_id, revision, fields, key):
    return Intent.bind(
        key=key, actor_id=member.user_id, membership_id=member.pk, organization_id=member.organization_id,
        operation=operation, purpose=rights.PURPOSE, resource_id=resource_id, resource_revision=revision,
        schema_version=1, fields=fields,
    )


def _source_words(digest):
    return unpack("!8I", bytes.fromhex(digest))


def _check_snapshot(intent, member, case, case_grant, decisions):
    if (intent.membership_id, intent.actor_id, intent.membership_revision, intent.case_revision,
            intent.case_grant_revision, intent.upload_revision, intent.store_revision) != (
        member.pk, member.user_id, member.revision, case.revision, case_grant,
        decisions[0].revision, decisions[1].revision,
    ) or intent.expires_at <= timezone.now():
        raise Denied


def initiate(request, *, case_id, key, fixture_id, family, document_id, expected, reconcile_only=False,
             managed_custody=False):
    fixture = _family_and_revision(fixture_id, family, expected)
    with transaction.atomic(durable=True):
        member, case = _context(request, case_id)
        with private_lookup():  # The case was found, but nothing about it is authorized yet.
            _qualify(request, member, case, fixture_id, commit=False)
        prior = locked_create_receipt(member.user_id, key)
        if prior is None and reconcile_only:
            raise UnresolvedIntent
        upload_id = prior.audit.resource_id if prior is not None else uuid4()
        fields = storage_lifecycle.initiation_fields(case.pk, document_id, expected, fixture.digest, managed_custody)
        intent = _bind(member, "initiate_document_upload", upload_id, 1, fields, key)
        verified = verify_intake(fixture_id, family)
        case_grant, decisions = _qualify(request, member, case, fixture_id, commit=False)
        if prior is not None:
            locked_receipt(intent)
            with private_lookup():
                upload = UploadIntent.objects.filter(pk=upload_id, case_id=case.pk, organization_id=case.organization_id).first()
            if upload is None or prior.effect_id != upload_id:
                raise Denied
            _check_snapshot(upload, member, case, case_grant, decisions)
            return upload_id, False

        # The organization lock serializes version allocation and grant revisions.
        _target(case, document_id, expected, family, fixture_id)
        upload, store = decisions
        UploadIntent.objects.create(
            pk=upload_id, organization_id=case.organization_id, case_id=case.pk, membership_id=member.pk,
            actor_id=member.user_id, membership_revision=member.revision, case_revision=case.revision,
            case_grant_revision=case_grant, document_id=document_id, expected_version=expected, family=family,
            fixture_id=fixture_id, digest=verified.digest, byte_count=verified.byte_count,
            upload_revision=upload.revision, store_revision=store.revision,
            expires_at=min(upload.expires_at, store.expires_at),
        )
        applied = record_applied(intent, AppliedDecision(uuid4(), member.revision, upload.revision, 1, upload_id))
        record_receipt(request, "document.upload", "O12", applied, Right.signed(upload))
        return upload_id, True


def _verify_commit_source(upload):
    if storage_lifecycle.is_managed(upload):
        storage_lifecycle.verified_for_commit(upload)
    else:
        verify_intake(upload.fixture_id, upload.family)


def commit(request, *, upload_id, key, reconcile_only=False):
    with transaction.atomic(durable=True):
        if not rights.enabled():
            raise Denied
        member = locked_member(request, (Role.CONTRIBUTOR,), "document.version.commit", LINKED_CHANGE)
        with private_lookup():
            upload = UploadIntent.objects.filter(
                pk=upload_id, organization_id=member.organization_id, membership_id=member.pk, actor_id=member.user_id,
            ).first()
        if upload is None:
            raise Denied
        case = _case(member, upload.case_id)
        fixture = _family_and_revision(upload.fixture_id, upload.family, upload.expected_version)
        if (upload.digest, upload.byte_count) != (fixture.digest, fixture.byte_count):
            raise CustodyUnavailable

        with private_lookup():
            case_grant, decisions = _qualify(request, member, case, upload.fixture_id, commit=True)
        _check_snapshot(upload, member, case, case_grant, decisions)
        version_id = upload.version_id
        number = upload.expected_version + 1
        fields = commit_fields(case.pk, upload.pk, upload.document_id, number, fixture.digest)
        intent = _bind(member, COMMIT_OPERATION, version_id, number, fields, key)
        prior = locked_receipt(intent)
        if prior is None and reconcile_only:
            raise UnresolvedIntent
        if prior is not None:
            if prior.effect_id != version_id or not DocumentVersion.objects.filter(
                pk=version_id, organization_id=case.organization_id, case_id=case.pk, intent=upload,
                digest=fixture.digest, number=number,
            ).exists():
                raise CustodyUnavailable
            _verify_commit_source(upload)
            case_grant, decisions = _qualify(request, member, case, upload.fixture_id, commit=True)
            _check_snapshot(upload, member, case, case_grant, decisions)
            return

        if DocumentVersion.objects.filter(intent=upload).exists():
            raise IntentConflict("Version intent already committed")
        document = _target(case, upload.document_id, upload.expected_version, upload.family, upload.fixture_id)
        # Rehash bounded local bytes after the locks and immediately before effect.
        _verify_commit_source(upload)
        case_grant, decisions = _qualify(request, member, case, upload.fixture_id, commit=True)
        _check_snapshot(upload, member, case, case_grant, decisions)
        if document is None:
            document = Document.objects.create(
                pk=upload.new_document_id, organization_id=case.organization_id, case_id=case.pk, family=upload.family,
            )
        grant = decisions[-1]
        DocumentVersion.objects.create(
            pk=version_id, organization_id=case.organization_id, case_id=case.pk, document=document, intent=upload,
            number=number, fixture_id=upload.fixture_id, digest=fixture.digest, byte_count=fixture.byte_count,
            maker_actor_id=member.user_id, maker_membership_id=member.pk, commit_revision=grant.revision,
        )
        applied = record_applied(intent, AppliedDecision(uuid4(), member.revision, grant.revision, number, version_id))
        record_receipt(request, "document.version.commit", "O13", applied, Right.signed(grant))
