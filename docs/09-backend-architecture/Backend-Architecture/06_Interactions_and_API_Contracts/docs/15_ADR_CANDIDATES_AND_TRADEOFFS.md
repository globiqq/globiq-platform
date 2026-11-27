# 15 — Contract ADR Candidates & Trade-offs

These decisions are **recommended architecture directions, not Founder-approved product-policy changes**. The system's `ADR-0001 Monorepo Modular Core` remains Proposed in GitHub, not silently accepted here.

| Candidate | Recommendation | Rejected/alternative | Reason / revisit |
|---|---|---|---|
| S6-ADR-01 | Semantic commands/queries/decisions/facts before transport | Freeze HTTP/REST before Stage7 | Preserves modular/monolith and worker options; Stage7 technology evaluation |
| S6-ADR-02 | One authoritative owner for protected state, ports for cross-owner decisions | Shared ORM write into other domain modules | Avoid cycles, confused authority, partial inconsistent writes |
| S6-ADR-03 | Role-, purpose-, resource- and rights-specific DTO allowlists | FE hides fields from large detailed DTO | Prevent direct API leaks and new field creep |
| S6-ADR-04 | Intent-bound idempotency on protected commands | Retry always creates a new action | Prevent duplicate comparisons/recoveries/versions after timeout |
| S6-ADR-05 | AI result as proposal with exact attempt/version contract | OCR directly updates reviewed data | Keeps authority human and lineage version-specific |
| S6-ADR-06 | Authoritative effect-time hold & rights guards | Wait for async materialized projection only | Avoid unsafe gap when worker delayed |
| S6-ADR-07 | Error taxonomy separates domain not-run/inconclusive/held/timeout | Universal `success/error` boolean | UI accuracy and safe reconcilability |
| S6-ADR-08 | Historical result unchanged; freshness and reliance independent | Overwrite MATCHED with failed due to later issue | Forensic integrity & D1 policies |
| S6-ADR-09 | Synthetic catalog release qualified before browsing | Publish all AI-generated trade cards immediately | Rights and misleading real-supplier claims |
| S6-ADR-10 | Restricted finding disposition & rule publication until authority resolved | Infer Reviewer may close/author any rule | No unapproved product policy changes |
| S6-ADR-11 | No external bank/customs agent or supplier outreach contract in MVP | Design full agentic workflow upfront | MVP scope and safety gating |
| S6-ADR-12 | Reproducible synthetic fixture/schema validation first, then executed provider/consumer tests | Call documentation-only tests 'passed integration' | Evidence discipline |

## Unsettled choices deferred by design
- REST/gRPC/event broker/in-process and gateway strategy: Stage7.
- Physical endpoints/HTTP status/DB schema/stream processing: Stage11 after candidate selection.
- Quantitative SLOs/limits/retention: Stage3 had TBD without measurements; don't invent.
- Accountable business rule version publisher and Finding closer: Founder gate; contract blocked.
- Public browse access policy, real customer rights, review confidentiality, emergency recovery organization authority proof: competent gate.
