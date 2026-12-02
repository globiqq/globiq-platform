# WP-M5-06 fixture publication guard

## Source and scope

Baseline d6589a2524f52dc1eda45f10b6163e3e6d3f7e52 passed 19 checks and contains WP-M5-05 (PR #52) and WP-M2-05. A2 is active. Verification covered 13 source and 66 decision pins. The [task packet](../../../../docs/10-backend-implementation/Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M5-06.md) maps O38 to BE-M11, S4-I23/S4-I24 and ADR-11. [L-019](../../../../docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md) remains NOT_QUALIFIED / BLOCKED_POLICY.

Proposed GQ-02 scope is WP-M5-06_DISPOSABLE_POSTGRESQL_TEST_ONLY for the seven exact IDs and digests in [fixture_inventory.json](fixture_inventory.json). Globiq owns the freshly authored fictional identities and commercial values. Hash raw bytes before parsing. A changed byte requires requalification. Apply each rejection delta alone to A or its setup. The missing-rights delta omits a trusted setup row. Fixture payloads do not confer authority. Excluded uses are recorded in the inventory. Actual GQ-02 and separate B2 GO are pending.

## Proposed B2 design

- Reuse the WP-M2-01 lifecycle, SCRAM credentials and ownership receipts with postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f. Apply existing product migrations only inside the run-owned database. Seed fictional Django users, organizations and actual ACTIVE memberships with positive revisions. Attribute commands to the real fixture actor and membership. Use a second tenant for isolation controls.
- The run-owned schema holds scoped immutable snapshots (UUID, SHA-256, canonical bytes), revisioned candidates, a single revisioned pointer per scope, fixture-only authority and append-only transitions with old/new targets and revisions. Composite references bind candidate, pointer and history to exact scoped snapshot identities. Seed with distinct custodian credentials. The runner has no write authority over snapshots or test rights, and may only append transitions. Fixture rights bind actor, membership, organization, scope, action, purpose, effective time, expiry, revocation and revision. Case-scoped BE-M02 supplies no catalog rights. This guard exists only in the harness.
- In one Django PostgreSQL READ COMMITTED transaction, lock current identity and membership using existing lock order, lock the scope pointer and lock authoritative rights and candidate. Revocation takes the same authority lock. Check rights at effect-time after waiting, using the PostgreSQL clock. Validate candidate revision, scope, bytes, digest, shape and manifest before permitting a new effect. No external I/O in the transaction.
- Bind real BE-M12 Intent.bind to actor, membership, organization, operation, purpose, scope UUID as resource ID, and requested positive pointer revision. Use a UUID v4 key and a versioned tuple of target UUID, candidate revision and eight unsigned 32-bit words from the exact SHA-256. Use locked_receipt for serialization and conflict detection before requiring CAS on a new effect. Recheck current rights, exact scoped target and matching historical audit/transition before returning a replay, including after lost acknowledgment. Missing or inconsistent evidence fails closed. A prior result never grants authority.
- Start the empty pointer at revision 1. A new effect CASes the pointer, appends transition evidence and calls record_applied with real membership and policy revisions and the transition UUID as effect ID. Pointer, transition, APPLIED audit and receipt commit together. Failures escape the owning transaction. Reversion uses a distinct intent, new pointer revision, current reversion rights and valid evidence for the immutable historical target. Rollback of a failed transaction leaves the previous pointer intact. Reversion preserves all history.
- Local fixture reads independently recheck membership, read rights and the committed pointer revision before projecting bounded fixture fields. Cached values confer no disclosure. Verify run ownership before teardown. Confirm cleanup of fixture schema, database, roles and container on success and failure using the existing lifecycle. Return nonzero when execution or cleanup fails.

## Proposed P0 matrix

All cases are NOT_RUN. Future results classify synthetic guard proofs as EXECUTED_TEST_FIXTURE, existing product regressions as EXECUTED_PRODUCT and reference-only results as EXECUTED_REFERENCE_ONLY. Real O37/O38 are BLOCKED_POLICY and NOT_RUN. Local fixture reads provide no real O39/O40 endpoint evidence. Live O35 remains UNKNOWN and fail-closed.

| Case | Action | Required committed-state evidence |
| --- | --- | --- |
| PG-C01 | Activate A then B using current rights and successive revisions. | Pointer identifies exact scope and digest. One transition, APPLIED audit and receipt per effect with correct actor, membership revision and effect reference. |
| PG-C02 | Replay an identical authorized intent after a later activation. | Reconcile original effect, with no extra writes and no unrelated pointer disclosure. |
| PG-C03 | Revert B to historical A using current reversion rights and new key. | New revision and audit/receipt, with both snapshots and prior transitions preserved. Runner UPDATE/DELETE against immutable evidence denied. |
| PG-C04 | Omit the test right, expire it and revoke it in separate tests. | Deny original command and replay. No changes or disclosure. |
| PG-C05 | Use an unauthorized actor, inactive membership, foreign scope and wrong organization. | Deny without exposure or side effects. Unrelated tenant remains unchanged. |
| PG-C06 | Remove the candidate or advance its revision. | Deny the stale or missing activation without changes. |
| PG-C07 | Send wrong digest, then separately reuse a key with different target/digest/scope. | Deny invalid digest or conflict. Keep prior result private and intact. |
| PG-C08 | Race distinct intents on one expected revision and race matching intents independently. Include direct wrong revision. | One CAS winner. Stale revision fails. Matching intents reconcile one effect. |
| PG-C09 | Hold an authority lock and commit revocation before blocked activation or replay. Also order activation first. | Waiter rechecks on acquiring the lock. Revocation-first denies. Earlier lawful effects remain historical and replay disclosure is denied. |
| PG-C10 | Apply frozen unresolved-geography, invalid-provenance and false-commercial-claim deltas. Separately vary supplier/product links, association eligibility, verification/origin claims and Decimal/currency/quantity/unit. | Deny all malformed cases individually, including scoped FK evidence for foreign references. Pointer and evidence remain unchanged. |
| PG-C11 | Inject transition, audit and receipt insert failures independently. | Verify zero partial changes from another connection. |
| PG-C12 | Drop commit acknowledgment before retry. | Reconcile matching audit, receipt and transition once. Unavailable or contradictory evidence fails closed. |
| PG-C13 | Attempt local read using a stale cache after pointer change and after revocation. | Give only currently qualified authoritative projection or deny. Revocation denies all disclosure. |
| PG-C14 | Withhold required historical evidence in isolated setup for reversion and replay. | Deny both with intact pointer and history. |
| PG-C15 | Inspect teardown after passing and failed runs, with separate teardown-failure injection. | No remaining owned resources on successful cleanup. Test or cleanup failure yields nonzero exit. Unowned resources untouched. |

Use independent PostgreSQL connections, bounded barriers and pg_blocking_pids for PG-C08/C09. For negatives, inspect committed rows and relevant SQLSTATEs and compare unaffected tenant state. Use bounded in-memory mutations or isolated setup changes for faults beyond the five frozen deltas.

## B2 files and evidence

Propose tests/integration/postgres/wp_m5_06/{run.py,publication_cases.py,fixture_schema.sql} and one postgres-fixture-publication-guard job in .github/workflows/backend-harness.yml. Use existing CPython 3.12/Linux x86_64 and hash-pinned apps/api/requirements.lock. Run python tests/integration/postgres/wp_m5_06/run.py --run-id with the isolated run ID, plus existing required checks and applicable M2/M5 regressions. Capture final head, commands, input/lock/schema hashes, image and version, role grants, counts, lock waits, rollback and cleanup. B2 requires separate authorization for the runner and CI changes.

Independent QA is unperformed. Real catalog provenance, durable rights ownership, BE-M11/BE-M02 integration, O37/O38 execution and O39/O40 disclosure require separate authority and evidence. Stop on source or hash mismatch, unqualified rights, unsafe target or teardown, missing mandatory P0 proof, or a need to change product boundaries. Preserve product modules, migrations, public APIs, ledger and canonical releases. No real ingestion, external providers or commercial operations.
