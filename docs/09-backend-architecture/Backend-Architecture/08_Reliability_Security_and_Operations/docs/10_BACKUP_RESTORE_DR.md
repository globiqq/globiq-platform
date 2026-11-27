# 10 — Backup, Restore, RPO/RTO and Disaster Recovery

## Goal
Restore an **internally consistent, authorized** picture of Organization/TradeCase/DocumentVersion/ReviewEvent/Link/ComparisonRun/Holds/Audit, private source blobs, catalog release pointers and any durable pending jobs. Restoration success is NOT merely “PostgreSQL starts”.

## Proposed backup components
| Component | Back up/replicate | Restore consistency check |
|---|---|---|
| PostgreSQL relational state | Versioned base backup plus WAL/PITR if selected; encrypted and access-scoped | Transaction/constraint integrity, chosen consistent recovery point |
| Private object storage | Encrypted versioned object backups with integrity digests; scoped storage policy | Every exposed DocumentVersion resolves exact bytes/digest |
| Audit and decision lineage | Mandatory DB audit records or qualified durable audit chain | Every protected effect has traceable historical decision evidence |
| Outbox/job state | DB-persisted intents and leases | Reconcile pending vs known complete; do not replay remote unknown blindly |
| Secret/config/infra as code | Restricted encrypted config backup and reproducible deployment manifests | Known-good credential/key restoration and rotation |
| Catalog release pointer | Immutable qualified snapshot and current release reference | Public/demo projection matches authorized release; no mixed cards |

## Restore drill protocol — must actually be executed to claim pass
1. Select synthetic fixture snapshot and controlled fault; record source commit, dataset identifier, DB backup ID, blob snapshot ID, region/env, recovery operator.
2. Isolate restore into a **new restricted environment**, no live partner/provider egress and no active unqualified background dispatch.
3. Restore DB to documented consistent point; check archived WAL coverage when PITR is used (PostgreSQL WAL does not automatically restore external object bytes/config).
4. Restore object snapshot and verify byte-level hashes for sampled/all relevant DocumentVersion fixture references; resolve missing objects/retention not by substituting current files.
5. Restore audit, holds, recovery plan and catalog release references; reconcile job state without blindly duplicating outcomes.
6. Run tenant isolation, Viewer projection, maker-checker, hold effect-time and version/STALE invariants on restored fixture.
7. Re-enable only permitted jobs following qualified fresh rights; compare final observed recovery time and lost-change window to **approved** RTO/RPO if targets exist, else report measured values as unapproved observations.
8. Record artifact, owner, result and corrective action. Drill `NOT_RUN` until executed by DevOps/QA.

## RPO and RTO
- **RPO:** maximum tolerable loss of committed eligible data, business-approved target `TBD`.
- **RTO:** time to restore approved minimum service, business-approved target `TBD`.
- Define separately source files, human decisions, job recovery and browse-only catalog; do not invent “99.9%” or “1-hour RTO”.
- A tested PostgreSQL PITR plan is incomplete unless object retention, encryption keys, object revision alignment and application authority are also accounted for.

## Security and DR ownership
Samar DevOps: backup setup/runbook; Founder/Backend: lineage/invariant verifier; Aya QA: independent oracle and test evidence; Founder/rights holder: recovery objectives and location/retention approval. Two-human admin recovery is separate from operational database restoration.

Reference: https://www.postgresql.org/docs/current/continuous-archiving.html .
