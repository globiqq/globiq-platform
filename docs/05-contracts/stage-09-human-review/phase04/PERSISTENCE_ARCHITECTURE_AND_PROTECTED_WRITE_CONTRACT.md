# Phase 04 — advisory persistence: architecture and protected-write contract

**Status: PARTIALLY IMPLEMENTED, PROTECTED PART NOT COMMITTED.** One independently safe component is committed (a pure storage-validation module). The persistence model, its migration and its PostgreSQL proof exist as a **draft kept out of the commits**, because FLV-7 evidence for a protected write is incomplete and the decisions it depends on are open. Nothing here is a verification, an approval or a risk acceptance; no ledger entry, WP id or Founder verification is created or pre-filled. See [`OPEN_GATES_AND_MANUAL_VERIFICATION.md`](OPEN_GATES_AND_MANUAL_VERIFICATION.md) for the exact blockers.

## 1. What exists, and where

| Part | State | Location |
|---|---|---|
| **Pure storage validation** (`prepare_storage`, `validate_advisory`, `validate_bindings`, `payload_digest`, `classify_resubmission`) | **implemented, tested, committed** | `packages/contracts/stage09_advisory/storage.py`, `tests/contracts/stage09_advisory/test_storage_validation.py` |
| Persistence model `AdvisoryArtifact` and migration 0017 (composite foreign keys, constraints, triggers) | **draft, verified at database level on local PostgreSQL 17.11, NOT committed** | `phase04-protected-draft.patch`, kept outside the repository (see the manual verification section) |
| PostgreSQL proof of the draft (`wp_s09_04`, 18 cases) and a local PostgreSQL launcher | draft, in the same patch | same |
| **The protected write service** (authorization, tenancy, custody, audit, idempotency) | **NOT built** | needs an authority design and open decisions |
| A public ingestion API; an advisory read projection | **NOT built, by instruction and by policy** | n/a |

## 2. The pure component (committed)

`prepare_storage(advisory, bindings)` answers one question: *is this advisory, with these Backend-supplied bindings to two exact document versions, well-formed, consistent, non-authoritative and fully bound?* It does no I/O, qualifies nothing and writes nothing; an `accepted` decision is **never an authorization**. The Backend, in a transaction it owns and after its own checks, supplies the bindings.

It rejects, with stable codes: an unknown advisory or source contract version; anything that would make advice authoritative (any authority flag true, `granted_authority` other than `NONE`, a verified relationship, a Backend link, an approval-like key anywhere); a missing or malformed digest, comparison id or evidence id; an unknown mapping status; a payload that claims a Backend version binding; an advisory that was not validated; missing, extra or unqualified bindings (non-UUID, nil, upper-case, padded, wrong type); a version digest that differs from the advisory's source digest (roles cannot be swapped); the same version or the same document on both sides. Its accepted output is the exact column set of the stored record (without actor, membership or audit fields) and the SHA-256 of the canonical payload, which is the payload's immutable identity. `classify_resubmission` separates an identical replay from a conflicting resubmission; it never suggests an update.

Verified by 19 dedicated tests (63 contract tests in total pass), including agreement with the JSON schema and nine injected defects, all caught.

## 3. The draft persistence model (not committed)

`identity_advisoryartifact` is an append-only record of **advice**, bound to two exact Backend versions. Columns use `first_*` and `second_*`, not `invoice_*` and `packing_*`: Stage 08 pairs are not the Backend's Invoice/Packing List pair, and the model must not imply a family mapping that policy (Q8) withholds.

| Concern | How the draft enforces it (in the database itself) |
|---|---|
| Exact version binding, tenant and case isolation | **composite foreign keys** `(organization_id, case_id, document_id, version_id)` onto `identity_documentversion`'s existing exact-scope key: a version of another organization, another case or another document cannot be referenced, whatever a service does |
| Digest binding | `BEFORE INSERT` trigger (security definer) compares each digest with the stored version's digest; the runtime role needs no read access to versions |
| Non-authoritative by construction | check constraints: authority class constant, relationship never verified, contract versions fixed, relationship mode in the known set |
| Payload agrees with the columns | one check constraint over the JSON payload: advisory id, comparison id, contract versions, authority class, relationship mode, both source digests, every authority flag false, `granted_authority = NONE` |
| Distinct versions | check: two different versions of two different documents |
| Duplicate and conflicting submissions | unique `(organization, case, first version, second version, source comparison)`: an identical replay and a conflicting payload both collide; the service tells them apart with `classify_resubmission` |
| History is preserved | `BEFORE UPDATE OR DELETE` and `BEFORE TRUNCATE` triggers raise for **every** role, including the owner and the cluster administrator; the runtime role is also granted only `SELECT, INSERT`; foreign keys use `ON DELETE RESTRICT`, so a bound version cannot be deleted |
| Timestamp | `recorded_at` has a **database** default (`now()`): the caller cannot choose or omit it |
| Migration reversal | refused when any history exists; removes the protections cleanly when empty |

Limits of the draft: a PostgreSQL superuser can still `DISABLE TRIGGER`; the payload digest is not recomputed by the database (JSON canonicalization differs from `jsonb`), so the **service** must compute it with the pure component; nothing here records an actor-qualified audit event.

## 4. The protected-write contract (proposed; not implemented)

A future `record_advisory` operation, to be a Backend operation with an approved id and a Founder GO:

1. **Preconditions (all inside one PostgreSQL transaction, existing locking order):** an authenticated, active, session-verified actor; a membership whose role and revision are current; case read authority for the case; exact organization/case/document/version resolved through the existing exact-version reads; current provenance, rights and hold clearance (O31/O35) for **both** versions; a grant that names this exact operation, the exact scope, the comparison id and the payload digest (a **new authority type**: see the open gates); no unresolved intent for the key.
2. **Input:** an advisory (`stage09-advisory/1`) and an idempotency key. Backend-owned bindings are **looked up by the Backend**, never taken from the caller: the caller names selectors, not identities.
3. **Effect:** `prepare_storage`, then one INSERT, committed **atomically** with its audit decision and receipt (`record_applied`), so an audit failure leaves no artifact and an artifact failure leaves no audit effect.
4. **Idempotency:** the same key and the same intent replays; the same exact comparison with different content is a conflict (409) and never an update; a different comparison of the same versions is new history.
5. **Prohibited side effects (asserted in the draft by row counts):** no `ComparisonRun`, `Finding`, `VersionScopeLink`, review event, recheck or hold change; no mutation of any existing record; no automatic link or comparison.
6. **Errors:** every denial is the neutral not-found/denied of the existing operations; unavailable dependencies are 503; invalid advisories are a bounded 400 with the stable codes above (no payload echo).
7. **Disclosure:** none until a recipient-safe projection and its policy exist; an advisory is never returned to a caller who could not already see both versions.

## 5. FLV-7 mapping (what is and is not satisfied)

| FLV-7 item | Status |
|---|---|
| (a) P0 negative-path tests executed on the actual product | **partial**: database-level negatives executed locally (scope, digest, authority, duplicate, immutability, concurrency, rollback); service-level P0 (BOLA, role/membership revocation, maker-checker, rights, stale version, hold, audit) **cannot exist without the service** |
| (b) real PostgreSQL integration evidence | **partial**: real PostgreSQL 17.11 (local, Windows, conda-forge build) for the database level; the CI foundation (pinned Docker image, hosted runner) **not run** |
| (c) fail-closed authorization | **not met**: no authorization layer exists to test |
| (d) audit atomicity | **not met** for a service; only plain transaction rollback was shown |
| (e) risk acceptance recorded before merge | **none** (nothing for the Founder to accept yet) |
| (f) worker command paths | **not applicable** until a transport decision (D-11) |

Therefore the protected write is **not** presented as complete, and nothing protected is committed.
