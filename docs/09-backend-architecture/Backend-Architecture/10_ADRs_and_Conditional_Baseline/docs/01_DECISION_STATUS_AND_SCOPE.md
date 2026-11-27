# 01 — Scope, precedence and decision authority

## Product scope (existing founder direction)
- Synthetic-first Document Agent: Invoice ↔ Packing List exact immutable versions, AI candidates, qualified human review, exact scope linking, explicit compare, findings and independent holds.
- Browse-only clearly fictional marketplace; no search, autonomous workflow, RAG/chatbot, direct supplier trading or commercial validation claims.
- Later document families require type-specific qualification. No external banking/customs filing or automatic acceptance.

## Strict status vocabulary
| Label | Meaning in Stage10 | May it be promoted here? |
|---|---|---|
| `ACCEPTED_FOUNDER_POLICY` | 30 D1 decisions explicitly selected by founder | Preserve, do not fabricate new founder acceptances |
| `RECOMMENDED_*` | Engineer direction; insufficient runtime acceptance | No |
| `DEFERRED_TECH_SELECTION` | Framework/cloud/vendor not chosen | No |
| `PROPOSED_POLICY_GATED` | Logic can be described; commercial authority unapproved | No |
| `REFERENCE_PASS` | Isolated tests/contracts passed | Never count as product pass |
| `PRODUCT_RUNTIME_PASS` | Test evidence from real Globiq service | **None supplied** |
| `ACCEPTED_ADR` | Named approver, date, supporting evidence and passing gates | **None created in this package** |
| `RELEASE_AUTHORIZED` | Formal customer rights and deployment approval | **Not in scope** |

## Precedence and conflict policy
Original business/source documents keep their recorded status; later accepted founder policies clarify them within MVP scope; Stage4–8 are conditional models and Stage9 is partial reference evidence. Do not rewrite historical artifacts, silently turn diagrams into schemas, or upgrade tentative technology due to reference smoke success. `BE-D1-DEC-31` is explicitly RECOMMENDED even though source row metadata mentions founder accepted conversation; see `SOURCE_QUALITY_ISSUES.csv`.

## Boundaries
Backend design may specify denial defaults for unqualified actions, but cannot approve rights for real documents, vendor processing, customer confidentiality, trade rule publishing or finding closure. Framework/vendor pricing/region/performance SLO are open. This package is a design handoff, not source code, migration, endpoint implementation, or deployment.
