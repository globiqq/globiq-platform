# 12 — Incident Response Model and Runbook Navigation

## Incident lifecycle candidate
`DETECT -> TRIAGE -> CONTAIN -> ASSESS IMPACT -> RECOVER/RECONCILE -> VERIFY INVARIANTS -> DOCUMENT/LEARN` (adapted in principle to NIST SP 800-61r3, not an adopted compliance certification).

## Roles and decision rights
- **Incident Commander (assignment TBD):** coordinates, status, escalation; does not gain document-reading, admin recovery or business-approval rights by declaring an incident.
- **Backend owner:** containment of protected commands, DB/authorization/hold verification and audited repairs.
- **Samar DevOps:** infrastructure monitoring, credential rotation, backup restoration and operating deployment boundaries, within approved access.
- **Ragab AI/Data:** worker/provider adapter health and candidate evaluation.
- **Aya QA:** independent validation and evidence capture for negative tests.
- **Founder/right holder/qualified trade owner:** approve sensitive customer data/rights, real external consequences, crisis communications and rule/closure authority if applicable.

## When an emergency is not a bypass
No one may invoke an omnipotent superuser to approve his own document; last-Admin recovery still requires separately verified qualified people and a frozen plan. In data incident, stop or restrict affected operation rather than granting blanket permissions to “fix it quickly”.

## Required incident ticket fields
`incident_id`, event time, detected_by, severity_basis, impacted capability and tenant-visibility (restricted), exact versions/correlation where permitted, scope confidence (`KNOWN/UNKNOWN`), hold/denial applied, owner, mitigation, cause hypothesis, evidence links, recover/restore ID, independent test results, communication approval, next action. **Sensitive artifacts stored separately with purpose-limited access**.

## Runbooks
- `runbooks/RB01_BACKEND_DB_OUTAGE.md`
- `runbooks/RB02_PROVIDER_OCR_OUTAGE_AND_JOB_BACKLOG.md`
- `runbooks/RB03_AUDIT_FAILURE_OR_UNKNOWN_COMMIT.md`
- `runbooks/RB04_HOLD_PROJECTION_LAG_AND_PROVENANCE.md`
- `runbooks/RB05_PRIVATE_BLOB_LEAK_OR_INTEGRITY.md`
- `runbooks/RB06_TENANT_DATA_EXPOSURE_AND_CREDENTIAL.md`
- `runbooks/RB07_BACKUP_RESTORE_DRILL.md`
- `runbooks/RB08_CATALOG_RELEASE_ROLLBACK.md`
- `runbooks/RB09_LAST_ADMIN_RECOVERY_BLOCKER.md`

## Example communication — synthetic environment only
“Trade-document extraction is unavailable; existing authorized case history remains accessible if permissions can be verified. New comparisons will not be reported as qualified without current review/link/rule/hold checks. Updates will include known and unknown impacts, never invent completed decisions.”

External guidance: NIST SP 800-61 Rev.3 https://csrc.nist.gov/pubs/sp/800/61/r3/final .
