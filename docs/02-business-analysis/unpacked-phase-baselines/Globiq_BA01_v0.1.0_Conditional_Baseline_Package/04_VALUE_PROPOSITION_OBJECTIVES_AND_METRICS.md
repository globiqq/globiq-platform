# BA-01.4 — Value Proposition, Objectives, Measurement & Economics

## 1. Accepted candidate proposition v0.3

**Headline:** **Globiq — Turn Trade Exceptions into Informed, Authorized Action.**

> Globiq is an AI-assisted trade intelligence and coordination platform designed to help businesses managing international trade transactions understand material exceptions in context, connect relevant evidence, clarify decision ownership, and coordinate authorized next actions. Its intended value is to reduce avoidable investigation, follow-up, and rework while improving decision transparency, accountability, and evidence traceability.

**Interpretation qualifier:** materiality is determined within approved context, evidence and authority boundaries; customer results and net savings have **not** been demonstrated. AI is a contingent means of assistance, not the reason the customer must purchase.

## 2. Audience-specific candidate propositions

**Operational user:** *Understand what needs attention, why it matters, who can act, and what evidence supports the next step — without unnecessary investigation and repeated follow-up.*

**Economic buyer:** *Reduce the net operational cost of handling material trade exceptions while improving accountability, evidence quality, and control over authorized business actions.*

**Logical difference:** User convenience/adoption and economic willingness to pay must be separately validated. Less time on a workflow ≠ attributable cash savings. Neither proposition implies faster customs release, carrier performance, trade financing, or guaranteed goods quality.

## 3. Primary and supporting Business Objectives (candidate BO IDs)

| ID | Objective (direction, not proven result) | Measurement and validity |
|---|---|---|
| BO-01 | Reduce total human effort per material exception | Net labor incl. setup, upload, verification, correction and support burden |
| BO-02 | Reduce controllable time to an authorized next action | Split action-readiness time from third-party waiting; include authority sufficiency |
| BO-03 | Improve evidence sufficiency, provenance and interpretability | Expert/owner reviewed decision support; never equate upload to verification |
| BO-04 | Reduce avoidable rework from material discrepancies | Rework causally linked to preventable misunderstandings, against baseline |
| BO-05 | Improve accountability and status truthfulness | Accurate owner, allowed action, unresolved/blocked visibility; no false 'resolved' |
| BO-06 | Demonstrate positive customer net value and feasible cost-to-serve | Real price/buyer commitment, variable costs, adoption and alternative cost |

**Status:** Founder-approved as candidate analytical direction, not authorized numeric business targets.

## 4. Metric dictionary (prospective; no fabricated targets)

| Metric ID | Working definition | Baseline and stratification | Guardrail / failure |
|---|---|---|---|
| K-01 Net Human Effort / Material Exception | Sum of recorded human active time to investigate, enter, confirm, approve, coordinate and verify an eligible case; compare with current process and account for onboarding allocation | Per comparable case type/complexity/team; denominator is *adjudicated material cases* | Do not omit false-alert handling, training, retries, duplicated entry |
| K-02 Time to Authorized Next Action | Elapsed `issue noticed → next appropriate action identified, authorized and action initiated where within control`; keep a separate 'identified only' timestamp | By event/source, availability, authority route and dependency | Faster unauthorized or unsupported action is failure |
| K-03 Time to Confirmed Resolution | Elapsed `issue recognized → evidence-supported commercial disposition recognized by proper authority`; not the same as task completion | By resolved eligible case; report open/censored cases, not just resolved successes | No unresolved-case exclusion that artificially improves metric |
| K-04 Material Miss Rate | Eligible material issues overlooked, divided by expert-adjudicated eligible material issues in known reference set | Separate document/physical/external cases, source quality | High miss may make feature unsuitable regardless of speed |
| K-05 False Alert Burden | Human minutes and/or cases spent reviewing alerts adjudicated nonmaterial/incorrect | Expert labels and case complexity | Do not substitute precision only for labor/attention cost |
| K-06 Evidence Sufficiency for Decision | Proportion of sampled consequential decisions with right contextual and provenance evidence and accepted authorization | Reviewer/policy-owner rubric chosen beforehand | 'Document present' not sufficient |
| K-07 Avoidable Rework | Time/steps repeated due to preventable input, process, version or handoff error | Compare representative cases and classify controllable causes | No causal claim without attribution support |
| K-08 Data Entry / Adoption Burden | Additional active time per case and onboarding/training per firm, incl. external-party effort if demanded | Independent and collaborative conditions separately | Positive standalone value not assumed |
| K-09 Customer Net Value | Credibly attributed benefits − incremental labor/training/license/integration and service burden | Economic buyer valuation, repeat volume, alternative cost | Qualitative savings alone do not certify paid viability |
| K-10 Globiq Contribution per Customer | Collected revenue − attributable variable compute/storage/licensing/support/human-review costs | Measured usage and pricing scenarios (BM-01/02); exclude double counting | Contribution != profit: CAC/fixed costs also matter |

**Measurement rule:** collect event definitions, sampling boundaries, missing cases and time provenance before choosing thresholds. If numeric benchmarks unavailable: `TBD — named owner and experiment`.

## 5. Example illustrative value logic (no invented money)

`Customer credible benefit` = eligible hours actually saved × defensible labor value + credibly attributable prevented rework/cost + other evidenced benefits.  
`Customer incremental burden` = setup + integration + user data entry + human review + retraining + subscription/usage + workflow disruption.  
`Customer net value` = Benefit − Burden.

`Globiq unit contribution` = actual receipts − OCR/AI/document calls − storage/infra variable cost − paid data/licenses allocated − support/human-review/transaction expenses. Acquisition/fixed/compliance costs additionally affect viability.

**Important:** Avoid combining elapsed calendar days and active labor minutes into one savings figure; external customs/carrier time is frequently outside the customer's control. Stage effects may be non-causal.

## 6. Anti-claims / guardrails

No claim of lower demurrage, customs clearance, cargo preservation, fraud elimination, guaranteed supplier reliability, global regulatory compliance, 'verified' authenticity, model accuracy, savings percentage, adoption rates or product-market fit without relevant independent evidence.

## 7. Value validation design

Compare matched cases using (A) customer current process, (B) simple focused document/issue tool or manual improvement, (C) context + evidence + coordination approach. Collect net labor, misses, false alerts, correctness/authority, external waiting, time to action and confirmed outcome. Test independent company use before requiring supplier/forwarder membership. Run V-01/V-03/V-05/V-06/V-07/V-08; conditions, privacy, representative set, and stop criteria are detailed in `10_VALIDATION_PLAN_RISKS_AND_GATES.md`.
