"""WP-M4-02 O24 explicit recheck oracles, with disposable-only trusted adapters.

Every positive authority fact here is supplied by a process-local adapter that
exists only inside this disposable run. The adapters supply the approved
synthetic facts and nothing else: they never bypass the product's own
validation of those facts, never impersonate an identity, never force an
unconditional allow, and never forge a hold result. Live authority, live O35
and historical execution custody stay uncommissioned in the product.

The registered M402 package and pair profiles are resolved through the
product's own immutable registry. No module constant is replaced, so there is
no mutable global M402 override.
"""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import timedelta
import json
from threading import Event
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import DatabaseError, connections, transaction
from django.utils import timezone

from extraction_cases import ExtractionCases
from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.comparison import freshness, recheck, services as comparison
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun, RULE_ID, RULE_VERSION
from globiq.capabilities.trade_execution.documents import scope_review
from globiq.capabilities.trade_execution.documents.extraction_models import ExtractionAttempt, FieldCandidate
from globiq.capabilities.trade_execution.documents.models import DocumentVersion, Family
from globiq.capabilities.trade_execution.documents.scope_review_models import ScopeReviewCoverage
from globiq.capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES
from globiq.capabilities.trade_execution.links import services as link_services
from globiq.capabilities.trade_execution.links.models import VersionScopeLink
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import case_authority, comparison_authority
from globiq.platform.authorization import link_authority, recheck_authority, scope_review_authority as auth
from globiq.platform.authorization.review_authority import PersonBinding, Validity
from globiq.platform.decision_qualification import authority as hold_source
from globiq.platform.decision_qualification import services as reliance
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.models import AccountSecurity, Person
from globiq.platform.identity.services import revoke_all, session_digest
from scope_review_cases import snapshot

# Artifact identity reference -> disposable actor label. Each label is a
# distinct account with its own qualified Person, so maker-checker
# independence is a real identity fact rather than a test assertion.
IDENTITIES = {
    "syn-m402-invoice-maker-v1": "owner",
    "syn-m402-invoice-maker-v2": "maker_v2",
    "syn-m402-packing-maker": "packing",
    "syn-m402-reviewer-confirmer": "reviewer",
    "syn-m402-recheck-requester": "requester",
    "syn-m402-recheck-recipient": "recipient",
    "syn-m402-viewer": "viewer",
}
REQUESTERS = {"requester": "syn-m402-recheck-requester", "recipient": "syn-m402-recheck-recipient"}
# Endpoint key -> index into every artifact's three-endpoint ordering.
ENDPOINTS = ("invoice_v1", "invoice_v2", "packing")
SIDES = {"invoice_v1": "invoice", "invoice_v2": "invoice", "packing": "packing"}
ORIGINAL, RECHECK = link_authority.M402_ORIGINAL, link_authority.M402_RECHECK
PAIR_ENDPOINTS = {ORIGINAL.pair_ref: ("invoice_v1", "packing"), RECHECK.pair_ref: ("invoice_v2", "packing")}
GROWN_BY_INTAKE = {"identity_documentversion", "identity_uploadintent", "identity_document",
                   "identity_auditdecisionrecord", "identity_committedintent"}
EXPIRED = {"effective_offset_seconds": -600, "expiry_offset_seconds": -300, "revoked": False}


def evidence(name, **fields):
    print(json.dumps({"wp": "WP-M4-02", "oracle": name, **fields}, default=str, sort_keys=True), flush=True)


def bind_people(data):
    """Create one qualified Person per approved identity on the seeded tenant."""
    _, _, _, actors = data
    owner = actors["owner"]
    people = {}
    for label in sorted(set(IDENTITIES.values())):
        person = Person.objects.create()
        people[label] = person
        if label in actors:
            AccountSecurity.objects.filter(user_id=actors[label].user_id).update(
                evidence="QUALIFIED", person=person,
            )
            continue
        user = get_user_model().objects.create(
            username=f"synthetic-m402-{owner.user_id}-{label}", password=owner.user.password,
        )
        AccountSecurity.objects.create(user=user, evidence="QUALIFIED", person=person)
        actors[label] = Membership.objects.create(
            organization_id=owner.organization_id, user=user, status="ACTIVE",
            role="REVIEWER" if label == "recipient" else "CONTRIBUTOR",
        )
    return {label: person.pk for label, person in people.items()}


class RecheckCases(unittest.TestCase):
    """The approved two-pair M402 scenario on one disposable PostgreSQL tenant."""

    package_ref = auth.M402

    # ---------------------------------------------------------------- set-up

    def setUp(self):
        self.addCleanup(connections.close_all)
        name = self._testMethodName
        self.ex = ExtractionCases()
        self.ex.root, self.ex.fixture_dir = self.root, self.fixture_dir
        self.ex.fixtures = {"runTest": self.fixtures[name]}
        self.ex.setUp()
        self.people_ids = self.people[name]
        self.epoch = timezone.now()
        self.package = auth.resolve_package(self.package_ref)
        self.assertIsNotNone(self.package)
        self.context, self.facts, self.histories = {}, {}, {}
        self.link_grants, self.comparison_grants, self.recheck_grants, self.custody = {}, {}, {}, {}
        self.requests = {}
        self.request = self.session("reviewer")

        invoice = self.ex.version("IV-01")
        self.ex.source.intake.allow("PV-01", actor="packing")
        client = self.ex.source.intake.login("packing")
        upload = self.ex.source.intake.opened("PV-01", family=Family.PACKING, client=client)
        self.assertEqual(self.ex.source.intake.finish(upload, client=client).status_code, 204)
        packing = DocumentVersion.objects.get(intent_id=upload)
        self.case_grant(invoice, None)
        for label in REQUESTERS:
            member = self.ex.actors[label]
            if member.role == "CONTRIBUTOR":
                self.case_grant(invoice, member.pk)
        for key, version, maker in (("invoice_v1", invoice, "owner"), ("packing", packing, "packing")):
            self.extract_and_bind(key, version, maker)
        self.enterContext(patch.object(auth, "qualified_facts", side_effect=self.review_facts))
        self.enterContext(patch.object(hold_source, "qualified_facts", side_effect=self.hold_facts))
        self.enterContext(patch.object(link_authority, "qualified_grant", side_effect=self.link_grant))
        self.enterContext(patch.object(comparison_authority, "qualified_grant",
                                       side_effect=self.comparison_grant))
        self.enterContext(patch.object(recheck_authority, "qualified_grant", side_effect=self.recheck_grant))
        self.enterContext(patch.object(recheck_authority, "original_execution",
                                       side_effect=self.original_execution))

    def session(self, label):
        self.requests[label] = self.ex.source.request(label)
        return self.requests[label]

    def case_grant(self, version, recipient_id):
        with self.ex.source.intake.custodian(case_authority.CUSTODIAN):
            case_authority.provision(organization_id=version.organization_id, action=case_authority.READ,
                                     recipient_id=recipient_id, case_id=version.case_id,
                                     expires_at=self.epoch + timedelta(minutes=15), using="custody")

    def extract_and_bind(self, key, version, maker):
        request, attempt_id = self.ex.prepare(version, actor=maker)
        self.ex.process(request, version, attempt_id)
        self.bind_endpoint(key, version, maker, attempt_id)

    def period(self, row, revision):
        return Validity(revision, self.epoch + timedelta(seconds=row["effective_offset_seconds"]),
                        self.epoch + timedelta(seconds=row["expiry_offset_seconds"]), row["revoked"])

    def person(self, label, pin):
        member = self.ex.actors[label]
        return PersonBinding(member.user_id, self.people_ids[label], member.pk, pin["membership_revision"],
                             pin["identity_evidence_revision"], uuid4())

    def pin_for(self, actor_ref):
        return next(row for row in self.inputs["maker_review_authority"]["people"]
                    if row["actor_ref"] == actor_ref)

    def bind_endpoint(self, key, version, maker, attempt_id):
        """Bind one exact endpoint's approved review facts and O35 history."""
        idx = ENDPOINTS.index(key)
        spec = self.inputs["scope_review_evidence"]["endpoint_expectations"][idx]
        policy = self.inputs["maker_review_authority"]
        maker_set, right = policy["maker_sets"][idx], policy["review_rights"][idx]
        mapping = self.inputs["shipment_line_mapping"]
        anchor = mapping["source_side_bindings"][idx]
        coverage = self.inputs["o35_pair_coverage"]["endpoints"][idx]
        attempt = ExtractionAttempt.objects.get(pk=attempt_id)
        self.assertEqual((version.digest, attempt.profile, attempt.revision, version.number),
                         (spec["source_sha256"], spec["profile_revision"],
                          spec["expected_completed_attempt_revision"], spec["expected_version_number"]))
        self.assertEqual((version.maker_actor_id, version.maker_membership_id),
                         (self.ex.actors[maker].user_id, self.ex.actors[maker].pk))
        self.assertEqual({spec["source_version_ref"], maker_set["source_version_ref"],
                          right["source_version_ref"], anchor["source_version_ref"],
                          coverage["source_version_ref"]},
                         {mapping["source_dependencies"][idx]["source_version_ref"]})
        self.assertEqual({maker_set["source_sha256"], anchor["source_sha256"], coverage["source_sha256"]},
                         {version.digest})
        self.assertEqual(right["fields"], list(auth.FIELDS))
        self.assertEqual((right["line_ref"], anchor["line_ref"]), (spec["line_ref"], spec["line_ref"]))
        self.assertEqual(self.package.line_for(version.fixture_id), spec["line_ref"])
        # The recorded maker is never the qualified reviewer or the confirmer.
        self.assertEqual(maker_set["recorded_maker_actor_refs"],
                         [ref for ref, label in IDENTITIES.items() if label == maker])
        self.assertNotEqual(self.people_ids[maker], self.people_ids["reviewer"])
        candidates = {c.field_key: c for c in FieldCandidate.objects.filter(attempt=attempt)}
        fields = []
        for item in spec["fields"]:
            candidate = candidates[item["field"]]
            self.assertEqual(candidate.normalized_value, item["expected_source_and_candidate_value"])
            self.assertIn(item["source_selector"], anchor["selectors"])
            fields.append(auth.FieldEvidence(
                uuid4(), item["field"], item["source_selector"], candidate.pk,
                item["expected_source_and_candidate_value"], item["expected_state"],
                spec["planned_evidence_revision"],
            ))
        target = scope_review.Target(version.case_id, version.document_id, version.pk,
                                     anchor["line_ref"], attempt.pk)
        scope = (version.organization_id, version.case_id, version.document_id, version.pk)
        expected = scope_review.Expected(
            reliance.Revisions(**coverage["expected_revisions"]), attempt.revision,
            maker_set["qualification_revision"], right["revision"],
            spec["planned_evidence_revision"], mapping["revision"], 1,
        )
        self.facts[scope] = auth.Facts(
            scope, version.digest, target.line, attempt_id, attempt.result_digest, auth.ISSUER, uuid4(),
            maker_set["maker_history_revision"],
            (self.person(maker, self.pin_for(maker_set["recorded_maker_actor_refs"][0])),),
            maker_set["expected_complete"], self.period(maker_set["validity"], expected.maker),
            self.person("reviewer", self.pin_for("syn-m402-reviewer-confirmer")), uuid4(),
            right["action"], right["purpose"], self.period(right["validity"], expected.rights),
            self.package.evidence_digest, self.period(right["validity"], expected.evidence), tuple(fields),
            auth.Mapping(self.package.attestation_ref, auth.ISSUER, self.package.attestation_digest,
                         self.package.mapping_digest, self.period(mapping["validity"], expected.mapping)),
        )
        self.context[key] = SimpleNamespace(
            target=target, scope=scope, expected=expected, version=version, coverage=coverage,
            candidate_ids=tuple(f.candidate_id for f in fields), side=SIDES[key], index=idx,
        )
        self.histories[scope] = coverage["histories"][0]["id"]

    # -------------------------------------------------------------- adapters

    def review_facts(self, scope, actor_id):
        facts = self.facts.get(scope)
        return facts if facts is not None and facts.reviewer.actor_id == actor_id else None

    def hold_facts(self, scope, now):
        """Replay one approved synthetic history for one exact locked scope.

        The product decides the outcome. This returns facts only, never a
        decision, and returns nothing at all for an unexpected scope.
        """
        key = tuple(scope.selectors().values())
        if key not in self.histories:
            return ()
        endpoint = next(x for x in self.context.values() if x.scope == key)
        if (scope.revisions != endpoint.expected.reliance
                or scope.version.digest != endpoint.coverage["source_sha256"]):
            return ()
        chosen = next(x for x in endpoint.coverage["histories"] if x["id"] == self.histories[key])
        window, revisions = endpoint.coverage["validity"], endpoint.expected.reliance
        return tuple(SimpleNamespace(
            digest=scope.version.digest, kind=f["kind"], complete=f["complete"], revision=f["revision"],
            version_number=revisions.version, provenance_revision=revisions.provenance,
            dependency_revision=f.get("dependency_revision", revisions.dependency),
            policy_revision=revisions.policy,
            effective_at=self.epoch + timedelta(seconds=window["effective_offset_seconds"]),
            expires_at=self.epoch + timedelta(
                seconds=f.get("expiry_offset_seconds", window["expiry_offset_seconds"])),
        ) for f in chosen["facts"])

    def link_grant(self, scope, actor, action):
        item = self.link_grants.get((scope, action))
        return item if item is not None and item.actor.actor_id == actor else None

    def comparison_grant(self, scope, action):
        item = self.comparison_grants.get(action)
        return item if item is not None and item.scope == scope else None

    def recheck_grant(self, scope, action):
        item = self.recheck_grants.get((action, scope.actor_id))
        return item if item is not None and item.scope == scope else None

    def original_execution(self, run_id):
        return self.custody.get(run_id)

    # ---------------------------------------------------- staging the pairs

    def review(self, key, **overrides):
        ctx = self.context[key]
        request = overrides.pop("request", self.request)
        args = {"expected": ctx.expected, "candidate_ids": ctx.candidate_ids, "key": str(uuid4()),
                "package": self.package_ref} | overrides
        return scope_review.confirm(request, ctx.target, **args)

    def endpoints_of(self, profile):
        return tuple(self.context[key] for key in PAIR_ENDPOINTS[profile.pair_ref])

    def pair_of(self, profile):
        invoice, packing = self.endpoints_of(profile)
        return link_services.Pair(invoice.target.case_id, invoice.target.document_id,
                                  invoice.target.version_id, packing.target.document_id,
                                  packing.target.version_id)

    def scope_of(self, profile):
        invoice, packing = self.endpoints_of(profile)
        return invoice.scope + packing.scope[2:]

    def rows_for(self, profile):
        return {row["action"]: row for row in self.inputs["link_recheck_authority"]["rights"]
                if row.get("pair_ref") == profile.pair_ref}

    def provision_link(self, profile):
        """Bind the two approved O22 / LINK_READ grants for one exact pair."""
        coverage = tuple(ScopeReviewCoverage.objects.get(version_id=c.version.pk).pk
                         for c in self.endpoints_of(profile))
        reviewer = self.facts[self.context["packing"].scope].reviewer
        scope = self.scope_of(profile)
        expected = [self.inputs["scope_review_evidence"]["endpoint_expectations"][c.index][
            "coverage_expectation_ref"] for c in self.endpoints_of(profile)]
        for action, row in self.rows_for(profile).items():
            if action not in ("O22", "LINK_READ"):
                continue
            self.assertEqual(row["actor_ref"], "syn-m402-reviewer-confirmer")
            self.assertEqual(row["required_current_coverage_refs"], expected)
            self.link_grants[(scope, action)] = link_authority.Grant(
                uuid4(), auth.ISSUER, reviewer, scope, coverage, profile.relation, profile.mapping_ref,
                profile.attestation_digest, action, row["purpose"],
                tuple(row["allowed_result_fields"]), row["policy_revision"], row["scope_revision"],
                self.period(row["validity"], row["rights_revision"]),
            )
        return coverage

    def confirm_link(self, profile, **overrides):
        request = overrides.pop("request", self.request)
        args = {"key": str(uuid4()), "mapping_ref": profile.mapping_ref,
                "pair_ref": profile.pair_ref} | overrides
        return link_services.confirm(request, self.pair_of(profile), **args)

    def linked(self, profile):
        self.provision_link(profile)
        self.confirm_link(profile)
        invoice, _ = self.endpoints_of(profile)
        return VersionScopeLink.objects.get(mapping_ref=profile.mapping_ref,
                                            invoice_version_id=invoice.version.pk)

    def comparison_scope(self, link, profile):
        binding = self.link_grants[(self.scope_of(profile), "LINK_READ")].actor
        return comparison_authority.Scope(
            binding.actor_id, binding.person_id, binding.identity_revision, binding.membership_id,
            binding.membership_revision, link.organization_id, link.pk, link.revision,
            profile.mapping_ref, profile.attestation_digest,
            (link.invoice_version_id, link.packing_version_id),
            (link.invoice_coverage_id, link.packing_coverage_id), comparison.PURPOSE, RULE_ID, RULE_VERSION,
        )

    def provision_comparison(self, link, profile, *, disclose=True, shared=False):
        """Bind the independent O23 execution and optional O23_RESULT grants.

        An execution grant discloses nothing, so its product `fields` is the
        empty set; the artifact's execute-only response fields are the
        non-disclosing acknowledgement, which is asserted rather than granted.
        """
        rows = self.rows_for(profile)
        scope = self.comparison_scope(link, profile)
        self.assertEqual(frozenset(rows["O23"]["allowed_result_fields"]),
                         comparison.ACKNOWLEDGEMENT_FIELDS)
        self.assertEqual(frozenset(rows["O23_RESULT"]["allowed_result_fields"]),
                         comparison_authority.RESULT_FIELDS)
        reference = uuid4()
        self.comparison_grants.clear()
        self.comparison_grants[comparison_authority.EXECUTE] = comparison_authority.Grant(
            reference, scope, comparison_authority.EXECUTE, comparison_authority.ISSUER,
            rows["O23"]["policy_revision"], frozenset(),
            self.period(rows["O23"]["validity"], rows["O23"]["rights_revision"]),
        )
        if disclose:
            self.comparison_grants[comparison_authority.DISCLOSE] = comparison_authority.Grant(
                reference if shared else uuid4(), scope, comparison_authority.DISCLOSE,
                comparison_authority.ISSUER, rows["O23_RESULT"]["policy_revision"],
                comparison_authority.RESULT_FIELDS,
                self.period(rows["O23_RESULT"]["validity"], rows["O23_RESULT"]["rights_revision"]),
            )

    def compare(self, link, profile, **overrides):
        request = overrides.pop("request", self.request)
        args = {"link_id": link.pk, "key": str(uuid4()), "expected_link_revision": str(link.revision),
                "mapping_ref": profile.mapping_ref, "pair_ref": profile.pair_ref} | overrides
        return comparison.request_comparison(request, **args)

    def retain_custody(self, run, profile, *, link_read=True, execute=True, disclose=True):
        """Retain the actual issuer records used at the original O23 execution."""
        records = recheck_authority.OriginalExecution(
            self.link_grants[(self.scope_of(profile), "LINK_READ")] if link_read else None,
            self.comparison_grants.get(comparison_authority.EXECUTE) if execute else None,
            self.comparison_grants.get(comparison_authority.DISCLOSE) if disclose else None,
        )
        self.custody[run.pk] = records
        return records

    def original_run(self, *, disclose=True, custody=True):
        """Stage the committed original O23 comparison on the original pair."""
        self.review("invoice_v1")
        self.review("packing")
        link = self.linked(ORIGINAL)
        self.provision_comparison(link, ORIGINAL, disclose=disclose)
        result = self.compare(link, ORIGINAL)
        run = ComparisonRun.objects.get(link_id=link.pk)
        if custody:
            self.retain_custody(run, ORIGINAL, disclose=disclose)
        return link, run, result

    def successor(self):
        """Intake, extract and bind the approved successor invoice version.

        The successor carries its own independent maker, who is neither the
        predecessor's maker nor the qualified reviewer.
        """
        invoice = self.context["invoice_v1"].version
        self.ex.source.intake.allow("IV-02", actor="maker_v2")
        client = self.ex.source.intake.login("maker_v2")
        upload = self.ex.source.intake.opened(
            "IV-02", family=EXTRACTION_FIXTURES["IV-02"].family, client=client,
            extra={"document_id": str(invoice.document_id), "expected_version": 1})
        self.assertEqual(self.ex.source.intake.finish(upload, client=client).status_code, 204)
        version = DocumentVersion.objects.get(intent_id=upload)
        self.assertEqual((version.number, version.document_id), (2, invoice.document_id))
        request, attempt_id = self.ex.prepare(version, actor="maker_v2")
        self.ex.process(request, version, attempt_id)
        self.bind_endpoint("invoice_v2", version, "maker_v2", attempt_id)
        return version

    def successor_link(self):
        self.successor()
        self.review("invoice_v2")
        return self.linked(RECHECK)

    # ------------------------------------------------------ O24 provisioning

    def committed_coverage(self, link):
        with transaction.atomic():
            return recheck._committed_coverage(link, RECHECK)

    def recheck_scope(self, link, prior, coverage, label):
        member = Membership.objects.get(pk=self.ex.actors[label].pk)
        return recheck_authority.Scope(
            member.user_id, self.people_ids[label], session_digest(self.requests[label]),
            member.pk, member.revision, member.role, member.organization_id, link.case_id, link.pk,
            link.revision, RECHECK.pair_ref, ORIGINAL.pair_ref, prior.pk, prior.revision,
            RECHECK.mapping_ref, RECHECK.attestation_digest,
            (link.invoice_version_id, link.packing_version_id), RECHECK.version_numbers,
            tuple(item.pk for item in coverage), recheck_authority.PURPOSE, RULE_ID, RULE_VERSION,
        )

    def provision_recheck(self, link, prior, *, label="requester", disclose=True, shared=False,
                          scope=None):
        if label not in self.requests:
            self.session(label)
        scope = scope or self.recheck_scope(link, prior, self.committed_coverage(link), label)
        rows = {row["action"]: row for row in self.inputs["link_recheck_authority"]["recheck_rights"]
                if row["actor_ref"] == REQUESTERS[label]}
        self.assertEqual(sorted(rows), ["O24", "O24_RESULT"])
        self.assertEqual(rows["O24"]["required_role"], Membership.objects.get(
            pk=self.ex.actors[label].pk).role)
        self.assertEqual((rows["O24"]["required_prior_pair_ref"], rows["O24"]["pair_ref"]),
                         (ORIGINAL.pair_ref, RECHECK.pair_ref))
        self.assertEqual(frozenset(rows["O24"]["allowed_result_fields"]),
                         recheck_authority.ACKNOWLEDGEMENT_FIELDS)
        self.assertEqual(frozenset(rows["O24_RESULT"]["allowed_result_fields"]),
                         recheck_authority.RESULT_FIELDS)
        self.assertEqual(rows["O24"]["required_exact_versions"]["invoice_version_number"],
                         RECHECK.version_numbers[0])
        actor = self.ex.actors[label].user_id
        reference = uuid4()
        for action in (recheck_authority.EXECUTE, recheck_authority.DISCLOSE):
            self.recheck_grants.pop((action, actor), None)
        self.recheck_grants[(recheck_authority.EXECUTE, actor)] = recheck_authority.Grant(
            reference, scope, recheck_authority.EXECUTE, recheck_authority.ISSUER,
            rows["O24"]["policy_revision"], frozenset(),
            self.period(rows["O24"]["validity"], rows["O24"]["rights_revision"]),
        )
        if disclose:
            self.recheck_grants[(recheck_authority.DISCLOSE, actor)] = recheck_authority.Grant(
                reference if shared else uuid4(), scope, recheck_authority.DISCLOSE,
                recheck_authority.ISSUER, rows["O24_RESULT"]["policy_revision"],
                recheck_authority.RESULT_FIELDS,
                self.period(rows["O24_RESULT"]["validity"], rows["O24_RESULT"]["rights_revision"]),
            )
        return scope

    def recheck(self, link, prior, *, label="requester", **overrides):
        request = overrides.pop("request", self.requests[label])
        args = {"link_id": link.pk, "key": str(uuid4()), "expected_link_revision": str(link.revision),
                "prior_run_id": prior.pk} | overrides
        return recheck.request_explicit_recheck(request, **args)

    def staged(self, *, label="requester", disclose=True, shared=False):
        """The full approved path up to one authorized O24 for one requester."""
        original_link, prior, _ = self.original_run()
        link = self.successor_link()
        self.provision_recheck(link, prior, label=label, disclose=disclose, shared=shared)
        return original_link, prior, link

    # --------------------------------------------------------------- oracles

    def history(self):
        data = snapshot()
        for model in (ComparisonRun, VersionScopeLink):
            data[model._meta.db_table] = list(model.objects.using("custody").order_by("pk").values())
        return data

    def assert_preserved(self, before, after, grown=frozenset()):
        for table, rows in before.items():
            if table in grown:
                self.assertTrue(all(row in after[table] for row in rows), table)
            else:
                self.assertEqual(after[table], rows, table)

    def runs(self):
        return ComparisonRun.objects.count()

    def denied(self, call, *args, exception=Denied, **kwargs):
        before, runs = self.history(), self.runs()
        with self.assertRaises(exception):
            call(*args, **kwargs)
        self.assertEqual(self.runs(), runs)
        self.assert_preserved(before, self.history())

    def assess(self, run):
        with transaction.atomic():
            return freshness.assess_freshness(organization_id=run.organization_id, case_id=run.case_id,
                                              run_id=run.pk, expected_revision=run.revision)

    def disclosures(self, run, operation):
        audit = AuditDecisionRecord.objects.filter(resource_id=run.pk, operation=operation,
                                                   purpose=comparison.DISCLOSURE_PURPOSE)
        return audit.count(), CommittedIntent.objects.filter(audit__in=audit).count()

    def assert_result(self, result, run, *, outcome="MATCHED", fresh="CURRENT"):
        """The exact approved projection: nine fields and no broader disclosure."""
        self.assertEqual(result, {
            "representation": "DETAILED_COMPARISON",
            "comparison_id": f"cmp-syn-{run.pk}",
            "source_versions": [str(run.invoice_version_id), str(run.packing_version_id)],
            "link_confirmation_id": str(run.link_id),
            "scope": {"lot_ref": link_authority.M402_LOT},
            "comparison_outcome": outcome,
            "freshness": fresh,
            "current_reliance": "UNKNOWN",
            "differences": [],
        })
        self.assertEqual(frozenset(result), recheck_authority.RESULT_FIELDS)
        self.assertEqual(set(result["scope"]), {"lot_ref"})

    # ----------------------------------------------------- original pair O23

    def test_original_o23_commits_with_independently_qualified_rights(self):
        link, run, result = self.original_run()
        self.assert_result(result, run)
        self.assertEqual((run.comparison_outcome, run.differences, run.freshness_at_creation,
                          run.current_reliance, run.invoice_version_number, run.packing_version_number,
                          run.lot_ref),
                         ("MATCHED", [], "CURRENT", "UNKNOWN", 1, 1, link_authority.M402_LOT))
        self.assertEqual(self.disclosures(run, comparison.O23_DISCLOSURE), (1, 1))
        # Exactly one command receipt per committed comparison effect.
        self.assertEqual(CommittedIntent.objects.filter(effect_id=run.pk).count(), 1)
        self.assertEqual(self.assess(run)[1], freshness.CURRENT)
        evidence("original_o23", run=run.pk, link=link.pk, outcome=run.comparison_outcome,
                 disclosure_audits=self.disclosures(run, comparison.O23_DISCLOSURE))

    def test_execute_only_original_o23_returns_acknowledgement(self):
        _, run, result = self.original_run(disclose=False)
        self.assertEqual(result, comparison.ACKNOWLEDGEMENT)
        self.assertEqual(frozenset(result), comparison.ACKNOWLEDGEMENT_FIELDS)
        self.assertEqual(self.disclosures(run, comparison.O23_DISCLOSURE), (0, 0))
        self.assertEqual(self.runs(), 1)

    def test_historical_receipt_reconstruction_qualifies_the_original_run(self):
        link, run, _ = self.original_run()
        with transaction.atomic():
            reconstructed, coverage, candidates, link_read = comparison.qualify_original_run(run, ORIGINAL)
        self.assertEqual(reconstructed.pk, link.pk)
        self.assertEqual(tuple(c.pk for c in coverage),
                         (link.invoice_coverage_id, link.packing_coverage_id))
        self.assertEqual([c.normalized_value for c in candidates], [100, 100])
        self.assertEqual(link_read.action, "LINK_READ")
        evidence("historical_reconstruction", run=run.pk, coverage=[c.pk for c in coverage],
                 quantities=[c.normalized_value for c in candidates])

    def test_missing_or_inconsistent_historical_custody_denies(self):
        _, run, _ = self.original_run(custody=False)

        def qualify():
            with transaction.atomic():
                comparison.qualify_original_run(run, ORIGINAL)

        self.denied(qualify)
        for kwargs in ({"link_read": False}, {"execute": False}):
            self.retain_custody(run, ORIGINAL, **kwargs)
            self.denied(qualify)
        # An execute-only original run is authorized and still reconstructs.
        self.retain_custody(run, ORIGINAL, disclose=False)
        with transaction.atomic():
            self.assertIsNotNone(comparison.qualify_original_run(run, ORIGINAL))

    def test_shared_execution_and_disclosure_reference_denies_original_o23(self):
        self.review("invoice_v1")
        self.review("packing")
        link = self.linked(ORIGINAL)
        self.provision_comparison(link, ORIGINAL, shared=True)
        self.denied(self.compare, link, ORIGINAL)

    # ------------------------------------------- successor intake and review

    def test_successor_intake_leaves_the_original_run_stale_and_unchanged(self):
        _, run, _ = self.original_run()
        before, row = self.history(), ComparisonRun.objects.filter(pk=run.pk).values().get()
        version = self.successor()
        self.assert_preserved(before, self.history(), GROWN_BY_INTAKE)
        self.assertEqual(ComparisonRun.objects.filter(pk=run.pk).values().get(), row)
        self.assertEqual(self.runs(), 1)
        self.assertEqual(self.assess(run)[1], freshness.STALE)
        # No inherited review, no inherited link, and no automatic comparison.
        self.assertFalse(ScopeReviewCoverage.objects.filter(version_id=version.pk).exists())
        self.assertFalse(VersionScopeLink.objects.filter(invoice_version_id=version.pk).exists())
        evidence("successor_intake", prior_run=run.pk, prior_freshness=self.assess(run)[1],
                 successor_version=version.pk, number=version.number, runs=self.runs())

    def test_successor_review_and_link_share_the_exact_packing_coverage(self):
        self.original_run()
        packing = ScopeReviewCoverage.objects.get(version_id=self.context["packing"].version.pk)
        link = self.successor_link()
        successor = ScopeReviewCoverage.objects.get(version_id=self.context["invoice_v2"].version.pk)
        predecessor = ScopeReviewCoverage.objects.get(
            version_id=self.context["invoice_v1"].version.pk)
        self.assertNotEqual(successor.pk, predecessor.pk)
        self.assertEqual((link.invoice_coverage_id, link.packing_coverage_id),
                         (successor.pk, packing.pk))
        self.assertEqual(ScopeReviewCoverage.objects.filter(version_id=packing.version_id).count(), 1)
        self.assertEqual((successor.line, predecessor.line),
                         ("SYN-INV-LINE-M402-02", "SYN-INV-LINE-M402-01"))
        self.assertEqual(VersionScopeLink.objects.count(), 2)
        self.assertEqual(self.runs(), 1)
        evidence("successor_review_and_link", link=link.pk, invoice_coverage=successor.pk,
                 packing_coverage=packing.pk, shared_packing=True)

    def test_old_v1_link_is_never_qualified_for_the_successor_pair(self):
        original_link, prior, _ = self.original_run()
        link = self.successor_link()
        self.provision_recheck(link, prior)
        # The committed original link can never satisfy an O24.
        self.denied(self.recheck, original_link, prior)
        self.assertEqual(self.runs(), 1)

    def test_wrong_profile_operation_is_denied_for_both_pairs(self):
        original_link, prior, _ = self.original_run()
        link = self.successor_link()
        # O23 on the successor pair, then O24 on the original pair. The pair
        # profile refuses the operation before any grant is even resolved.
        self.denied(self.compare, link, RECHECK)
        self.provision_recheck(link, prior)
        self.denied(self.recheck, original_link, prior)
        self.assertFalse(ORIGINAL.permits(recheck_authority.EXECUTE))
        self.assertFalse(RECHECK.permits(comparison_authority.EXECUTE))

    # ----------------------------------------------------------- O24 success

    def test_contributor_recheck_commits_a_distinct_run_with_qualified_disclosure(self):
        _, prior, link = self.staged(label="requester")
        before = ComparisonRun.objects.filter(pk=prior.pk).values().get()
        result = self.recheck(link, prior)
        run = ComparisonRun.objects.get(link_id=link.pk)
        self.assertNotEqual(run.pk, prior.pk)
        self.assert_result(result, run)
        self.assertEqual((run.comparison_outcome, run.differences, run.freshness_at_creation,
                          run.current_reliance, run.invoice_version_number, run.packing_version_number),
                         ("MATCHED", [], "CURRENT", "UNKNOWN", 2, 1))
        self.assertEqual(Membership.objects.get(pk=run.membership_id).role, "CONTRIBUTOR")
        self.assertEqual(self.runs(), 2)
        self.assertEqual(ComparisonRun.objects.filter(pk=prior.pk).values().get(), before)
        self.assertEqual(self.assess(prior)[1], freshness.STALE)
        self.assertEqual(self.assess(run)[1], freshness.CURRENT)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=run.pk).count(), 1)
        self.assertEqual(self.disclosures(run, recheck.DISCLOSURE_OPERATION), (1, 1))
        evidence("contributor_o24", run=run.pk, prior=prior.pk, outcome=run.comparison_outcome,
                 prior_freshness=self.assess(prior)[1], new_freshness=self.assess(run)[1],
                 disclosure_audits=self.disclosures(run, recheck.DISCLOSURE_OPERATION))

    def test_reviewer_recheck_commits_a_distinct_run(self):
        _, prior, link = self.staged(label="recipient")
        result = self.recheck(link, prior, label="recipient")
        run = ComparisonRun.objects.get(link_id=link.pk)
        self.assert_result(result, run)
        self.assertEqual(Membership.objects.get(pk=run.membership_id).role, "REVIEWER")
        self.assertEqual(self.runs(), 2)
        self.assertEqual(self.disclosures(run, recheck.DISCLOSURE_OPERATION), (1, 1))
        evidence("reviewer_o24", run=run.pk, prior=prior.pk, role="REVIEWER")

    def test_execute_only_recheck_returns_the_non_disclosing_acknowledgement(self):
        _, prior, link = self.staged(disclose=False)
        result = self.recheck(link, prior)
        run = ComparisonRun.objects.get(link_id=link.pk)
        self.assertEqual(result, recheck_authority.ACKNOWLEDGEMENT)
        self.assertEqual(frozenset(result), recheck_authority.ACKNOWLEDGEMENT_FIELDS)
        self.assertEqual(self.disclosures(run, recheck.DISCLOSURE_OPERATION), (0, 0))
        self.assertEqual(self.runs(), 2)
        evidence("execute_only_o24", run=run.pk, response=result)

    def test_distinct_authorized_intents_create_distinct_runs(self):
        _, prior, link = self.staged()
        first = self.recheck(link, prior)
        second = self.recheck(link, prior)
        self.assertNotEqual(first["comparison_id"], second["comparison_id"])
        self.assertEqual(self.runs(), 3)
        self.assertEqual(sorted(ComparisonRun.objects.filter(link_id=link.pk).values_list(
            "revision", flat=True)), [1, 2])

    # -------------------------------------------------- mandatory disclosure

    def test_disclosure_audit_is_committed_before_the_protected_result(self):
        _, prior, link = self.staged()
        grant = self.recheck_grants[(recheck_authority.DISCLOSE, self.ex.actors["requester"].user_id)]
        result = self.recheck(link, prior)
        run = ComparisonRun.objects.get(link_id=link.pk)
        audit = AuditDecisionRecord.objects.get(resource_id=run.pk,
                                                operation=recheck.DISCLOSURE_OPERATION)
        receipt = CommittedIntent.objects.get(audit=audit)
        self.assertEqual((audit.purpose, audit.decision, audit.organization_id, audit.actor_id,
                          audit.membership_id, audit.resource_revision),
                         (comparison.DISCLOSURE_PURPOSE, "APPLIED", run.organization_id,
                          run.actor_id, run.membership_id, run.revision))
        # The disclosure effect is distinguishable from the execution effect and
        # never consumes the run's single command receipt.
        self.assertNotEqual(receipt.effect_id, run.pk)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=run.pk).count(), 1)
        self.assertEqual(result["comparison_id"], f"cmp-syn-{run.pk}")
        self.assertEqual(audit.policy_revision, grant.policy_revision)
        evidence("disclosure_audit", run=run.pk, disclosure_effect=receipt.effect_id,
                 grant=grant.reference, policy_revision=audit.policy_revision)

    def test_disclosure_audit_failure_prevents_disclosure_and_the_effect(self):
        _, prior, link = self.staged()
        with patch.object(comparison, "record_applied", side_effect=Denied):
            self.denied(self.recheck, link, prior)
        self.assertEqual(self.runs(), 1)
        self.assertFalse(ComparisonRun.objects.filter(link_id=link.pk).exists())
        # The run commits only when its mandatory disclosure audit does.
        self.assertEqual(self.recheck(link, prior)["representation"], "DETAILED_COMPARISON")
        self.assertEqual(self.runs(), 2)

    def test_replay_after_disclosure_revocation_adds_no_duplicate_effect(self):
        _, prior, link = self.staged()
        key = str(uuid4())
        self.assertEqual(self.recheck(link, prior, key=key)["representation"], "DETAILED_COMPARISON")
        run = ComparisonRun.objects.get(link_id=link.pk)
        audits = self.disclosures(run, recheck.DISCLOSURE_OPERATION)
        before = self.history()
        del self.recheck_grants[(recheck_authority.DISCLOSE, self.ex.actors["requester"].user_id)]
        self.assertEqual(self.recheck(link, prior, key=key), recheck_authority.ACKNOWLEDGEMENT)
        self.assertEqual(self.runs(), 2)
        self.assertEqual(self.disclosures(run, recheck.DISCLOSURE_OPERATION), audits)
        self.assert_preserved(before, self.history())
        evidence("disclosure_revocation_replay", run=run.pk, runs=self.runs(), audits=audits)

    def test_replay_under_the_same_intent_reconciles_one_committed_effect(self):
        _, prior, link = self.staged()
        key = str(uuid4())
        first = self.recheck(link, prior, key=key)
        run = ComparisonRun.objects.get(link_id=link.pk)
        second = self.recheck(link, prior, key=key)
        self.assertEqual(first, second)
        self.assertEqual(self.runs(), 2)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=run.pk).count(), 1)
        self.assertEqual(self.disclosures(run, recheck.DISCLOSURE_OPERATION), (1, 1))

    def test_reconcile_only_raises_unresolved_without_any_effect(self):
        _, prior, link = self.staged()
        self.denied(self.recheck, link, prior, exception=UnresolvedIntent, reconcile_only=True)

    # ----------------------------------------------------------- O24 denials

    def test_missing_or_revoked_execution_rights_deny_without_effect(self):
        _, prior, link = self.staged()
        actor = self.ex.actors["requester"].user_id
        execute = self.recheck_grants.pop((recheck_authority.EXECUTE, actor))
        self.denied(self.recheck, link, prior)
        for broken in (replace(execute, validity=replace(execute.validity, revoked=True)),
                       replace(execute, validity=self.period(EXPIRED, 1)),
                       replace(execute, action=recheck_authority.DISCLOSE),
                       replace(execute, issuer="other"),
                       replace(execute, fields=recheck_authority.RESULT_FIELDS),
                       replace(execute, policy_revision=2)):
            self.recheck_grants[(recheck_authority.EXECUTE, actor)] = broken
            self.denied(self.recheck, link, prior)
        self.recheck_grants[(recheck_authority.EXECUTE, actor)] = execute
        self.assertEqual(self.recheck(link, prior)["representation"], "DETAILED_COMPARISON")

    def test_shared_reference_and_foreign_recipient_disclosure_deny(self):
        _, prior, link = self.staged(shared=True)
        self.denied(self.recheck, link, prior)
        # A disclosure grant bound to another identity is not the requester's.
        foreign = self.provision_recheck(link, prior, label="recipient")
        self.provision_recheck(link, prior, label="requester")
        actor = self.ex.actors["requester"].user_id
        self.recheck_grants[(recheck_authority.DISCLOSE, actor)] = replace(
            self.recheck_grants[(recheck_authority.DISCLOSE, actor)], scope=foreign)
        self.denied(self.recheck, link, prior)

    def test_changed_requester_scope_or_rule_denies(self):
        _, prior, link = self.staged()
        rows = self.committed_coverage(link)
        base = self.recheck_scope(link, prior, rows, "requester")
        for broken in (replace(base, membership_revision=2), replace(base, role="VIEWER"),
                       replace(base, rule_version="other"), replace(base, pair_ref=ORIGINAL.pair_ref),
                       replace(base, prior_pair_ref=RECHECK.pair_ref),
                       replace(base, version_numbers=(1, 1)), replace(base, link_revision=99),
                       replace(base, case_id=uuid4()), replace(base, session_ref="x" * 64),
                       replace(base, coverage_ids=(rows[1].pk, rows[0].pk))):
            self.provision_recheck(link, prior, scope=broken)
            self.denied(self.recheck, link, prior)
        self.provision_recheck(link, prior)
        self.assertEqual(self.recheck(link, prior)["representation"], "DETAILED_COMPARISON")

    def test_wrong_prior_run_rule_or_link_revision_denies(self):
        _, prior, link = self.staged()
        self.denied(self.recheck, link, prior, prior_run_id=uuid4())
        self.denied(self.recheck, link, prior, rule_id="other")
        self.denied(self.recheck, link, prior, rule_version="other")
        self.denied(self.recheck, link, prior, expected_link_revision="99")

    def test_viewer_and_admin_only_requester_are_denied(self):
        _, prior, link = self.staged()
        for label in ("viewer", "admin"):
            self.denied(self.recheck, link, prior, request=self.ex.source.request(label))

    def test_held_and_unknown_o35_deny_the_recheck(self):
        _, prior, link = self.staged()
        for key in ("invoice_v2", "packing"):
            scope = self.context[key].scope
            original = self.histories[scope]
            for state in ("held", "unavailable"):
                self.histories[scope] = next(h["id"] for h in self.context[key].coverage["histories"]
                                             if h["id"].endswith(state))
                self.denied(self.recheck, link, prior)
            self.histories[scope] = original
        self.assertEqual(self.recheck(link, prior)["representation"], "DETAILED_COMPARISON")

    def test_direct_clearance_invocation_cannot_bypass_execution_rights(self):
        _, prior, link = self.staged()
        self.recheck_grants.pop((recheck_authority.EXECUTE, self.ex.actors["requester"].user_id))

        def clearance():
            with transaction.atomic():
                reliance.require_recheck_clearance(
                    self.requests["requester"], link_id=link.pk,
                    expected_link_revision=str(link.revision), prior_run_id=prior.pk,
                    action=recheck_authority.EXECUTE)

        self.denied(clearance)
        # Standalone Reviewer-only O35 behaviour is unchanged.
        invoice = self.context["invoice_v2"]
        with transaction.atomic():
            decision = reliance.evaluate(
                self.request, case_id=invoice.target.case_id, document_id=invoice.target.document_id,
                version_id=invoice.version.pk, expected=invoice.expected.reliance)
        self.assertIs(decision.outcome, reliance.Outcome.VERIFIED_NO_HOLD)

    def test_cross_tenant_and_revoked_identity_are_denied(self):
        _, prior, link = self.staged()
        self.denied(self.recheck, link, prior, request=self.ex.source.request("foreign"))
        revoke_all(self.ex.actors["requester"].user_id)
        self.denied(self.recheck, link, prior)

    def test_missing_committed_coverage_receipt_denies(self):
        _, prior, _ = self.original_run()
        self.successor()
        self.review("invoice_v2")
        coverage = ScopeReviewCoverage.objects.get(version_id=self.context["invoice_v2"].version.pk)
        link = self.linked(RECHECK)
        self.provision_recheck(link, prior)
        receipts = CommittedIntent.objects.using("custody").filter(effect_id=coverage.pk)
        row = receipts.values().get()
        self.assertEqual(receipts.delete()[0], 1)
        self.denied(self.recheck, link, prior)
        CommittedIntent.objects.using("custody").create(**row)
        self.assertEqual(self.recheck(link, prior)["representation"], "DETAILED_COMPARISON")

    # --------------------------------------------- concurrency and rollback

    def test_same_intent_concurrency_commits_exactly_one_effect(self):
        _, prior, link = self.staged(disclose=False)
        key, started, results = str(uuid4()), Event(), []

        def attempt():
            try:
                started.wait(30)
                results.append(self.recheck(link, prior, key=key))
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(attempt) for _ in range(2)]
            started.set()
            for future in futures:
                future.result()
        self.assertEqual(results, [recheck_authority.ACKNOWLEDGEMENT] * 2)
        self.assertEqual(ComparisonRun.objects.filter(link_id=link.pk).count(), 1)
        run = ComparisonRun.objects.get(link_id=link.pk)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=run.pk).count(), 1)
        evidence("same_intent_concurrency", run=run.pk, responses=len(results), runs=self.runs())

    def test_effect_time_revocation_rolls_back_the_whole_effect(self):
        _, prior, link = self.staged()
        actor = self.ex.actors["requester"].user_id
        execute = self.recheck_grants[(recheck_authority.EXECUTE, actor)]
        seen = []

        def revoke_late(scope, action):
            if action == recheck_authority.EXECUTE:
                seen.append(action)
                if len(seen) > 3:
                    return None
            return self.recheck_grant(scope, action)

        with patch.object(recheck_authority, "qualified_grant", side_effect=revoke_late):
            self.denied(self.recheck, link, prior)
        self.recheck_grants[(recheck_authority.EXECUTE, actor)] = execute
        self.assertEqual(self.runs(), 1)
        evidence("effect_time_revocation", execute_qualifications=len(seen), runs=self.runs())

    def test_final_o36_failure_rolls_back_the_recheck(self):
        _, prior, link = self.staged()
        with patch.object(recheck, "_assess_freshness",
                          side_effect=lambda **kwargs: (None, freshness.STALE)):
            self.denied(self.recheck, link, prior)
        self.assertEqual(self.recheck(link, prior)["representation"], "DETAILED_COMPARISON")

    def test_command_audit_failure_rolls_back_the_recheck(self):
        _, prior, link = self.staged(disclose=False)
        with patch.object(recheck, "record_applied", side_effect=DatabaseError("audit")):
            self.denied(self.recheck, link, prior, exception=Unavailable)
        self.assertEqual(self.runs(), 1)

    def test_historical_comparisons_and_reviews_remain_immutable(self):
        _, prior, link = self.staged()
        before = self.history()
        self.recheck(link, prior)
        after = self.history()
        for table, rows in before.items():
            self.assertTrue(all(row in after[table] for row in rows), table)
        self.assertEqual(ComparisonRun.objects.filter(pk=prior.pk).values().get(),
                         next(r for r in before["identity_comparisonrun"] if r["id"] == prior.pk))
        self.assertEqual(ScopeReviewCoverage.objects.count(), 3)
        self.assertEqual(VersionScopeLink.objects.count(), 2)
