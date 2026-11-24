# Logical architecture challenged by SD01 and SD02
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.

These are **design hypotheses** for a test harness, not executed security/performance tests.

| Risk ID | Candidate failure | Affected module seams | Inherited pressure | Required future test |
|---|---|---|---|---|
| AR-01 | Cross-org evidence derivative leak | LM-03/04/05/09/12 | QAS-04;QAS-24;TB-02/08 | Deny direct and derived access; report redaction |
| AR-02 | Stale grant accepted after queue | LM-07/09 | QAS-15;TB-01 | Revoke before effect; zero disallowed sends |
| AR-03 | AI prompt-injection becomes command | LM-12/05/07/04 | QAS-08;TB-06/07 | Synthetic adversarial content; zero unauthorized effects |
| AR-04 | Timeout treated delivered | LM-09/10 | QAS-11;TB-04 | Transport ambiguity remains unknown |
| AR-05 | Admin closed treated resolved | LM-08/10 | QAS-20;HC-07 | Separate histories/residual duties |
| AR-06 | Context-mismatched evidence falsely Passed | LM-02/03/05 | QR-001..003;HC-01/02 | Incomplete context => inconclusive |
| AR-07 | Supplier stale offer ranked as live | LM-11/04 | HC-11;TB-10 | Source/time/unknown displayed |
| AR-08 | Business authority inferred from org membership | LM-01/07 | QR-009;HC-04 | Staff login no approval |
| AR-09 | Duplicate external effect on retry | LM-09 | HC-06;AD-07 | Reconcile without blind replay |
| AR-10 | Over-split modules create cyclic dependencies | all | SD03 O2/O3/O4 | Dependency lint, ownership/contract review |
| AR-11 | Workflow engine presumed from tasks | LM-08 | HC-04/09 | Measure actual routing/deadline variability |
| AR-12 | AI benchmark uses model-labelled oracle | LM-12 | HC-10;TB-09 | Independent qualified labels & rights |

Non-compensatory property: A favorable deployment/cost score cannot offset a failed authorization, source/rights or business-state truth invariant. Design decisions remain proposed pending review and actual tests.
