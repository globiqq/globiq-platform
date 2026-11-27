# 01 — Scope, Authority, Evidence and Precedence

## Source-derived binding constraints
1. **D1 founder-accepted:** identity/org membership, admin vs operational role; exact-version independent Reviewer; scoped version links; explicit compare; viewer lifecycle-only projection with permission; immutable history; protective hold propagation and independent requalification; limited evidence submission. Exact accepted set = D1.01–30. D1.31 system-guard+human-triage remains recommended.
2. **Stages 2–3:** drivers/security first, workload measurements unknown, numeric reliability/availability/cost unapproved.
3. **Stages 4–6:** entity and ownership maps plus 41 logical commands/queries and error taxonomy are **candidate contracts**, not implemented routes or database tables.
4. **Stage 7:** preferred candidate modular core, PostgreSQL, private object storage, durable jobs and replaceable AI processing; Django leading but not selected; no cloud/broker/provider approved.
5. **System Design SD07/SD09:** candidate threats and tests, rights-first approach; build authorization separately gated; failure/uncertainty cannot be promoted to passed or verified.

## Source-specific references reviewed
- `Backend-Architecture-Skill(1).zip`: `01-core/architecture-workflow.md` Stage 8; `01-core/cross-concept-reliability-map.md`; `02-concepts/partial-failures-and-recovery.md`, `timeouts-deadlines-cancellation.md`, `retries-backoff-circuit-breakers.md`, `idempotency-delivery-semantics-deduplication.md`, `throttling-and-capacity.md`, `testing-and-verification.md`; `04-checklists/reliability-checklist.md`.
- `Globiq_System_Design.zip` nested `Globiq_SD07_Security_Quality_Architecture_v0.1.zip`: `02_threat_model/THREAT_MODEL_METHOD_AND_ABUSE_CASES.md`, `04_quality_and_reliability/QUALITY_ARCHITECTURE_AND_MEASUREMENT.md`, `06_verification/ORACLE_AND_TEST_EXECUTION_PROTOCOL.md`; nested SD09 `07_gates_release/BUILD_READINESS_GATES.md`.
- Stage7 `docs/15_STAGE8_HANDOFF.md` and `registers/VALIDATION_SPIKES.csv`, `docs/19_FOUNDER_GATES_AND_UNKNOWNS.md`.
- Stage6 `registers/STAGE6_OPERATIONS.csv`, `STAGE6_SEAM_CONTRACTS.csv`, `STAGE6_ERROR_TAXONOMY.csv`.

## Important statuses
`FOUNDER_ACCEPTED`: D1.01–30 business policies. `PROPOSED`: architecture, control and runbook suggestions made here. `UNVERIFIED`: no runtime measurement or executed test. `BLOCKED`: do not enable actual sensitive action. `TBD`: needed decision or metric with owner and evidence trigger.

## Out of scope
No Agentic Workflow, Search/RAG/chatbot, bank/customs transactions, actual supplier verification, automated financial/legal compliance certification, real customer document upload/external provider processing without rights, unauthorized Finding closure or RuleVersion publishing. No invention of an accepted SLO or personnel for emergency recovery.
