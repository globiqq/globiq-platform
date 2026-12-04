# Test coverage matrix

| Authorization boundary | Required assertions |
| --- | --- |
| Exact IV-03/PV-03 confirmation | Both persisted coverages have three exact fields, digests, selectors and independent maker/reviewer bindings |
| Field and scope evidence | Missing each field, wrong selector, field-only records, ambiguous/unsupported/NOT_APPLICABLE evidence, stale/revoked evidence |
| Identity and membership | Missing/incomplete maker sets, unknown/conflicting identity, maker and alias denial, revoked identity/session, suspended membership |
| Tenant and mapping | Foreign tenant, unrelated document/version, wrong family/digest/line, bad mapping or attestation and supersession |
| O35 | Positive clear and all non-clear histories on both endpoints plus wrong source binding |
| Persistence | Replay and reconciliation, competing confirms, post-wait revocation, foreign-key and completeness constraints, denied runtime mutation, rollback on effect/audit/receipt failure |

The S2 setup checks both authorized negative-case controls through reconcile-only calls before any evidence mutation. Outputs and execution status are tracked separately in [CI execution](06_CI_EXECUTION_RESULTS.md).
