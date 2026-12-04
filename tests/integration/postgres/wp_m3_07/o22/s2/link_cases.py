"""O22 and independent LINK_READ on the exact S2 pair."""

from dataclasses import replace
from uuid import uuid4

from django.db import transaction

from o22.link_cases import LinkCases
from s2.s2_cases import ScopeReviewS2Cases
from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.documents.models import DocumentVersion, UploadIntent
from globiq.capabilities.trade_execution.documents.scope_review_models import ScopeReviewCoverage
from globiq.capabilities.trade_execution.links import services
from globiq.capabilities.trade_execution.links.models import VersionScopeLink
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.authorization import link_authority as source, scope_review_authority as review
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.services import revoke_all


class LinkS2Cases(LinkCases, ScopeReviewS2Cases):
    @classmethod
    def o22_test_names(cls):
        return sorted({name for suite in (LinkCases, cls) for name in vars(suite) if name.startswith("test_")})

    def provision(self):
        fixture = self.inputs["link_authority"]
        mapping = self.inputs["shipment_line_mapping"]
        cov = tuple(ScopeReviewCoverage.objects.get(version_id=self.context[side].version.pk).pk
                    for side in ("invoice", "packing"))
        reviewer = self.facts[self.context["invoice"].scope].reviewer
        reviewer_pin = next(p for p in self.inputs["maker_review_authority"]["people"]
                            if p["operational_role"] == "REVIEWER" and "reviewer-confirmer" in p["actor_ref"])
        self.assertEqual(fixture["scope"], mapping["scope"])
        self.assertEqual({row["action"] for row in fixture["rights"]}, {"O22", "LINK_READ"})
        self.assertEqual(len(fixture["rights"]), 2)
        for row in fixture["rights"]:
            for bound in ("actor_ref", "person_ref", "membership_ref", "membership_revision"):
                self.assertEqual(row[bound], reviewer_pin[bound])
            self.assertEqual(row["identity_evidence_revision"], reviewer.identity_revision)
            self.assertEqual((row["mapping_ref"], row["attestation_ref"], row["attestation_revision"]),
                             (source.S2.mapping_ref, source.S2.attestation_ref, source.S2.revision))
            self.assertEqual(row["required_mapping_revision"], mapping["revision"])
            self.assertEqual(row["required_source_version_refs"],
                             [p["source_version_ref"] for p in mapping["source_dependencies"]])
            self.assertEqual(row["required_source_sha256"], [c.version.digest for c in self.context.values()])
            self.assertEqual(row["required_current_coverage_refs"], [
                e["coverage_expectation_ref"] for e in self.inputs["scope_review_evidence"]["endpoint_expectations"]
            ])
            self.grants[row["action"]] = source.Grant(
                uuid4(), review.ISSUER, reviewer, self.scope, cov,
                tuple(mapping["scope"][key] for key in
                      ("shipment_ref", "lot_ref", "invoice_line_ref", "packing_line_ref")),
                row["mapping_ref"], review.ATTESTATION_DIGEST, row["action"], row["purpose"],
                tuple(row["allowed_result_fields"]), row["policy_revision"], row["scope_revision"],
                self.period(row["validity"], row["rights_revision"]),
            )

    def link(self, *, request=None, pair=None, key=None, reconcile_only=False):
        return services.confirm(request or self.request, pair or self.pair, key=key or str(uuid4()),
                                reconcile_only=reconcile_only, mapping_ref=source.S2.mapping_ref)

    def read(self):
        return services.read(self.request, self.pair, mapping_ref=source.S2.mapping_ref)

    def test_positive_replay_and_separate_disclosure(self):
        self.prepare_pair()
        key = str(uuid4())
        with self.assertRaises(UnresolvedIntent):
            self.link(key=key, reconcile_only=True)
        self.assertEqual(self.totals(), (0, 0, 0))
        self.assertIsNone(self.link(key=key))
        self.assertIsNone(self.link(key=key, reconcile_only=True))
        link = VersionScopeLink.objects.get(organization_id=self.scope[0])
        self.assertEqual((link.mapping_ref, link.revision, link.attestation_ref, link.attestation_digest),
                         (source.S2.mapping_ref, source.S2.revision, source.S2.attestation_ref,
                          source.S2.attestation_digest))
        self.assertEqual((link.invoice_version_id, link.packing_version_id),
                         (self.pair.invoice_version, self.pair.packing_version))
        self.assertEqual((link.invoice_coverage_id, link.packing_coverage_id), self.grants["O22"].coverage)
        self.assertEqual((link.invoice_digest, link.packing_digest),
                         tuple(ctx.version.digest for ctx in self.context.values()))
        self.assertEqual(self.read(), {"reference": link.pk, "revision": 1, "disposition": "QUALIFIED"})
        read = self.grants["LINK_READ"]
        for invalid in (None, replace(read, validity=replace(read.validity, revoked=True)),
                        replace(read, validity=replace(read.validity, expires_at=self.epoch)),
                        replace(read, fields=(*read.fields, "quantity"))):
            self.grants["LINK_READ"] = invalid
            self.assertIsNone(self.link(key=key))
            with self.assertRaises(Denied):
                self.read()
        write = self.grants["O22"]
        self.grants["O22"] = replace(write, reference=uuid4())
        with self.assertRaises(IntentConflict):
            self.link(key=key)
        for validity in (replace(write.validity, revoked=True), replace(write.validity, expires_at=self.epoch)):
            self.grants["O22"] = replace(write, validity=validity)
            self.rejected(key=key, reconcile_only=True)
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_revoked_session_and_suspended_membership_on_replay(self):
        self.prepare_pair()
        key = str(uuid4())
        self.link(key=key)
        reviewer = self.grants["O22"].actor
        member = Membership.objects.using("custody").filter(pk=reviewer.membership_id)
        member.update(status="SUSPENDED")
        self.rejected(key=key, reconcile_only=True)
        with self.assertRaises(Denied):
            self.read()
        member.update(status="ACTIVE")
        revoke_all(reviewer.actor_id)
        self.rejected(key=key)
        with self.assertRaises(Denied):
            self.read()
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_exact_endpoint_and_tenant(self):
        self.prepare_pair()
        for name in vars(self.pair):
            self.rejected(pair=replace(self.pair, **{name: uuid4()}))
        for case in (self.ex.source.sibling, self.ex.source.foreign):
            self.rejected(pair=replace(self.pair, case_id=case.pk))
        self.rejected(pair=services.Pair(self.pair.case_id, *self.scope[4:], *self.scope[2:4]))
        self.rejected(request=self.ex.source.request("foreign"))
        self.rejected(request=self.ex.source.request("admin"))
        self.link()
        # Seed a later version under disposable custody. The original source
        # and historical link remain intact, and version 2 gains no authority.
        version = self.context["invoice"].version
        with transaction.atomic(using="custody"):
            original = UploadIntent.objects.using("custody").get(pk=version.intent_id)
            original.pk, original.version_id = uuid4(), uuid4()
            original.document_id = original.new_document_id = version.document_id
            original.expected_version = 1
            original.save(using="custody", force_insert=True)
            DocumentVersion.objects.using("custody").create(
                id=original.version_id, organization_id=version.organization_id, case_id=version.case_id,
                document_id=version.document_id, intent_id=original.pk, number=2,
                fixture_id=version.fixture_id, digest=version.digest, byte_count=version.byte_count,
                maker_actor_id=version.maker_actor_id, maker_membership_id=version.maker_membership_id,
                commit_revision=2,
            )
        self.rejected()
        with self.assertRaises(Denied):
            self.read()
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_both_hold_histories_at_commit_and_read(self):
        self.prepare_pair()
        self.link()
        for side, ctx in self.context.items():
            for h in ctx.coverage["histories"]:
                if h["expected"] != "VERIFIED_NO_HOLD":
                    with self.subTest(side=side, history=h["id"]):
                        self.histories[ctx.scope] = h["id"]
                        self.rejected()
                        with self.assertRaises(Denied):
                            self.read()
            self.histories[ctx.scope] = f"{side}-clear"

    def test_mapping_b_is_inaccessible_through_mapping_a_default(self):
        self.prepare_pair()
        self.link()
        for mapping_ref in (source.MAPPING, "unknown"):
            with self.assertRaises(Denied):
                services.confirm(self.request, self.pair, key=str(uuid4()), mapping_ref=mapping_ref)
            with self.assertRaises(Denied):
                services.read(self.request, self.pair, mapping_ref=mapping_ref)
        with transaction.atomic(), self.assertRaises(Denied):
            services._qualified(self.request, self.pair, "LINK_READ")
        self.assertEqual(self.totals(), (1, 1, 1))
