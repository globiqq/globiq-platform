# Globiq MVP — Lean Acceptance Criteria + Non-Negotiable Gates
**Purpose:** make each stage testable without creating a bureaucracy. These are design acceptance targets until code/tests are executed.

## A. First Document Intelligence Vertical Slice — ACCEPT when:
- [ ] An authorized user can create/open a private case and attach two actual **permitted sample** documents (Invoice+Packing List); both get stable immutable version references.
- [ ] Backend invokes Ragab's service/adapter and stores extracted candidates + evidence or explicit unavailable status. Real OCR capability is identified separately from fixtures.
- [ ] Reviewer can explicitly confirm/correct values for **that version**; Contributor cannot approve and Admin is not auto-reviewer.
- [ ] An authorized Reviewer confirms the link and its exact versions + shipment/lot/line scope; cannot infer comparison eligibility merely from shared PO.
- [ ] An explicit compare action produces a rule-qualified scoped outcome or `NOT_RUN/INCONCLUSIVE`; findings can be tracked independently.
- [ ] Uploading v2 preserves v1 audit but does NOT inherit review/link; dependent previous result becomes `STALE`; the server will not re-check automatically.
- [ ] Explicit Re-check after re-review/re-link produces a new versioned comparison; the previous result/history remains.
- [ ] Cross-tenant/raw+derived access is denied on the server; prohibited real-doc provider processing cannot occur.
- [ ] Aya has ACTUAL executed test results against the integrated code; Samar has reproducible local run instructions.

## B. Marketplace Browse-Only — ACCEPT when:
- [ ] Ragab provides a **reproducible source-qualified analysis** of country→product→country data, with source/period/rights and transformation limitations.
- [ ] Exported catalog has clearly fictional company/product records and a version; source-derived measures separated from invented scenario values; basic missing/duplicate checks pass.
- [ ] Backend validates the data and exposes **list + item details** without a Search API.
- [ ] Frontend displays products and company cards, details, visible `Demo/Synthetic` labels and accurate source/provenance disclaimers; unknown product origin remains unknown.
- [ ] Aya verifies list/detail/empty/erroneous records and no false real-supplier claim. If actual source isn't available yet, this track is **not done**, even if mock cards look good.

## C. Document family qualification — TARGET register
- [ ] All founder-targeted **15 document families** remain in the scope register (12 original + Credit Note, Receipt, GRN).
- [ ] Each released family/subtype needs actual representative permitted samples, a field applicability profile, evaluation, qualified rule(s) if available, UI handling and executed tests.
- [ ] `Receipt` subtype cannot silently default to payment. Unqualified types are explicitly `NOT_YET_QUALIFIED`, never marked supported or compliance-reviewed.
- [ ] If target families cannot qualify before MVP release, founder explicitly decides release scope rather than silently dropping D01.

## D. Safe demo vs pilot vs production
| Milestone | Minimum demonstrated | What it does NOT mean |
|---|---|---|
| **Mock (current)** | Synthetic UI+Backend behavior simulation | Real AI/doc processing, auth, trade-derived dataset, or readiness |
| **Integrated synthetic demo** | Real components connected on synthetic data, QA run | Permission to process real customer documents |
| **Staging release candidate** | Repeatable deploy, tests and permission checks, failure behavior | Formal bank/customs compliance, verified suppliers |
| **Controlled real-doc pilot** | Explicit source-specific use rights, providers/retention/privacy/security checked and authorized | Automatic general production launch |
| **Production release** | Separate go/no-go based on demonstrated function, safety, monitoring and current release scope | Blanket qualification of all future features |

## E. Minimal P0 test pack (Aya executes; all owners fix)
1. Authorized case upload; malformed/unreadable file; independent version IDs.
2. Candidate evidence present/unavailable, ambiguous fields; processing `COMPLETED` ≠ review approved.
3. Unauthorized org, Viewer and Contributor approval denial (server-side, not HTML-only).
4. Reviewer version-scoped field acceptance; exact-version/scope link confirmation.
5. Missing fields, lot mismatch, UOM incompatibility, unqualified rules: no false `MATCHED`.
6. Finding closed with reason doesn't rewrite outcome.
7. v2 → `STALE`, no inherited review/link and no auto-run; explicit Re-check only after prerequisites.
8. Catalog records synthetic labels, source lineage, unknown origin, browse detail/list and empty/errors; no Search.
9. Deployment fresh-run, no hardcoded secrets, controlled failure/recovery smoke.

**Decision rule:** Gate B `Draft` and working plan are not `Frozen`. An integrated milestone can pass without perfect coverage, but no unsafe/unsupported claim is allowed. Formal freeze or release requires evidence relevant to the capability being frozen/released.
