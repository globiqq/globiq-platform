# 14 — Sequence Walkthroughs, Failures & Recovery

## Golden path (logical sequence)
```mermaid
sequenceDiagram
  participant F as Frontend
  participant B as Backend
  participant A as AI/Data Processor
  participant R as Independent Reviewer
  F->>B: CreateCase (authorized principal)
  B-->>F: case_ref (scoped)
  F->>B: Commit Invoice v1 + Packing v1 (permitted)
  B-->>F: immutable version refs
  B->>A: extraction attempts (scoped content refs)
  A-->>B: candidate fields + evidence states
  B-->>F: processing completed ≠ reviewed
  R->>B: Confirm fields on exact versions
  B-->>R: qualified review events
  R->>B: Confirm exact versions/lot/line link
  B-->>R: link confirmation
  F->>B: Explicit comparison intent + idempotency
  B-->>F: qualified scoped result OR NOT_RUN/INCONCLUSIVE
```

## New v2 does not rewrite prior run
```mermaid
sequenceDiagram
  participant F as Frontend
  participant B as Backend
  participant R as Reviewer
  F->>B: Commit Invoice v2
  B->>B: Preserve v1/history; derive prior result STALE
  B-->>F: v2 ref, no inherited review/link
  R->>B: Review v2; re-confirm exact v2/PL scope
  F->>B: Explicit re-check (new intent)
  B-->>F: New ComparisonRun
```

## Provenance conflict/Hold path
```mermaid
sequenceDiagram
  participant C as Contributor
  participant B as Backend
  participant Q as Independent Reviewer
  C->>B: Submit maker amendment on Invoice v1
  B-->>C: intake accepted, not qualified
  Q->>B: Record triage with materiality assessment
  B->>B: Authoritative scoped hold + audit
  B-->>Q: hold ref; dependents safe from reliance
  Q->>B: Qualified assessment/resolution or new review
  B-->>Q: hold resolution/requalification state
  Note over B: Historical outcome unchanged; no auto re-check
```

## Failure cases traced to contract guards
1. AI returns candidates for another DocumentVersion ⇒ quarantine/reject; do not attach wrong version.
2. FE submits `is_admin:true` ⇒ ignored for authority; actor derived from trusted context.
3. Rights revoked between accepted OCR job and provider call ⇒ deny provider access, mark attempt state safely.
4. Reviewer approves v1 while maker revision changed ⇒ version conflict or qualification hold.
5. Hold arrives while comparison running ⇒ final reliance check prevents qualified publication.
6. Request times out after state commit ⇒ reconcile same idempotency intent, never duplicate decision.
7. Catalog release lacks trade source rights ⇒ no publish; demo fixture must state NOT_PERFORMED derivation.
8. Viewer guesses comparison ID and asks for details ⇒ deny/hide without existence leak.
9. Finding closure attempt without policy authority ⇒ reject; not inferred from Viewer/Contributor/Reviewer role.
10. Same person tries recovery as both verifier and approver ⇒ deny despite two different accounts.
