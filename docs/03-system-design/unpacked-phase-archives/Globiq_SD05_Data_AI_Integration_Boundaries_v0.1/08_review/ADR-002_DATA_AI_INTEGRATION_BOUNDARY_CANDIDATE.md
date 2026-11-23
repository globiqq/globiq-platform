# ADR-002 (PROPOSED) — Source-qualified data and advisory AI boundary
**Status:** `PROPOSED / NOT ACCEPTED FOR BUILD`

### Context
Globiq has evidence claims from multi-party trade processes, rights/competence uncertainty, possible AI assistance and uncommitted external providers. SD03 O2 is an exploration baseline; SD04 identifies 12 logical responsibilities without service decisions.

### Proposal
Use immutable-reference concepts for evidence revisions and separate (a) data-source qualification, (b) operation-specific rights, (c) action authority, (d) external effect observation. Treat AI output as a scoped advisory proposal. Distinguish `EFFECT_UNKNOWN` and source-attributed external claims. Represent all as *logical interfaces* compatible with in-process or future worker topology.

### Alternatives considered
- Single `isVerified` flag and shared global document table — rejected as semantics conflation and data leak risk.
- All trade capabilities as 12 independent services — not chosen: unproven operational workload, coupling and rights complexity.
- AI agent directly owns workflow and sends external actions — rejected because authority remains human/competent institutional.
- No AI, deterministic + humans — retained as **mandatory experimental baseline** for each AO opportunity.

### Consequences
Higher upfront contract/provenance rigor; additional unknown statuses and test cases; clearer service extraction seams if proven useful; more explicit UI explanations; required competent owner sign-off per jurisdiction and dataset.

### Validation / triggers
Approve only after independent source-rights, feasibility, test oracle and product scope. Revisit if actual users/workflows show different lifecycle/rights or O3 workloads justify isolation. Source gate G06-02/03/04 remains open.
