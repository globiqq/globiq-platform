"""Exact S2 test bindings and BE-M06 product assertions."""

from dataclasses import replace
from uuid import uuid4

from django.db import transaction

from scope_review_cases import ScopeReviewCases, snapshot
from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.documents.extraction_models import ExtractionAttempt
from globiq.capabilities.trade_execution.documents.models import Document, DocumentVersion, Family, UploadIntent
from globiq.capabilities.trade_execution.documents.scope_review_models import ScopeReviewCoverage
from globiq.platform.authorization import scope_review_authority as auth
from globiq.platform.identity.models import SessionGrant
from django.utils import timezone


class ScopeReviewS2Cases(ScopeReviewCases):
    invoice_fixture = "IV-03"
    packing_fixture = "PV-03"
    custody_fixtures = (invoice_fixture, packing_fixture)

    def setUp(self):
        super().setUp()
        # Prove that both exact requests pass every qualification check before
        # injecting a denial. Reconciliation without a receipt writes nothing.
        before = snapshot()
        for side in self.context:
            with self.assertRaises(UnresolvedIntent):
                self.command(side, reconcile_only=True)
        self.assertEqual(snapshot(), before)

    def test_both_exact_endpoints_confirm_three_fields_without_corrections(self):
        original = {fixture: (self.root / f"{fixture}.content.json").read_bytes()
                    for fixture in (self.invoice_fixture, self.packing_fixture)}
        before = snapshot(include_coverage=False)
        for side, ctx in self.context.items():
            self.assertIsNone(self.command(side))
            self.assertEqual(self.counts(side), (1, 3, 1, 1))
            row = ScopeReviewCoverage.objects.get(version_id=ctx.version.pk)
            expected = self.inputs["scope_review_evidence"]["endpoint_expectations"][
                ("invoice", "packing").index(side)
            ]
            self.assertEqual((row.line, row.source_digest, row.result_digest, row.attestation_ref,
                              row.attestation_digest, row.mapping_digest, row.evidence_digest),
                             (ctx.target.line, ctx.version.digest, expected["expected_result_digest"],
                              auth.ATTESTATION_REF, auth.ATTESTATION_DIGEST, auth.MAPPING_DIGEST,
                              auth.EVIDENCE_DIGEST))
            self.assertEqual(ExtractionAttempt.objects.get(pk=row.attempt_id).result_digest,
                             expected["expected_result_digest"])
            self.assertEqual(dict(row.scopereviewfielddecision_set.values_list("field_key", "confirmed_value")),
                             {f["field"]: f["expected_source_and_candidate_value"] for f in expected["fields"]})
            self.assertEqual(set(row.scopereviewfielddecision_set.values_list("selector", flat=True)),
                             {f"/fields/{field}" for field in auth.FIELDS})
        self.assertEqual({f: (self.root / f"{f}.content.json").read_bytes() for f in original}, original)
        after = snapshot(include_coverage=False)
        for name in before.keys() - {"identity_auditdecisionrecord", "identity_committedintent"}:
            self.assertEqual(after[name], before[name])

    def test_missing_each_field_unsupported_values_and_stale_evidence(self):
        for side, ctx in self.context.items():
            valid = self.facts[ctx.scope]
            for idx, field in enumerate(auth.FIELDS):
                with self.subTest(endpoint=side, missing=field):
                    self.facts[ctx.scope] = replace(valid, fields=valid.fields[:idx] + valid.fields[idx+1:])
                    self.denied(side)
                bad = replace(valid.fields[idx], value={"unsupported": "structured object"})
                self.facts[ctx.scope] = replace(valid, fields=valid.fields[:idx] + (bad,) + valid.fields[idx+1:])
                self.denied(side)
            for validity in (replace(valid.evidence_validity, revision=2),
                             replace(valid.evidence_validity, revoked=True)):
                self.facts[ctx.scope] = replace(valid, evidence_validity=validity)
                self.denied(side)
            self.facts[ctx.scope] = valid

    def test_wrong_scope_family_line_and_supersession(self):
        for side, ctx in self.context.items():
            other = self.context["packing" if side == "invoice" else "invoice"]
            for target in (replace(ctx.target, case_id=self.ex.source.foreign.pk),
                           replace(ctx.target, document_id=other.version.document_id),
                           replace(ctx.target, version_id=other.version.pk),
                           replace(ctx.target, version_id=uuid4()),
                           replace(ctx.target, line=other.target.line)):
                self.denied(side, target=target)
            self.denied(side, request=self.ex.source.request("foreign"))
            valid = self.facts[ctx.scope]
            self.facts[ctx.scope] = replace(valid, source_digest=other.version.digest)
            self.denied(side)
            self.facts[ctx.scope] = valid
            doc = Document.objects.using("custody").filter(pk=ctx.version.document_id)
            doc.update(family=Family.PACKING if side == "invoice" else Family.INVOICE)
            self.denied(side)
            doc.update(family=Family.INVOICE if side == "invoice" else Family.PACKING)
            # A disposable custody seed supplies a later version, without
            # making up a new eligible fixture or changing the original.
            v = ctx.version
            with transaction.atomic(using="custody"):
                old = UploadIntent.objects.using("custody").get(pk=v.intent_id)
                later = UploadIntent.objects.using("custody").create(
                    organization_id=v.organization_id, case_id=v.case_id, membership_id=v.maker_membership_id,
                    actor_id=v.maker_actor_id, membership_revision=old.membership_revision,
                    case_revision=old.case_revision, case_grant_revision=old.case_grant_revision,
                    document_id=v.document_id, new_document_id=v.document_id, expected_version=1,
                    family=old.family, fixture_id=v.fixture_id, digest=v.digest, byte_count=v.byte_count,
                    upload_revision=old.upload_revision, store_revision=old.store_revision, expires_at=old.expires_at,
                )
                DocumentVersion.objects.using("custody").create(
                    id=later.version_id, organization_id=v.organization_id, case_id=v.case_id,
                    document_id=v.document_id, intent_id=later.pk, number=2, fixture_id=v.fixture_id,
                    digest=v.digest, byte_count=v.byte_count, maker_actor_id=v.maker_actor_id,
                    maker_membership_id=v.maker_membership_id, commit_revision=2,
                )
            self.denied(side)

    def test_mapping_attestation_and_wrong_hold_endpoint_bindings(self):
        from globiq.platform.decision_qualification import authority as hold_source
        from unittest.mock import patch

        for side, ctx in self.context.items():
            valid = self.facts[ctx.scope]
            for mapping in (replace(valid.mapping, reference="wrong-attestation"),
                            replace(valid.mapping, fixture_digest="0" * 64),
                            replace(valid.mapping, validity=replace(valid.mapping.validity, expires_at=self.epoch))):
                self.facts[ctx.scope] = replace(valid, mapping=mapping)
                self.denied(side)
            self.facts[ctx.scope] = valid

            def wrong_source(scope, now):
                facts = self.hold_facts(scope, now)
                for fact in facts:
                    fact.digest = "0" * 64
                return facts

            with patch.object(hold_source, "qualified_facts", side_effect=wrong_source):
                self.denied(side)

    def test_revoked_reviewer_identity(self):
        # Seed revocation only through the disposable custody connection.
        # The product assertion below still runs with the restricted runner.
        reviewer_id = self.ex.actors["reviewer"].user_id
        with transaction.atomic(using="custody"):
            revoked = SessionGrant.objects.using("custody").filter(
                user_id=reviewer_id, revoked_at__isnull=True,
            ).update(revoked_at=timezone.now())
        self.assertGreater(revoked, 0)
        for side in self.context:
            self.denied(side)
