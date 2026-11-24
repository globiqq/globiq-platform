# Diagram — Claims vs business disposition (conceptual)

```mermaid
flowchart TD
  T[Trade context and relevant obligations] --> I[Potential exception identified]
  I --> E[Collect attributed evidence / revisions]
  E --> S[Supplier claim or external report]
  E --> J[Importer's qualified review]
  S --> J
  J --> C{Evidence + rule + competent decision?}
  C -->|Confirmed authorized outcome| O[Scoped business disposition]
  C -->|Contradiction / missing proof| U[Disputed / Unresolved / Awaiting]
  J --> A[Action/task result tracked separately]
  A -.-> N[Task completed is not automatically case resolved]
  U --> X[Escalation or further evidence when authorized]
```

**Invariant:** task success, a partner's opinion, regulator claim, closure and settlement are distinct.
