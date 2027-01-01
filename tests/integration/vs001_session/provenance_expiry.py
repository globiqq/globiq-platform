"""Disposable PostgreSQL developer check for O31. Does not execute a guarded hosted suite."""
from contextlib import ExitStack
from datetime import timedelta
from pathlib import Path
import secrets
import socket
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID, uuid4

import developer_postgres as dev

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "postgres"))
from wp_m4_03.expiry_boundary import check_expiry, killed_post_audit_mutant


def exercise(suite):
    from django.db import connections, transaction
    from django.test import override_settings
    from django.utils import timezone
    from globiq.capabilities.trade_execution.documents import provenance
    from globiq.capabilities.trade_execution.documents.models import DocumentVersion
    from globiq.platform.authorization import provenance_authority as rights
    from trade_effects import TradeEffects
    from wp_m4_03.run import MUTANTS

    # Reuse the synthetic account and document setup under the restricted runtime login.
    base = next(type(test) for test in suite if isinstance(test, TradeEffects) and type(test).__name__ == "TradeEffects")
    with base.owner() as owner:
        owner.execute(f"""
            CREATE ROLE {rights.CUSTODIAN} NOLOGIN NOINHERIT NOBYPASSRLS;
            GRANT SELECT ON identity_organization, identity_membership, identity_document,
                identity_documentversion TO {rights.CUSTODIAN};
            GRANT SELECT, INSERT ON identity_provenancegrant TO {rights.CUSTODIAN};
            GRANT USAGE ON SEQUENCE identity_provenancegrant_id_seq TO {rights.CUSTODIAN};
            GRANT SELECT ON identity_provenancegrant TO {dev.RUNTIME};
            GRANT SELECT, INSERT ON identity_provenanceclaim TO {dev.RUNTIME};
        """)

    class Expiry(base):
        def runTest(self):
            self.enterContext(override_settings(PROVENANCE_AUTHORITY_KEY=secrets.token_urlsafe(48)))
            case, _ = self.opened()
            upload = self.upload(case).json()["upload_intent_id"]
            self.assertEqual(self.commit(upload).status_code, 204)
            version = DocumentVersion.objects.get(intent_id=upload)
            request = self.worker.get("/auth/session/", secure=True).wsgi_request
            refs = dict(case_id=case, document_id=version.document_id, version_id=version.pk)
            with self.owner() as db:
                preparer = db.execute("SELECT id FROM identity_membership WHERE user_id=%s", [self.outsider]).fetchone()[0]
            expires = timezone.now() + timedelta(seconds=3)
            with transaction.atomic(using="custody"), connections["custody"].cursor() as cursor:
                cursor.execute(f"SET LOCAL ROLE {rights.CUSTODIAN}")
                rights.provision(**refs, organization_id=UUID(self.org), membership_id=UUID(str(self.member_id)),
                                 action=rights.SUBMIT, expires_at=expires, using="custody")

            def submit():
                provenance.submit(request, **refs, preparer_membership_id=preparer,
                                  expected_revision=1, key=str(uuid4()))

            check_expiry(self, version, expires, submit, after_evidence=self.late)

    mutate = next(apply for name, apply, _ in MUTANTS if name == "removed_post_audit_requalification")
    for mutant in (False, True):
        for late in (False, True):
            with ExitStack() as stack:
                if mutant:
                    mutate(stack)
                test = Expiry()
                test.late = late
                result = test.run()
            if result.errors or result.skipped or result.testsRun != 1:
                raise AssertionError(result.errors or result.skipped or result)
            if mutant and late:
                if not killed_post_audit_mutant(result):
                    raise AssertionError(result.failures or "Post-audit mutant survived")
                outcome = "mutant killed by committed expired effect"
            else:
                if not result.wasSuccessful():
                    raise AssertionError(result.failures)
                outcome = "denied and rolled back"
            print(f"LOCAL_DEVELOPER_CHECK mutant={mutant} after_evidence={late}: {outcome}", flush=True)


def main():
    with TemporaryDirectory(prefix="vs001-o31-") as folder:
        dev.local.STATE = Path(folder)
        dev.local.CLUSTER = dev.local.STATE / "pgdata"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        with dev.local.database(port):
            from django.db import connections
            try:
                with dev.membership_suite() as suite:
                    exercise(suite)
            finally:
                connections.close_all()


if __name__ == "__main__":
    main()
