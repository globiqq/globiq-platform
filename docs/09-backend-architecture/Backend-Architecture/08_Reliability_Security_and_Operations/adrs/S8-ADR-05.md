# S8-ADR-05 — Multi-component backup and verified restore drills
**Status:** PROPOSED / NOT ACCEPTED. **Decision owner:** Founder/Backend with qualified security/ops reviewers; product/rights approval separate.

## Context
D1.01–30 accepted protected Document Agent policies require safe version lineage, Maker–Checker independence, rights and tenant isolation; Stage7 Modular Core/PostgreSQL/worker are candidates. The existing repository main is not an executable test baseline.

## Proposed decision
Multi-component backup and verified restore drills. Scope is a **synthetic MVP candidate** and does not authorize customer documents.

## Compared alternative
PostgreSQL dump alone. This was not chosen as the leading candidate because it risks integrity, confidentiality, operability or cost without measured project evidence.

## Consequences / tradeoffs
Adds explicit guards, tests, monitoring and staff ownership. May cause safe denial or temporary pending workflows during dependency failure, while preserving unaffected operations. Avoids premature infrastructure choices; actual implementation may need revisions.

## Proof to accept
SP-08 DB+blob+audit restore, hash and state assertions. Test evidence must include commit, fixture, owner, environment, independent negative oracle and measured outcome. No test has been executed.

## Reopen trigger
Approved recovery targets or new managed storage recovery guarantees. Also reopen if business scope, data processing rights or quality target changes.
