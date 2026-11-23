# Business-continuity exploration and recovery integrity

## Two objectives **not yet approved**
- **RTO:** maximum business-acceptable interruption before selected service is restored, decided by business owner.
- **RPO:** maximum business-acceptable recovery-point gap/data loss, also business-owned. Do not conflate with replication lag or provider marketing promises (EXT-01 / EXT-02).

## Discover dependencies before designing schedules
1. Core durable state: context/reviews/authorization decisions and timestamps; source reference may be append-oriented but immutability is design candidate.
2. Evidence blobs + versions + document/lot applicability: recovery must be **mutually consistent** with DB metadata.
3. Policy evidence and revocation timeline: restored older grants must not automatically regain effect power.
4. External-effect intents/attempts/observations: a restored pending job might already have caused an external submission, so block and reconcile.
5. Secrets/config/release manifest: technically restore only approved secrets, rotated as needed after incident.
6. Audit and process rights: a backup copy is another processing/disclosure location; protect its retention/residency.

## Recovery modes (candidate, not selected)
A. Backup-and-restore for infrequent critical outage, if validated RTO/RPO and cost allow.  
B. Redundant in-region runtime/state and automated failover if there is business need, verified replication and rights.  
C. Cross-region DR only if commercial/legal data residence, processor rights, quantified RTO/RPO and operational maturity justify it. **Never default to geo-replication of protected evidence.**

## Conservative recovery workflow
**Quarantine first:** pause all external effects + worker dispatch; gate protected reads as needed. → Verify backup provenance, lawful restore destination and secrets. → Restore DB and evidence objects to mutually compatible versioned point. → Validate source links, revocation/authority history, outstanding cases and status separation. → Reconcile any external attempts whose state could have changed during outage using competent external evidence, not re-send. → Run tenant separation tests and controlled manual fixture. → Qualified technical/security/business owner approves resuming scoped work. → Report known gaps and decisions.

## Test evidence checklist
Restore end-to-end to isolated environment with synthetic/permissioned fixtures; checksum and version references; document-to-lot mapping; prior/historical findings; revoked grants; unknown effects; tenant-visibility denies; restore timing and actual data gap; operator observation and rollback. **Copy exists ≠ restorable business state.**
