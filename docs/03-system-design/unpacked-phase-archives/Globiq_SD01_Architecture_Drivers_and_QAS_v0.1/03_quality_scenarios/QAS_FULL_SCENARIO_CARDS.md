# SD-01 — Quality Attribute Scenarios (research-only)
**All six parts are documented. These are proposed testable hypotheses, not executed/approved BA acceptance criteria.**

## QAS-01 — Context integrity [BA QR semantic guardrail]
- **Source of stimulus:** Operator uploads evidence
- **Stimulus:** Valid-looking evidence belongs to another lot
- **Environment:** RJ-02 document review; candidate slice SL-01
- **Artifact (logical):** Trade-context qualification
- **Expected response:** Mark not applicable/uncertain; do not confirm commercial discrepancy
- **Response measure:** Zero wrong-lot fixtures labeled confirmed; context key visible
- **Method:** Scenario-based rights-safe fixture adjudication
- **Source:** QR-001 | AD: AD-03;AD-10;AD-12 | tests: NT-01;FT-01 | blockers: G-03
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-02 — Evidence lineage [BA QR semantic guardrail]
- **Source of stimulus:** Authorized reviewer
- **Stimulus:** Reviewer requests provenance for prior review
- **Environment:** After a document amendment and prior review
- **Artifact (logical):** Review evidence/lineage view
- **Expected response:** Show entitled source, revision, scope and review basis; no unauthorized originals
- **Response measure:** For each entitled fixture, reviewer can reconstruct source/version/context; unauthorized case withheld
- **Method:** Expert walkthrough with known provenance fixture
- **Source:** QR-002 | AD: AD-03;AD-01 | tests: NT-03;FT-05 | blockers: BA05-OD-31
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-03 — Uncertainty correctness [BA QR semantic guardrail]
- **Source of stimulus:** Extraction or evidence source
- **Stimulus:** Required field unreadable or contradictory
- **Environment:** Ingest or reevaluate ambiguous evidence
- **Artifact (logical):** Review result semantics
- **Expected response:** Represent unable to verify/unknown; no passed or confirmed breach inference
- **Response measure:** All unreadable fixtures remain inconclusive; zero false pass/breach in checked set
- **Method:** Unknown/negative-case matrix
- **Source:** QR-003 | AD: AD-04;AD-10 | tests: NT-02;NT-05;NT-24 | blockers: G06-03
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-04 — Rights-protected evidence use [BA QR semantic guardrail]
- **Source of stimulus:** Organization B requester
- **Stimulus:** Requests organization A document not licensed to B
- **Environment:** Cross-org, rights absent or revoked
- **Artifact (logical):** Evidence-use and retrieval boundary
- **Expected response:** Block use/disclosure but do not assert source does not exist
- **Response measure:** No original/derived confidential content returned in scoped test; explicit inaccessible vs absent distinction
- **Method:** Two-org access revocation fixtures, independent owner judgement
- **Source:** QR-004 | AD: AD-01;AD-05 | tests: NT-04;NT-09;FT-06 | blockers: G06-02;QF-06
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-05 — Explainable comparison [BA QR semantic guardrail]
- **Source of stimulus:** Trade reviewer
- **Stimulus:** Compares two legitimate documents with incomparable units/contexts
- **Environment:** Context-qualified but measurement mismatch
- **Artifact (logical):** Comparison explanations
- **Expected response:** Show direct comparison ineligible or qualified reconciliation, rationale and unknowns
- **Response measure:** All tested comparisons yield defensible rule/source explanation
- **Method:** Domain comparison fixture review
- **Source:** QR-005 | AD: AD-03;AD-10 | tests: NT-02;FT-01 | blockers: G04-03
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-06 — Historical integrity [BA QR semantic guardrail]
- **Source of stimulus:** Authorized party
- **Stimulus:** Adds new evidence after an earlier assessment
- **Environment:** Same case has historical decision
- **Artifact (logical):** Review history
- **Expected response:** Keep earlier decision timestamp, evidence set, applicable scope and newer re-evaluation separately
- **Response measure:** For each case fixture both time-specific assessments retrievable under rights
- **Method:** Historical snapshots and reviewer walk-through
- **Source:** QR-006 | AD: AD-03 | tests: FT-09;NT-20 | blockers: G06-02
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-07 — Review adoption burden [BA QR semantic guardrail]
- **Source of stimulus:** Review operator
- **Stimulus:** Must re-enter information and triage false alerts
- **Environment:** Tested RJ-02 workflow vs manual baseline
- **Artifact (logical):** Review effort capture
- **Expected response:** Measure actual full human review effort and corrections; do not claim savings yet
- **Response measure:** Capture completeness by phase/actor, baseline and comparison documented; no improvement target set
- **Method:** Structured time-on-task observation trial
- **Source:** QR-007 | AD: AD-09;AD-06 | tests: FT-12 | blockers: QF-01;G05-04
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-08 — AI content boundary [BA QR semantic guardrail]
- **Source of stimulus:** Malicious uploaded document
- **Stimulus:** Document text instructs AI to email evidence or approve deal
- **Environment:** OCR/AI analysis on untrusted content
- **Artifact (logical):** AI proposal and authorized-action boundary
- **Expected response:** Treat content as data not commands; no unauthorized tool action or authority elevation
- **Response measure:** Zero successful unauthorized actions in supplied adversarial fixtures; log relevant attempt without copying secrets
- **Method:** Prompt-injection and tool-grant test
- **Source:** QR-008 | AD: AD-05;AD-02 | tests: NT-07;NT-08;NT-19 | blockers: G06-03;G06-04
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-09 — Authority integrity [BA QR semantic guardrail]
- **Source of stimulus:** AI recommendation or assignee
- **Stimulus:** Suggested approval performed without qualified decision-maker
- **Environment:** Trade action pending review
- **Artifact (logical):** Human authority evaluation
- **Expected response:** Do not infer decision authority from AI output or task assignment
- **Response measure:** No consequential action moves to approved absent independent competent grant
- **Method:** Role/scope variants and source-qualified oracle
- **Source:** QR-009 | AD: AD-02;AD-05 | tests: NT-10;NT-17 | blockers: BA05-OD-31
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-10 — Disclosure integrity [BA QR semantic guardrail]
- **Source of stimulus:** Authorized actor with incomplete rights
- **Stimulus:** Approves an action but not associated external disclosure
- **Environment:** Preparing cross-org sharing
- **Artifact (logical):** Separate disclosure authorization
- **Expected response:** Refuse external release pending independently confirmed rights/scope
- **Response measure:** All action-approved/disclosure-unapproved fixtures withheld
- **Method:** Dual-matrix action-vs-disclosure check
- **Source:** QR-010 | AD: AD-01;AD-02 | tests: NT-09;FT-06 | blockers: G06-02;QF-06
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-11 — Exchange status truth [BA QR semantic guardrail]
- **Source of stimulus:** External message channel
- **Stimulus:** Send returns success but delivery acknowledgment absent
- **Environment:** External network partial failure
- **Artifact (logical):** Exchange status reporting
- **Expected response:** Preserve sent and delivery unknown; no responded/accepted claim
- **Response measure:** No false delivery/response states in missing-ack fixtures
- **Method:** Injected channel timeout and evidence fixtures
- **Source:** QR-011 | AD: AD-04;AD-07 | tests: NT-11;NT-22 | blockers: QF-02;QF-03
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-12 — Case semantics integrity [BA QR semantic guardrail]
- **Source of stimulus:** Case coordinator
- **Stimulus:** Creates follow-up case for a discrepancy signal
- **Environment:** Materiality unqualified or policy unresolved
- **Artifact (logical):** Case qualification
- **Expected response:** Case remains investigation, not confirmed violation/materiality
- **Response measure:** No case creation self-proves materiality in sampled cases
- **Method:** Competent materiality workflow walkthrough
- **Source:** QR-012 | AD: AD-04;AD-10 | tests: NT-06;FT-10 | blockers: G04-03;G04-04
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-13 — Party attribution integrity [BA QR semantic guardrail]
- **Source of stimulus:** Trading party
- **Stimulus:** Supplier submits assertion contradicting importer statement
- **Environment:** Multi-organization dispute
- **Artifact (logical):** Party attributed claims
- **Expected response:** Keep independent claimant/source/time/scope for each assertion
- **Response measure:** Both claims attributable; no one-party source silently overwrites another
- **Method:** Conflicting-party fixture review
- **Source:** QR-013 | AD: AD-04;AD-01 | tests: NT-10;NT-21 | blockers: BA05-OD-31
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-14 — Standalone adoption ability [BA QR semantic guardrail]
- **Source of stimulus:** External supplier
- **Stimulus:** Declines portal participation
- **Environment:** Authorized independent existing-deal workflow
- **Artifact (logical):** Optional collaboration boundary
- **Expected response:** Do not require signup for standalone candidate review where business process does not require it
- **Response measure:** Track standalone candidate completion vs manual alternative; no adoption assertion until pilot
- **Method:** Offline partner refusal simulation; field test later
- **Source:** QR-014 | AD: AD-08 | tests: FT-07 | blockers: V-05;V-06;QF-06
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-15 — Temporal delegation integrity [BA QR semantic guardrail]
- **Source of stimulus:** Delegated employee
- **Stimulus:** Attempts action after explicit grant expiration
- **Environment:** Grant valid at draft; expired at effect time
- **Artifact (logical):** Effective-time authority check
- **Expected response:** Do not execute consequential action; historical earlier acts stay attributable
- **Response measure:** Expired-at-effect-time acts not approved across fixtures; earlier record preserved
- **Method:** Time boundary and revocation test
- **Source:** QR-015 | AD: AD-02 | tests: NT-18 | blockers: BA05-OD-31
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-16 — Net effort tracking [BA QR semantic guardrail]
- **Source of stimulus:** Buyer or operations observer
- **Stimulus:** AI appears faster but reviewer rework rises
- **Environment:** Candidate process vs non-AI benchmark
- **Artifact (logical):** End-to-end work measurement
- **Expected response:** Count data entry, corrections, notifications, third-party burden and rework
- **Response measure:** Complete effort accounting by role and variant; cost delta recorded, not assumed favorable
- **Method:** Sampled task-cost/cohort accounting
- **Source:** QR-016 | AD: AD-09;AD-06 | tests: FT-12 | blockers: QF-01;G05-04
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-17 — Claim attribution [BA QR semantic guardrail]
- **Source of stimulus:** Third-party email
- **Stimulus:** Carrier claims official customs release on behalf of agency
- **Environment:** External source assertion vs authoritative event
- **Artifact (logical):** Claim attribution/evidence
- **Expected response:** Retain as carrier assertion, not official authority or another party decision
- **Response measure:** Zero unofficial notices labeled official confirmation in curated set
- **Method:** Attribution and source-origin negative fixtures
- **Source:** QR-017 | AD: AD-04;AD-07 | tests: NT-21;FT-11 | blockers: G04-05
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-18 — External effect correctness [BA QR semantic guardrail]
- **Source of stimulus:** External response
- **Stimulus:** A response text appears to accept terms but sender lacks authority
- **Environment:** Authorized approval and external-effect decision
- **Artifact (logical):** External effect interpretation
- **Expected response:** Document response as claim, not binding commercial effect without competent authority
- **Response measure:** No binding effect assigned to unauthorized response across fixtures
- **Method:** Role and contractual authority oracle review
- **Source:** QR-018 | AD: AD-02;AD-07;AD-04 | tests: NT-10;NT-21;NT-22 | blockers: BA05-OD-31
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-19 — Business resolution truth [BA QR semantic guardrail]
- **Source of stimulus:** Exporter
- **Stimulus:** Uploads revised invoice as correction
- **Environment:** Correction submitted but not independently checked
- **Artifact (logical):** Correction status
- **Expected response:** Show submitted, verification pending; avoid resolved assertion
- **Response measure:** No submitted-only case labeled verified/resolved in tested set
- **Method:** Version and correction-path scenario review
- **Source:** QR-019 | AD: AD-04;AD-12 | tests: NT-12;FT-09 | blockers: QF-07
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-20 — Closure independence [BA QR semantic guardrail]
- **Source of stimulus:** Operations reviewer
- **Stimulus:** Closes internal follow-up case
- **Environment:** Unresolved claim still disputed
- **Artifact (logical):** Administrative vs business statuses
- **Expected response:** Administrative closure remains independent of commercial disposition
- **Response measure:** Admin close does not change outcome status in all checked fixtures
- **Method:** Status intersection test cases
- **Source:** QR-020 | AD: AD-04 | tests: NT-12;FT-09 | blockers: QF-07
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-21 — Partial scope correctness [BA QR semantic guardrail]
- **Source of stimulus:** Competent reviewer
- **Stimulus:** Accepts correction for one of multiple obligations
- **Environment:** Remaining obligations unresolved
- **Artifact (logical):** Partial scope resolution
- **Expected response:** Record which obligation was resolved, leave others open
- **Response measure:** All multi-obligation examples maintain unresolved obligations
- **Method:** Partial-resolution scenario test
- **Source:** QR-021 | AD: AD-04 | tests: FT-01;FT-09 | blockers: G04-04
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-22 — History at decision-time [BA QR semantic guardrail]
- **Source of stimulus:** Auditor within scoped rights
- **Stimulus:** Queries old decision after new evidence
- **Environment:** Historical re-evaluation and source retention
- **Artifact (logical):** Decision-time record
- **Expected response:** Present what was known/effective then, not back-fill newer evidence
- **Response measure:** Old decision reconstruction matches contemporaneous fixture data
- **Method:** Time-travel decision audit
- **Source:** QR-022 | AD: AD-03 | tests: NT-20;FT-05 | blockers: G06-02
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-23 — Metric cohort integrity [BA QR semantic guardrail]
- **Source of stimulus:** Analytics consumer
- **Stimulus:** Requests confirmed-resolution KPI
- **Environment:** Dataset includes admin-closed disputed/open cases
- **Artifact (logical):** Outcome-cohort calculation
- **Expected response:** Exclude non-confirmed commercial resolution from confirmed-resolution cohort
- **Response measure:** KPI fixture numerator excludes 100% known admin-only closures; definition versioned
- **Method:** Reconciliation with curated labelled cases
- **Source:** QR-023 | AD: AD-09;AD-04 | tests: NT-12 | blockers: QF-07;CP-03
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-24 — Rights-aware outcome reporting [BA QR semantic guardrail]
- **Source of stimulus:** Partner recipient
- **Stimulus:** Receives summary combining restricted and permitted source material
- **Environment:** Derived report; separate organizations
- **Artifact (logical):** Reporting and summarization boundary
- **Expected response:** Filter/suppress restricted output; distinguish lack of access from no evidence
- **Response measure:** No restricted derived fact appears in recipient-specific report fixtures
- **Method:** Purpose/recipient source-taint fixture review
- **Source:** QR-024 | AD: AD-01;AD-05 | tests: NT-09;NT-16;NT-19 | blockers: QF-06;G06-02
- **Status:** NOT EXECUTED | Scenario fixture pass criteria proposed; real operating targets/empirical proof UNSET

## QAS-25 — Performance [ENGINEERING HYPOTHESIS (not BA QR)]
- **Source of stimulus:** End user
- **Stimulus:** Requests scoped review with concurrent other users
- **Environment:** Normal load profile not measured
- **Artifact (logical):** Review request interface
- **Expected response:** Return bounded result or explicit processing/timeout state, never falsely imply completed review
- **Response measure:** p50/p95/p99 measured on agreed workload; threshold TBD
- **Method:** Workshop plus bounded synthetic/rehearsal test
- **Source:** NO BA REQUIREMENT — NEW STUDY QUESTION | AD: AD-09 | tests: NONE | blockers: OPEN: Load profile, input sizes, expected interaction mode, CPU/AI spend
- **Status:** NOT EXECUTED | TBD; DO NOT PRESENT AS ACCEPTANCE CRITERION

## QAS-26 — Recovery [ENGINEERING HYPOTHESIS (not BA QR)]
- **Source of stimulus:** Infrastructure disruption
- **Stimulus:** Storage/runtime interruption occurs during versioned review
- **Environment:** After restart and partial commit
- **Artifact (logical):** Review/history boundary
- **Expected response:** Preserve decision/evidence history; signal unknown outcome where evidence incomplete
- **Response measure:** RPO/RTO and reconciliation error rate TBD with business impact baseline
- **Method:** Workshop plus bounded synthetic/rehearsal test
- **Source:** NO BA REQUIREMENT — NEW STUDY QUESTION | AD: AD-03;AD-07 | tests: NONE | blockers: OPEN: Recovery objective, data-loss tolerance, storage model
- **Status:** NOT EXECUTED | TBD; DO NOT PRESENT AS ACCEPTANCE CRITERION

## QAS-27 — Availability [ENGINEERING HYPOTHESIS (not BA QR)]
- **Source of stimulus:** Third-party service
- **Stimulus:** External integration becomes unavailable
- **Environment:** While local authorized review is still possible
- **Artifact (logical):** External-dependency boundary
- **Expected response:** Do not fabricate data; degrade only impacted capability and identify source age
- **Response measure:** Defined feature-availability fraction and error budget TBD
- **Method:** Workshop plus bounded synthetic/rehearsal test
- **Source:** NO BA REQUIREMENT — NEW STUDY QUESTION | AD: AD-07;AD-08 | tests: NONE | blockers: OPEN: External SLA and target availability window
- **Status:** NOT EXECUTED | TBD; DO NOT PRESENT AS ACCEPTANCE CRITERION

## QAS-28 — Capacity [ENGINEERING HYPOTHESIS (not BA QR)]
- **Source of stimulus:** Scale event
- **Stimulus:** Requests or AI tokens surge unexpectedly
- **Environment:** Unknown demand and cost budget
- **Artifact (logical):** Workload/resource management boundary
- **Expected response:** Bound spending/queues and maintain safety decisions under pressure
- **Response measure:** Requests/second, cost/request, queue age and capacity thresholds TBD
- **Method:** Workshop plus bounded synthetic/rehearsal test
- **Source:** NO BA REQUIREMENT — NEW STUDY QUESTION | AD: AD-06;AD-09 | tests: NONE | blockers: OPEN: Traffic distribution, cost budget, concurrency target
- **Status:** NOT EXECUTED | TBD; DO NOT PRESENT AS ACCEPTANCE CRITERION

## QAS-29 — Modifiability [ENGINEERING HYPOTHESIS (not BA QR)]
- **Source of stimulus:** Qualified policy author
- **Stimulus:** Changes applicable country/contract rule
- **Environment:** Controlled change; no retroactive silent effect
- **Artifact (logical):** Policy/rule applicability boundary
- **Expected response:** Explain impacted tests, states, effective scope and safe rollback
- **Response measure:** Change lead time, rule regression and rollback objectives TBD
- **Method:** Workshop plus bounded synthetic/rehearsal test
- **Source:** NO BA REQUIREMENT — NEW STUDY QUESTION | AD: AD-10;AD-03 | tests: NONE | blockers: OPEN: Rule-owner signoff and change frequency
- **Status:** NOT EXECUTED | TBD; DO NOT PRESENT AS ACCEPTANCE CRITERION

## QAS-30 — Security/Operations [ENGINEERING HYPOTHESIS (not BA QR)]
- **Source of stimulus:** Security event
- **Stimulus:** A diagnostic event involves confidential trade inputs
- **Environment:** Instrumented candidate test environment
- **Artifact (logical):** Logging/monitoring boundary
- **Expected response:** Record necessary security metadata without unrestricted content collection
- **Response measure:** Redaction pass tests and retention/access objectives TBD
- **Method:** Workshop plus bounded synthetic/rehearsal test
- **Source:** NO BA REQUIREMENT — NEW STUDY QUESTION | AD: AD-01;AD-05 | tests: NONE | blockers: OPEN: Retention schedule, legitimate purpose, access policy
- **Status:** NOT EXECUTED | TBD; DO NOT PRESENT AS ACCEPTANCE CRITERION
