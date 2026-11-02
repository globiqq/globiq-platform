# Document and decision status vocabulary — proposed

| Label | Meaning | Not implied |
| --- | --- | --- |
| Draft | Working material for review | Accuracy, signoff, build authorization |
| Conditional Baseline | A reference model accepted only within explicitly stated assumptions/conditions | Accepted customer policy or unrestricted implementation |
| Founder Direction | Recorded product/scope intention from accountable founder | Validated technical feasibility, customer consent, legal acceptance |
| Proposed Design | Architecture or contract candidate subject to review | Final tech choice, deployed service, approval |
| Accepted ADR | Engineering choice approved by named, accountable decision-maker | Business-policy authority or successful implementation |
| Validated Evidence | Actual observed result with reproducible scope/method | Universality across other customers, documents or jurisdictions |
| Build-ready | Explicit gate that requirements, rights, contracts, tests and accountable reviewers are sufficient for a given implementation scope | Production-ready or pilot-authorized |
| Release-authorized | Separate explicit operational signoff for named scope and permitted data/users | Regulatory/bank/customs outcomes |

## Change and precedence
- A later founder decision may change future intent, while older baselines remain historically accurate with their original status.
- Technical decisions cannot on their own authorize a business, legal or regulatory action.
- Record each supersession with linked source IDs, impact on modules/contracts/tests/data rights, accountable review and date.
- An imported document, a Git commit or a merged PR is **not** evidence of field validation, test success, approved business rules or production readiness.
- When the answer is unknown, state `OPEN` or `UNKNOWN` with an owner/next verification step; don't infer a green check.
