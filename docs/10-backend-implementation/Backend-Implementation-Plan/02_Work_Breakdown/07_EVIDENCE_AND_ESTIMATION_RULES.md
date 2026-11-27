# Evidence, Definition of Ready/Done, and Estimates

## Before a task is Ready (at eventual implementation time)
- Source refs, exact approval status, owner and reviewer are pinned.
- Its dependency prerequisites are accepted or an explicit safe test-only stub is qualified.
- Fixture data may legally be used; scope and forbidden paths are explicit.
- Positive and negative acceptance oracles are reviewed **before** implementation.
- Relevant framework/DB/worker choices are proven or held open behind adapters.
- Reproducible environment and Git branch policy are known.

## After implementation — Definition of Done proposal (not already met)
1. Product code and regression tests on a reviewable PR/commit.
2. Successful **actual** test commands with environment, SHA, timestamp and fixture hash.
3. Negative tests include Tenant BOLA, same-human maker, revoked rights, stale v2, hold and audit failure whenever relevant.
4. Any disabled protected endpoint stays disabled; no unauthorized business rule or simulated success.
5. Reviewer checks contracts, domain boundaries, database migrations and P0 test evidence independently.
6. Documentation and trace IDs updated; blocked/skipped tests marked honestly.
7. Rollback/recovery behavior proven where state changing; implementation lead records acceptance or rework.

## Evidence classes
- `DESIGNED_NOT_RUN`: test exists as plan/spec, never counted as executed.
- `EXECUTED_REFERENCE_ONLY`: small independent model/fixture; **not** Globiq backend implementation evidence.
- `EXECUTED_PRODUCT`: executable test on identified actual product build + environment.
- `REVIEWED`: independent review evidence attached.
- `ACCEPTED`: authorized named signature and date with explicit scope. Does not imply product release.
- `BLOCKED_POLICY`, `BLOCKED_ENV`, `FAILED`, `WAIVED_WITH_AUTHORITY`: explicit separate states; waiver cannot bypass immutable rights/safety requirements.

## Effort and scheduling policy
All effort estimates remain `TBD_AFTER_TEAM_CAPACITY_AND_SPIKE` (not zero). Do not fill arbitrary dates or story points. After framework and DB proof, estimate each package using lower/likely/upper **with assumptions, experience, capacity and risk**, then derive an actual capacity-aware critical path. Our current longest graph chain counts prerequisites only, **not duration**.

## Work split for Claude Code — later Stage12.3, not today
Each WP can be split into smaller coding tasks **after** Stage12 full plan acceptance. Each coding task is one bounded PR with source+tests; no autonomous ADR rewriting, auto-merge, credential/data exfiltration, or broad repository modification.
