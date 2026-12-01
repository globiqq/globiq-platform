# WP-M5-02 — Deferred Backend QA handoff

**Delivery boundary** · `PARTIAL_ENGINEERING_SLICE` · Human QA `NOT_PERFORMED`. The Founder owns the later handoff and assignment of qualified reviewers. Full WP-M5-02, WP-M5-01 and M5 acceptance remain pending.

| Pending decision | Evidence required for future review |
|---|---|
| Production worker identity and credential lifecycle | Verify restricted provisioning, credential rotation and revocation, tenant isolation, worker bypass controls, and append-only worker grant evidence. Approve any change to the conditional originating-session policy. A new session does not revive a synthetic job. |
| Source and derivative rights | Verify action, purpose, exact attempt/version and producer scopes for any additional fixture, provider or real source. Review custody and restoration separately. IV-05 and PV-05 remain synchronous-only. The PV-05 reference discrepancy remains open. |
| Dispatch durability and operating policy | Observe actual restart, lease expiry, stale generation rejection and receipt reconciliation. Determine recovery and backoff budgets with measured evidence. Review source or database unavailability, terminal inconsistency, and retention under competent policy. |
| Effect-time security and audit | Independently verify failed rights checks, cross-tenant probes, stale leases, audit rollback and candidate-only terminal writes. Review safe disclosure after revocation and confirm that no worker effect grants human approval, link, comparison or Hold authority. |
| Separate O18 execution boundary | Verify production database and process isolation, restricted credential custody, and that only the trusted executor qualifies and commits O18. Review the link from the service audit to the exact human O16 receipt and the recorded fencing generation. Disposable PostgreSQL roles and Linux process isolation supply synthetic evidence only. |

The scope uses the fixed local producer and the L-018 managed fixtures IV-01, IV-02 and PV-01. The Draft PR records final-head PostgreSQL evidence. Provider integration, real source data, production SLA or retention policy, public worker ingress, full Stage 11 and human verification remain `NOT_RUN`. ADR-05 remains `RECOMMENDED_UNVALIDATED`. [WP packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M5-02.md) · [Source pins](SOURCE_PINS.csv) · [Baseline CI](https://github.com/globiqq/globiq-platform/actions/runs/46688324882)
