"""VS-001 authorization policy: IC-EP04-062, 063, 065, 071 and the list of 072, without a database.

SimpleTestCase forbids every query. These cases prove the decision tables and the HTTP layer only. Locks, the final
check, tenant isolation and evidence are proven on a real PostgreSQL elsewhere. A pass here is never product evidence.

Run (needs apps/api/requirements.lock):
    PYTHONPATH=apps/api/src python3 -m unittest discover -s tests/integration/vs001_session -v
"""
import ast
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from importlib import import_module
from itertools import product
import logging
import re
from types import SimpleNamespace
import unittest
from unittest import mock
from uuid import UUID, uuid4

from test_session_routes import REPO, load  # Also prepares Django.

from django.apps import apps  # noqa: E402
from django.db import OperationalError  # noqa: E402
from django.http import HttpResponse  # noqa: E402
from django.test import RequestFactory, SimpleTestCase, override_settings  # noqa: E402
from django.urls import get_resolver  # noqa: E402

from globiq.capabilities.trade_execution.cases import views as case_views  # noqa: E402
from globiq.config.database import POOL, pooled  # noqa: E402
from globiq.platform.audit import evidence, refusals  # noqa: E402
from globiq.platform.audit.evidence_models import AuthorizationEvidence, RefusalSignal  # noqa: E402
from globiq.platform.authorization import denial, enforcement, registry  # noqa: E402
from globiq.platform.authorization.eligibility import (  # noqa: E402
    Basis, Eligibility, Outcome, Reason, TenantScope, evaluate, fits, issue_scope, same_person, scope_fits,
)
from globiq.platform.authorization.registry import ACTIONS, ACTION_PATHS, OBLIGATIONS, DataPath  # noqa: E402
from globiq.platform.authorization import trusted_context as context  # noqa: E402
from globiq.platform.identity import tenancy  # noqa: E402
from globiq.platform.identity.membership.errors import AuthorityUnavailable, Denied, SessionEnded  # noqa: E402
from globiq.platform.identity.middleware import private  # noqa: E402

INTERNAL = "contracts/internal/"
ROLES = (None, "VIEWER", "CONTRIBUTOR", "REVIEWER")
OPERATION = object()

# Every public path and its view. The two paths marked closed always refuse (UnapprovedReadView).
ROUTES = {
    "auth/csrf/": "CsrfView",
    "auth/login/": "LoginView",
    "auth/session/": "CurrentSessionView",
    "auth/logout/": "LogoutView",
    "auth/context/": "CurrentContextView",
    "membership/organizations/": "OrganizationsView",
    "membership/organizations/<uuid:org_id>/invitations/": "InviteView",
    "membership/invitations/accept/": "AcceptView",
    "membership/organizations/<uuid:org_id>/members/<uuid:member_id>/role/": "RoleView",
    "membership/organizations/<uuid:org_id>/members/<uuid:member_id>/status/": "StatusView",
    "api/v1/trade-cases": "CasesView",
    "api/v1/trade-cases/<uuid:case_id>": "CaseDetailView",
    "api/v1/trade-cases/<uuid:case_id>/document-uploads": "UploadView",
    "api/v1/document-uploads/<uuid:upload_id>/commit": "CommitView",
    "api/v1/comparison-runs/<uuid:run_id>/revisions/<int:revision>/detail": "ComparisonDetailView",
    "api/v1/comparison-runs/<uuid:run_id>/revisions/<int:revision>/lifecycle-summary": "ComparisonSummaryView",
    "api/v1/findings/<uuid:finding_id>/revisions/<int:revision>": "FindingView",
    "api/v1/trade-cases/<uuid:case_id>/documents/<uuid:document_id>/versions/<uuid:version_id>/metadata": "VersionMetadataView",  # Closed.
    "api/v1/trade-cases/<uuid:case_id>/version-scope-links": "LinkStateView",  # Closed.
}

# Written by hand from the stories, and never derived from the product table.
BOTH = """case.list case.create case.open document.history.read document.upload document.version.commit
    document.version.replace document.source.preview provenance.amendment.submit extraction.request
    extraction.status.read extraction.candidate.read extraction.evidence.read correction.propose comparison.request
    comparison.recheck comparison.detail.read comparison.outcome.read finding.detail.read""".split()
INDEPENDENT = """review.field.decide review.version.qualify review.link.confirm finding.disposition.record
    provenance.amendment.qualify review.hold.resolve review.requalify""".split()
ADMIN = """membership.invite organization.profile.update membership.list membership.invitation.list
    membership.invitation.revoke membership.role.change membership.suspend membership.reactivate membership.remove
    membership.reenroll.invite membership.audit.read""".split()
CLOSED = """document.source.download comparison.export finding.share shipment.certify maker.history.overwrite
    comparison.autoRerun pilot.realDocument.review membership.role.selfChange membership.adminTarget.role.change
    membership.adminGrant.promote membership.adminGrant.revoke membership.adminTarget.suspend
    membership.adminTarget.remove membership.lastAdmin.bypass membership.adminGrant.restore
    organization.recovery.request organization.recovery.verify organization.recovery.execute
    organization.founder.bootstrap support.trade.override""".split()
EVERY = ["comparison.lifecycle.read", *BOTH, *INDEPENDENT, "review.generic", *ADMIN, *CLOSED]


def expected(action, role, grant):
    if action in CLOSED:
        return "DENY", "DISABLED"
    if action in ADMIN:
        return ("ELIGIBLE", "ADMIN_GRANT_MATCH") if grant else ("DENY", "GRANT_REQUIRED")
    if action == "comparison.lifecycle.read":
        allowed = role is not None
    elif action in BOTH:
        allowed = role in ("CONTRIBUTOR", "REVIEWER")
    else:
        allowed = role == "REVIEWER"
    if not allowed:
        return "DENY", "ROLE_MISMATCH"
    return ("UNKNOWN", "OWNER_PATH_REQUIRED") if action == "review.generic" else ("ELIGIBLE", "ROLE_MATCH")


def person(role="CONTRIBUTOR", grant=False, **facts):
    return context.TrustedActor(**{
        "user_id": 1042, "person_evidence": "QUALIFIED", "person_id": UUID("34d4497f-f86e-461c-b691-0ed65137b71b"),
        "organization_id": UUID("a43d5e27-8489-4a11-b78c-c45578b30001"),
        "membership_id": UUID("b6309d24-fcbc-41cb-9f73-3d640b5e0001"), "membership_revision": 7,
        "operational_role": role, "admin_grant": grant,
        "checked_at": datetime(2026, 12, 24, 8, tzinfo=timezone.utc), **facts,
    })


def resolved(role="CONTRIBUTOR", grant=False, **facts):
    return context.Resolution(context.Outcome.RESOLVED, actor=person(role, grant, **facts))


REFUSED = context.Resolution(context.Outcome.DENY, context.Reason.SESSION_INVALID)
UNREADABLE = context.Resolution(context.Outcome.UNKNOWN, context.Reason.AUTHORITY_UNAVAILABLE)


def able(action):
    """A context with the authority that the action asks for, if anybody can have it."""
    return resolved("REVIEWER", True) if action not in ADMIN else resolved(None, True)


class ContractTables(SimpleTestCase):
    def test_the_registry_equals_the_contract(self):
        contract = load(INTERNAL + "ic-ep04-062.v1.1.registry.json")
        self.assertEqual({a: (e.gate.value, set(e.roles)) for a, e in ACTIONS.items()},
                         {row["action"]: (row["gate"], set(row["roles"])) for row in contract["actions"]})
        self.assertEqual((len(ACTIONS), set(ACTIONS)), (59, set(EVERY)))

    def test_the_paths_equal_the_contract(self):
        contract = load(INTERNAL + "ic-ep04-065.v1.paths.json")
        self.assertEqual({a: {p.value for p in paths} for a, paths in ACTION_PATHS.items()},
                         {row["action"]: set(row["allowedPaths"]) for row in contract["actions"]})
        self.assertEqual({p.value: p in registry.OPEN_PATHS for p in DataPath},
                         {row["path"]: row["status"] == "DEFINED_OWNER_GUARDS_REQUIRED" for row in contract["paths"]})

    def test_the_obligations_equal_the_contract(self):
        """QA-EP04-072-04, 05 and 26: the exact pair decides, in both directions."""
        contract = load(INTERNAL + "ic-ep04-072.v1.audit-policy.json")["actions"]
        self.assertEqual(
            {a: (o.operation, o.purpose.value, o.held) for a, o in OBLIGATIONS.items()},
            {row["action"]: (row["ownerOperation"], row["purpose"], row["qualification"] == "BLOCKED_POLICY")
             for row in contract})
        operations = {o.operation for o in OBLIGATIONS.values()} | {"O01", "O99", ""}
        required = {(a, o) for a in EVERY for o in operations if registry.audit_required(a, o)}
        self.assertEqual(len(required), 15)
        self.assertEqual({a for a, _ in required}, {
            row["action"] for row in contract
            if row["auditRequirement"] == "MANDATORY" and row["qualification"] != "BLOCKED_POLICY"})
        self.assertFalse(registry.audit_required("finding.disposition.record", "O30"))
        self.assertFalse(registry.audit_required("case.open", None))

    def test_the_kept_policies_are_the_bound_obligations(self):
        """Migration 0019 keeps revision 1 of each obligation that the product binds, and no other."""
        kept = import_module("globiq.platform.identity.migrations.0019_authorization_evidence").POLICIES
        for action, *terms in kept:
            self.assertEqual((*terms, terms[1] == "OPERATIONAL_ROLE"), evidence.policy_terms(action), action)
            self.assertTrue(registry.audit_required(action, terms[0]), action)
        self.assertEqual(set(evidence.AUDIT_OPERATIONS), set(evidence.EFFECTS))
        required = {action for action in OBLIGATIONS if registry.audit_required(action, OBLIGATIONS[action].operation)}
        self.assertEqual(required - {action for action, *_ in kept}, {"review.hold.resolve"})  # The product has no such command.
        self.assertEqual({action for action, *_ in kept} - set(evidence.EFFECTS),
                         {"membership.invite", "membership.role.change", "membership.suspend", "membership.remove"})

    def test_the_evidence_and_the_signal_are_closed(self):
        """QA-EP04-072-06, 07 and 18: a field outside the list refuses the whole record."""
        schema = load(INTERNAL + "ic-ep04-072.v1.schema.json")["$defs"]
        event = {"eventId": "id", "correlationId": "correlation_id", "recordedAt": "recorded_at",
                 "category": "category", "outcome": "outcome"}
        self.assertEqual(set(schema["denialEvent"]["properties"]), {*event, "actor"})
        self.assertEqual({field.name for field in RefusalSignal._meta.fields},
                         {*event.values(), "user_id", "organization_id", "membership_id"})
        for extra in ("token", "target", "resource_id_requested", "kind", "worker"):
            with self.assertRaises(TypeError):
                AuthorizationEvidence(**{extra: "x"})
            with self.assertRaises(TypeError):
                RefusalSignal(**{extra: "x"})
            with self.assertRaises(TypeError):
                refusals.signal(None, refusals.Category.AUTHORIZATION, **{extra: "x"})
        with self.assertRaises(ValueError):
            refusals.signal(None, "SOMETHING")

    def test_the_safe_replies_equal_the_contract(self):
        table = load("contracts/mixed/ic-ep04-071.v1.map.json")["mapping"]
        for name, row in table.items():
            reply = getattr(denial, name)
            self.assertEqual((reply.status, reply.body), (row["status"], row["body"]), name)


class EligibilityMatrix(SimpleTestCase):
    def test_472_combinations(self):
        """QA-EP04-062-04 and 05."""
        counted = Counter()
        for action, role, grant in product(EVERY, ROLES, (False, True)):
            answer = evaluate(action, resolved(role, grant))
            self.assertEqual((answer.outcome, answer.reason), expected(action, role, grant), (action, role, grant))
            self.assertEqual(answer.basis, {"ROLE_MATCH": Basis.OPERATIONAL_ROLE,
                                            "ADMIN_GRANT_MATCH": Basis.ADMIN_GRANT}.get(answer.reason))
            counted[answer.outcome.value] += 1
        self.assertEqual(counted, {"ELIGIBLE": 140, "DENY": 330, "UNKNOWN": 2})

    def test_258_pairs_where_the_other_authority_changes_nothing(self):
        """QA-EP04-062-06: a grant never answers for a role, and a role never for a grant."""
        pairs = 0
        for action in EVERY:
            if action in ADMIN:
                variants = [[resolved(role, grant) for role in ROLES] for grant in (False, True)]
            elif action not in CLOSED:
                variants = [[resolved(role, grant) for grant in (False, True)] for role in ROLES]
            else:
                continue
            for group in variants:
                answers = [evaluate(action, item) for item in group]
                self.assertEqual(len(set(answers)), 1, action)
                pairs += len(group) - 1
        self.assertEqual(pairs, 28 * 4 + 11 * 2 * 3)  # Every action that anybody can hold.
        # The closed actions give one answer to all eight.
        for action in CLOSED:
            self.assertEqual(len({evaluate(action, resolved(r, g)) for r in ROLES for g in (False, True)}), 1)
            pairs += 4
        self.assertEqual(pairs, 258)

    def test_the_order_of_the_answers(self):
        """QA-EP04-062-10 and 11."""
        for action in ("case.open", "unregistered", "comparison.export"):
            for actions in (ACTIONS, None):
                self.assertEqual(evaluate(action, REFUSED, actions=actions), Eligibility(Outcome.DENY, Reason.CONTEXT_DENIED))
                self.assertEqual(evaluate(action, UNREADABLE, actions=actions),
                                 Eligibility(Outcome.UNKNOWN, Reason.CONTEXT_UNKNOWN))
            self.assertEqual(evaluate(action, resolved(), actions=None),
                             Eligibility(Outcome.UNKNOWN, Reason.POLICY_UNAVAILABLE))

    def test_near_miss_names_are_not_registered(self):
        """QA-EP04-062-09."""
        for name in ("archive", "case", "CASE.OPEN", "case.open ", " case.open", "case.open\n", "case.*"):
            for role in ROLES:
                self.assertEqual(evaluate(name, resolved(role, True)), Eligibility(Outcome.DENY, Reason.UNREGISTERED))

    def test_malformed_input_gets_no_answer(self):
        """QA-EP04-062-19 and 063-27. The input has no place for a founder, a staff flag or a claimed role."""
        good = resolved()
        for action, facts in (
            ("", good), (None, good), ("x" * 101, good), ("case.open", None), ("case.open", {"outcome": "RESOLVED"}),
            ("case.open", context.Resolution(context.Outcome.RESOLVED)),
            ("case.open", context.Resolution(context.Outcome.DENY, context.Reason.SESSION_INVALID, person())),
            ("case.open", resolved("ADMIN")), ("case.open", resolved(grant=None)), ("case.open", resolved(grant="true")),
        ):
            with self.assertRaises(TypeError):
                evaluate(action, facts)
        for extra in ("is_founder", "is_staff", "role"):
            with self.assertRaises(TypeError):
                replace(person(), **{extra: True})

    def test_an_answer_counts_only_for_its_own_action_and_actor(self):
        """QA-EP04-063-28."""
        detail, invite = "comparison.detail.read", "membership.invite"
        self.assertTrue(fits(evaluate(detail, resolved()), detail, resolved()))
        by_role = Eligibility(Outcome.ELIGIBLE, Reason.ROLE_MATCH, Basis.OPERATIONAL_ROLE)
        by_grant = Eligibility(Outcome.ELIGIBLE, Reason.ADMIN_GRANT_MATCH, Basis.ADMIN_GRANT)
        self.assertFalse(fits(by_grant, detail, resolved(grant=True)))
        self.assertFalse(fits(by_role, invite, resolved(grant=True)))
        self.assertFalse(fits(by_role, detail, resolved("VIEWER")))
        self.assertFalse(fits(Eligibility(Outcome.ELIGIBLE, Reason.ROLE_MATCH, Basis.ADMIN_GRANT), detail, resolved()))
        self.assertFalse(fits(SimpleNamespace(outcome="ALLOW"), detail, resolved()))
        self.assertNotIn("ALLOW", {item.value for item in Outcome})

    def test_one_person_with_two_accounts(self):
        """QA-EP04-063-16."""
        actor, other = person(), uuid4()
        self.assertTrue(same_person(actor, actor.user_id, other, "UNKNOWN", None))
        self.assertTrue(same_person(actor, 7, actor.membership_id, "UNKNOWN", None))
        self.assertTrue(same_person(actor, 7, other, "QUALIFIED", actor.person_id))
        self.assertFalse(same_person(actor, 7, other, "QUALIFIED", uuid4()))
        self.assertFalse(same_person(actor, 7, other, "UNKNOWN", actor.person_id))
        nobody = replace(actor, person_evidence="UNKNOWN", person_id=None)
        self.assertFalse(same_person(nobody, 7, other, "UNKNOWN", None))


class ScopeMatrix(SimpleTestCase):
    def ask(self, action, path, facts, **policy):
        answer = issue_scope(action, path, facts, issued_for=OPERATION, **policy)
        self.assertEqual(answer.scope is not None, answer.outcome is Outcome.SCOPED)
        self.assertEqual(answer.reason is None, answer.outcome is Outcome.SCOPED)
        return answer

    def test_590_pairs(self):
        """QA-EP04-065-04, 06 and the DERIVED scenarios of criteria 20 to 22."""
        listed = {row["action"]: row["allowedPaths"]
                  for row in load(INTERNAL + "ic-ep04-065.v1.paths.json")["actions"]}
        opened, counted, closed_pairs = {"DATABASE_READ", "DATABASE_WRITE", "RELATIONSHIP", "AUDIT"}, Counter(), 0
        for action, path in product(EVERY, DataPath):
            answer = self.ask(action, path, able(action))
            counted[answer.outcome.value] += 1
            if action not in CLOSED and path.value not in opened:
                self.assertEqual(answer.reason, Reason.PATH_NOT_ENABLED)
                closed_pairs += path.value in listed[action]
            if answer.outcome is Outcome.SCOPED:
                self.assertIn(path.value, opened & set(listed[action]))
                actor = able(action).actor
                self.assertEqual(answer.scope, TenantScope(actor.organization_id, actor.membership_id, path, action, OPERATION))
            elif answer.outcome is Outcome.UNKNOWN:
                self.assertEqual((action, answer.reason), ("review.generic", Reason.SCOPE_UNAVAILABLE))
        self.assertEqual((counted, closed_pairs), ({"SCOPED": 108, "DENY": 478, "UNKNOWN": 4}, 9))

    def test_4720_combinations(self):
        """QA-EP04-065-05: no scope without the eligibility of IC-EP04-062."""
        seen = 0
        for action, path, role, grant in product(EVERY, DataPath, ROLES, (False, True)):
            answer = self.ask(action, path, resolved(role, grant))
            if expected(action, role, grant)[0] == "DENY":
                self.assertEqual((answer.outcome, answer.reason), (Outcome.DENY, Reason.ACTION_INELIGIBLE))
            seen += 1
        self.assertEqual(seen, 4720)

    def test_a_missing_row_or_policy_is_unknown(self):
        """QA-EP04-065-07."""
        without = {a: p for a, p in ACTION_PATHS.items() if a != "case.open"}
        for policy in ({"paths": without}, {"paths": None}, {"actions": None}):
            answer = self.ask("case.open", DataPath.DATABASE_READ, resolved(), **policy)
            self.assertEqual((answer.outcome, answer.reason), (Outcome.UNKNOWN, Reason.POLICY_UNAVAILABLE))
        self.assertEqual(self.ask("archive", DataPath.DATABASE_READ, resolved()).reason, Reason.UNREGISTERED_ACTION)
        self.assertEqual(self.ask("case.open", DataPath.DATABASE_READ, REFUSED).reason, Reason.CONTEXT_DENIED)
        self.assertEqual(self.ask("case.open", DataPath.DATABASE_READ, UNREADABLE).reason, Reason.CONTEXT_UNKNOWN)

    def test_a_borrowed_scope_is_refused(self):
        """QA-EP04-065-08: also four identical values of a second operation."""
        actor, path = person(), DataPath.DATABASE_READ
        own = self.ask("case.open", path, resolved()).scope
        wanted = {"action": "case.open", "path": path, "actor": actor, "issued_for": OPERATION}
        self.assertTrue(scope_fits(own, **wanted))
        for change in ({"organization_id": uuid4()}, {"membership_id": uuid4()}, {"path": DataPath.AUDIT},
                       {"action": "case.list"}, {"issued_for": object()}):
            self.assertFalse(scope_fits(replace(own, **change), **wanted), change)
        self.assertFalse(scope_fits(None, **wanted))

    def test_the_caller_cannot_name_a_company(self):
        """QA-EP04-065-09."""
        for extra in ("organizationId", "organization_id", "tenantId", "role"):
            with self.assertRaises(TypeError):
                issue_scope("case.open", DataPath.DATABASE_READ, resolved(), issued_for=OPERATION, **{extra: "x"})
        for path in ("DATABASE_READ", "EVERYTHING", None):
            with self.assertRaises(TypeError):
                issue_scope("case.open", path, resolved(), issued_for=OPERATION)


class OneRun(SimpleTestCase):
    """The binding of an operation to its answers. The facts are given: no database takes part."""

    def operation(self, *answers, action="case.open", paths=enforcement.READ):
        operation = enforcement.OwnerOperation(SimpleNamespace(), action, paths)
        patcher = mock.patch.object(operation._context, "resolve", side_effect=answers)
        self.resolve = patcher.start()
        self.addCleanup(patcher.stop)
        return operation

    def test_each_refusal_is_the_owners_refusal(self):
        for answer, error in (
            (REFUSED, SessionEnded), (UNREADABLE, AuthorityUnavailable),
            (context.Resolution(context.Outcome.DENY, context.Reason.NO_ACTIVE_MEMBERSHIP), Denied),
            (context.Resolution(context.Outcome.DENY, context.Reason.ACTOR_CHANGED), Denied),
            (resolved("VIEWER"), Denied), (resolved(None, True), Denied),
        ):
            operation = self.operation(answer)
            with self.assertRaises(error) as raised:
                operation.qualify()
            self.assertIs(type(raised.exception), error)
            self.assertEqual((operation.actor, operation.basis, operation._scopes), (None, None, {}))
        with self.assertRaises(AuthorityUnavailable):
            self.operation(resolved("REVIEWER"), action="review.generic").qualify()
        with self.assertRaises(Denied):  # A closed path is not a reason to look further.
            self.operation(resolved(), action="document.upload", paths=(DataPath.STORAGE,)).qualify()

    def test_nothing_of_the_first_answer_survives_the_second(self):
        operation = self.operation(resolved(), resolved("VIEWER"))
        operation.qualify()
        first = operation._scopes[DataPath.DATABASE_READ]
        with self.assertRaises(Denied):
            operation.qualify()
        self.assertEqual((operation.actor, operation._scopes), (None, {}))
        self.assertEqual([call.args[0] for call in self.resolve.call_args_list],
                         [context.Phase.INITIAL, context.Phase.UNDER_LOCK])
        again = self.operation(resolved(), resolved())
        again.qualify()
        self.assertIsNot(first.issued_for, again)
        issued = again._scopes[DataPath.DATABASE_READ]
        again.qualify()
        self.assertIsNot(again._scopes[DataPath.DATABASE_READ], issued)

    @override_settings(SYNTHETIC_ORG_BOOTSTRAP=True)
    def test_a_listed_internal_operation_gets_no_scope(self):
        for name in enforcement.InternalOperation:
            operation = self.operation(resolved(), action=name, paths=())
            operation.qualify()
            self.assertEqual((operation.action, operation.basis, operation._scopes), (None, None, {}))
        # A plain string cannot stand for a listed name, and nothing runs without a name.
        for action, paths in ((None, ()), (None, enforcement.READ), ("case.open", ()), ("link.read", ()),
                              (enforcement.InternalOperation.LINK_READ, enforcement.READ)):
            with self.subTest(action=action), self.assertRaises(TypeError):
                enforcement.OwnerOperation(SimpleNamespace(), action, paths)
        with self.assertRaises(TypeError):
            enforcement.OwnerOperation(SimpleNamespace())

    def test_internal_operations_exist_in_the_synthetic_environment_only(self):
        """Owner decision D6. A registered action does not depend on that setting."""
        for value in (False, None, "yes"):
            with override_settings(SYNTHETIC_ORG_BOOTSTRAP=value):
                for name in enforcement.InternalOperation:
                    with self.subTest(name=name, value=value), self.assertRaises(Denied):
                        enforcement.OwnerOperation(SimpleNamespace(), name)
                enforcement.OwnerOperation(SimpleNamespace(), "case.open", enforcement.READ)

    def test_the_internal_operations_and_their_only_callers(self):
        """The list is closed. A new entry, a second caller or a call without a name fails here."""
        self.assertFalse({name.value for name in enforcement.InternalOperation} & set(ACTIONS))
        used, unnamed = {}, []
        for file in (REPO / "apps/api/src/globiq").rglob("*.py"):
            where = file.parent.name if file.stem == "services" else file.stem
            position = {"OwnerOperation": 1, "locked_member": 2}
            if where in ("extraction", "provenance"):  # Their `_scope` hands the action on. Others share its name only.
                position["_scope"] = 4
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
                        and node.value.id == "InternalOperation"):
                    used.setdefault(node.attr, []).append(where)
                if isinstance(node, ast.Call):
                    called = getattr(node.func, "id", getattr(node.func, "attr", None))
                    if called == "_scope" and isinstance(node.func, ast.Attribute):
                        continue  # `rights._scope` is the owner's scope of a grant.
                    if called in position and not any(isinstance(arg, ast.Starred) for arg in node.args):
                        action = [*node.args[position[called]:position[called] + 1],
                                  *(word.value for word in node.keywords if word.arg == "action")]
                        if not action or isinstance(action[0], ast.Constant) and action[0].value is None:
                            unnamed.append((where, called, node.lineno))
        self.assertEqual(unnamed, [])
        self.assertEqual(used, {
            "AUTHORIZATION_PORT": ["authorization"], "COMPARISON_RUN_QUALIFICATION": ["comparison"],
            "EXTRACTION_PROCESS": ["extraction"], "FIELD_REVIEW_READ": ["review"], "LINK_READ": ["links"],
            "RELIANCE_QUALIFICATION": ["decision_qualification"], "SCOPE_REVIEW_CONFIRM": ["scope_review"],
            "SOURCE_READ": ["source_read"], "STORAGE_LIFECYCLE": ["storage_lifecycle"],
            "VERSION_METADATA": ["provenance"],
        })
        self.assertEqual(set(used), set(enforcement.InternalOperation.__members__))

    def test_the_routes_of_the_product(self):
        """A route is public access. A new one must be added here on purpose, with its approved contract."""
        def walk(patterns, prefix=""):
            for item in patterns:
                path = prefix + str(item.pattern)
                yield from walk(item.url_patterns, path) if hasattr(item, "url_patterns") else ((path, item.callback),)

        found = {path: getattr(callback, "cls", callback).__name__ for path, callback in walk(get_resolver().url_patterns)}
        self.assertEqual(found, ROUTES)
        # No view reaches an unregistered operation. The finding read qualifies its run inside its own registered action.
        for file in (REPO / "apps/api/src/globiq").rglob("views.py"):
            names = {getattr(node, "id", getattr(node, "attr", None)) for node in ast.walk(ast.parse(file.read_text(encoding="utf-8")))}
            self.assertFalse(names & {
                "InternalOperation", "OwnerOperation", "AuthorizationPort", "process", "metadata", "scope_review", "source_read",
                "open_verified_source", "storage_lifecycle", "link_services", "qualify_finding_run", "evaluate",
            }, file)

    def test_the_actions_that_the_product_binds(self):
        """The names are constants of the owners. A new binding must be added here on purpose."""
        found = {}
        for file in (REPO / "apps/api/src/globiq").rglob("*.py"):
            # The tables themselves, the kept policies and the evidence of the effects bind nothing.
            if file.name in ("registry.py", "case_authority.py", "evidence.py") or file.parent.name == "migrations":
                continue
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Constant) and node.value in ACTIONS:
                    found.setdefault(node.value, set()).add(file.stem if file.stem != "services" else file.parent.name)
        self.assertEqual(found, {
            "membership.invite": {"membership"}, "membership.role.change": {"membership"},
            "membership.suspend": {"membership"}, "membership.remove": {"membership"},
            "case.create": {"cases"}, "case.open": {"cases"}, "case.list": {"cases"},
            "document.upload": {"documents"}, "document.version.commit": {"documents"},
            "provenance.amendment.submit": {"provenance"}, "extraction.request": {"extraction"},
            "extraction.status.read": {"extraction"}, "extraction.candidate.read": {"extraction"},
            "extraction.evidence.read": {"evidence_read"}, "correction.propose": {"review"},
            "review.field.decide": {"review"}, "review.link.confirm": {"links"}, "comparison.request": {"comparison"},
            "comparison.recheck": {"recheck"}, "comparison.detail.read": {"projection_queries"},
            "comparison.lifecycle.read": {"projection_queries"}, "finding.detail.read": {"findings"},
        })


class PooledConnections(SimpleTestCase):
    def test_the_product_keeps_nothing_in_a_database_session(self):
        """The next borrower of a pooled connection would find it. Only a transaction may hold a setting or a lock."""
        session = re.compile(r"^\s*(SET|RESET|LISTEN|PREPARE)\b(?! LOCAL\b)|\bSET (SESSION|ROLE)\b"
                             r"|\bpg_(try_)?advisory_lock|\bWITH HOLD\b|\bCREATE TEMP")
        found = []
        for file in (REPO / "apps/api/src/globiq").rglob("*.py"):
            if file.parent.name != "migrations":
                found += [(file.name, node.value) for node in ast.walk(ast.parse(file.read_text(encoding="utf-8")))
                          if isinstance(node, ast.Constant) and isinstance(node.value, str) and session.search(node.value)]
        self.assertEqual(found, [])

    def test_the_pool_keeps_the_settings_of_the_environment(self):
        given = {"ENGINE": "django.db.backends.postgresql", "NAME": "x", "OPTIONS": {"sslmode": "verify-full"}}
        self.assertEqual(pooled(given), {**given, "CONN_MAX_AGE": 0, "CONN_HEALTH_CHECKS": True,
                                         "OPTIONS": {"sslmode": "verify-full", "pool": POOL}})
        self.assertEqual(given["OPTIONS"], {"sslmode": "verify-full"})


class SafeDenial(SimpleTestCase):
    FIELDS = {"surface": denial.Surface, "session": denial.SessionState, "decision": denial.Decision,
              "failure": denial.Failure, "independent_outage": (False, True), "all_owner_guards_passed": (False, True)}

    @staticmethod
    def by_hand(surface, session, decision, failure, outage, guards):
        """The table in words: session, refusal, known outage, unconfirmed, success, plain failure."""
        hidden = 404 if surface == "PRIVATE_OBJECT" else 403
        if session == "INVALID":
            return 401
        if session == "VALID" and decision == "DENY":
            return hidden
        if outage:
            return 503
        confirmed = session == "VALID" and decision == "ALLOW" and guards and failure != "AUTHORITY_UNAVAILABLE"
        if not confirmed:
            return hidden
        return None if failure == "NONE" else 500

    def test_360_combinations_without_a_route_contract(self):
        """QA-EP04-071-04."""
        seen = Counter()
        for values in product(*self.FIELDS.values()):
            reply = denial.classify(**dict(zip(self.FIELDS, values)))
            status = reply and reply.status
            self.assertEqual(status, self.by_hand(*(getattr(v, "value", v) for v in values)), values)
            seen[status] += 1
            if values[0] is denial.Surface.PRIVATE_OBJECT and status is not None:
                self.assertIn(status, (401, 404, 503, 500))
        self.assertEqual(sum(seen.values()), 360)
        self.assertNotIn(409, seen)
        self.assertEqual(seen[None], 2)  # One success for each surface.

    def test_the_published_examples(self):
        examples = {item["id"]: item["value"] for item in load("examples/internal/examples.json")["examples"]}
        for name in ("denial-exampleDenial", "denial-exampleStale"):
            value = examples[name]
            reply = denial.classify(
                surface=denial.Surface(value["surface"]), session=denial.SessionState(value["session"]),
                decision=denial.Decision(value["decision"]), failure=denial.Failure(value["failure"]),
                independent_outage=value["independentOutage"], all_owner_guards_passed=value["allOwnerGuardsPassed"])
            self.assertEqual(reply.body, examples[f"{name}-body"])
        for extra in ("organization_id", "reason", "route", "qualified"):
            with self.assertRaises(TypeError):
                denial.classify(surface=denial.Surface.PRIVATE_OBJECT, session=denial.SessionState.VALID,
                                decision=denial.Decision.DENY, failure=denial.Failure.NONE, independent_outage=False,
                                all_owner_guards_passed=False, **{extra: "x"})
        with self.assertRaises(TypeError):
            denial.classify(surface="PRIVATE_OBJECT", session="VALID", decision="DENY", failure="NONE",
                            independent_outage=False, all_owner_guards_passed=False)

    def test_the_owner_speaks_only_through_a_reviewed_contract(self):
        """QA-EP04-071-09, 10, 11, 12 and 20."""
        stale = {"surface": denial.Surface.PRIVATE_OBJECT, "session": denial.SessionState.VALID,
                 "decision": denial.Decision.ALLOW, "failure": denial.Failure.STALE, "independent_outage": False,
                 "all_owner_guards_passed": True}
        declared = denial.OwnerReply(412, {"error": {"code": "PRECONDITION", "message": "Changed."}}, ("ETag",))
        reviewed = denial.RouteContract(reviewed=True, stale=True, replies=(declared,))
        draft = replace(reviewed, reviewed=False)
        self.assertEqual(denial.classify(**stale, contract=reviewed), denial.AUTHORIZED_STALE)
        for contract in (None, draft, denial.RouteContract(reviewed=True)):
            self.assertEqual(denial.classify(**stale, contract=contract), denial.UNCLASSIFIED_FAILURE)
        for change in ({"decision": denial.Decision.DENY}, {"all_owner_guards_passed": False}):
            self.assertEqual(denial.classify(**{**stale, **change}, contract=reviewed), denial.HIDDEN_RESOURCE)
        self.assertIs(denial.owner_reply(reviewed, 412, declared.body, ("ETag",)), declared)
        for contract, status, body, headers in (
            (None, 412, declared.body, ()), (draft, 412, declared.body, ()), (reviewed, 409, declared.body, ()),
            (reviewed, 412, {"error": {}}, ()), (reviewed, 412, declared.body, ("X-Item",)),
        ):
            self.assertEqual(denial.owner_reply(contract, status, body, headers), denial.UNCLASSIFIED_FAILURE)


class ProtectedAnswers(SimpleTestCase):
    def test_no_answer_may_be_stored(self):
        """QA-EP04-071-06, 13 and 21."""
        for before, vary, after in (
            (None, None, ("no-store", "Cookie")),
            ("public, max-age=600, s-maxage=9, immutable", "Accept", ("no-store", "Accept, Cookie")),
            ("private, No-Store, stale-if-error=60", "cookie", ("private, no-store", "cookie")),
            ("max-age=0, no-cache, no-store, must-revalidate, private", "*",
             ("no-cache, must-revalidate, private, no-store", "*")),
        ):
            response = HttpResponse()
            for name, value in (("Cache-Control", before), ("Vary", vary)):
                if value:
                    response[name] = value
            private(response)
            self.assertEqual((response["Cache-Control"], response["Vary"]), after)

    def test_early_framework_errors_are_private_too(self):
        for path, status in (("/api/v1/nothing/", 404), ("/membership/nothing/", 404), ("/nothing", 404)):
            reply = self.client.get(path, secure=True)
            self.assertEqual(reply.status_code, status)
            self.assertIn("no-store", reply["Cache-Control"])
            self.assertIn("Cookie", reply["Vary"])
            self.assertFalse(reply.cookies)
        reply = self.client.get("/api/v1/cases")  # The redirect to HTTPS.
        self.assertEqual((reply.status_code, reply["Cache-Control"]), (301, "no-store"))

    def test_a_route_answers_only_what_it_declares(self):
        secret = "row 7 of Delta Trading"
        answers = {}
        for error in (Denied(secret), SessionEnded(secret), AuthorityUnavailable(secret), OperationalError(secret),
                      KeyError(secret), RuntimeError(secret)):
            view = case_views.CaseDetailView.as_view(authentication_classes=[], permission_classes=[])
            with mock.patch.object(case_views.services, "detail", side_effect=error), \
                    self.assertLogs(level=logging.ERROR) if isinstance(error, KeyError) or type(error) is RuntimeError \
                    else mock.patch.object(logging, "raiseExceptions", False) as logs:
                reply = view(RequestFactory().get("/", secure=True), case_id=uuid4())
                reply.render()
            answers[type(error)] = (reply.status_code, reply.content)
            self.assertNotIn(secret.encode(), reply.content)
            if hasattr(logs, "output"):
                self.assertNotIn(secret, "".join(logs.output))
        self.assertEqual(answers[Denied], (404, b'{"error":{"code":"RESOURCE_NOT_AVAILABLE","message":"This item is not available."}}'))
        self.assertEqual(answers[SessionEnded], (401, b'{"error":{"code":"AUTHENTICATION_REQUIRED","message":"Please sign in again."}}'))
        self.assertEqual(answers[OperationalError], (503, b'{"detail":"Case operation unavailable."}'))
        self.assertEqual(answers[AuthorityUnavailable], (503, b'{"error":{"code":"AUTHORIZATION_UNAVAILABLE","message":"Service unavailable."}}'))
        self.assertEqual(answers[KeyError], (500, b'{"error":{"code":"INTERNAL_ERROR","message":"Something went wrong."}}'))
        self.assertEqual(answers[RuntimeError], answers[KeyError])


class TenantContract(SimpleTestCase):
    """What needs no database. The policies themselves are proven in isolation_effects.py."""

    PROOF_CALLS = {  # Each module that proves a company or a person, and on which basis.
        "platform/audit/evidence.py": {"EVIDENCE_READER"},
        "platform/authorization/case_authority.py": {"CUSTODIAN"},
        "platform/authorization/document_authority.py": {"CUSTODIAN"},
        "platform/authorization/document_read_authority.py": {"CUSTODIAN"},
        "platform/authorization/enforcement.py": {"ACTOR"},
        "platform/authorization/evidence_authority.py": {"CUSTODIAN"},
        "platform/authorization/extraction_authority.py": {"CUSTODIAN"},
        "platform/authorization/extraction_worker_authority.py": {"CUSTODIAN", "WORKER"},
        "platform/authorization/provenance_authority.py": {"CUSTODIAN"},
        "platform/identity/membership/services.py": {"ENROLLMENT", "INVITATION"},
    }

    def test_every_table_has_a_class(self):
        tables = {model._meta.db_table for model in apps.get_models(include_auto_created=True)
                  if model._meta.app_label == "identity"}
        self.assertEqual(tables | {"auth_user", "identity_tenantproofkey"}, set(tenancy.TABLES))
        self.assertLessEqual({f"identity_{name}" for name in (
            "organization", "membership", "admingrant", "invitation", "membershipevent")},
            {name for name, kind in tenancy.TABLES.items() if kind is tenancy.Table.TENANT})

    def test_only_the_listed_modules_prove_a_company(self):
        source, found = REPO / "apps/api/src/globiq", {}
        for path in source.rglob("*.py"):
            name = path.relative_to(source).as_posix()
            text = path.read_text(encoding="utf-8")
            if name in ("platform/identity/tenancy.py", "platform/identity/migrations/0020_tenant_isolation.py"):
                continue
            self.assertNotIn("_proof", text.replace("identity_tenantproofkey", ""), name)
            for node in ast.walk(ast.parse(text)):
                if isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "enter" \
                        and getattr(node.func.value, "id", None) == "tenancy":
                    found.setdefault(name, set()).add(node.args[1].attr)
                elif isinstance(node, ast.ImportFrom) and (node.module or "").endswith("tenancy"):
                    self.fail(f"{name} imports a part of the tenancy module, which this test cannot follow")
        self.assertEqual(found, self.PROOF_CALLS)

    def test_a_proof_needs_a_key_a_basis_and_a_transaction(self):
        for key in ("", "x" * 31):
            with self.settings(TENANT_PROOF_KEY=key), self.assertRaises(AuthorityUnavailable):
                tenancy.enter(uuid4(), tenancy.Basis.ACTOR)
        with self.settings(TENANT_PROOF_KEY="x" * 32):
            with self.assertRaises(AuthorityUnavailable):  # No transaction, and no PostgreSQL.
                tenancy.enter(uuid4(), tenancy.Basis.ACTOR)
            for basis in (None, "ACTOR", "ADMIN"):
                with self.assertRaises(TypeError):
                    tenancy.enter(uuid4(), basis)
            for person in (None, "7", True, uuid4()):
                with self.assertRaises(TypeError):
                    tenancy.prove_actor(person)
        with self.settings(TENANT_PROOF_KEY="x" * 32):
            sql = "".join(tenancy.provisioning("public"))
            self.assertIn("VALUES (true, %s, %s)", sql)
            for pad in tenancy.proof_parameters():
                self.assertNotIn(pad.hex(), sql)
        for schema in ("a b", "x; DROP", "é", ""):
            with self.assertRaises(ValueError):
                tenancy.provisioning(schema)


if __name__ == "__main__":
    unittest.main()
