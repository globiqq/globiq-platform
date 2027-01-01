"""The approved tables of IC-EP04-062 v1.1.0, IC-EP04-065 v1.0.0 and IC-EP04-072 v1.0.0.

They are code, not configuration: nothing reads a contract file at runtime. A contract test compares
each table with packages/contracts/vs-001. A listed action, path or obligation activates nothing.
"""
from dataclasses import dataclass
from enum import StrEnum

from ..identity.membership.models import Role


class Gate(StrEnum):
    SUMMARY = "SUMMARY"
    SCOPED = "SCOPED"
    INDEPENDENT = "INDEPENDENT"
    MISSING_OWNER_PATH = "MISSING_OWNER_PATH"
    ADMIN_GRANT = "ADMIN_GRANT"
    BLOCKED = "BLOCKED"


class DataPath(StrEnum):
    DATABASE_READ = "DATABASE_READ"
    DATABASE_WRITE = "DATABASE_WRITE"
    RELATIONSHIP = "RELATIONSHIP"
    CACHE = "CACHE"
    STORAGE = "STORAGE"
    SEARCH = "SEARCH"
    AI_RETRIEVAL = "AI_RETRIEVAL"
    JOB_DISPATCH = "JOB_DISPATCH"
    AUDIT = "AUDIT"
    NOTIFICATION = "NOTIFICATION"


class Purpose(StrEnum):
    MEMBERSHIP_ADMINISTRATION = "MEMBERSHIP_ADMINISTRATION"
    ORGANIZATION_ADMINISTRATION = "ORGANIZATION_ADMINISTRATION"
    TRADE_OPERATION = "TRADE_OPERATION"
    DOCUMENT_PROCESSING = "DOCUMENT_PROCESSING"
    INDEPENDENT_REVIEW = "INDEPENDENT_REVIEW"


@dataclass(frozen=True)
class Entry:
    gate: Gate
    roles: frozenset[str]


@dataclass(frozen=True)
class Obligation:
    """What the owner contract of one action says about its audit."""

    operation: str | None  # None: no owner contract names an operation, so the effect stays closed.
    purpose: Purpose
    held: bool = False  # An approved policy holds the operation.


_VIEWERS = frozenset(Role.values)
_WORKERS = frozenset({Role.CONTRIBUTOR.value, Role.REVIEWER.value})
_REVIEWERS = frozenset({Role.REVIEWER.value})


def _entries(gate, roles, *actions):
    return {action: Entry(gate, roles) for action in actions}


ACTIONS = {
    **_entries(Gate.SUMMARY, _VIEWERS, "comparison.lifecycle.read"),
    **_entries(
        Gate.SCOPED, _WORKERS,
        "case.list", "case.create", "case.open", "document.history.read", "document.upload",
        "document.version.commit", "document.version.replace", "document.source.preview",
        "provenance.amendment.submit", "extraction.request", "extraction.status.read",
        "extraction.candidate.read", "extraction.evidence.read", "correction.propose", "comparison.request",
        "comparison.recheck", "comparison.detail.read", "comparison.outcome.read", "finding.detail.read",
    ),
    **_entries(
        Gate.INDEPENDENT, _REVIEWERS,
        "review.field.decide", "review.version.qualify", "review.link.confirm", "finding.disposition.record",
        "provenance.amendment.qualify", "review.hold.resolve", "review.requalify",
    ),
    **_entries(Gate.MISSING_OWNER_PATH, _REVIEWERS, "review.generic"),
    **_entries(
        Gate.ADMIN_GRANT, frozenset(),
        "membership.invite", "organization.profile.update", "membership.list", "membership.invitation.list",
        "membership.invitation.revoke", "membership.role.change", "membership.suspend", "membership.reactivate",
        "membership.remove", "membership.reenroll.invite", "membership.audit.read",
    ),
    **_entries(
        Gate.BLOCKED, frozenset(),
        "document.source.download", "comparison.export", "finding.share", "shipment.certify",
        "maker.history.overwrite", "comparison.autoRerun", "pilot.realDocument.review",
        "membership.role.selfChange", "membership.adminTarget.role.change", "membership.adminGrant.promote",
        "membership.adminGrant.revoke", "membership.adminTarget.suspend", "membership.adminTarget.remove",
        "membership.lastAdmin.bypass", "membership.adminGrant.restore", "organization.recovery.request",
        "organization.recovery.verify", "organization.recovery.execute", "organization.founder.bootstrap",
        "support.trade.override",
    ),
}

OPEN_PATHS = frozenset({
    DataPath.DATABASE_READ, DataPath.DATABASE_WRITE, DataPath.RELATIONSHIP, DataPath.AUDIT,
})  # Every other path is disabled in VS-001, also where an action lists it.

_READ = frozenset({DataPath.DATABASE_READ})
_CHANGE = _READ | {DataPath.DATABASE_WRITE, DataPath.AUDIT}
_LINKED = _CHANGE | {DataPath.RELATIONSHIP}


def _paths(paths, *actions):
    return dict.fromkeys(actions, frozenset(paths))


ACTION_PATHS = {
    **_paths(
        _READ, "comparison.lifecycle.read", "case.list", "case.open", "document.history.read",
        "extraction.status.read", "extraction.candidate.read", "extraction.evidence.read",
        "comparison.detail.read", "comparison.outcome.read", "finding.detail.read", "membership.list",
        "membership.invitation.list", "membership.audit.read",
    ),
    **_paths(_CHANGE, "case.create", "organization.profile.update"),
    **_paths(
        _LINKED, "provenance.amendment.submit", "correction.propose", "review.field.decide",
        "review.version.qualify", "review.link.confirm", "finding.disposition.record",
        "provenance.amendment.qualify", "review.hold.resolve", "review.requalify",
        "membership.invitation.revoke", "membership.role.change", "membership.suspend",
        "membership.reactivate", "membership.remove",
    ),
    **_paths(_LINKED | {DataPath.STORAGE}, "document.upload", "document.version.commit", "document.version.replace"),
    **_paths(_READ | {DataPath.STORAGE}, "document.source.preview"),
    **_paths(_LINKED | {DataPath.JOB_DISPATCH}, "extraction.request", "comparison.request", "comparison.recheck"),
    **_paths(_LINKED | {DataPath.NOTIFICATION}, "membership.invite", "membership.reenroll.invite"),
    **_paths((), "review.generic", *(action for action, entry in ACTIONS.items() if entry.gate is Gate.BLOCKED)),
}

OBLIGATIONS = {
    "case.create": Obligation("O09", Purpose.TRADE_OPERATION),
    "document.upload": Obligation("O12", Purpose.DOCUMENT_PROCESSING),
    "document.version.commit": Obligation("O13", Purpose.DOCUMENT_PROCESSING),
    "document.version.replace": Obligation(None, Purpose.DOCUMENT_PROCESSING),
    "provenance.amendment.submit": Obligation("O31", Purpose.DOCUMENT_PROCESSING),
    "extraction.request": Obligation("O16", Purpose.DOCUMENT_PROCESSING),
    "correction.propose": Obligation("O20", Purpose.TRADE_OPERATION),
    "comparison.request": Obligation("O23", Purpose.TRADE_OPERATION),
    "comparison.recheck": Obligation("O24", Purpose.TRADE_OPERATION),
    "review.field.decide": Obligation("O21", Purpose.INDEPENDENT_REVIEW),
    "review.version.qualify": Obligation(None, Purpose.INDEPENDENT_REVIEW),
    "review.link.confirm": Obligation("O22", Purpose.INDEPENDENT_REVIEW),
    "finding.disposition.record": Obligation("O30", Purpose.INDEPENDENT_REVIEW, held=True),
    "provenance.amendment.qualify": Obligation(None, Purpose.INDEPENDENT_REVIEW),
    "review.hold.resolve": Obligation("O34", Purpose.INDEPENDENT_REVIEW),
    "review.requalify": Obligation(None, Purpose.INDEPENDENT_REVIEW),
    "membership.invite": Obligation("O02", Purpose.MEMBERSHIP_ADMINISTRATION),
    "organization.profile.update": Obligation(None, Purpose.ORGANIZATION_ADMINISTRATION),
    "membership.invitation.revoke": Obligation(None, Purpose.MEMBERSHIP_ADMINISTRATION),
    "membership.role.change": Obligation("O04", Purpose.MEMBERSHIP_ADMINISTRATION),
    "membership.suspend": Obligation("O05", Purpose.MEMBERSHIP_ADMINISTRATION),
    "membership.reactivate": Obligation(None, Purpose.MEMBERSHIP_ADMINISTRATION),
    "membership.remove": Obligation("O05", Purpose.MEMBERSHIP_ADMINISTRATION),
    "membership.reenroll.invite": Obligation(None, Purpose.MEMBERSHIP_ADMINISTRATION),
}


def audit_required(action, operation):
    """True only for the exact pair that an owner contract makes mandatory. Everything else is blocked."""
    entry = OBLIGATIONS.get(action)
    return entry is not None and entry.operation is not None and entry.operation == operation and not entry.held
