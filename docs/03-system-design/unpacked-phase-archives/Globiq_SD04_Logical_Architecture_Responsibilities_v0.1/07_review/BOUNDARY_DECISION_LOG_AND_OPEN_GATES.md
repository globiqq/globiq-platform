# SD04 boundary adjudication & unresolved gates
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.

## Recommendations for next study (not accepted ADRs)
- **BND-01:** Try 12 concern modules *on paper*; do not automatically split into 12 code packages or services. Compare merged alternatives for LM-05/06, LM-07/08 and LM-09/10.
- **BND-02:** Make evidence revision record internally owned by LM-03, but keep rights and business/issuer authority independently attributed. Preserve data access gates in every read/export boundary.
- **BND-03:** Keep action and disclosure authorization as two independently checkable semantic gates; no grant implied by identity, assignment, event or AI output.
- **BND-04:** Keep RJ-01 optional. LM-11 cannot be mandatory predecessor of LM-02.
- **BND-05:** Keep external effect status claims source-qualified; recorded transport attempts aren't business success.
- **BND-06:** O3/worker seam for LM-12 and optional document extraction is test subject only; do not settle queue, object store, service or provider.

## Hold for competent decision
Which scope/SP option is selected; which jurisdiction/company context applies; whose authorization and rights policies are legally and contractually valid; whether actual organizations will collaborate or stay outside; source/AI data rights; qualified independent oracle; lifetime/history/deletion rules; provider integrations; workload/operations and commercial budget; who approves outcomes. See `OPEN_DECISIONS.csv` for suggested owners and unblock evidence.

## Why we did not decide databases, events or microservice extraction here
Current BA does not contain signed technical/nontechnical evidence for those choices. Prematurely fixing transport/data design could make a false claim about cross-org rights, official state or business finality. SD05 will explore data, AI and integration **boundaries** and their validation/evaluation needs; later specialized engineers can select components/technologies with their ADR and tests.
