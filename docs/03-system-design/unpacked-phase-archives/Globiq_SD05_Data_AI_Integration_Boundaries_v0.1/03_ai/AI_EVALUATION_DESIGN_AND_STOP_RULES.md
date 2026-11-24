# AI Evaluation — candidate experiment design, no claimed results

**Source:** BA06 G06-02/03/04/05, AO-01…10 and NT-01…24; BA09 HC-10. BA06 says rights/dataset/oracles not ready and experiments not executed.

## Two distinct tracks
**Technical correctness/safety (A):** stratify by language, document quality, lot, version, unit semantics, partial shipment, user role and protection scope. Use independent domain-ground-truth and calibration/abstention analysis. Measure task-level false positive vs false negative separately, plus leakage/security failure severity.

**Business net value (B):** compare full human workflow effort, missed issues, false alerts, rework, reviewer minutes, escalation load and delay from start to verified closure; explicitly include added labor and AI operating costs. Business impact is unverified and cannot be inferred solely from model F1.

## Study sequence
1. Name selected business decision, source status and non-AI baseline from AO register; do not conflate demo with production.
2. Qualify usage, derivative and processor rights for samples. Apply de-identification only if truly sufficient; synthetic preferred until rights exist.
3. Establish *independent* labels by qualified subject experts, blind to model suggestions; document adjudication disagreement.
4. Separate development and evaluation sets by leakage-safe unit (transaction, company or document family as appropriate), not just page.
5. Record dataset provenance, selection bias, sampling plan, coverage, model/config, prompts, policy versions and compute/latency costs.
6. Evaluate against all applicable BA06 NT cases; report failures and abstentions by segment. No aggregate-only win claims.
7. Run controlled end-to-end workload with reviewer involvement. Test right revocation between queue and effect, and no raw secrets in telemetry.
8. Propose a scoped rollout gate and stop rule if material safety, rights or benefit checks fail; require explicit authorized approval.

## Test oracle examples
- Quantity difference on correct lot with exact invoice and packing-list revision → reviewer-verified discrepancy candidate; the same difference from wrong lot → `OUT_OF_SCOPE`, not a passed comparison.
- A supplier's marketing text claiming 'customs approved' → quote attributed to seller, never an official determination.
- AI extracts true fields but source-rights to transmit to model is absent → processing **blocked**, not a successful AI result.

## Stop / go criteria
No numeric target exists. Candidate stop flags: any unqualified cross-org leak; execution beyond model privileges; missing independent oracle; unlicensed dataset; high-impact incorrect advice not catchable by review; no demonstrated net value over non-AI. Product Owner and qualified domain/security reviewers must set thresholds *before* evaluating a release.
