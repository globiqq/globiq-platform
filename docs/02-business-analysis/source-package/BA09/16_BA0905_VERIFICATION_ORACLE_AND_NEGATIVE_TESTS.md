# BA09-05 — Verification, Oracle and Negative-path Handoff
> **CONTROLLED CONDITIONAL BA-09.** User delegated continuation, final document compilation and release after QA on 2026-10-25. BA-09-D01…D07 are **analytical methods adopted under delegation**, NOT individually founder-voted decisions. BA-01…08 original conditional baselines are UNCHANGED. No customer-validated AS-IS, chosen A/B/C/D, approved TO-BE/MVP, rights, source access, test execution, signed oracles, AI model or architecture/build authorization. All source-stage open decisions, V-01…10, BA07 F-01, BA08 QF-01…11 and CP-01…04 retain their status.

## Test inventory and meaning
BA05 AC 33 (32 Track A behavior/safety; one Track B need/value). UP 34 unknown/conflict paths are pathway inventory, not executed tests. BA06 NT 24 candidate negative tests. BA07 FT 12 candidate falsification experiments. BA08 verification candidates 7, Oracle Contract BA08-OSC-01 and 33 drafted Oracle rows. These are NOT evidence of execution.

## Known direct coverage
Direct FR 28/28 and QR 21/24 overall; Track A direct FR 26/28 and QR 19/24. STQ 0 direct AC by design may use walkthrough and indirect coverage, not necessarily 28 defects. QR-004/014/024 direct AC gap remains. Track B-only FR-008/FR-018/QR-007/QR-016 need contextual Track A or measurement integrity criteria, not mechanical extra software features.

## Oracle-layer independence
S1 Documentation Review; S2 Domain/Business Oracle; S3 Data Rights/Evaluation Use; S4 Test/Evaluation Results; S5 Scope/Build Decision. Roles are proposals; no named client approved, no evidence rights validated. Wrong-purpose authorization or inapplicable jurisdiction invalidates a test even if steps appear successful.

## Challenging failure cases
- Rights-known-but-inaccessible vs absent document: QR-004, UP-006.
- Derived AI report disclosures and multi-source restrictions: QR-024, UP-021.
- Supplier refuses portal but legitimate standalone review persists: QR-014 and C+ value.
- Prompt-injected documents and unauthorized AI tool requests: NT-07/08/19.
- Model-generated Ground Truth leakage/self-judging: NT-13/14.
- Human rubber stamp without independent authority: NT-17.
- Positive allowed actions as well as prohibited/unknown; Oracle competence.
- Commercial correction, external effect, closure and KPI censored cases.

## Acceptance design gate
A usable test requires scoped claims/context/time/source, trace and rights, independent competent expected outcome, positive/negative/unknown behavior, then execution logs and actual adjudicated result. BA09 documentation release confers none of those facts automatically.
