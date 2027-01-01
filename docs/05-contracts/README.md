# Interface and integration contracts

Record candidate vs reviewed vs approved contracts explicitly. Capture request/response or event schema versions, ownership, security and data rights, errors and backward compatibility.

No API is deployed by this scaffold. Each package below states its own approval status.

## Packages

- [`vs-001/`](vs-001/README.md) — VS-001 authenticated workspace: sign in, organization context, session end and sign out (design approved by the product owner; product verification `NOT_RUN`).
- [`stage-09-human-review/`](stage-09-human-review/README.md) — Stage 09 human review architecture, advisory contract and the Local Document Agent (PDF).
- [`excel-trade-reconciliation/`](excel-trade-reconciliation/README.md) — Excel Trade Reconciliation in the Local Document Agent (local, synthetic-data MVP; candidate, not approved).
