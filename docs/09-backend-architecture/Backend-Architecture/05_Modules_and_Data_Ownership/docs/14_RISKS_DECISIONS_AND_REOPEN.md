# 14 — Risk and Decisions-by-Exception Register

The following risks are prioritized for reviewer attention; they are not solved by drawing modules. `registers/STAGE5_RISK_REGISTER.csv` preserves machine-readable status, severity, owner and mitigation.

| ID | Severity | Risk | Status | Action |
|---|---|---|---|---|
| S5-R01 | HIGH | Real customer source/derivative/processors rights unqualified | OPEN real data | No real document/provider processing; source-specific rights by actual authority |
| S5-R02 | HIGH | Org-wide Reviewer access conflicts with customer confidentiality | OPEN real data | Validate per-customer access policy pre-pilot, no blanket new rights |
| S5-R03 | HIGH | Recovery needs two actual independent qualified humans | OPEN real accounts | No recovery superuser; staff/proof/runbook gate |
| S5-R04 | HIGH | Unqualified rule owner and finding closure authority | OPEN Stage6 before frozen contract | Keep policy authority TBD; no compliance stamp or arbitrary closure |
| S5-R05 | HIGH | Owner bypass via cross-module persistence calls | RECOMMENDED | Interface boundaries and code fitness; no direct foreign writes |
| S5-R06 | HIGH | Review auto-accepts candidate or new version | RECOMMENDED | No AI approval; effect-time maker-set and version refs |
| S5-R07 | HIGH | Delayed holds/freshness wrongly shown current | RECOMMENDED | Authoritative effect-time guard and version-specific checks |
| S5-R08 | HIGH | Rights check concentrated at UI or gateway only | RECOMMENDED | Per resource/action/purpose and derivatives on backend |
| S5-R09 | MEDIUM | Too many logical modules implemented as forced microservices | RECOMMENDED | Group by capability first; measurement before deployment split |
| S5-R10 | MEDIUM | Unqualified tradeflow dataset published as verified firm | RECOMMENDED | Fictional catalog, release validation/labels and provenance |
| S5-R11 | HIGH | Non-atomic protected command & audit divergence | RECOMMENDED | Required decision audit commit consistent with state |
| S5-R12 | HIGH | Reviewer both submits and assesses material self-interest | OPEN policy detail | Independent reviewer guard; escalate conflicts, define standard |
| S5-R13 | MEDIUM | No executable app verified on current main | KNOWN main only | Keep spec-only; recheck branches/code at implementation |
| S5-R14 | MEDIUM | No workload/SLO data to justify separate deployments | OPEN measurements | Measure stage3 workload; no fixed p95/QPS/cost promise |
| S5-R15 | HIGH | Lineage evidence paths expose source data to Viewer/admin | RECOMMENDED | Field-level disclosure and guarded evidence refs |
| S5-R16 | MEDIUM | Future 15 families default to fully qualified | OPEN qualification | Per family/subtype qualification; founder approves released subset if gate fails |
| S5-R17 | MEDIUM | Scope references mistaken for verified global shipment/order | RECOMMENDED | Use typed claims and explicit link scope, avoid global shipment schema inference |
| S5-R18 | HIGH | Cross-organization data leak via async worker or cache | RECOMMENDED | Explicit scope in job and action, re-evaluate rights at effect, no unsafe cache |

## Founder interruption policy
**No interruption needed** for reversible source-first synthetic modeling, code module packaging alternatives, exact DTO shape when semantics unchanged, example fixtures, dependency diagrams, or test candidates.

**Pause for accountable decision before real-world effect** if any of: (a) new access to actual client/customer data, (b) external processor/provider approval, (c) broadening confidentiality/share/export rights, (d) changing who can approve Findings or commercial rules, (e) unilaterally reducing founder-targeted document family release scope, (f) adopting cross-company collaboration or verified supplier/transaction workflow, (g) real recovery without independent people.

## Future evidence to collect
- Feasible source-specific rights, retain/delete policy, pilot confidentiality and processor contracts.
- Actual protected operation counts, payload/page sizes, user concurrency, OCR throughput, evaluation accuracy and budget.
- Executable code/branch checkout and dependency manifests; main branch is documentation scaffold today.
- Authority designation for finding close and rule version approval.
- Contract review by Founder Backend, Ragab AI/Data, Mostafa FE, Aya QA and Samar DevOps.
