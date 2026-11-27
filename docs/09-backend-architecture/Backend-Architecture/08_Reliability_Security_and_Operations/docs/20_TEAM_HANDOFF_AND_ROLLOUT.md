# 20 — Team Handoff & Task Ownership

| Role | Stage8 deliverables to own/verify | Exit evidence expected |
|---|---|---|
| Founder / Backend | Command transaction, authz/hold decision port, versioned state, audit/outbox, restore lineage | Committed code + DB transaction tests + signed ADR proposal review |
| Mohamed Ragab / AI | Version-specific extraction adapter, schema validation, permission-scoped worker, poison/unknown handling | Synthetic adversarial fixtures, provider/missing evidence tests, latency/cost measurements |
| Mostafa / Frontend | `UNKNOWN`, `HELD`, `STALE`, `FAILED` UI truth; no sensitive data in Viewer responses; idempotent request UX | FE contract tests and forbidden-field snapshots; no client-side auth bypass |
| Aya / QA | 41-operation failure matrix and P0/P1 tests, independent authz/restore oracles, time/revision collision harness | Test report with commit/env/fixture/log proof and reruns |
| Samar / DevOps | Private storage, encrypted backups, monitoring, log redaction, rotate/restore/runbook rehearsal | Restore drill, least-privilege infra, incident tabletop and observed metrics |
| Founder + actual rights holder / trade domain expert | Customer/source rights, SLO/RPO/RTO tolerance, trade rule/finding authority, recovery representatives | Named approved scope and evidence, distinct from engineering recommendation |

## Review cadence — proposal
At Stage9 kickoff freeze exact synthetic test fixtures and ADR candidate revisions. P0 first; no 'passed' status without evidence. Review changes through traceability to Stage4 invariants, Stage6 logical operations and Stage7 selected candidate.
