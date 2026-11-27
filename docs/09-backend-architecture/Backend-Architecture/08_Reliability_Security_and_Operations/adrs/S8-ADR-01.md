# S8-ADR-01 — Fail-closed protected effects and scoped degradation
**Status:** PROPOSED / NOT ACCEPTED. **Decision owner:** Founder/Backend with qualified security/ops reviewers; product/rights approval separate.

## Context
D1.01–30 accepted protected Document Agent policies require safe version lineage, Maker–Checker independence, rights and tenant isolation; Stage7 Modular Core/PostgreSQL/worker are candidates. The existing repository main is not an executable test baseline.

## Proposed decision
Fail-closed protected effects and scoped degradation. Scope is a **synthetic MVP candidate** and does not authorize customer documents.

## Compared alternative
Permit with stale cached auth. This was not chosen as the leading candidate because it risks integrity, confidentiality, operability or cost without measured project evidence.

## Consequences / tradeoffs
Adds explicit guards, tests, monitoring and staff ownership. May cause safe denial or temporary pending workflows during dependency failure, while preserving unaffected operations. Avoids premature infrastructure choices; actual implementation may need revisions.

## Proof to accept
SP-06 authorization outage/hold race; no unrelated blanket outage. Test evidence must include commit, fixture, owner, environment, independent negative oracle and measured outcome. No test has been executed.

## Reopen trigger
Real availability data demonstrating alternative safe authoritative policy replication. Also reopen if business scope, data processing rights or quality target changes.
