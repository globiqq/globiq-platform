# Decision Authority, Evidence Levels and Non-Negotiable Gates

## A. Founder-accepted policy (D1 v0.1)
Thirty founder-accepted decisions `BE-D1-DEC-01` through `BE-D1-DEC-30` are carried forward **as recorded**. Additional dispositions, especially `BE-D1-DEC-31`, remain `RECOMMENDED`, not founder accepted. Consult `D1_Identity_Authorization_and_Trust_Boundaries/docs/01_DECISION_REGISTER.md` and `.../registers/DECISION_REGISTER.csv` for exact text and source status.

## B. Proposed architecture and technology
- Modular core + replaceable OCR processing + private storage are **architecture candidates**, not production commitments.
- PostgreSQL is recommended for structured state. The candidate SQL schema has **not** been applied to a running PostgreSQL instance.
- Django/DRF is a leading candidate, FastAPI a challenger; **framework selection OPEN** until fair spike and relevant runtime tests.
- Queue/broker, hosting/cloud, OIDC/session configuration, storage provider, caching, RLS implementation and numerical availability/RPO/RTO/cost targets remain open or conditional.
- Stage 10 `S10-ADR-01…11` are **proposed/canonical records**; reconciliation is not acceptance.

## C. Validation evidence (do not conflate)
- Stage 09: 72 tests passed and 1 expected XFAIL in **isolated reference/contract tests**, not the Globiq product.
- Stage 08: 80 production-runtime candidate tests **not executed** against a real Globiq backend.
- Stage 11: 103 runtime test candidates **not executed**; its 26 static checks test documentation, example schemas and basic structure.
- Green documentation CI, an OpenAPI draft, a SQL candidate, or a successful ZIP integrity check are **not** evidence of product implementation or readiness.

## D. Blocking business/release gates
1. Rights to store/process/share actual customer documents, retention, provider and geography requirements.
2. Business authority for Finding Closure and Rule Publishing.
3. Privacy scope for reviewer access to real customer cases.
4. Two independent verified humans for emergency last-admin recovery; no bypass or self-approval.
5. Real backend security/tenant/version/concurrency tests, PostgreSQL transaction/RLS, recovery and cost evidence before a validated architecture claim.

## E. Synthetic-only allowed planning
Can continue with **synthetic fixture-based design and bounded engineering spikes** while keeping all unapproved effects disabled and not making actual supplier or compliance claims. Source data licensing/rights are purpose-specific, not inferred from a synthetic label.
