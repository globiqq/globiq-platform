# BA-03.10 — Measurement Dictionary, Cohorts, Attribution & Economics

## 1. Continuity with BA-01 metrics (not replacing them)

| ID | BA-01 metric | BA-03 process evidence required | Bias to prevent |
|---|---|---|---|
| K-01 | Net Human Effort / Material Exception | Active time across all relevant actors incl. setup/upload/review/correction; adjudicated case cohort | Leave out time spent on signal reviews or move work to manager |
| K-02 | Time to Authorized Next Action | `signal noticed` → appropriate action actually initiated with authority; record identified/ready intermediate | Measure only from case creation or count unapproved send |
| K-03 | Time to Confirmed Resolution | Recognition → competent documented settlement, note open/censored cases and scope | Only count solved/fastest cases |
| K-04 | Material Miss Rate | Expert/qualified reference labels for material exceptions; denominator fixed | Assume tool labels its own ground truth |
| K-05 | False Alert Burden | Minutes and count of reviewed incorrect/nonmaterial signals | Cases falling out at bounded review count as zero |
| K-06 | Evidence Sufficiency | Independent rubric applied to decision packet, provenance and scope | Uploaded file alone means verified |
| K-07 | Avoidable Rework | Repeated activity with evidence-supported controllable cause | Assign all repeats to system lack |
| K-08 | Adoption Burden | Onboarding, external training, duplicate input, false result checking, policy setup | Hide upfront work or partner effort |
| K-09 | Customer Net Value | Credible attributable benefit less license, incremental effort and change costs | Convert all calendar waiting into hourly wage savings |
| K-10 | Globiq Contribution per Customer | Collected revenue minus variable OCR/AI/storage/support/licenses/review | Treat contribution as profit, ignore CAC/fixed costs |

All numeric baselines/targets: **TBD pending authorized actual data and metric owners**. K-01 denominator specifically *adjudicated material cases*; track all signal-review work separately, and when allocating it to business-case economics do not silently modify K-01 denominator.

## 2. Process timestamps and interval classification

`T0` First **recognized** signal (record source occurrence separately); `T1` review started; `T2` appropriate authorized action actually initiated; `T3` confirmed business resolution if it happens. `T3` absent ≠ zero time to solve. `T2` should not be a premature proposed action, nor a supplier handoff absent right to send. Each event: `observed/reported/inferred`, timezone, precision and evidence reference.

- Human **active** durations may be added across multiple people when total labor is the quantity sought, carefully avoiding overlap if a person double-logs.
- **Elapsed** wall time between T0 and T2/T3 must use actual timestamps; overlapping internal and external waits aren't sequentially additive.
- Report waiting by source/actor with partial controllability; don't convert wait days into prevented demurrage without a supported cause.
- Provide `Signal cohort`, `Bounded review cohort`, `Qualified case cohort`, `Adjudicated material case cohort`, `Resolved subset` and `Still-open subset` as distinctly named populations.
- Negative outcomes: missed material cases, unjustified approvals/shares, false official/physical status, reclassification of unresolved as resolved are **hard safety concerns**, not merely KPI penalties.

## 3. Value estimands and observational limits

`Customer Net Value = attributable credible benefits − adoption/operation/license/integration/review burdens`. `Globiq contribution = actual receipts − variable compute/storage/data/support/human-review costs`; fixed/CAC costs remain additional. Compare A/B/C/D on actual per-case and adoption components. Changes in case mix, seasonality, employee learning, selected outcomes or extra supplier work confound effects. A small matched trial may indicate feasibility, **not** universal ROI.

## 4. Minimum measurement quality gate

Named metric owner, agreed event/denominator definitions, permission to use data, traceable timestamps, process variant, missing data report, sampling strategy, comparison design, independent decision-quality rubric and explicit stop/review conditions. All experimental output labelled `synthetic`, `pilot`, `reported`, or `verified under scope`; no numeric performance entered in this release.
