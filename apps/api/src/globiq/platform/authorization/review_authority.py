"""BE-M06 trusted facts seam. No operational issuer is commissioned."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


PROPOSE = "propose_field_correction"
CONFIRM = "confirm_field_review"
READ = "review_read"
PURPOSE = "internal_synthetic_field_review"
ISSUER = "founder-backend-lead-synthetic-test-authority"
POLICY = 1
FIELD_EVIDENCE_DIGEST = "efcf82cec3e18d6b603f2e4bd2e0ea2e389d87e8467cf645b38f7cbef1670664"


@dataclass(frozen=True)
class Validity:
    revision: int
    effective_at: datetime
    expires_at: datetime
    revoked: bool = False

    def current(self, now):
        return (
            type(self.revision) is int and self.revision > 0 and self.revoked is False
            and self.effective_at <= now < self.expires_at
        )


@dataclass(frozen=True)
class PersonBinding:
    actor_id: int
    person_id: UUID
    membership_id: UUID
    membership_revision: int
    identity_revision: int
    evidence_ref: UUID


@dataclass(frozen=True)
class Right:
    actor: PersonBinding
    operation: str
    purpose: str
    field: str
    validity: Validity


@dataclass(frozen=True)
class Evidence:
    ref: UUID
    digest: str
    source_digest: str
    attempt_id: UUID
    result_digest: str
    candidate_id: int
    field: str
    original_quantity: int
    corrected_quantity: int
    unit: str
    reviewer_person_id: UUID


@dataclass(frozen=True)
class Facts:
    # One immutable exact-scope authority snapshot. Every constituent fact is
    # qualified by the trusted issuer for this tuple, never supplied by a caller.
    scope: tuple[UUID, UUID, UUID, UUID]
    issuer: str
    maker_decision_ref: UUID
    maker_history_revision: int
    makers: tuple[PersonBinding, ...]
    maker_validity: Validity
    complete: bool
    grants: tuple[Right, ...]
    evidence: Evidence


def qualified_facts(scope, actor_id):
    """Only a disposable test adapter can supply B1 facts for this slice."""
    return None
