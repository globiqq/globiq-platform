# BA-00.4 — Decisions, Dependencies, Risks & Validation Gates

**Status:** Open decision queue, **not decisions made by the analyst**. This file inherits open items from Discovery and adds BA investigation IDs; it does not modify the original Discovery Decision Log.

## 1. Immediate governance decision: DQ-013 (PROPOSED, NOT APPROVED)

| Field | Proposed record |
|---|---|
| ID | DQ-013 — Provisional Discovery Baseline Acceptance |
| Decision requested | Accept `Globiq_Discovery_v0.1.1-RC` as the **provisional desk-discovery documentation baseline**, with DQ-012 conditional handoff and all open tests/risks retained |
| Decision owner | Founder / Product Owner |
| Current status | **Pending explicit disposition** in the reviewed source package; subsequent "let's begin" is authorization to undertake BA work but is not recorded as an exact acceptance of this release |
| Evidence | `00_README.md`, `05_DECISION_LOG.md`, `10_CONDITIONAL_HANDOFF.md`, `Globiq_Discovery_Baseline_Review_Report_v0.1.1_RC.md` |
| Alternatives | Approve provisional version; approve with editorial conditions; return for specific corrections; defer sign-off but permit conditional BA |
| Consequences | Creates stable reference for downstream links; **does not** validate customers/market or allow sensitive production work |
| Open qualifications | QA-09/10/11 source pinpoint/asset custody/document presentation; interview, data license, legal and model performance gates |
| Reopen trigger | Material contrary interview, regulatory/data-rights change, selected lane, new version or baseline audit finding |
| Required action | Founder selects exact disposition and effective date; update Discovery DQ log **in a new controlled revision**, not silently in original ZIP |

## 2. Business decisions to investigate (not early implementation approvals)

| BA decision ID | Question for the true authority | Recommendation for current analysis | Owner role | Prerequisite / impacted material |
|---|---|---|---|---|
| BA-D-001 | What operating segment/economic buyer has enough pain and practical access for the initial launch? | Keep S-01…S-05 research candidates; compare only after customer/data access evidence | Founder + commercial research | V-01/V-07/V-10; R-09/R-14 |
| BA-D-002 | Which first lane, commodity and legal scope can actually be supported? | Geography-neutral *research*; lane-specific operational rules must await choice | Founder + legal/trade SME | DQ-004; V-10; R-20/R-23 |
| BA-D-003 | What is the minimal useful scope and relationship between RJ-01 and RJ-02? | Preserve both; RJ-02 independent entry; RJ-01→RJ-02 optional; evaluate first-scope packages later | Founder/Product | DQ-006/07/12; V-02/05/06/07 |
| BA-D-004 | Who owns/shares each organization/transaction/document datum and who can revoke access? | Do not assume uploader owns data or external party has account | Data owner/privacy/legal + client authority | BR-P-03; R-01/04/20/24 |
| BA-D-005 | Who may approve amendments, publish status, close exceptions or attest receipt? | Separate actor, role, review, issuer and authorized approver; no AI self-approval | Trade process owner + contract/legal | BR-P-01/04/06/07/09; R-07/R-21/R-22 |
| BA-D-006 | What qualifies as adequate evidence/inspection, at what trade stage? | Stage- and risk-specific, not universal; condition/scope/issuer must be separate | Trade SME + legally authorized business owner | DQ-008/09/10; V-04; R-03/06/23 |
| BA-D-007 | Which external states can Globiq truthfully know and assert? | Default to unknown unless authenticated event or permitted human attestation exists | External system owner + operations | BR-P-04/10; R-05/08/25 |
| BA-D-008 | Which rules require a deterministic engine vs human vs AI assistance? | Choose technique only after failure costs, data and evaluation are understood; number of agents undecided | Product + AI/Data + Security + SME | V-03/V-09; FE-01…07; R-01/02/19 |
| BA-D-009 | What business model and pricing unit can justify cost and effort? | Evaluate BM-01…06, not select price now | Founder + economic buyers | V-07/08; R-09/12/13 |
| BA-D-010 | What constitutes acceptance by the customer, third party, bank, customs, or insurer? | Keep separate states and do not infer external or legal acceptance from internal checks | Authorized domain/legal owners | BR-P-01/07; R-03/21/22/26 |

## 3. Blocking dependencies (for implementation, not every BA activity)

| Gate | Depends on | May proceed meanwhile | MUST NOT be claimed/started as if proven |
|---|---|---|---|
| G-BA-P | Founder DQ-013 / charter review | Conditional source-grounded analysis under DQ-012 | Approved formal documentation baseline |
| G-MKT | Customer recent cases, economic buyers, competitor comparison, accessible first segment | Needs/process/option analysis, scenario reviews | PMF, readiness to pay, quantified savings, first profitable unit economics |
| G-DATA | Licensed/consented source data, valid purposes, freshness, representative samples | Synthetic examples clearly marked; data-quality schema and evaluation plans | Live current global supplier/freight data or right to share partner records |
| G-LEGAL | Selected jurisdiction/contract/commodity/transaction direction + authorized review | Generic conditional rule structure, identification of legal questions | Uniform global customs, LC or inspection approval rules |
| G-SEC | Security policy, privacy/legal rights, isolation and unauthorized-action testing | Define negative tests and controls, run non-sensitive prototype tests if authorized | Production handling of confidential customer files or unrestricted agents |
| G-FEAS | Executed FE-01…07 and agreed target/error budgets | Write test cases and success signals | Model accuracy, safe autonomy, SLA, cost improvement as achieved |
| G-MVP | Founder product decision based on available value/feasibility/risk signals | Candidate scope packages and alternatives | Final MVP scope, schedule or technology stack approval |

## 4. Research/validation plan carried from Discovery

| Validation | Purpose and method | Outcome that changes BA decision | Evidence status today |
|---|---|---|---|
| V-01 | Varied recent-case interviews with users, buyers and approvers | Real roles/baselines and recurring material needs may confirm, qualify or undermine RJ-02 hypotheses | **Pending field** |
| V-02 | Actual or consented sourcing tasks vs alternatives | If quality is not better, defer/reshape RJ-01 matching premise | **Pending data/field** |
| V-03 | OCR & document discrepancy, expert-labeled packages | High miss/false-alarm burden changes allowable automation and claim wording | **Pending tests** |
| V-04 | Issuer/inspection report authorization and authenticity mechanisms | If authenticity or sharing rights cannot be checked, downgrade/limit assurance claims | **Pending SME/field** |
| V-05 | One-firm workflow versus real baseline incl upload/training overhead | If net benefit is absent, standalone value is not validated | **Pending field** |
| V-06 | Multi-organization incremental benefit and permissions | If collaboration friction exceeds gains, do not force enrollment | **Pending field** |
| V-07 | Economic buyer actual willingness and budget allocation | No budget or purchase signal undermines monetization assumption | **Pending field** |
| V-08 | Measured per-use inference, human review, licensing and support costs | Unit economics may make a feature unattractive despite good demo | **Pending tests** |
| V-09 | Attack + tool-permission scenarios, AI vs rules-only | Unsafe agent workflow must not ship; revisit method | **Pending tests** |
| V-10 | Chosen first lane/customer access and rules feasibility | May narrow target before final MVP commitment | **Open** |

**When customers are delayed:** use document analysis, public authoritative rules, walkthroughs with explicit hypotheticals, expert desk review, risk scenarios and synthetic fixtures—without claiming customer validation. Prepare interview guides and sample-permission requirements now. Preserve falsification criteria.

## 5. Immediate BA-01 question set (preparatory, not a survey)

1. Which **underlying jobs/outcomes** occur at RJ-01 and RJ-02, and which can be performed by one firm without another registered user?
2. For each S-01…S-05, who performs the job, carries the business consequence and pays? Can the buyer veto procurement or data sharing?
3. What current substitute (ERP/TMS, forwarder, email, spreadsheet, existing provider) solves each job; when is it better than another portal?
4. What is the relevant **total net effort** before/after (including upload, permissions, human corrections, training and rework)? No invented KPI baseline.
5. What is a defensible minimum outcome for RJ-01 and for RJ-02 without deciding implementation features?
6. Which claims could materially harm users if wrong (supplier identity, landed cost, compliance, external status, inspection, receipt)? What evidence must accompany them?
7. What would falsify the standalone value / network value / multi-feature-platform hypotheses, respectively?
8. Which decisions can we safely defer to first country/commodity selection vs which business concepts must be stable globally?

## 6. Provisional founder interaction protocol

Ask only decisions that materially change scope or invalidate a necessary assumption. Present recommendation, options, evidence, risk and reversibility. **Do not require a field interview before drafting a conditional process, but do require it before asserting measured commercial outcomes.**

**First single decision requested:** `DQ-013` provisional baseline acceptance, distinct from beginning BA. This decision can remain `Pending` while BA-01 candidate analysis begins under DQ-012.
