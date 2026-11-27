# Living plan change control after signoff

1. **Read-only status**: Stage12.4 reviewed plan v1.0 becomes the execution *reference* only once the Founder signs its specific hash. Its 53/9 WP IDs, 134 dependency edges and D1/ADR statuses may not be silently edited.
2. **Small scope change**: if a task needs a different file path or test command, attach a task amendment with exact reason, source/approval impact and QA review; preserve original WP ID and trace.
3. **Architecture change**: Framework/provider, module ownership, API breaking change, DB isolation or authorization effect requires a named ADR change proposal, alternatives, rollback, test evidence and authority before rebaselining.
4. **Business authority change**: Never let coding agents accept Finding closure, real-data/provider rights, D1.31 automation or emergency recovery; only qualified human/rightsholder decisions can unlock G items.
5. **Security failure**: P0 failure means affected acceptance blocked. No silent waiver or lowering severity; any exception requires actual authority, compensating controls, expiry and follow-up.
6. **Plan versioning**: Bump plan version, new SHA manifest, affected WP/review/test crosswalk and supersession note; retain historical signed snapshot.
7. **Repository drift**: Source files in GitHub must be reverified against package hash if altered; manual copy with missing files is an incomplete import.

## Minimal request for exception
`exception_id, original WP/source/decision, requested deviation, why, risk tier, alternatives, affected tests, data rights, migration/rollback, qualified approver, signature/UTC, expiry, release implication, new plan version`.

**Implementation feedback stage:** Architecture evolution is a later tracked activity. Documentation completion does not imply a stable product codebase exists.
