"""Independent expiry windows for the real O31 transaction, shared by PostgreSQL tests."""
from time import sleep
from unittest.mock import patch

COMMITTED_EXPIRED = "O31 committed the expired claim, audit, receipt and authorization evidence"


def killed_post_audit_mutant(result):
    """Only a successful commit of the expired effect proves this mutant was exposed."""
    return (result.testsRun == 1 and not result.errors and not result.skipped and len(result.failures) == 1
            and result.failures[0][1].strip().splitlines()[-1] == f"AssertionError: {COMMITTED_EXPIRED}")


def check_expiry(case, version, expires, submit, *, after_evidence):
    from django.db import connection
    from django.utils import timezone
    from globiq.capabilities.trade_execution.documents import provenance
    from globiq.platform.audit.evidence_models import AuthorizationEvidence, RightsVersion
    from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
    from globiq.platform.identity.clock import database_now
    from globiq.platform.identity.membership.errors import Denied

    applied, record = provenance.record_applied, provenance.record_receipt
    receipts, evidence, refused = [], [], []

    def cross_expiry():
        case.assertTrue(connection.in_atomic_block)
        case.assertLess(database_now(), expires, "Grant expired before the intended boundary")
        sleep(max(0, (expires - timezone.now()).total_seconds()) + 0.2)
        case.assertGreaterEqual(database_now(), expires)
        case.assertGreaterEqual(timezone.now(), expires)

    def audit(*args):
        receipt = applied(*args)
        receipts.append(receipt)
        case.assertEqual(receipt.audit.resource_id, version.pk)
        case.assertTrue(provenance.ProvenanceClaim.objects.filter(pk=receipt.effect_id, version_id=version.pk).exists())
        case.assertTrue(AuditDecisionRecord.objects.filter(pk=receipt.audit_id, decision="APPLIED").exists())
        case.assertTrue(CommittedIntent.objects.filter(audit_id=receipt.audit_id, effect_id=receipt.effect_id).exists())
        if not after_evidence:
            cross_expiry()
        return receipt

    def keep(*args):
        case.assertEqual(args[-1].effective_until, expires)
        try:
            row = record(*args)
        except Denied:
            refused.append("evidence")
            raise
        evidence.append(row)
        case.assertEqual((row.audit_id, row.effect_id), (receipts[0].audit_id, receipts[0].effect_id))
        case.assertEqual(row.action, "provenance.amendment.submit")
        case.assertLess(row.authorized_at, expires)
        if after_evidence:
            cross_expiry()
        return row

    # Observe the actual grant lookup. A refusal from any other guard is not this proof.
    qualified = provenance.rights.qualified

    def observe(member, item, action, now):
        try:
            return qualified(member, item, action, now)
        except Denied:
            if evidence and now >= expires and action == provenance.rights.SUBMIT and item.pk == version.pk:
                refused.append("final grant")
            raise

    with patch.object(provenance, "record_applied", audit), patch.object(provenance, "record_receipt", keep), \
            patch.object(provenance.rights, "qualified", observe):
        try:
            submit()
        except Denied:
            denied = True
        else:
            denied = False

    case.assertFalse(connection.in_atomic_block)
    case.assertEqual(len(receipts), 1)
    case.assertEqual(len(evidence), int(after_evidence))
    receipt = receipts[0]
    # Observe committed state on the separate fixture connection, without granting
    # the command role read access to authorization evidence.
    stored = (
        provenance.ProvenanceClaim.objects.using("custody").filter(pk=receipt.effect_id).exists(),
        AuditDecisionRecord.objects.using("custody").filter(pk=receipt.audit_id).exists(),
        CommittedIntent.objects.using("custody").filter(audit_id=receipt.audit_id).exists(),
        AuthorizationEvidence.objects.using("custody").filter(audit_id=receipt.audit_id).exists(),
    )
    if not denied and after_evidence and all(stored):
        case.fail(COMMITTED_EXPIRED)
    case.assertTrue(denied)
    case.assertEqual(refused, ["final grant" if after_evidence else "evidence"])
    case.assertEqual(stored, (False,) * 4)
    if after_evidence:
        case.assertFalse(RightsVersion.objects.using("custody").filter(pk=evidence[0].rights_id).exists())
    return receipt.effect_id
