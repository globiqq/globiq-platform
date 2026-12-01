"""Bind deduplication to a validated command and the owner's trusted context."""

from dataclasses import dataclass, replace
import hashlib
import json
import re
from uuid import UUID


class InvalidIntent(ValueError):
    """An intent field is outside the supported, bounded input shape."""


class IntentConflict(Exception):
    """The key already identifies a different or already committed intent."""


_OPERATION = re.compile(r"[a-z][a-z0-9_]{0,47}")
EXTRACTION_RESULT = "accept_worker_extraction_result"
_MAX_REVISION = (1 << 63) - 1


def positive_revision(value):
    return type(value) is int and 0 < value <= _MAX_REVISION


def intent_key_digest(key):
    if type(key) is not str or len(key) != 36:
        raise InvalidIntent("Invalid intent key")
    try:
        key_id = UUID(key)
    except ValueError:
        raise InvalidIntent("Invalid intent key") from None
    if key_id.version != 4 or str(key_id) != key:
        raise InvalidIntent("Invalid intent key")
    return hashlib.sha256(key.encode("ascii")).hexdigest()


def canonical_digest(schema_version, fields):
    """Use the owning command's fixed field order; accept only typed scalars.

    A command must validate its exact field names, cardinality and semantics
    before calling. Arbitrary JSON and text are outside this interface.
    """
    if not positive_revision(schema_version) or type(fields) is not tuple or len(fields) > 32:
        raise InvalidIntent("Invalid canonical shape")
    values = []
    for value in fields:
        if type(value) is UUID:
            values.append(str(value))
        elif value is None or type(value) is bool or positive_revision(value) or type(value) is int and value == 0:
            values.append(value)
        else:
            raise InvalidIntent("Invalid canonical field")
    encoded = json.dumps([schema_version, values], separators=(",", ":")).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class Intent:
    """Server-bound values. Only key and command fields originate with a caller."""

    actor_id: int
    membership_id: UUID | None
    organization_id: UUID
    operation: str
    purpose: str
    resource_id: UUID
    resource_revision: int
    key_digest: str
    payload_digest: str
    origin_receipt_id: UUID | None = None
    execution_generation: int | None = None

    @classmethod
    def bind(cls, *, key, actor_id, membership_id, organization_id, operation, purpose,
             resource_id, resource_revision, schema_version, fields):
        if operation == EXTRACTION_RESULT:
            raise InvalidIntent("Service attribution required")
        return cls._bind(key, actor_id, membership_id, organization_id, operation, purpose,
                         resource_id, resource_revision, schema_version, fields)

    @classmethod
    def bind_extraction_result(cls, *, key, actor_id, organization_id, origin_receipt_id, generation,
                               purpose, resource_id, resource_revision, schema_version, fields):
        if type(origin_receipt_id) is not UUID or not positive_revision(generation):
            raise InvalidIntent("Invalid extraction execution provenance")
        intent = cls._bind(key, actor_id, origin_receipt_id, organization_id, EXTRACTION_RESULT, purpose,
                           resource_id, resource_revision, schema_version, fields)
        return replace(intent, membership_id=None, origin_receipt_id=origin_receipt_id, execution_generation=generation)

    @classmethod
    def _bind(cls, key, actor_id, scope_ref, organization_id, operation, purpose,
              resource_id, resource_revision, schema_version, fields):
        key_digest = intent_key_digest(key)
        if (not positive_revision(actor_id) or not positive_revision(resource_revision)
                or any(type(ref) is not UUID for ref in (scope_ref, organization_id, resource_id))
                or any(type(value) is not str or _OPERATION.fullmatch(value) is None
                       for value in (operation, purpose))):
            raise InvalidIntent("Invalid intent scope")
        return cls(actor_id, scope_ref, organization_id, operation, purpose, resource_id, resource_revision,
                   key_digest, canonical_digest(schema_version, fields))
