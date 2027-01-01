"""Managed synthetic custody tied to the existing upload and audit records."""

from enum import StrEnum
import hashlib
from struct import unpack
from uuid import UUID, uuid4

from django.conf import settings
from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest

from ....platform.audit.intents import IntentConflict, canonical_digest
from ....platform.audit.models import CommittedIntent
from ....platform.audit.services import AppliedDecision, locked_create_receipt, locked_receipt, record_applied
from ....platform.authorization import document_authority
from ....platform.authorization.enforcement import InternalOperation
from ....platform.identity.membership.models import Role
from ....platform.identity.membership.services import Denied
from ..cases.services import UnresolvedIntent, locked_member
from .models import DocumentVersion, UploadIntent
from .private_source import CustodyUnavailable, read_sealed, seal_copy
from .staging import FIXTURES, read_verified, verify_bytes

CUSTODIAN = "globiq_private_storage_custodian"
SEAL = "seal_private_source"


class Reconciliation(StrEnum):
    QUARANTINED = "QUARANTINED"
    UNAVAILABLE = "UNAVAILABLE"
    SEALED = "SEALED"
    COMMITTED = "COMMITTED"
    UNKNOWN = "UNKNOWN"


def enabled():
    return settings.SYNTHETIC_ORG_BOOTSTRAP and bool(settings.PRIVATE_STORAGE_ROOT)


def _require_custodian():
    if not enabled() or connection.vendor != "postgresql":
        raise Denied
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_user, current_setting('transaction_isolation')")
        if cursor.fetchone() != (CUSTODIAN, "read committed"):
            raise Denied


def _fixture(upload):
    fixture = FIXTURES.get(upload.fixture_id)
    if fixture is None or (fixture.family, fixture.number, fixture.digest, fixture.byte_count) != (
        upload.family, upload.expected_version + 1, upload.digest, upload.byte_count,
    ):
        raise CustodyUnavailable
    return fixture


def _seal_fields(upload, identity):
    return (upload.case_id, upload.document_id, upload.version_id, upload.expected_version + 1,
            *unpack("!8I", bytes.fromhex(upload.digest)), upload.byte_count,
            *unpack("!8I", hashlib.sha256(repr(identity).encode("ascii")).digest()))


def initiation_fields(case_id, document_id, revision, digest, managed):
    legacy = (case_id, document_id, revision, *unpack("!8I", bytes.fromhex(digest)))
    return legacy + (True,) if managed else legacy


def _receipts(upload, operation, resource_id, revision, effect_id):
    return list(CommittedIntent.objects.using(upload._state.db).filter(
        actor_id=upload.actor_id, audit__actor_id=upload.actor_id, audit__membership_id=upload.membership_id,
        audit__organization_id=upload.organization_id, audit__resource_id=resource_id,
        audit__resource_revision=revision, audit__operation=operation, audit__purpose=document_authority.PURPOSE,
        effect_id=effect_id,
    )[:2])


def _seal_receipt(upload):
    proofs = _receipts(upload, SEAL, upload.pk, 1, upload.pk)
    if len(proofs) > 1:
        raise CustodyUnavailable
    return proofs[0] if proofs else None


def is_managed(upload):
    """Resolve the immutable custody mode from the original O12 receipt."""
    records = _receipts(upload, "initiate_document_upload", upload.pk, 1, upload.pk)
    if len(records) != 1:
        raise CustodyUnavailable
    try:
        for managed in (True, False):
            fields = initiation_fields(upload.case_id, upload.document_id, upload.expected_version,
                                       upload.digest, managed)
            if records[0].payload_digest == canonical_digest(1, fields):
                return managed
    except (ValueError, TypeError):
        raise CustodyUnavailable from None
    raise CustodyUnavailable


def _read(upload, *, sync=False):
    fixture = _fixture(upload)
    data, identity = read_sealed(upload.pk, fixture.byte_count, sync=sync)
    verify_bytes(upload.fixture_id, upload.family, fixture, data)
    return data, identity


def verified_for_commit(upload):
    proof = _seal_receipt(upload)
    if not is_managed(upload) or proof is None:
        raise CustodyUnavailable
    data, identity = _read(upload)
    if proof.payload_digest != canonical_digest(1, _seal_fields(upload, identity)):
        raise CustodyUnavailable
    return data


def read_committed(version):
    """Read the specific managed object under the owning source-access lock."""
    upload = version.intent
    _fixture(upload)
    if (version.pk, version.organization_id, version.case_id, version.document_id, version.fixture_id, version.digest,
            version.byte_count, version.number, version.document.family) != (
        upload.version_id, upload.organization_id, upload.case_id, upload.document_id or upload.new_document_id,
        upload.fixture_id, upload.digest, upload.byte_count, upload.expected_version + 1, upload.family,
    ):
        raise CustodyUnavailable
    receipts = _receipts(upload, "commit_document_version", version.pk, version.number, version.pk)
    fields = (upload.case_id, upload.pk, upload.document_id, version.number,
              *unpack("!8I", bytes.fromhex(upload.digest)))
    if len(receipts) != 1 or receipts[0].payload_digest != canonical_digest(1, fields):
        raise CustodyUnavailable
    return verified_for_commit(upload)


def begin(request, *, case_id, key, fixture_id, family, document_id=None, expected=0, reconcile_only=False):
    """Internal managed initiation. Public legacy intake cannot set the mode."""
    from . import services

    if not enabled() or not isinstance(request, HttpRequest) or fixture_id not in FIXTURES:
        raise Denied
    return services.initiate(
        request, case_id=case_id, key=key, fixture_id=fixture_id, family=family, document_id=document_id,
        expected=expected, reconcile_only=reconcile_only, managed_custody=True,
    )


def _locked_upload(request, upload_id):
    if not isinstance(request, HttpRequest) or type(upload_id) is not UUID:
        raise Denied
    _require_custodian()
    member = locked_member(request, (Role.CONTRIBUTOR,), InternalOperation.STORAGE_LIFECYCLE)
    upload = UploadIntent.objects.filter(
        pk=upload_id, organization_id=member.organization_id, membership_id=member.pk, actor_id=member.user_id,
    ).first()
    return member, upload if upload is not None and is_managed(upload) else None


def seal(request, *, upload_id, key, reconcile_only=False):
    """Seal under restricted custody and record the audit and receipt on the same DB transaction."""
    from . import services

    with transaction.atomic(durable=True):
        member, upload = _locked_upload(request, upload_id)
        if upload is None:
            raise Denied
        case = services._case(member, upload.case_id)

        def qualify():
            access, decisions = services._qualify(request, member, case, upload.fixture_id, commit=False)
            services._check_snapshot(upload, member, case, access, decisions)
            return decisions[-1].revision

        grant_revision = qualify()
        prior = locked_create_receipt(member.user_id, key)
        if prior is not None:
            if prior.audit.operation != SEAL or prior.effect_id != upload.pk:
                raise IntentConflict("Intent does not match")
            _, identity = _read(upload)
            intent = services._bind(member, SEAL, upload.pk, 1, _seal_fields(upload, identity), key)
            locked_receipt(intent)
            proof = _seal_receipt(upload)
            if proof is None or prior.pk != proof.pk:
                raise CustodyUnavailable
            qualify()
            return
        if reconcile_only:
            raise UnresolvedIntent
        if _seal_receipt(upload) is not None or DocumentVersion.objects.filter(intent=upload).exists():
            raise IntentConflict("Source already sealed")
        _fixture(upload)
        _, data = read_verified(upload.fixture_id, upload.family)
        qualify()
        seal_copy(upload.pk, data)
        _, identity = _read(upload, sync=True)
        if qualify() != grant_revision:
            raise Denied
        intent = services._bind(member, SEAL, upload.pk, 1, _seal_fields(upload, identity), key)
        record_applied(intent, AppliedDecision(uuid4(), member.revision, grant_revision, 1, upload.pk))


def reconcile(request, *, upload_id):
    """Observe custody and database evidence. No repair, deletion or publication."""
    from . import services

    try:
        with transaction.atomic(durable=True):
            member, upload = _locked_upload(request, upload_id)
            if upload is None:
                return Reconciliation.QUARANTINED
            case = services._case(member, upload.case_id)
            access, decisions = services._qualify(request, member, case, upload.fixture_id, commit=False)
            services._check_snapshot(upload, member, case, access, decisions)
            version = DocumentVersion.objects.select_related("intent", "document").filter(intent=upload).first()
            if version is not None:
                read_committed(version)
                return Reconciliation.COMMITTED
            if _receipts(upload, "commit_document_version", upload.version_id, upload.expected_version + 1,
                         upload.version_id):
                return Reconciliation.UNKNOWN
            if _seal_receipt(upload) is None:
                return Reconciliation.QUARANTINED
            verified_for_commit(upload)
            return Reconciliation.SEALED
    except CustodyUnavailable:
        return Reconciliation.UNAVAILABLE
    except DatabaseError:
        return Reconciliation.UNKNOWN
