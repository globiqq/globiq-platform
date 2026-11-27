# 02 — Stage 2: Requirement quality and architecture drivers

## Scope/rule classification
| Input class | Current relevant evidence | Architecture effect | Status |
|---|---|---|---|
| Business outcome | Reduce document confusion and need for human checking; compare documents within exact version/scope | Preserve meaningful human workflow and audit | Founder working MVP goal; value not validated by customers |
| Functional | Private Trade Case, invoice/packing list upload, extraction, independent review, link, compare, finding; synthetic browse | Drives protected commands, references and status | Working MVP scope; implementation absent on main |
| Quality/security | Tenant isolation, evidence-backed output, no auto approval, no leaked viewer detail | Mandatory rejection cases | Guardrail design; untested |
| Transition | From documented synthetic mock to real integrated vertical slice | Identify missing code and cross-role contracts | Repo main scaffold, no API server |
| Constraints | Controlled synthetic input; no Search; no agentic external action; source rights per operation | Prevents broad system build scope | Founder scope; later real data separately gated |
| Workload | User counts, document sizes, peaks, provider caps, cost | Needed before operational architecture selection | UNKNOWN; measures defined, targets not approved |
| Risk/decision debt | Recovery staffing, real customer confidentiality, origin/rights, BA09/SD09 pending | Non-compensatory gates | OPEN for real-world pilot |

## Driver priorities and why
**P0 guardrails** are architecturally significant because failure could create unauthorized disclosure, self-approval, false trade claim, unrecoverable admin state, or invalid historical reliance. **P1** means measure/prepare before irreversible scaling or cost commitments. These labels are engineering attention order, NOT founder-signed requirement priority.

| Driver | What makes it architectural | Priority | Source anchors |
|---|---|---|---|
| BE-AD-01 — Tenant/resource/action + derived disclosure | Server-side object/action/purpose authorization and response projections independent from frontend | P0 | SD01 AD-01;D1 DEC-10,24,25 |
| BE-AD-02 — Independent Maker–Checker and link | Human review and exact two-version link must use qualified independent persons | P0 | SD01 AD-02/03;D1 DEC-21,22,26 |
| BE-AD-03 — Version-specific document/evidence lineage | Immutable DocumentVersion and historical review/comparison snapshots with evidence availability/uncertainty | P0 | SD01 AD-03;MVP SC-01 |
| BE-AD-04 — Non-collapsed status axes & bounded trade claims | Keep extraction/review/link/comparison/freshness/finding/reliance separate; never infer shipment compliance | P0 | SD01 AD-04,AD-12;MVP SC-01 |
| BE-AD-05 — Untrusted AI/OCR and permitted source data | AI emits candidates with evidence/unknown; Backend owns policy and processing rights | P0 | SD01 AD-05;SD07;MVP SC-01 |
| BE-AD-06 — Revocation-aware operation and hold propagation | Effect-time authorization; new credible maker evidence can hold current reliance and descendants | P0 | D1 DEC-18,27-30;SD08 |
| BE-AD-07 — Recovery with two independent actual humans | No universal support superuser, no solo account double approval, immutable approved recovery plan | P0 | D1 DEC-12-17;SD01 AD-02 |
| BE-AD-08 — Partial failures, exact-once intent and replay safety | Repeat/timeout never duplicates protected decisions or invents completion; reconcile unknown outcomes | P0 | SD01 AD-07;SD08;MVP Roadmap |
| BE-AD-09 — Qualified version/scope comparison semantics | Review+link+rule+rights must qualify before run; only scoped result; explicit rerun after change | P0 | MVP SC-01;D1 DEC-22,23 |
| BE-AD-10 — Source-aware extraction quality and effort | Measure field-level accuracy and evidence against independent permitted labels; manual effort and false alerts | P0 | SD01 AD-06,AD-09;MVP SC-01 |
| BE-AD-11 — Synthetic browse-only catalog provenance | Fictional supplier/product listings with lineage, nonverified claims; no search or transactions | P0 | SD01 AD-11;MVP SC-01;TRACE-01 |
| BE-AD-12 — Workload/capacity and operating budget | Capture page sizes/concurrency/retry peaks/cost without invented SLO; isolate expensive tasks if justified | P1 | SD08 Capacity/Cost;SD01 unset SLOs |
| BE-AD-13 — Restore/audit integrity and retention | Restore source versions+reviews+holds+lineage; prevent audit privacy leaks | P0 | SD08 Recovery;SD01 AD-03 |
| BE-AD-14 — Secure, versioned FE↔BE↔AI contracts | Stable shapes for candidate/evidence/unknown/errors; no unqualified data disclosure | P0 | MVP Ownership/Interfaces;D1 logical contracts |
| BE-AD-15 — Change cost and modular responsibility cohesion | Baseline modular core; optional worker study. No irreversible service/DB/framework selection prior to evidence | P1 | SD03 ADR-001;repo ADR-0001 |
| BE-AD-16 — Scoped release/readiness and non-deceptive evidence | Prepared docs, mock tests, live pilot and production approvals kept separate | P0 | SD09 gates;D1 handoff |

## Driver conflicts and explicit non-decisions
- `BE-AD-01` and `BE-AD-02` may require central consistency but do **not** force microservices, separate databases or a specific ID provider.
- `BE-AD-05` and `BE-AD-12` motivate isolation of OCR workload **if measured**; no mandatory queue/broker provider.
- `BE-AD-03` and `BE-AD-13` motivate immutable history/audit; this **does not select event sourcing**.
- `BE-AD-09` enforces scope and human qualification; no claim that matching papers certify physical cargo, bank/customs validity or all trade rules.
- Source SD01 `AD-08` collaboration path is not a current dependency; suppliers need not sign into Globiq just to review synthetic uploaded documents.
- Source SD01 `AD-10` worldwide trade-rules engine is a longer-term decision; only rule-qualified, bounded deterministic demo comparison now.
- Real data, supplier records, provider processing, external sharing, case confidentiality and recovery operators require competent authority; no engineering design can silently grant them.

## Stage 2 exit assessment
`PREPARED / CONDITIONAL`: drivers are categorized, priority lenses documented, source trace registered, and risks visible. Reopen when actual code, customer source rights, independent oracles, selected deployment or new business scope changes. Formal owner review still pending.
