# Stage 12.2 — Work Package Cards

**Legend:** all deliverables are **PLANNED, NOT IMPLEMENTED**. `Gate` is the safest current execution status; `G` tasks are quarantined.

## M0 — Increment A

### WP-M0-01 — Pin source-of-truth and approval ledger
- **Outcome / scope:** Import/freeze selected D1 and architecture references; preserve ACCEPTED vs PROPOSED status and hash/version; no direct source rewriting.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** None
- **Source:** Operations `—`; Invariants `—`; Modules `BE-M02`; ADRs `S10-ADR-11`
- **Positive acceptance:** Agent/task reader resolves cited D1/S4/S6/S10/S11 source + version + hash.
- **Negative acceptance:** Missing or conflicting source => STOP, never assume approval.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/architecture, docs/implementation, evidence/source-manifest`

### WP-M0-02 — Repository branch and review governance
- **Outcome / scope:** Verify branch protection or alternative documented human merge control; CODEOWNERS, PR template and permissions; never direct main writes.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M0-01
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-11`
- **Positive acceptance:** Draft PR cannot be merged as accepted without recorded reviewer and configured checks or manual gate.
- **Negative acceptance:** CODEOWNERS text alone is not treated as enforced GitHub rule.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `.github, CONTRIBUTING.md, governance`

### WP-M0-03 — Backend test and contract harness baseline
- **Outcome / scope:** Introduce deterministic CI harness and contract/schema test commands, negative-test convention and explicit skipped-reporting.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M0-01
- **Source:** Operations `—`; Invariants `—`; Modules `BE-M02`; ADRs `S10-ADR-04`
- **Positive acceptance:** Fresh checkout runs baseline assertions repeatably and logs status.
- **Negative acceptance:** Product tests show NOT_RUN until product exists; no false green CI.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `tests, .github/workflows, scripts`

### WP-M0-04 — Permissioned synthetic fixtures and reference oracles
- **Outcome / scope:** Create fixture inventory, provenance/rights label, expected Invoice/PL values and source-evidence unknown states; qualify catalog source separately.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Ragab / AI-Data / Founder / Backend + Aya / QA
- **Dependencies:** WP-M0-01
- **Source:** Operations `—`; Invariants `S4-I21;S4-I23;S4-I24`; Modules `BE-M04;BE-M05;BE-M11`; ADRs `S10-ADR-07;S10-ADR-11`
- **Positive acceptance:** Fixtures have exact family/version/scoped fields, checksum and honest origin label.
- **Negative acceptance:** No invented PDF locator, real supplier verification, or permissioned-source claim without evidence.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `tests/fixtures, services/document-processor, docs/data-rights`

### WP-M0-05 — Reproducible local and integration environments
- **Outcome / scope:** Document pinned dev tools, isolated synthetic secrets, test database lifecycle, local smoke and tear-down commands.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Samar / DevOps / Founder / Backend + Aya / QA
- **Dependencies:** WP-M0-02
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-10`
- **Positive acceptance:** Another developer can bootstrap without external/customer data, with recorded versions.
- **Negative acceptance:** No production secrets or permissive default tenant access.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `infra, apps/api, docs/development`

## M1 — Increment A

### WP-M1-01 — Equal-oracle framework spike specification
- **Outcome / scope:** Freeze same scenario and security test oracles for Django/DRF and FastAPI: membership, review, version, transaction, audit.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M0-01;WP-M0-03;WP-M0-04
- **Source:** Operations `—`; Invariants `S4-I01;S4-I03;S4-I09;S4-I28`; Modules `BE-M01;BE-M02;BE-M06`; ADRs `S10-ADR-02`
- **Positive acceptance:** Identical fixture IDs and independent same-oracle pass/fail report template.
- **Negative acceptance:** No winner decided from a single scaffold smoke test.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `experiments/framework-spike, tests/architecture`

### WP-M1-02 — Django/DRF controlled reference slice
- **Outcome / scope:** Implement isolated candidate exact-version review+auth+audit with real development persistence to the agreed oracles.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M1-01;WP-M0-05
- **Source:** Operations `—`; Invariants `S4-I09;S4-I28`; Modules `BE-M01;BE-M02;BE-M06;BE-M12`; ADRs `S10-ADR-02`
- **Positive acceptance:** Same golden/negative cases pass with code and setup documented.
- **Negative acceptance:** Cross-tenant and maker review rejected; no fake x-user trust header.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `experiments/framework-spike/django-drf`

### WP-M1-03 — FastAPI controlled reference slice
- **Outcome / scope:** Implement equivalent isolated exact-version review+auth+audit using same fixture and test specification.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M1-01;WP-M0-05
- **Source:** Operations `—`; Invariants `S4-I09;S4-I28`; Modules `BE-M01;BE-M02;BE-M06;BE-M12`; ADRs `S10-ADR-02`
- **Positive acceptance:** Same-oracle results with inspectable artifacts and complexity notes.
- **Negative acceptance:** No self-approval or test manipulation to manufacture parity.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `experiments/framework-spike/fastapi`

### WP-M1-04 — Framework evidence & selection decision
- **Outcome / scope:** Compare security, transactions, maintainability, team fit and test evidence; record signed decision or NO_GO.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M1-02;WP-M1-03
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-02;S10-ADR-01`
- **Positive acceptance:** Founder records evidence-linked decision and re-open criteria.
- **Negative acceptance:** No inference that passing FastAPI ref slice alone settles winner.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `DECISION_GATE`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/architecture/adr, evidence/framework-comparison`

## M2 — Increment A

### WP-M2-01 — PostgreSQL test environment & migration proof
- **Outcome / scope:** Run actual PostgreSQL in isolated nonproduction setup; test reversible candidate migrations and foreign-key/tenant constraints.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Samar / DevOps / Founder / Backend + Aya / QA
- **Dependencies:** WP-M0-05;WP-M0-03
- **Source:** Operations `—`; Invariants `S4-I01;S4-I06`; Modules `BE-M01;BE-M03;BE-M04`; ADRs `S10-ADR-03`
- **Positive acceptance:** Clean DB bootstrap/migrate/rebuild with logs and version pinned.
- **Negative acceptance:** SQLite results never accepted as PostgreSQL/RLS evidence.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `infra/postgresql, apps/api/migrations, tests/integration`

### WP-M2-02 — Trusted identity and authentication boundary
- **Outcome / scope:** Implement genuine auth/session identity with verified human-equivalence assumptions and revocation semantics.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M1-04;WP-M2-01
- **Source:** Operations `—`; Invariants `S4-I29;S4-I03`; Modules `BE-M01`; ADRs `S10-ADR-04`
- **Positive acceptance:** Authenticated actor resolved server-side with active identity state.
- **Negative acceptance:** Forged x-user or client-supplied role never authorizes protected actions.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/platform/identity`

### WP-M2-03 — Organization membership and administrative roles
- **Outcome / scope:** Implement org bootstrap, invitations, active membership, nonadmin role change, suspension and last-admin protections; recovery separate.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M2-02;WP-M2-01
- **Source:** Operations `O01;O02;O03;O04;O05`; Invariants `S4-I01;S4-I02;S4-I04`; Modules `BE-M01`; ADRs `S10-ADR-04`
- **Positive acceptance:** Concurrent memberships respect one ACTIVE org; grants distinguish admin from reviewer.
- **Negative acceptance:** Admin-only cannot review; last-admin removal rejected where policy requires.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/platform/identity`

### WP-M2-04 — Tenant, resource and source-rights enforcement ports
- **Outcome / scope:** Implement server-side qualified action/resource/purpose/rights checks and default-deny protected effects.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M2-02;WP-M2-03
- **Source:** Operations `—`; Invariants `S4-I03;S4-I05;S4-I17;S4-I22;S4-I31`; Modules `BE-M02`; ADRs `S10-ADR-04;S10-ADR-08`
- **Positive acceptance:** Tenant+role+resource+rights re-evaluated at effect-time, including derived reads.
- **Negative acceptance:** BOLA, foreign evidence, stale role and missing rights fail closed.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/platform/authorization`

### WP-M2-05 — Transactional audit and idempotency primitives
- **Outcome / scope:** Implement protected state+required audit in consistent commit boundary and deduplicated intent records.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M2-01;WP-M2-02
- **Source:** Operations `O41`; Invariants `S4-I28`; Modules `BE-M12`; ADRs `S10-ADR-09;S10-ADR-05`
- **Positive acceptance:** Audit and effect commit/abort together; retry resolves same intent.
- **Negative acceptance:** Audit insert error prevents a nominally successful protected effect.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/platform/audit, apps/api/src/globiq/platform/idempotency`

### WP-M2-06 — PostgreSQL isolation, RLS and cross-tenant concurrency test
- **Outcome / scope:** Verify row locks, unique partial membership, composite references, pooled tenant context and migration safety.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M2-03;WP-M2-04;WP-M2-05
- **Source:** Operations `—`; Invariants `S4-I01;S4-I05;S4-I31`; Modules `BE-M01;BE-M02`; ADRs `S10-ADR-03;S10-ADR-08`
- **Positive acceptance:** Real PostgreSQL tests prove guarded scenarios incl pooled connections.
- **Negative acceptance:** No claim RLS enabled/sufficient just from schema presence.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `tests/integration/postgres, infra`

## M3 — Increment B

### WP-M3-01 — Trade Case create/list/detail
- **Outcome / scope:** Implement tenant-scoped trade case state and safe projection list/detail with owner-qualified access.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M2-04;WP-M2-05;WP-M2-06
- **Source:** Operations `O09;O10;O11`; Invariants `S4-I05;S4-I31`; Modules `BE-M03`; ADRs `S10-ADR-04`
- **Positive acceptance:** Authorized contributor creates case; tenant-scoped views paginate correctly.
- **Negative acceptance:** Foreign case ID hides confidential existence and fields.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/trade_execution/cases`

### WP-M3-02 — Immutable Invoice/PL version intake
- **Outcome / scope:** Design and implement synthetic upload intent, commit and exact-version document records with digest and provenance.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-01;WP-M2-05;WP-M0-04
- **Source:** Operations `O12;O13`; Invariants `S4-I06;S4-I07`; Modules `BE-M04`; ADRs `S10-ADR-06`
- **Positive acceptance:** Version v1 committed once; exact digest and maker recorded.
- **Negative acceptance:** No overwrite, forged object, alternate-org upload or approval inheritance.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/trade_execution/documents`

### WP-M3-03 — Initial private synthetic storage adapter
- **Outcome / scope:** Use safe local/private test-only bytes and strict access path to support version read; full object lifecycle postponed to M5.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-02;WP-M2-04
- **Source:** Operations `—`; Invariants `S4-I07;S4-I17`; Modules `BE-M04`; ADRs `S10-ADR-06`
- **Positive acceptance:** Synthetic blob retrieved only by exact version/digest with rights.
- **Negative acceptance:** No public URL, wrong digest or unqualified provider upload.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/trade_execution/documents/storage`

### WP-M3-04 — Maker, evidence and versioned provenance registry
- **Outcome / scope:** Register source preparers, extraction source refs and explicit evidence AVAILABLE/UNAVAILABLE; no access bypass.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-02;WP-M3-03
- **Source:** Operations `O14`; Invariants `S4-I07;S4-I21;S4-I31`; Modules `BE-M04`; ADRs `S10-ADR-06;S10-ADR-08`
- **Positive acceptance:** Correct version and maker evidence persist and show only permitted data.
- **Negative acceptance:** No imaginary PDF locator; foreign evidence reference refused.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/trade_execution/evidence`

### WP-M3-05 — Mock extraction and field candidates
- **Outcome / scope:** Consume version-bound local synthetic extractor, store FieldCandidates and safe attempt status; no AI authority.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Ragab / AI-Data + Aya / QA
- **Dependencies:** WP-M3-04;WP-M0-04
- **Source:** Operations `O16;O17;O18;O19`; Invariants `S4-I08;S4-I21`; Modules `BE-M05`; ADRs `S10-ADR-05;S10-ADR-07`
- **Positive acceptance:** Candidates linked to attempt/version/digest incl MISSING/UNREADABLE/UNAVAILABLE.
- **Negative acceptance:** Wrong digest rejected; no AI review approval; no real provider egress.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `services/document-processor, apps/api/.../extraction`

### WP-M3-11 — Minimal authoritative hold/reliance guard
- **Outcome / scope:** Provide verified no-hold state or explicit unknown/held response before any review/link/compare; never permissive stub.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M2-04;WP-M2-05;WP-M3-02
- **Source:** Operations `O35`; Invariants `S4-I19;S4-I20`; Modules `BE-M10`; ADRs `S10-ADR-08`
- **Positive acceptance:** Protected use checks current authoritative hold state and rights; unknown fails closed.
- **Negative acceptance:** No unconditional TRUE/ALLOW mock guard or delayed read projection as enforcement.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/trade_execution/qualification`

### WP-M3-06 — Independent field review and correction
- **Outcome / scope:** Implement candidate corrections with separate qualified human ReviewEvent; exact version and maker-checker checks.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-05;WP-M3-11;WP-M2-05
- **Source:** Operations `O20;O21`; Invariants `S4-I08;S4-I09`; Modules `BE-M06`; ADRs `S10-ADR-07;S10-ADR-08`
- **Positive acceptance:** Independent reviewer commits version-scoped review + audit.
- **Negative acceptance:** Self-review, same-human account, stale role and unknown maker denied.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/trade_execution/review`

### WP-M3-07 — Independent version-to-scope link
- **Outcome / scope:** Confirm Invoice/PL exact versions within qualified lot/shipment/line and independent reviewer.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-06;WP-M3-11
- **Source:** Operations `O22`; Invariants `S4-I10;S4-I11`; Modules `BE-M07`; ADRs `S10-ADR-07`
- **Positive acceptance:** Qualified scoped link points to two reviewed versions.
- **Negative acceptance:** Same PO alone or maker of either version never qualifies.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/trade_execution/links`

### WP-M3-08 — Explicit demo-only deterministic comparison
- **Outcome / scope:** Implement explicit compare on two qualified versions, qualified scope, compatible UOM and demo test-only rule revision.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-07;WP-M3-11;WP-M2-05
- **Source:** Operations `O23`; Invariants `S4-I12;S4-I32`; Modules `BE-M08`; ADRs `S10-ADR-07`
- **Positive acceptance:** Versioned, scoped result records MATCHED/POTENTIAL_DISCREPANCY or NOT_RUN/INCONCLUSIVE faithfully.
- **Negative acceptance:** Unqualified commercial rule cannot create authoritative MATCHED or external compliance claim.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `SYNTHETIC_ONLY_RULE_GATED`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/trade_execution/comparison`

### WP-M3-09 — Finding record from comparison and safe detail
- **Outcome / scope:** Record discrepancy findings as separate immutable-linked objects and allow rights-filtered reading only.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-08
- **Source:** Operations `O27;O28`; Invariants `S4-I15`; Modules `BE-M09`; ADRs `S10-ADR-07`
- **Positive acceptance:** Finding points to exact comparison run and source evidence.
- **Negative acceptance:** No close/disposition endpoint; changing finding cannot rewrite outcome.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/trade_execution/findings`

### WP-M3-10 — Recipient-safe comparison DTO projections
- **Outcome / scope:** Implement detailed authorized result and Viewer lifecycle-only projection as separate allowlists.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Mostafa / Frontend + Aya / QA
- **Dependencies:** WP-M3-08;WP-M2-04
- **Source:** Operations `O25;O26`; Invariants `S4-I16`; Modules `BE-M08;BE-M02`; ADRs `S10-ADR-04`
- **Positive acceptance:** Viewer sees lifecycle-only details under qualified rights.
- **Negative acceptance:** No outcome, supplier, counts, amounts or evidence in Viewer DTO.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/serializers, apps/web/typed-contracts`

### WP-M3-12 — Integrated P0 Golden Path acceptance
- **Outcome / scope:** Run actual product synthetic case→version→mock candidates→review→link→compare→Viewer+audit and negative oracles.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M3-09;WP-M3-10;WP-M3-11;WP-M2-06
- **Source:** Operations `—`; Invariants `S4-I05;S4-I09;S4-I10;S4-I12;S4-I16;S4-I28`; Modules `BE-M01;BE-M02;BE-M03;BE-M04;BE-M05;BE-M06;BE-M07;BE-M08;BE-M09;BE-M10;BE-M12`; ADRs `S10-ADR-07;S10-ADR-08`
- **Positive acceptance:** Happy path + cross-org, self-review, denied rights, stale/held guards and audit on real backend.
- **Negative acceptance:** No acceptance if any required guard is bypassed to make happy path pass.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `tests/e2e, evidence/product-runtime`

## M4 — Increment C

### WP-M4-01 — Version v2 and independent freshness
- **Outcome / scope:** Implement affected-run freshness derivation, immutable old outcome and no inherited review/link.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-08;WP-M3-02
- **Source:** Operations `O36`; Invariants `S4-I13;S4-I14`; Modules `BE-M04;BE-M08`; ADRs `S10-ADR-07`
- **Positive acceptance:** Affected v1 runs are STALE after v2 while history unchanged.
- **Negative acceptance:** No automatic re-review or changing old outcome.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/.../documents, .../comparison`

### WP-M4-02 — Explicit recheck intent and new run
- **Outcome / scope:** Enable new qualified intent only after fresh version/scope/rule/review, not automatic on upload.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M4-01;WP-M3-07
- **Source:** Operations `O24`; Invariants `S4-I12;S4-I13`; Modules `BE-M08`; ADRs `S10-ADR-07;S10-ADR-05`
- **Positive acceptance:** New explicit recheck creates distinct run once.
- **Negative acceptance:** Old link on v2 or implicit recheck denied.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/.../comparison`

### WP-M4-03 — Append-only late maker provenance evidence
- **Outcome / scope:** Accept authorized source-preparation amendment, preserve historical maker records and evidence revision.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-04;WP-M3-06
- **Source:** Operations `O31`; Invariants `S4-I18;S4-I29`; Modules `BE-M04`; ADRs `S10-ADR-08`
- **Positive acceptance:** Provenance amendment creates append-only trace + targeted risk signal.
- **Negative acceptance:** Submission alone never unconditionally holds all cases nor rewrites history.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/.../evidence`

### WP-M4-04 — Independent triage and qualification contract
- **Outcome / scope:** Implement internal triage record with qualified independent human review; deterministic guard mechanics remain policy-gated.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M4-03;WP-M3-11
- **Source:** Operations `O32`; Invariants `S4-I18;S4-I19`; Modules `BE-M10`; ADRs `S10-ADR-08`
- **Positive acceptance:** Risk and independence determination recorded with evidence version and actor.
- **Negative acceptance:** No default acceptance of D1.31 recommended auto-triage rule as approved.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `DESIGN_ONLY_UNTIL_D1_31_MECHANICS_APPROVED`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/.../qualification, docs/policy-gates`

### WP-M4-05 — Scoped protective hold and reliance propagation
- **Outcome / scope:** Implement authoritative hold targets, relation-aware current reliance and independently qualified resolution only per approved rules.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-11;WP-M4-03;WP-M2-05
- **Source:** Operations `O33;O34;O35`; Invariants `S4-I19;S4-I20`; Modules `BE-M10`; ADRs `S10-ADR-08`
- **Positive acceptance:** Verified guard violation blocks dependent current reliance but preserves historical run.
- **Negative acceptance:** Unapproved auto-hold/auto-release prohibited; unknown rev/actor fail closed.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `POLICY_GUARD_REQUIRED`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/.../qualification`

### WP-M4-06 — Idempotency recovery and unknown-commit reconciliation
- **Outcome / scope:** Extend operation-scoped idempotency with retry after lost response, changed payload and revoked read authorization.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M2-05;WP-M3-08;WP-M4-02
- **Source:** Operations `—`; Invariants `S4-I28;S4-I05`; Modules `BE-M08;BE-M12`; ADRs `S10-ADR-05;S10-ADR-09`
- **Positive acceptance:** Same intent single effect; unknown reconciled before safe retry.
- **Negative acceptance:** No duplicate run or stale read after role revocation.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/.../idempotency, .../comparison`

### WP-M4-07 — Race and late-change P0 regression
- **Outcome / scope:** Run concurrent v2, independent reviewer, cross-case evidence, hold, and replay negative tests.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M4-01;WP-M4-02;WP-M4-03;WP-M4-05;WP-M4-06
- **Source:** Operations `—`; Invariants `S4-I05;S4-I09;S4-I14;S4-I19;S4-I28`; Modules `BE-M02;BE-M04;BE-M06;BE-M08;BE-M10`; ADRs `S10-ADR-08;S10-ADR-09`
- **Positive acceptance:** Race injection records valid outcomes without bypassing policy.
- **Negative acceptance:** No success declared if hold mechanism or identity proof not qualified.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `tests/concurrency, tests/security`

## M5 — Increment C

### WP-M5-01 — Private storage lifecycle & evidence dereference
- **Outcome / scope:** Harden private object adapter, version digest, staging/orphan reconciliation, rights revocation and exact evidence read.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-03;WP-M2-04;WP-M2-05
- **Source:** Operations `O15`; Invariants `S4-I07;S4-I17;S4-I30;S4-I31`; Modules `BE-M04`; ADRs `S10-ADR-06`
- **Positive acceptance:** Source byte/digest and authorized evidence resolve consistently; revoked access blocked.
- **Negative acceptance:** No public bucket, unauthorized presigned link or customer upload.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/.../storage, infra/private-storage`

### WP-M5-02 — Durable job dispatcher, outbox and worker recovery
- **Outcome / scope:** Replace simple mock execution with durable scoped attempt, lease/reconciliation/retries and duplicate delivery controls.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M3-05;WP-M2-05;WP-M5-01
- **Source:** Operations `O16;O17;O18`; Invariants `S4-I08;S4-I28`; Modules `BE-M05;BE-M12`; ADRs `S10-ADR-05`
- **Positive acceptance:** Crash and duplicate delivery never create approved field; job survives process restart.
- **Negative acceptance:** No endless retries or exactly-once claim.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `services/document-processor, apps/api/.../jobs`

### WP-M5-03 — Extraction contract, evidence and offline evaluation
- **Outcome / scope:** AI/Data adapter accepts scoped exact-version request, returns candidates and uncertainty; independent evaluation on labeled synthetic fixtures.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Ragab / AI-Data / Founder / Backend + Aya / QA
- **Dependencies:** WP-M5-02;WP-M0-04
- **Source:** Operations `O18;O19`; Invariants `S4-I08;S4-I21`; Modules `BE-M05`; ADRs `S10-ADR-07`
- **Positive acceptance:** All 12 initial extraction keys, evidence states and missing fields evaluated with metrics and provenance.
- **Negative acceptance:** No invented page locator, hidden source rights or AI approval write.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `services/document-processor, tests/ai-evals`

### WP-M5-04 — Provider integration boundary with no egress by default
- **Outcome / scope:** Specify provider adapter/network egress controls and negative tests; real-customer/provider call remains disabled pending rights.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Samar / DevOps / Founder / Backend + Aya / QA
- **Dependencies:** WP-M5-03;WP-M2-04
- **Source:** Operations `—`; Invariants `S4-I17;S4-I22`; Modules `BE-M05;BE-M02`; ADRs `S10-ADR-05;S10-ADR-11`
- **Positive acceptance:** Blocked network egress tested; synthetic offline path works.
- **Negative acceptance:** No real document or unapproved external provider call.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `EGRESS_DISABLED_UNTIL_RIGHTS`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `infra/network-policies, services/document-processor`

### WP-M5-05 — Synthetic catalog release intake with provenance
- **Outcome / scope:** Build clearly fictional product/supplier release import contract; verify dataset permission and upstream lineage separately.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Ragab / AI-Data + Aya / QA
- **Dependencies:** WP-M0-04;WP-M2-04;WP-M2-05
- **Source:** Operations `O37`; Invariants `S4-I23;S4-I24`; Modules `BE-M11`; ADRs `S10-ADR-11`
- **Positive acceptance:** Release has reproducible manifest, rights evidence, fictional labels and country semantics.
- **Negative acceptance:** No invented real offer/prices or false trade-flow derivation claim.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `data/synthetic-marketplace, apps/api/.../sourcing/catalog`

### WP-M5-06 — Catalog qualification and atomic publish/rollback
- **Outcome / scope:** Validate rights and release manifest before enabling immutable qualified synthetic catalog snapshot.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M5-05;WP-M2-05
- **Source:** Operations `O38`; Invariants `S4-I23;S4-I24`; Modules `BE-M11`; ADRs `S10-ADR-11`
- **Positive acceptance:** Rights-qualified release can publish/rollback with audit after actual signoff.
- **Negative acceptance:** Missing rights => no published release; hand-authored demo labeled accurately.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `RIGHTS_GATED_PUBLISH`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/src/globiq/capabilities/sourcing/catalog`

### WP-M5-07 — Browse-only catalog list/detail
- **Outcome / scope:** Expose rights-qualified published fictional catalog list/detail; no Search/Chat/order endpoint.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M5-06;WP-M2-04
- **Source:** Operations `O39;O40`; Invariants `S4-I23;S4-I25`; Modules `BE-M11`; ADRs `S10-ADR-11`
- **Positive acceptance:** Paginated list/detail of qualified fictional release without cross-track dependency.
- **Negative acceptance:** No real supplier verified claim, unqualified release or search endpoint.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `AFTER_QUALIFIED_CATALOG`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/api/.../sourcing/catalog`

### WP-M5-08 — Typed frontend contract integration and safe UI states
- **Outcome / scope:** Consume versioned safe DTOs for case, review, pending/unknown/stale/held and fictional catalog; no frontend authorization.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Mostafa / Frontend / Founder / Backend + Aya / QA
- **Dependencies:** WP-M3-10;WP-M5-07;WP-M4-01
- **Source:** Operations `—`; Invariants `S4-I16;S4-I25`; Modules `BE-M02;BE-M08;BE-M11`; ADRs `S10-ADR-04;S10-ADR-11`
- **Positive acceptance:** UI receives only allowed recipient projection; staged synthetic flows display correctly.
- **Negative acceptance:** No direct OCR/DB/secure blob call, result hidden solely in UI, or false status.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/web, packages/contracts`

## M6 — Increment D

### WP-M6-01 — Product P0 authorization and tenant suite
- **Outcome / scope:** Execute Stage11 negative auth tests against actual Backend + PostgreSQL and verify BOLA/revocations.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M3-12;WP-M4-07;WP-M5-01
- **Source:** Operations `—`; Invariants `S4-I03;S4-I05;S4-I16;S4-I17;S4-I31`; Modules `BE-M01;BE-M02;BE-M04;BE-M06`; ADRs `S10-ADR-08`
- **Positive acceptance:** P0 auth tests with product build/commit and true test log.
- **Negative acceptance:** Never count reference prototype passes as product passes.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `tests/security, evidence/product-runtime`

### WP-M6-02 — Product lifecycle, historical integrity & business safety
- **Outcome / scope:** Execute Stage11 invariant & operation oracles across v1/v2, review, link, compare, finding and hold states.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M4-07;WP-M3-12
- **Source:** Operations `—`; Invariants `S4-I09;S4-I10;S4-I12;S4-I13;S4-I14;S4-I15;S4-I19`; Modules `BE-M06;BE-M07;BE-M08;BE-M09;BE-M10`; ADRs `S10-ADR-07;S10-ADR-08`
- **Positive acceptance:** Version-scoped states remain consistent under deliberate error injection.
- **Negative acceptance:** No unqualified rule or Finding closure is reported successful.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `tests/integration/trade-execution`

### WP-M6-03 — Crash, duplicate job, retry and audit failure injection
- **Outcome / scope:** Test worker lost lease, replay after timeout, audit insert crash and source rights revocation.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M5-02;WP-M4-06
- **Source:** Operations `—`; Invariants `S4-I08;S4-I28`; Modules `BE-M05;BE-M12`; ADRs `S10-ADR-05;S10-ADR-09`
- **Positive acceptance:** Actual worker/job rollback and reconciliation evidence retained.
- **Negative acceptance:** No duplicate meaningful effect or false completion on UNKNOWN.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `tests/fault-injection, evidence/product-runtime`

### WP-M6-04 — Coordinated PostgreSQL/object/audit/hold restore drill
- **Outcome / scope:** Perform real isolated restore verifying DB-version/digest, audit, holds and outstanding jobs.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Samar / DevOps / Founder / Backend + Aya / QA
- **Dependencies:** WP-M5-01;WP-M5-02;WP-M4-05;WP-M2-01
- **Source:** Operations `—`; Invariants `S4-I07;S4-I14;S4-I28`; Modules `BE-M04;BE-M10;BE-M12`; ADRs `S10-ADR-10`
- **Positive acceptance:** Recovered fixtures show exact source and current reliance or block explicitly.
- **Negative acceptance:** Missing object/hold not silently treated as healthy.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `infra/backup, tests/recovery`

### WP-M6-05 — Measured synthetic workload, telemetry and costs
- **Outcome / scope:** Measure response latency, throughput, job backlog, restore duration and per-case compute cost on known fixture mix.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Samar / DevOps / Founder / Backend + Aya / QA
- **Dependencies:** WP-M3-12;WP-M5-02;WP-M5-07
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-10;S10-ADR-11`
- **Positive acceptance:** Metrics include environment/specimen volume and raw measurements, no made-up targets.
- **Negative acceptance:** No SLO/RPO/RTO/budget declared without founder and ops input.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `infra/observability, evidence/performance`

### WP-M6-06 — End-to-end synthetic staging & client compatibility
- **Outcome / scope:** Run safe staging flows with contract version alignment, FE and Backend, no real customer documents.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M5-08;WP-M6-01;WP-M6-02;WP-M6-03
- **Source:** Operations `—`; Invariants `S4-I16;S4-I25`; Modules `BE-M03;BE-M04;BE-M08;BE-M11`; ADRs `S10-ADR-11`
- **Positive acceptance:** Repeatable staging E2E and accessibility/status sanity with recorded commit IDs.
- **Negative acceptance:** No pilot/production or external provider use inferred from staging.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `apps/web, apps/api, tests/e2e, infra/staging`

### WP-M6-07 — Cross-source test matrix & explicit release NO-GO
- **Outcome / scope:** Reconcile all 103 Stage11 tests + D1 safety + Stage9 spikes as executed/blocked/failed; classify P0 releases.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M6-01;WP-M6-02;WP-M6-03;WP-M6-04;WP-M6-05;WP-M6-06
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-11`
- **Positive acceptance:** Each mandatory test has source, build, result, reviewer, proof; critical blockers visible.
- **Negative acceptance:** Unrun test never reported green; blocked policy never silently waived.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/implementation/evidence, tests/reports`

## M7 — Increment D

### WP-M7-01 — Stage9 SP01–09 evidence reconciliation
- **Outcome / scope:** Compare M1–M6 evidence against original 9 spike criteria and publish gaps or pass criteria per spike.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Aya / QA / Founder / Backend Lead
- **Dependencies:** WP-M6-07
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-02;S10-ADR-03;S10-ADR-05;S10-ADR-10`
- **Positive acceptance:** All SP01-09 have evidence verdict PASS/PARTIAL/BLOCKED with rationale.
- **Negative acceptance:** 72 ref tests do not become Globiq production pass.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/architecture/validation, evidence/spikes`

### WP-M7-02 — ADR acceptance with named authority
- **Outcome / scope:** For each S10 ADR, preserve state unless proof and authorized founder review permit explicit acceptance.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M7-01
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-01;S10-ADR-02;S10-ADR-03;S10-ADR-04;S10-ADR-05;S10-ADR-06;S10-ADR-07;S10-ADR-08;S10-ADR-09;S10-ADR-10;S10-ADR-11`
- **Positive acceptance:** Signed decision record cites exact commit/test/build and open risks.
- **Negative acceptance:** No auto ACCEPTED on feature flag/test count alone.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `DECISION_GATE`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/architecture/adrs`

### WP-M7-03 — Final technical handoff, runbooks and change register
- **Outcome / scope:** Assemble implementation facts, API contracts, rollback, operations and QA evidence by owner; baseline immutable history.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / Backend Lead / Aya / QA + founder architecture review
- **Dependencies:** WP-M7-01;WP-M7-02
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-01;S10-ADR-10`
- **Positive acceptance:** Review-ready reproducible handoff with source hashes and unresolved issues.
- **Negative acceptance:** No statement that unimplemented modules or unrehearsed procedures are complete.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `CONDITIONAL_IMPLEMENTATION`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/implementation, docs/operations`

### WP-M7-04 — Founder synthetic-release decision and no-go policy check
- **Outcome / scope:** Review P0 evidence and data-rights scope; approve/reject limited synthetic demonstration separately from real-data pilot.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M7-03
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-11`
- **Positive acceptance:** Explicit ACCEPT_SYNTHETIC_DEMO/REWORK/NO_GO decision with signature and limits.
- **Negative acceptance:** No real customer processing, provider egress or production launch inferred.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `DECISION_GATE`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/implementation/release-acceptance`

## G — Policy/Scope-Gated Backlog

### WP-G-01 — Finding disposition policy and actor qualification
- **Outcome / scope:** Agree authorized human/process to propose and close findings; until approved no mutation endpoint.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M3-09
- **Source:** Operations `O29;O30`; Invariants `S4-I15`; Modules `BE-M09`; ADRs `S10-ADR-07`
- **Positive acceptance:** Approved policy identifies actor, evidence and effect-time check, then separately scheduled implementation.
- **Negative acceptance:** No closing finding as a shortcut to altering comparison outcome.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `BLOCKED_POLICY`; **Priority:** `P1`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/policy-decisions; no public endpoint until approved`

### WP-G-02 — Last-admin emergency recovery governance
- **Outcome / scope:** Name two genuinely independent authorized humans and recovery identity verification before any live execute command.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M2-03
- **Source:** Operations `O06;O07;O08`; Invariants `S4-I04;S4-I29`; Modules `BE-M01`; ADRs `S10-ADR-08`
- **Positive acceptance:** Two qualified independent-human approvals and auditable runbook formally signed.
- **Negative acceptance:** Single admin, two accounts same human, or superuser bypass all denied.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `BLOCKED_REAL_AUTHORITY`; **Priority:** `P1`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/policy-decisions; no recovery execution route`

### WP-G-03 — Real-customer data, processor egress and retention rights
- **Outcome / scope:** Secure source-specific rights for actual customer files, derived records, OCR provider, jurisdiction and retention.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M5-04
- **Source:** Operations `—`; Invariants `S4-I17;S4-I22;S4-I30`; Modules `BE-M02;BE-M04;BE-M05`; ADRs `S10-ADR-06;S10-ADR-11`
- **Positive acceptance:** Signed rights matrix and privacy/security signoff for each action and provider.
- **Negative acceptance:** No copying uploaded real PDF to agent/vendor without explicit authorization.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `BLOCKED_REAL_DATA`; **Priority:** `P1`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/policy-decisions; no real customer bytes`

### WP-G-04 — Production comparison rule publisher authority
- **Outcome / scope:** Define qualified owner and business truth authority for commercial comparison rule versions.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M3-08
- **Source:** Operations `—`; Invariants `S4-I12;S4-I32`; Modules `BE-M08`; ADRs `S10-ADR-07`
- **Positive acceptance:** Rule lifecycle and publisher authorization approved before non-demo rule activation.
- **Negative acceptance:** Test-only rules cannot issue verified customs/LC/banking claims.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `BLOCKED_POLICY`; **Priority:** `P1`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/policy-decisions; commercial publisher disabled`

### WP-G-05 — Catalog dataset source rights for real derived release
- **Outcome / scope:** Qualify upstream trade dataset license/permissions and derivative claims for release publication.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M5-05
- **Source:** Operations `O38`; Invariants `S4-I23;S4-I24`; Modules `BE-M11`; ADRs `S10-ADR-11`
- **Positive acceptance:** Catalog release signed with source hash and scope of derived rights.
- **Negative acceptance:** Hand-authored demo cannot claim verified trade-flow derivation.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `BLOCKED_UNTIL_SOURCE_RIGHTS`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/data-rights; catalog publish default denied`

### WP-G-06 — D1.31 late-provenance deterministic guard mechanics
- **Outcome / scope:** Resolve recommended triage automation mechanics with founder before enabling automated risk holds.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M4-03
- **Source:** Operations `O32;O33`; Invariants `S4-I18;S4-I19`; Modules `BE-M10`; ADRs `S10-ADR-08`
- **Positive acceptance:** Signed narrow deterministic predicate and independent triage fallback or retain human-only guard.
- **Negative acceptance:** Submission by itself cannot trigger unconditional blanket hold.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `BLOCKED_MECHANICS_APPROVAL`; **Priority:** `P0`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/policy-decisions; no unqualified auto-hold`

### WP-G-07 — Real-customer reviewer confidentiality boundary
- **Outcome / scope:** Validate organization-wide Reviewer access vs customer/case confidentiality before pilot.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M2-04
- **Source:** Operations `—`; Invariants `S4-I05;S4-I16`; Modules `BE-M02;BE-M06`; ADRs `S10-ADR-08`
- **Positive acceptance:** Explicit confidentiality scope and org/case/role matrix reviewed.
- **Negative acceptance:** No cross-customer document exposure by inherited organization role.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `BLOCKED_REAL_PILOT`; **Priority:** `P1`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/policy-decisions; synthetic test scope only`

### WP-G-08 — Recovery targets and operational budget agreement
- **Outcome / scope:** Determine measurable SLO, RTO, RPO, provider budget, monitoring/on-call owner and acceptance thresholds.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M6-05;WP-M6-04
- **Source:** Operations `—`; Invariants `—`; Modules `—`; ADRs `S10-ADR-10`
- **Positive acceptance:** Named cost/reliability targets with feasible measured options and approver.
- **Negative acceptance:** No numeric SLA/cost invented and no production ready claim.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `BLOCKED_APPROVAL`; **Priority:** `P1`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/operations/service-objectives`

### WP-G-09 — Additional document-family and receipt subtype qualification
- **Outcome / scope:** Qualify remaining target families and explicit Receipt subtype individually, outside initial Invoice/PL release.
- **Excluded:** No real customer documents, unapproved provider egress, autonomous commercial decision or production launch
- **Owner / reviewer:** Founder / authorized policy owner / Authorized business/rightsholder + QA where applicable
- **Dependencies:** WP-M5-03
- **Source:** Operations `—`; Invariants `S4-I26;S4-I27`; Modules `BE-M05;BE-M08`; ADRs `S10-ADR-07;S10-ADR-11`
- **Positive acceptance:** Each family/subtype has field extraction, review, rule and evidence acceptance.
- **Negative acceptance:** No blanket 15-family support or implicit payment receipt interpretation.
- **Failure / rollback:** Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.
- **Evidence:** Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.
- **Status:** `DEFERRED_SCOPE_QUALIFICATION`; **Priority:** `P1`; **Estimate:** `TBD`
- **Candidate touchpoints (not real code yet):** `docs/document-family-qualification`
