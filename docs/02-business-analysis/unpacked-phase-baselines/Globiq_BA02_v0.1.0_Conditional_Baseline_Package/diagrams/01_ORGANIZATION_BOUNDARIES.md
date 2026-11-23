# Diagram — Organization-led scoped exchange (conceptual)

```mermaid
flowchart TB
  I[Importer business perspective] --> X[Scoped evidence/action exchange]
  S[Supplier or service-provider perspective] --> X
  X --> C{Valid rights + acting mandate?}
  C -->|Yes; routine within policy| R[Bounded communication]
  C -->|Special approval applies| A[Competent domain approval]
  C -->|Unknown / conflict| H[Hold consequential act + review]
  C -->|Known prohibited| D[Do not release]
  A -->|Approved within scope| R
  R --> IC[Importer case: independent decision]
  R --> SC[Counterparty: independent claim/decision]
  IC --> O[Disposition only with authorized evidence]
```

**Invariant:** shared events do not merge rights, case dispositions or legal status. This is not network, tenant, or database architecture.
