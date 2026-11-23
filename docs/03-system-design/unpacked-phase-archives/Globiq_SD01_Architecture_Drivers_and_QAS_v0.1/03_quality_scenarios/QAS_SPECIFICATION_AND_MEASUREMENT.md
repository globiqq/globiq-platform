# Quality Attribute Scenario (QAS) method and measurement contract

## Why six fields
SEI Quality Attribute Workshop (QAW): **source of stimulus / stimulus / environment / artifact / response / response measure**. Each of 24 BA-source candidates is one directly linked QR; 6 additional performance/operational questions are **new engineering hypotheses, not new adopted requirements**. Source: https://sei.cmu.edu/documents/5465/2013_018_101_60984.pdf (methodological source only). ISO/IEC 25010:2023 is an optional taxonomy reference, not Globiq-specific targets: https://www.iso.org/standard/78176.html.

## Integrity of measures
- Some semantic safety properties allow a **binary observable check over a rights-safe curated fixture** (`no restricted content returned`, `never mark sent as delivered without evidence`). The expectation applies **only to the specified cases**, not an empirically certified error/accuracy guarantee for production.
- False-positives / false-negatives need competent independent labels; an LLM must not assign its own oracle, nor can uploading synthetic fixtures prove real model quality.
- A performance property without workload, load profile and business risk has **measure to record** but **no numeric acceptance threshold**. Never invent 99.9%, 2 seconds, 10k users or monthly cost.
- Every quantitative target later needs: stakeholder, environment, load/workload basis, baseline, percentile/cohort definition, threshold, measurement method, data rights, version/effective time, budget and review approval.

## Mini-workshop protocol
1. Read exact BA requirement and QF debt; distinguish conditional requirements from binding policy.
2. Play scenario with clean positive case, negative case, unknown/indeterminate case, race/timeout where applicable.
3. Record source/rights/competent business-oracle applicability to scenario and region/time/lot.
4. Write observable behavior and explicit expected outcomes. Do **not** infer authority or official acceptance.
5. Test on permitted synthetic fixtures if authorized; label that as conceptual evidence only.
6. Hold broader production design pending named competent business rights signoff and phase gates.

## No accidental QA closure
Proposing QAS-04/14/24 is NOT closing BA08 `QF-06` (direct AC gap for QR-004, QR-014, QR-024). Also preserves `QF-01`, `QF-02`, `QF-03`, `QF-04`, `QF-05`, `QF-07`, `QF-08`, `QF-09`, `QF-10`, `QF-11` exactly as inherited. The BA05 original archive is unchanged.
