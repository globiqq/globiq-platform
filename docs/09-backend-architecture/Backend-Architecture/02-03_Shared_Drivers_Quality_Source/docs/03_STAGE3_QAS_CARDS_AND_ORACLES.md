# 03 — Stage 3: Six-part Quality Attribute Scenario (QAS) cards

**Method:** source of stimulus → stimulus → environment → affected artifact → expected response → response measure. Each measure is an observable proposal, not a passing production result.

**Status:** all 20 scenarios `NOT_EXECUTED`; testing owners named; numeric thresholds explicitly `TBD` until workload/business evidence. Crosswalk to SD01 30 prior scenarios is conceptual rather than false one-to-one signoff.

## BE-QAS-01 — Tenant isolation [P0]
- **1. Source of stimulus:** Malicious/incorrect org member
- **2. Stimulus:** Requests another org comparison or evidence by guessed ID
- **3. Environment:** Authenticated, parallel organizations
- **4. Artifact affected:** Comparison/evidence read API
- **5. Expected response:** Resolve org ownership + action rights; return no protected fields or resource existence
- **6. Response measure:** Cross-org disclosure events=0 in controlled fixture
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Aya; drivers: BE-AD-01; execution: **NOT RUN**.

## BE-QAS-02 — Maker-checker separation [P0]
- **1. Source of stimulus:** Prior document maker now Reviewer
- **2. Stimulus:** Attempts to approve own version after role/membership change
- **3. Environment:** Invoice v1 with maker provenance
- **4. Artifact affected:** Review command
- **5. Expected response:** Reject decision despite current role; preserve maker historical identity
- **6. Response measure:** Improper ReviewEvents committed=0 for known-conflict fixture
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Aya; drivers: BE-AD-02; execution: **NOT RUN**.

## BE-QAS-03 — Link independence [P0]
- **1. Source of stimulus:** Conflicted link confirmer
- **2. Stimulus:** Attempts exact Invoice/PackingList link confirmation
- **3. Environment:** Two source versions with different makers
- **4. Artifact affected:** Link confirmation operation
- **5. Expected response:** Check both maker sets + scope and refuse conflicted confirmer
- **6. Response measure:** Unqualified links committed=0 in negative fixtures
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Aya; drivers: BE-AD-02;BE-AD-09; execution: **NOT RUN**.

## BE-QAS-04 — Evidence quality [P0]
- **1. Source of stimulus:** Extraction adapter
- **2. Stimulus:** Returns ambiguous value or missing source location
- **3. Environment:** Permitted synthetic invoice
- **4. Artifact affected:** Field candidate persistence/API
- **5. Expected response:** Keep AMBIGUOUS/UNAVAILABLE, no fabricated source/confidence
- **6. Response measure:** Fabricated-evidence cases=0 in controlled fixture
- **Evidence/oracle:** INDEPENDENT_ORACLE_REQUIRED; owners: Ragab/Aya; drivers: BE-AD-03;BE-AD-05; execution: **NOT RUN**.

## BE-QAS-05 — Version history [P0]
- **1. Source of stimulus:** Contributor
- **2. Stimulus:** Uploads Invoice v2 after v1 comparison completed
- **3. Environment:** Reviewed v1 + confirmed link + comparison
- **4. Artifact affected:** Version/lineage/freshness
- **5. Expected response:** Preserve v1 decision, mark affected result STALE, v2 not approved
- **6. Response measure:** Auto inherited approvals=0; new version ID; stale dependencies observable
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Aya; drivers: BE-AD-03;BE-AD-04; execution: **NOT RUN**.

## BE-QAS-06 — Explicit recomparison [P0]
- **1. Source of stimulus:** Contributor/Reviewer
- **2. Stimulus:** Requests explicit Re-check after new v2 review/link
- **3. Environment:** Valid v2 review/link; prior stale result
- **4. Artifact affected:** Comparison command/result
- **5. Expected response:** Create distinct run retaining history, no automatic compare on version arrival
- **6. Response measure:** Unsolicited runs=0; outcome old immutable
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Aya; drivers: BE-AD-09; execution: **NOT RUN**.

## BE-QAS-07 — Viewer disclosure [P0]
- **1. Source of stimulus:** Viewer
- **2. Stimulus:** Calls detail route or manipulates summary projection
- **3. Environment:** Same organization and qualified lifecycle summary
- **4. Artifact affected:** Read response projection
- **5. Expected response:** Return only allowlisted lifecycle/freshness; never finding count/value/outcome
- **6. Response measure:** Protected detailed fields in viewer responses=0
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Mostafa/Aya; drivers: BE-AD-01; execution: **NOT RUN**.

## BE-QAS-08 — Revocation timing [P0]
- **1. Source of stimulus:** Admin/security action
- **2. Stimulus:** Revokes member/rights while extraction or review operation waits
- **3. Environment:** Queued work, changed permissions
- **4. Artifact affected:** Effect-time operation and outbound content
- **5. Expected response:** Revalidate; prevent subsequent unauthorized effect; record reason
- **6. Response measure:** Effects after effective revocation=0 in fixture
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Samar/Aya; drivers: BE-AD-06;BE-AD-08; execution: **NOT RUN**.

## BE-QAS-09 — Idempotency [P0]
- **1. Source of stimulus:** Client retry
- **2. Stimulus:** Repeats submission after timeout/unknown response
- **3. Environment:** Concurrent requests and same idempotency identity
- **4. Artifact affected:** Evidence/compare/update command
- **5. Expected response:** Reconcile and dedupe same intent, allow explicit new intent
- **6. Response measure:** Duplicate consequential effects=0; distinct explicit intents preserved
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Aya; drivers: BE-AD-08; execution: **NOT RUN**.

## BE-QAS-10 — Provider degradation [P0]
- **1. Source of stimulus:** External OCR/provider
- **2. Stimulus:** Times out after accepting a request
- **3. Environment:** Partial failure, unknown remote state
- **4. Artifact affected:** Extraction job and status
- **5. Expected response:** Express UNKNOWN/retry eligibility; no fabricated extraction or approval
- **6. Response measure:** Unproven success/approval events=0
- **Evidence/oracle:** PROVIDER_CONTRACT_MISSING; owners: Ragab/Backend/Samar; drivers: BE-AD-05;BE-AD-08; execution: **NOT RUN**.

## BE-QAS-11 — Late provenance hold [P0]
- **1. Source of stimulus:** Contributor/Reviewer
- **2. Stimulus:** Adds credible maker evidence affecting prior review
- **3. Environment:** Reviews/links/comparisons exist; downstream projection lag
- **4. Artifact affected:** Qualification and dependent reads
- **5. Expected response:** Authoritative hold blocks current reliance; historical outcomes unchanged
- **6. Response measure:** Affected current-reliance leaks=0 while worker delayed
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Aya; drivers: BE-AD-06; execution: **NOT RUN**.

## BE-QAS-12 — Recovery separation [P0]
- **1. Source of stimulus:** Compromised or locked admin
- **2. Stimulus:** Requests emergency access using same person across two accounts
- **3. Environment:** Last-admin scenario, no verified dual humans
- **4. Artifact affected:** Recovery authorization
- **5. Expected response:** Reject fake independence; no automatic admin; exact approved plan only
- **6. Response measure:** Illegitimate grants=0; legitimate recovery requires 2 human approvals
- **Evidence/oracle:** REAL_OPERATORS_NOT_STAFFED; owners: Founder/Security/Aya; drivers: BE-AD-07; execution: **NOT RUN**.

## BE-QAS-13 — Synthetic catalog truthfulness [P0]
- **1. Source of stimulus:** Browser user
- **2. Stimulus:** Requests supplier/product browse list
- **3. Environment:** Permitted synthetic catalog dataset
- **4. Artifact affected:** Catalog API/read projection
- **5. Expected response:** Return only synthetic-labelled and rights-qualified data; no search
- **6. Response measure:** Undisclosed real supplier claim=0; search endpoints not presumed
- **Evidence/oracle:** DERIVATION_NOT_RUN; owners: Ragab/Backend/Mostafa; drivers: BE-AD-11; execution: **NOT RUN**.

## BE-QAS-14 — Trade claim boundaries [P0]
- **1. Source of stimulus:** Operator
- **2. Stimulus:** Interprets MATCHED as cargo inspected or trade compliant
- **3. Environment:** Document-only comparison
- **4. Artifact affected:** Result and UI semantics
- **5. Expected response:** Limit claim to rule+document version+scope; no global verified/compliant
- **6. Response measure:** Overbroad verified/compliant assertions=0 in UI/API review
- **Evidence/oracle:** DOMAIN_ORACLE_PENDING; owners: Backend/Mostafa/Aya; drivers: BE-AD-04; execution: **NOT RUN**.

## BE-QAS-15 — Audit completeness [P0]
- **1. Source of stimulus:** Concurrent approver
- **2. Stimulus:** Commits qualified human decision when logging fails
- **3. Environment:** Audit persistence unavailable
- **4. Artifact affected:** Authoritative state transition
- **5. Expected response:** Do not commit unaudited consequential mutation; distinguish unknown commit outcome
- **6. Response measure:** Untraceable committed decisions=0
- **Evidence/oracle:** SYNTHETIC_ORACLE; owners: Backend/Aya/Samar; drivers: BE-AD-13;BE-AD-08; execution: **NOT RUN**.

## BE-QAS-16 — Interactive latency [P1]
- **1. Source of stimulus:** User
- **2. Stimulus:** Opens case, statuses or results
- **3. Environment:** Defined load profile (not yet measured)
- **4. Artifact affected:** Read/query path
- **5. Expected response:** Return authorized response or safe failure without leaking data
- **6. Response measure:** p50/p95/p99 ms by operation + payload + concurrent users; targets TBD
- **Evidence/oracle:** TARGET_TBD; owners: Founder/Backend/Samar; drivers: BE-AD-12; execution: **NOT RUN**.

## BE-QAS-17 — Extraction completion latency [P1]
- **1. Source of stimulus:** User/worker
- **2. Stimulus:** Uploads multiple documents with long OCR tasks
- **3. Environment:** Defined upload burst and provider limits (unknown)
- **4. Artifact affected:** Queued processing path
- **5. Expected response:** Provide honest processing state; progress/cancel/retry semantics
- **6. Response measure:** queue_wait p95; processing_time p95; errors/retries; targets TBD
- **Evidence/oracle:** TARGET_TBD; owners: Ragab/Backend/Samar; drivers: BE-AD-12;BE-AD-08; execution: **NOT RUN**.

## BE-QAS-18 — Restore integrity [P1]
- **1. Source of stimulus:** DevOps engineer
- **2. Stimulus:** Restores backup after lost state
- **3. Environment:** Isolated restore rehearsal using synthetic fixtures
- **4. Artifact affected:** DB/document storage/audit and holds
- **5. Expected response:** Recover consistent versions/reviews/holds/rights; invalidate stale access
- **6. Response measure:** Measured data gap and restore time; RPO/RTO TBD
- **Evidence/oracle:** TARGET_TBD; owners: Samar/Backend/Aya; drivers: BE-AD-13; execution: **NOT RUN**.

## BE-QAS-19 — Cost and backpressure [P1]
- **1. Source of stimulus:** Load/budget pressure
- **2. Stimulus:** Batch uploads exceed worker/provider budget
- **3. Environment:** Synthetic stress profile, variable pages/size
- **4. Artifact affected:** Worker + queue + provider boundary
- **5. Expected response:** Bound concurrent work and defer noncritical work; retain safe results
- **6. Response measure:** cost per qualified case + queue depth + rejected/rate-limited counts; targets TBD
- **Evidence/oracle:** BUDGET_TBD; owners: Founder/Ragab/Samar; drivers: BE-AD-12; execution: **NOT RUN**.

## BE-QAS-20 — Contract stability [P0]
- **1. Source of stimulus:** AI/Data adapter update
- **2. Stimulus:** Returns previously unknown error/field state
- **3. Environment:** Mixed adapter and frontend versions
- **4. Artifact affected:** BE/AI/FE contract
- **5. Expected response:** Reject unsupported or map to explicit UNKNOWN safely; no silent approval
- **6. Response measure:** Contract fixture mismatches & incompatible states count; acceptance TBD
- **Evidence/oracle:** CONTRACT_VERSION_TBD; owners: Backend/Ragab/Mostafa/Aya; drivers: BE-AD-14; execution: **NOT RUN**.

## Quality-oracle disciplines
- Security tests use synthetic deliberately unauthorized/role-switched fixtures; successful `403` alone is insufficient without checking response body, headers, caches and logs.
- Domain rule correctness requires a competent independent trade/document oracle. A model cannot self-certify its accuracy.
- Separate action authority from data rights and comparison result from physical truth.
- Numeric p95/p99, recovery targets, alert thresholds, provider caps and budget are **not accepted** until named context, percentile, environment and measurement are available.
