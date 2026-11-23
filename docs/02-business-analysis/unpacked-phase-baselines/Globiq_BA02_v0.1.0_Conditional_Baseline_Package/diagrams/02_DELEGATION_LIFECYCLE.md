# Diagram — Delegation authority lifecycle (conceptual)

```mermaid
flowchart TD
  P[Principal and authority source established] --> G[Scoped grant issued]
  G --> U{At time of proposed action: right and grant valid?}
  U -->|Yes| Q{Special approval required?}
  Q -->|No| E[Execute bounded allowed action + record]
  Q -->|Yes| A[Competent action approval]
  A -->|Approved| E
  A -->|Denied| H[Do not execute; record reason]
  U -->|Unknown/expired/revoked| H
  G --> M[Change, suspension, expiry or revocation]
  M --> U
  E --> L[Retain historical attribution and authority evidence under applicable retention rules]
```

**Invariant:** new access cannot rely on expired grant; historical validity needs separate temporal reasoning. No generalized legal revocation effect assumed.
