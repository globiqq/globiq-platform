# 01 — Evidence Base, Source Precedence and Scope

## Source observations (FACT)
| Artifact | Relevant evidence | Status and implications |
|---|---|---|
| D1 `docs/01_DECISION_REGISTER.md` | 30 founder-selected D1 decisions, separate 14 technical recommendations | D1 policy accepted, tech details not auto-approved |
| S02–03 drivers and workload register | 16 drivers (P0/P1), 20 scenarios, 18 workload inputs | No measured request rate, page count, latency, provider caps, cost or retention |
| S04 domain and invariants | 36 logical entities, 32 invariants; distinct version/review/link/comparison/finding/hold | Logical only, not SQL DDL |
| S05 module catalog and seam register | BE-M01..BE-M12, S01..S16 | Logical boundaries, **not** physical services |
| S06 contract register | 41 logical operations; schemas and errors; no HTTP freeze | Schema examples validate static shape only |
| GitHub `globiqq/globiq-platform` main | README and app placeholders; `apps/api/README.md` says no API server/production DB | Actual stack implementation unverified; repository's `ADR-0001` is Proposed |
| Backend Architecture Skill / Stage 7 | Compare simplest viable baseline and alternatives against drivers and lifecycle cost | Recommend, write ADR, validate; don't silently approve |

## Precedence
1. Direct founder-approved current MVP policy and D1 policy for synthetic scope.
2. Current MVP roadmap and explicit current scope: Invoice/Packing List vertical slice, synthetic browse-only; 15 families targeted incrementally not prequalified.
3. Later conditional Stages 2–6 design for technical modeling, not product-policy authority.
4. SD/BA older material used as *candidate source*, especially where newer roadmap changes scope (Search out, Marketplace browse-only in).
5. GitHub physical repository observations for **current implementation only**, not for rewriting design/source approval.
6. Official platform/vendor docs for technology capabilities, with independent validation required.

## Facts vs recommendations
- **FACT:** Stage5 logical 12-block model, Stage6 16 seams / 41 operations and current repo scaffold.
- **RECOMMENDATION:** modular monolith, HTTP/JSON, PostgreSQL, Django/DRF leading candidate, small async worker boundary, source-protected object storage.
- **UNKNOWN:** Founder team's exact framework skills; current branch deployments outside main; provider quotas; case volumes/page-size percentiles; encryption/retention rights; customer confidentiality; detailed rules/finding closure authority.
- **BLOCKED for real pilot:** rights to actual documents/provider processing, confidentiality constraints, production controls and recovery staffing.

## Requirement boundary
We are selecting an **architecture candidate**, not building, deploying, testing, accepting a vendor contract, publishing trade rules, authorizing protected customer data, or declaring whole-shipment compliance.
