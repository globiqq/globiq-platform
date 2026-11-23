# SD08 — Scope, provenance, and operational design question
**Status:** DRAFT / LANE A / EXPLORATION ONLY / NOT APPROVED FOR BUILD

## Architecture question
How could selected Globiq capabilities be deployed, operated, monitored, recovered and evolved with credible cost and safety constraints **without inventing product selection, legal data permission, SLAs or integration maturity**?

## Binding upstream semantics — do not reinterpret
- **BA09-06 / BA09-05:** Lane A exploratory work allowed. Lane B implementation/build is blocked by separately approved scope, business authority, rights, oracle and architecture decision. SP-A/B/C/D are unselected. See BA09 chapter 12 and 20 from `Globiq_Final_Business_Analysis_BA00-BA09_Complete_Package.zip`.
- **SD03:** user accepted O2 as **exploration baseline**, O3 as conditional worker isolation, O4 as future hypothesis. Source `03_evaluation/DECISION_RATIONALE.md`, `04_evolution/EXTRACTION_TRIGGERS_AND_READINESS.md`.
- **SD04:** LM-01…LM-12 are logical responsibilities, **not independently deployed services**. Source `02_modules/MODULE_REGISTER.csv`.
- **SD05:** unauthorized inputs must never enter AI/effect adapters; derived outputs keep rights. `EFFECT_UNKNOWN` not inferred failure. Source `01_governance/SD05_CHARTER_SCOPE_AND_AUTHORITY.md`, `04_integrations/OBSERVABILITY_AND_OPERATOR_BOUNDARY.md`.
- **SD06 v0.1.1:** diagram semantics and patches are candidates; render/human validation outstanding. Source `05_review/SD06_REVIEW_SUMMARY_AR.md`.
- **SD07:** 24 threat cases + 14 quality candidates NOT executed. `SD07-G06` specifically leaves workload, region, SLO, budget, RTO/RPO unsettled. Source `04_quality_and_reliability/QUALITY_ARCHITECTURE_AND_MEASUREMENT.md` and `07_review/OPEN_DECISIONS_AND_GATES.md`.

## Deliverable classification
**Source-preserving:** documentation of upstream conditions and IDs. **Engineering proposal:** deployment units, strategies, controls, runbooks, observations, experiments. **Unknown / gate:** provider, legal processing region, retention, user load, budget, SLIs/SLO, on-call and backups. Do not upgrade proposals into facts by producing a diagram.

## Non-goals
No production runbooks with verified commands, no approved IaC, no specific availability percentage, no automatic merchant/customs effect, no supposed live agent platform, no claimed ISO/SOC2 status. SentinelX remains an uncommitted concept, not an operational monitoring dependency.

## Decision priority
Noncompensatory safety first (tenant rights, commercial authority, evidence provenance, reconciliation), then operational simplicity/cost/upgradeability, then measured scaling/fault isolation. Workload size is unknown; proposed costs are cost dimensions, not currency quotations.
