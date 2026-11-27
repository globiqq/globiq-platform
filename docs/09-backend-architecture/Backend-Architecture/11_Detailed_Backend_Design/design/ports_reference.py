"""Stage11 candidate Python typing sketch. NOT a running Globiq backend or auth module.
No framework, persistence, credential or compliance guarantee is implemented here.
"""
from dataclasses import dataclass
from typing import Protocol, Literal, Mapping, Sequence

Decision = Literal["ALLOW", "DENY", "UNKNOWN"]
Reliance = Literal["QUALIFIED", "HELD", "UNKNOWN"]

@dataclass(frozen=True)
class TrustedActor:
    user_id: str
    membership_id: str
    organization_id: str
    operational_role: str | None
    admin_grant_active: bool
    security_locked: bool

@dataclass(frozen=True)
class ActionContext:
    actor: TrustedActor
    action: str
    resource_id: str
    purpose: str
    policy_revision: str
    expected_revision: int

@dataclass(frozen=True)
class AuthorizationResult:
    decision: Decision
    policy_revision: str
    safe_reason: str
    rights_decision_ref: str | None

class AuthorizerPort(Protocol):
    def evaluate(self, ctx: ActionContext) -> AuthorizationResult: ...

class CurrentReliancePort(Protocol):
    def evaluate(self, organization_id: str, decision_refs: Sequence[str],
                 expected_hold_revision: int) -> Reliance: ...

class UnitOfWork(Protocol):
    def __enter__(self) -> 'UnitOfWork': ...
    def __exit__(self, exc_type, exc, tb) -> None: ...
    def assert_current_eligibility(self, ctx: ActionContext) -> None: ...
    def write_immutable_decision(self, kind: str, payload: Mapping) -> str: ...
    def write_required_audit(self, payload: Mapping) -> None: ...
    def record_idempotency(self, key: str, digest: str, result_ref: str) -> None: ...
    def commit(self) -> None: ...

class ExtractionAdapter(Protocol):
    def request_candidates(self, authorized_version_ref: str, version_digest: str,
                           attempt_ref: str) -> str: ...

# Importing this file must never perform a protected action or issue a network call.
