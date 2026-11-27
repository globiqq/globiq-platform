# 07 — Verification/traceability plan

## Coverage chain
`Source -> Driver -> QAS -> Test -> Measured evidence -> Signed gate`.
- Source: original SD01 driver/QAS methods and SD07/SD08 constraints; current MVP Roadmap and D1 founder decisions take precedence for current scope.
- 16 BE-specific drivers with sources, priority, owner, falsification path: `registers/BE_ARCHITECTURE_DRIVERS.csv`.
- 20 six-field QAS: `registers/BE_QUALITY_ATTRIBUTE_SCENARIOS.csv`; all NOT_EXECUTED.
- 30 sample tests spanning 20 QAS: `registers/BE_NEGATIVE_TEST_CANDIDATES.csv`; all NOT_RUN.
- 18 workload metrics need evidence capture; `registers/BE_WORKLOAD_INPUTS.csv`.
- 12 risks/gates: `registers/BE_RISKS_AND_GATES.csv`.

## Independent verification criteria
| Validation layer | Acceptance evidence required | Current status |
|---|---|---|
| Semantic consistency | Source review of role/version/rights/trust invariants | Documented, pending stakeholder review |
| Pure logic | Negative tests on authorized synthetic fixtures | NOT RUN |
| AI quality | Independent permitted oracle on held-out document pairs + provenance | NOT RUN / DATA PENDING |
| API authorization | Cross-tenant, viewer leakage, revocation, identity and role transition execution | NOT RUN; API not on main |
| Partial failure | Repeated/unknown job, delayed hold propagation and restore tests | NOT RUN |
| Runtime quality | Latency percentiles by environment/load/route | NO DATA / TARGET TBD |
| Cost | Attributable cost/qualified complete case | NO DATA |
| Release | SD09 inherited gates with actual signatures/tests/rights | BLOCKED for actual pilot/production |

## No false conclusions
A static test plan or matching CSV references does not prove implementation. Negative tests should inspect *content absence*, side effects and stored state, not only HTTP status. No tests listed here were executed against application code. Existing GitHub scripts/docs checks are documentation quality only; those results were not rerun for this report.
