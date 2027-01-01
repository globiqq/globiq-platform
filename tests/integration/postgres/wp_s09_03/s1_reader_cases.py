"""Stage 09 S1 link and version metadata reads on disposable PostgreSQL.

Neither read has an approved public contract. So each case asks twice with the same selectors and grants: the registered
route, which must answer the neutral 404 without a service call, and the internal owner read, which keeps every guard.
"""
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta
from hashlib import sha256
from unittest.mock import patch
from uuid import uuid4

from django.db import OperationalError
from django.utils import timezone

from o22.link_cases import LinkCases
from globiq.capabilities.trade_execution.cases.models import CaseGrant
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
from globiq.capabilities.trade_execution.documents import provenance
from globiq.capabilities.trade_execution.documents.models import DocumentReadGrant, DocumentVersion, UploadIntent
from globiq.capabilities.trade_execution.documents.provenance_models import ProvenanceClaim, ProvenanceGrant
from globiq.capabilities.trade_execution.documents.scope_review_models import ScopeReviewCoverage, ScopeReviewFieldDecision
from globiq.capabilities.trade_execution.findings.models import Finding
from globiq.capabilities.trade_execution.links import services
from globiq.capabilities.trade_execution.links.models import VersionScopeLink
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import document_read_authority, link_authority, provenance_authority
from globiq.platform.identity.membership.errors import AuthorityUnavailable
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.services import resolve, session_digest


NEUTRAL = b'{"error":{"code":"RESOURCE_NOT_AVAILABLE","message":"This item is not available."}}'


class S1ReaderApiCases(LinkCases):
    custody_fixtures = ("IV-01", "PV-01")

    def setUp(self):
        from intake_cases import IntakeCases

        login = IntakeCases.login

        def retain_reviewer_client(intake, actor):
            client = login(intake, actor)
            if actor == "reviewer":
                self.assertFalse(hasattr(self, "client"))
                self.client = client
            return client

        with patch.object(IntakeCases, "login", retain_reviewer_client):
            super().setUp()
        self.reviewer = self.ex.actors["reviewer"]
        self.case, self.sibling, self.foreign, _ = self.fixtures[self._testMethodName]
        self.invoice = self.context["invoice"].version
        self.packing = self.context["packing"].version
        self.assertEqual((self.invoice.fixture_id, self.packing.fixture_id), self.custody_fixtures)
        self.assertEqual((self.invoice.number, self.packing.number), (1, 1))
        self.assertEqual({self.invoice.case_id, self.packing.case_id}, {self.case.pk})
        self.assertTrue(session_digest(self.request), "Setup must establish a verified session")

    @staticmethod
    def rows(model, **scope):
        return list(model.objects.using("custody").filter(**scope).order_by("pk").values())

    def snapshot(self):
        scope = {"organization_id__in": (self.case.organization_id, self.foreign.organization_id),
                 "case_id__in": (self.case.pk, self.sibling.pk, self.foreign.pk)}
        rows = {model.__name__: self.rows(model, **scope) for model in (
            DocumentVersion, UploadIntent, ProvenanceClaim, ScopeReviewCoverage, ScopeReviewFieldDecision,
            VersionScopeLink, CaseGrant, DocumentReadGrant, ProvenanceGrant, ComparisonRun,
        )}
        rows["Finding"] = self.rows(Finding, run_id__in=[row["id"] for row in rows["ComparisonRun"]])
        # Include both selected tenants' evidence, including an attempted effect with a false resource ID.
        rows["AuditDecisionRecord"] = self.rows(AuditDecisionRecord, organization_id__in=scope["organization_id__in"])
        rows["CommittedIntent"] = self.rows(
            CommittedIntent, audit_id__in=[row["id"] for row in rows["AuditDecisionRecord"]],
        )
        custody = {}
        for fixture in self.custody_fixtures:
            path = self.root / f"{fixture}.content.json"
            if path.exists():
                state = path.lstat()
                custody[fixture] = (state.st_dev, state.st_ino, state.st_mode, state.st_size, state.st_mtime_ns,
                                    sha256(path.read_bytes()).hexdigest())
            else:
                custody[fixture] = None
        return rows, deepcopy((self.grants, self.facts, self.histories)), custody

    def closed(self, path, service, selectors):
        """The route answers a missing item to a qualified reviewer, before it parses or reads anything."""
        module, name = service
        with patch.object(module, name, wraps=getattr(module, name)) as called, patch.object(
            provenance, "_verify_source", wraps=provenance._verify_source,
        ) as custody:
            response = self.client.get(path, data=selectors, secure=True)
        called.assert_not_called()
        custody.assert_not_called()
        self.assertEqual((response.status_code, response.content), (404, NEUTRAL))
        request = response.wsgi_request
        self.assertTrue(request.is_secure())
        self.assertEqual(request.method, "GET")
        self.assertTrue(request.resolver_match)
        self.assertTrue(session_digest(request) == session_digest(self.request), "Reviewer session changed")
        verified = resolve(request)
        self.assertIsNotNone(verified, "Reviewer session did not resolve")
        self.assertEqual((verified[1].user_id, verified[1].person_id, verified[1].person_evidence),
                         (self.reviewer.user_id, self.people_ids["reviewer"], "QUALIFIED"))
        self.assertTrue(Membership.objects.using("custody").filter(
            pk=self.reviewer.pk, user_id=verified[1].user_id, organization_id=self.case.organization_id,
            status="ACTIVE", role="REVIEWER", revision=self.reviewer.revision,
        ).exists())
        self.assertIn("no-store", response["Cache-Control"])

    def get(self, path, service, *args, selectors=None, denied=False, **kwargs):
        module, name = service
        before = self.snapshot()
        self.closed(path, service, selectors)
        started, result = timezone.now(), None
        with patch.object(provenance, "_verify_source", wraps=provenance._verify_source) as custody:
            try:
                result = getattr(module, name)(self.request, *args, **kwargs)
            except Denied as refusal:
                self.assertTrue(denied, "The internal read refused a qualified reviewer")
                self.assertEqual(str(refusal), "")
        stopped = timezone.now()
        self.assertTrue(self.snapshot() == before, "A read changed scoped database, adapter or custody state")
        if denied:
            self.assertIsNone(result)
            custody.assert_not_called()
            return None
        if module is provenance:
            custody.assert_called_once()
        return result, started, stopped

    def committed_link(self):
        self.prepare_pair()
        self.link()
        link = VersionScopeLink.objects.get(
            organization_id=self.case.organization_id, case_id=self.case.pk,
            invoice_document_id=self.invoice.document_id, invoice_version_id=self.invoice.pk,
            packing_document_id=self.packing.document_id, packing_version_id=self.packing.pk,
            mapping_ref=link_authority.MAPPING, revision=1,
        )
        receipt = CommittedIntent.objects.select_related("audit").get(effect_id=link.pk)
        audit = receipt.audit
        self.assertEqual((audit.operation, audit.decision, audit.actor_id, audit.membership_id,
                          audit.organization_id, audit.resource_id, audit.after_revision),
                         (link_authority.OPERATION, "APPLIED", self.reviewer.user_id, self.reviewer.pk,
                          self.case.organization_id, self.invoice.pk, 1))
        self.assertEqual(receipt.actor_id, self.reviewer.user_id)
        return {"reference": link.pk, "revision": 1, "disposition": "QUALIFIED"}

    def read_link(self, *, case=None, denied=False, **overrides):
        selectors = {"invoice_document": self.invoice.document_id, "invoice_version": self.invoice.pk,
                     "packing_document": self.packing.document_id, "packing_version": self.packing.pk}
        selectors.update(overrides)
        case = case or self.case.pk
        return self.get(f"/api/v1/trade-cases/{case}/version-scope-links", (services, "read"),
                        services.Pair(case, *selectors.values()), selectors=selectors, denied=denied)

    def metadata_grant(self, version, authority, *, revoke=False):
        expires = self.epoch + timedelta(seconds=900)
        if authority is document_read_authority:
            self.ex.source.grant(version, "reviewer", expires=expires, revoke=revoke)
        else:
            with self.ex.source.intake.custodian(provenance_authority.CUSTODIAN):
                provenance_authority.provision(
                    **self.ex.source.grant_args(version, "reviewer", expires), action=provenance_authority.METADATA,
                    revoke=revoke, using="custody",
                )

    def read_metadata(self, version, *, case=None, document=None, version_id=None, denied=False):
        chosen = {"case_id": case or version.case_id, "document_id": document or version.document_id,
                  "version_id": version_id or version.pk}
        return self.get(
            "/api/v1/trade-cases/{case_id}/documents/{document_id}/versions/{version_id}/metadata".format(**chosen),
            (provenance, "metadata"), denied=denied, **chosen,
        )

    def assert_metadata(self, version, availability="AVAILABLE"):
        self.assertFalse(ProvenanceClaim.objects.using("custody").filter(
            organization_id=version.organization_id, case_id=version.case_id,
            document_id=version.document_id, version_id=version.pk,
        ).exists())
        body, started, stopped = self.read_metadata(version)
        self.assertEqual(set(body), {"version_id", "document_id", "provenance_revision",
                                     "evidence_availability", "observed_at"})
        observed = datetime.fromisoformat(body.pop("observed_at"))
        self.assertTrue(timezone.is_aware(observed))
        self.assertTrue(started <= observed <= stopped)
        self.assertEqual(body, {"version_id": str(version.pk), "document_id": str(version.document_id),
                                "provenance_revision": 1, "evidence_availability": availability})
        self.assertIs(type(body["provenance_revision"]), int)

    def test_o22_exact_s1_pair_is_read_internally_and_never_by_its_route(self):
        expected = self.committed_link()
        self.assertEqual(self.read_link()[0], expected)

    def test_o22_wrong_scope_or_link_read_authority_is_denied(self):
        expected = self.committed_link()
        self.assertEqual(self.read_link()[0], expected)
        self.read_link(packing_version=uuid4(), denied=True)
        for case in (self.foreign.pk, uuid4()):
            self.read_link(case=case, denied=True)
        original = self.grants["LINK_READ"]
        try:
            self.grants.pop("LINK_READ")
            self.read_link(denied=True)
            self.grants["LINK_READ"] = replace(original, validity=replace(original.validity, revoked=True))
            self.read_link(denied=True)
        finally:
            self.grants["LINK_READ"] = original
        self.assertEqual(self.read_link()[0], expected)

    def test_outage_after_the_lookup_is_the_refusal_of_a_missing_object(self):
        """AC-EP04-071-07 on real, qualified objects. Before the lookup the same failure is an outage."""
        expected = self.committed_link()
        for authority in (document_read_authority, provenance_authority):
            self.metadata_grant(self.invoice, authority)
        self.assertEqual(self.read_link()[0], expected)
        self.assert_metadata(self.invoice)
        for failure in (OperationalError("synthetic outage"), AuthorityUnavailable()):
            for module, name in ((services, "users_locked"), (services, "_check_holds"), (services, "_coverage"),
                                 (services, "_grant"), (services, "_lookup")):
                with self.subTest(link=name, failure=type(failure).__name__):
                    with patch.object(module, name, side_effect=failure):
                        self.read_link(denied=True)
            for module, name in ((provenance_authority, "exact_version"), (provenance_authority, "qualified"),
                                 (document_read_authority, "qualified"), (provenance, "actor_now")):
                with self.subTest(metadata=name, failure=type(failure).__name__):
                    with patch.object(module, name, side_effect=failure):
                        self.read_metadata(self.invoice, denied=True)
            known = (AuthorityUnavailable, Unavailable)
            with patch.object(services, "acting_reviewer", side_effect=failure), self.assertRaises(known):
                self.read_link()
            with patch.object(provenance, "locked_member", side_effect=failure), self.assertRaises(known):
                self.read_metadata(self.invoice)
        self.assertEqual(self.read_link()[0], expected)
        self.assert_metadata(self.invoice)

    def test_o31_exact_s1_versions_are_read_internally_and_never_by_their_route(self):
        for version in (self.invoice, self.packing):
            with self.subTest(fixture=version.fixture_id):
                self.metadata_grant(version, document_read_authority)
                self.metadata_grant(version, provenance_authority)
                self.assert_metadata(version)

    def test_o31_wrong_scope_or_independent_grant_is_denied(self):
        source, metadata = document_read_authority, provenance_authority
        self.metadata_grant(self.invoice, metadata)
        self.metadata_grant(self.packing, source)
        self.metadata_grant(self.packing, metadata)
        self.assert_metadata(self.packing)
        self.read_metadata(self.invoice, denied=True)
        self.metadata_grant(self.invoice, source)
        self.assert_metadata(self.invoice)

        # A fresh tenant preserves the same fictional actor bindings and exact
        # sources, while letting the second grant be genuinely absent.
        second = S1ReaderApiCases(self._testMethodName)
        for attribute in ("root", "fixture_dir", "inputs", "cluster"):
            setattr(second, attribute, getattr(self, attribute))
        extra = self._testMethodName + "_metadata_absent"
        second.fixtures = {self._testMethodName: self.fixtures[extra]}
        second.people = {self._testMethodName: self.people[extra]}
        try:
            second.setUp()
            second.metadata_grant(second.invoice, source)
            second.metadata_grant(second.invoice, metadata)
            second.assert_metadata(second.invoice)
            second.metadata_grant(second.packing, source)
            second.read_metadata(second.packing, denied=True)
            second.metadata_grant(second.packing, metadata)
            second.assert_metadata(second.packing)
        finally:
            self.assertTrue(second.doCleanups(), "Independent metadata scenario cleanup failed")

        for selectors in ({"case": self.foreign.pk}, {"document": self.packing.document_id}, {"version_id": uuid4()}):
            self.read_metadata(self.invoice, denied=True, **selectors)
        for authority in (source, metadata):
            with self.subTest(authority=authority.__name__):
                self.assert_metadata(self.invoice)
                self.metadata_grant(self.invoice, authority, revoke=True)
                self.read_metadata(self.invoice, denied=True)
                self.metadata_grant(self.invoice, authority)
                self.assert_metadata(self.invoice)

    def test_o31_authorized_unavailable_custody_is_truthful(self):
        self.metadata_grant(self.invoice, document_read_authority)
        self.metadata_grant(self.invoice, provenance_authority)
        self.assert_metadata(self.invoice)
        initial_custody = self.snapshot()[2]
        path = self.root / "IV-01.content.json"
        parked = self.root / "parked-iv-01"
        self.root.chmod(0o700)
        try:
            path.rename(parked)
            self.root.chmod(0o500)
            self.assert_metadata(self.invoice, "UNAVAILABLE")
            self.assertFalse(path.exists(), "GET recreated the unavailable source")
        finally:
            self.root.chmod(0o700)
            if parked.exists() and not path.exists():
                parked.rename(path)
            self.root.chmod(0o500)
        self.assertEqual(self.snapshot()[2], initial_custody)
        self.assert_metadata(self.invoice)
