"""Who may verify one evidence record. Nobody is appointed yet, so every question is refused.

US-072 needs a least-privilege reader that its owner appoints. An Admin Grant or the Reviewer role is
not one. There is no route.
"""
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ReaderScope:
    evidence_id: UUID
    organization_id: UUID
    purpose: str


def current_scope(request, evidence_id, organization_id, purpose):
    """Uncommissioned. Only a test binding can supply a scope."""
    return None
