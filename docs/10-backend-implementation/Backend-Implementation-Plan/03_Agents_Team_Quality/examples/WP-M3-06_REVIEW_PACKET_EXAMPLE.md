# Worked example: `WP-M3-06 — Independent field review and correction`

**Example only. No execution authorization.** Source: Stage12.2 WP-M3-06 (`CONDITIONAL_IMPLEMENTATION`), owner `Founder / Backend Lead`, reviewer `Aya / QA + founder architecture review`; actual WP dependencies: `WP-M3-05;WP-M3-11;WP-M2-05`. Source Stage6 operations `O20;O21`, Stage4 invariants `S4-I08;S4-I09`.

## Backend-only objective
Implement the *authoritative server-side* action confirming a human's version-scoped review of mock AI-derived Invoice/PL FieldCandidates, with audited immutable ReviewEvent. **Not** build AI model, FE review page, real OCR, or live source handling.

## Entry gate
- `WP-M3-05` validated synthetic candidates, `WP-M3-11` deny-by-default authoritative hold/reliance guard, `WP-M2-05` transactional audit/idempotency primitives accepted as appropriate.
- D1 maker-checker and exact-version rights policy pinned, same-person evidence available, trusted authentication, org permissions and data-rights scopes effective; default block if any dependency unqualified.
- Role owners/human reviewers assigned; isolated synthetic DB and fixtures; Stage9 product validation still open generally.

## Acceptance oracles — no invented PASS
1. Independent eligible reviewer with correct organization/rights and evidence confirms exact version and records immutable review + mandatory audit consistently.
2. Same actual person via another account cannot self-review; AdminGrant alone cannot review.
3. Foreign organization/resource, missing document rights, revoked role, UNKNOWN maker, stale version/attempt or active qualified hold denies safely.
4. Competing revisions or changed current qualification at commit lead to conflict/deny; no half-written ReviewEvent or missing audit.
5. Outbound DTO doesn't disclose source bytes/evidence or unauthorized fields to a Viewer.
6. Tests are run against actual Backend/product datastore once ready; recording written or reference tests is **not** a pass.

## Allowed action at future implementation time
Scoped Backend domain/app/repository adapter files selected in signed task; tests in dedicated Backend suite; explicit PR/branch. No public `Finding Closure`, emergency recovery, rule publishing, real OCR calls, broad policy changes, or shared migration edit alongside other agent.

## Human signoff
Backend Lead (implementation authority), independent QA and qualified code reviewer. If founder wrote implementation, second eligible **human** reviewer required for protected state. AI reviewer report supplements this, never signs off.

## Failure / rollback
If P0 deny path fails, PR `BLOCKED` and task remains unaccepted. On unknown-commit retry, reconcile idempotency effect; never delete historic audit to 'undo' a decision. Rollback and hold behavior to be tested in later actual environment.
