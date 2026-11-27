# 14 — Candidate Architecture Walkthroughs

## Scenario GP-01 — Two-human Invoice/Packing List path
1. Contributor authenticates, current Membership/tenant/rights checked.
2. `CreateTradeCase` through BE-M03; `CommitDocumentVersion` via BE-M04 creates immutable references and audit; object blob is private.
3. BE-M05 creates idempotent permitted extraction intent. When worker enabled, dispatcher claims job after commit. AI returns candidates bound to attempt/version/digest, never approval.
4. BE-M06 Reviewer independent of known Makers reviews field evidence, records ReviewEvent with exact DocumentVersion.
5. BE-M07 independent Link Confirmer verifies both versions and lot/line scope.
6. BE-M08 gets explicit request, revalidates role/version/link/rule/rights/holds, creates immutable ComparisonRun and potentially BE-M09 Finding.
7. BE-M02 checks read projection; Viewer receives only lifecycle and freshness if permitted; detailed values not serialized.
8. BE-M12 writes required audit for protected mutations; correlation preserved.

## Scenario GP-02 — Version replacement
Invoice v2 creates a **new immutable version**. Historical ReviewEvent and Link for v1 remain historical; dependent comparisons become `STALE`, not altered. No automatic compare. New field review/link and explicit intent are required.

## Scenario GP-03 — Late provenance hold during background processing
Credible maker evidence is submitted; independent triage or trusted deterministic guard activates authoritative hold on affected reliance. Async materialized views may lag; effect-time sensitive commands check authoritative state and refuse stale eligibility. Historical Outcome and closed Finding disposition do not magically change. Requalification via independent Reviewer, then fresh explicit Re-check if needed.

## Scenario GP-04 — Timeout after comparison commit
Client sends idempotency K. Server commits ComparisonRun C, but network reply lost. Retry with K + same canonical intent returns/reconciles C; a deliberately new Re-check uses new intent and creates distinct run. Unknown commit state is reconciled rather than assumed failure.

## Scenario GP-05 — OCR provider quota/timeout
Job remains retryable with bounded backoff after qualified rights and state revalidation; no fake reviewed fields, no OCR `COMPLETED` if status unknown. Interactive case operations continue without false completion. Worker does not inherit session privileges.

## Scenario GP-06 — Synthetic catalog
Ragab AI/Data delivers versioned demo card release with truthful `origin_class` and rights evidence. BE-M11 validates permitted publication, serves browse/list and item detail only. No Search, no supplier authenticity claim, no unqualified release override.

## Scenario GP-07 — Admin recovery
Backend protects last Admin; multi-human identity and org authority proof remain open. Technology evaluation cannot invent verifier/approver identities. No emergency execution in synthetic demo without verified case-specific operators.
