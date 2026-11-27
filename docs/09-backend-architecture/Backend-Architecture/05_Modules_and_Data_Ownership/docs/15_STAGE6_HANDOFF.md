# 15 — Stage 6 Handoff: Interaction & Contract Design

## Scope of handoff
Stage 6 converts Stage5 **semantic contracts** into concrete interface specifications. Does not inherit authority to select a provider, role policy, data-rights waiver or distributed topology.

## Start from
- `registers/STAGE5_INTERACTION_SEAMS.csv`: **16 seams** to model as command/query/fact/proposal.
- `registers/STAGE5_ENTITY_OWNERSHIP.csv`: one internal source-of-truth owner per **36** Stage4 logical concepts; not 36 physical tables.
- `registers/STAGE5_DEPENDENCY_POLICY.csv`: **33 allowed/forbidden edges** to avoid hidden duplicate writers.
- `registers/STAGE5_DECISION_REGISTER.csv`: ADR candidates and policy unknowns.
- `registers/STAGE5_FITNESS_TEST_CANDIDATES.csv`: P0 contract/security tests.

## Stage6 deliverables required
1. Logical operation register for protected resource/action and rights; stable request/response models separate Viewer summary vs detailed result.
2. FE↔BE: identity/session, membership, case, upload, status, review, link, comparison, findings, hold-safe visibility and browse-only catalog. No search.
3. Backend↔AI/Data: scoped analysis request/response, idempotent attempt, evidence status `UNAVAILABLE`, invalid version handling, provider failure and permission expiry.
4. AI/Data↔Backend catalog import: qualified dataset rights, versioned fictional release, provenance and unknown goods origin; no real supplier verification.
5. Per operation: owner/actor and source/derived right check, request and policy versions, schema/examples, error taxonomy, timeout/retry/cancel, idempotency, concurrency, ordering, audit and visibility.
6. Safe external integrations: none required in the present MVP; do not design agentic customs/bank execution contracts accidentally.
7. QA contract tests matrix and signed reviewer ownership across Backend, AI/Data, FE, QA, DevOps.

## Stage6 dependencies/gates
- Rule author and Finding disposition actor: OPEN business policy; return restricted/unknown until formally set.
- Source rights to actual customers: OPEN; synthetic only now.
- Worker isolation/queue and transport: pending Stage7; logical asynchronous semantics can be specified without choosing broker.
- Physical persistence, FK/index and tenant DB split: pending Stage11 and measured workload.

## Roles
- Founder/Backend: final state/effective authorization and API/business contract integration.
- Ragab AI/Data: OCR, extraction eval, tradeflow transformation and candidate artifacts.
- Mostafa: FE payload/read/error states and accessibility.
- Aya: contract/failure/security test execution and evidence.
- Samar: deployability, logs, secrets, versioned environment behavior.

## Required signoff before more than conditional design
Accountable technical owner(s) review state ownership and contract seams; business/right owner approves nontechnical legal confidentiality/rights and real release scope separately. Stage5 remains PREPARED until signoff is recorded.
