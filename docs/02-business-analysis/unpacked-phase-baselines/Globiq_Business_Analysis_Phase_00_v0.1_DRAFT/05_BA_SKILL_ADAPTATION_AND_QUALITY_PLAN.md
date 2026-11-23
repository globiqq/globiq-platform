# BA-00.5 — Business Analysis Skill Integration and Quality Plan

**Input:** user-supplied `Business-Analysis-Skill.md` v1.0.0 (fully read).  
**Decision:** Integrate useful methods into the previously agreed Globiq BA-00…09 roadmap. No wholesale replacement or blind template compliance.

## 1. What the skill strengthens

| Skill idea | Application in Globiq | Why necessary |
|---|---|---|
| BACCM: Need, Change, Solution, Stakeholder, Value, Context | Every major opportunity gets a need/value/owner/context/alternatives chain | Two-sided trade platform risks feature-led thinking |
| Adaptive, non-linear BA | Keep phase nomenclature for documentation, work by dependencies and risk | Interviews delayed; independent desk analysis possible |
| Evidence vs requirement lifecycle status | Two separate labels (`Reported` / `Hypothesis` vs `Draft` / `Approved`) | Prevent founder aspiration or community post becoming regulation |
| Analysis of actual current state vs future state | AS-IS = supported cases + reported practices + gaps; TO-BE = proposals | A trade scenario is not a verified customer process |
| Actor vs authority vs policy owner vs issuer | Explicit authority and data rights record, not one generic RACI cell | Multi-firm confidentiality, approvals and inspection provenance |
| Need before feature and solution alternatives | Compare training/process change/existing tool/rules/AI for each business job | Fewer novel features can sometimes create greater value |
| Requirements quality vs value vs elicitation confirmation | Separate Verify / Validate / Confirm records | Well-worded requirements may still solve wrong need |
| Many-to-many traceability with anti-orphan checks | `E/INT/SRC → Finding → Need → BR/StR → Rule/FR/NFR → Test`; many-to-many links | Helps future changes, source correction and QA |
| Risk-proportionate model inventory | BPMN/decision table/state machine only where it changes understanding | Reduce ceremony, preserve detail in high-risk trade rules |
| Quality scenarios for NFR | Context, stimulus, response, threshold/owner `TBD` | Avoid inventing 99.9% uptime or guessed latency |
| Conditional/incremental baselines | Version and sign off a coherent subset, state unapproved areas | BA can advance before market/AI results exist |
| Downstream non-invention list | Specific instructions to Architecture/QA on unapproved rules/permissions | No silent legal or policy invention in design |

## 2. No methodological overreach

- The skill is a **workflow lens**, not customer evidence, legal policy, a global compulsory standard or an implementation prescription.
- Some BA-00 artifacts are intentionally separated because the initiative has many cross-company roles and high-impact information rights; fewer files are preferable if later consolidation improves maintainability.
- No arbitrary requirement counts, mandatory number of process diagrams, numeric NFR thresholds, hard-coded 10-phase waterfall or fake interview outcome.
- No standard or source is used to override DQ-004…DQ-012 founder business direction.

## 3. QA review protocol per work package

| Dimension | Reviewer asks | Flag as failed if |
|---|---|---|
| Evidence & provenance | Does each material factual statement have specific source, date, scope and limitations? | Story/one post treated as widespread customer proof |
| Business meaning | Need/impact/goal distinguishable from UI or tech proposal? | Dashboard or agent assumed before cause is clear |
| Rights & accountability | Actor/issuer/uploader/approver/data owner distinct? | User can approve/share outside authority |
| Process & exception coverage | Missing/incomplete/timeout/withdrawal/cancel/revision/dispute modeled where relevant? | Happy-path-only model influences requirements |
| Rule jurisdiction | Does rule have authority, scope, effective date, conflicts and exception path? | One global rule invented for all trade |
| Evidence state integrity | Document check, original authenticity, external acceptance and goods condition distinct? | Generic `Verified` conflates incompatible claims |
| Quality & AI | Correctness, false positives/negatives, cost and human-in-loop defined? | AI completeness/accuracy promised without executed test |
| Requirement precision | Atomic, unambiguous, feasible or conditional, verifiable and source-linked? | No discernible acceptance outcome or owner |
| Financial/business viability | Net value and alternative baseline with data plan? | No actual WTP but subscription marked viable |
| Change propagation | Links and downstream consumers can be identified on change? | Contradiction silently edits source material |

## 4. Three complementary review modes

1. **Analyst verification** — syntactic/semantic quality, process consistency, source labels, orphans, version links, conflict checks.
2. **Stakeholder/domain validation** — actual business need, contextual exceptions, authority, cost and policy/market fit; reviewer feedback and dissent preserved.
3. **Scenario/feasibility validation** — controlled acceptance examples, dangerous negative tests, expert ground truth, rights/technical prerequisites, measured results; distinguish simulation from field performance.

## 5. Artifact promotion / approval chain

`Proposed analysis element → Analyst consistency review → Source + rule + actor reconciliation → Relevant domain/policy owner review → Founder scope decision where needed → Explicit Approved/Conditional/Blocked status → Downstream handoff with tests & dependencies`.

Never change state just because a draft is polished. An `Approved for Conditional Baseline` item may still have field-validation conditions. `Approved for Build` also requires known critical dependencies to be resolved or consciously accepted by appropriate authorities.

## 6. Review checkpoints beyond templates

- DQ-012 and any subsequent DQ are read **as written**; avoid compressing nuance into a green checkmark.
- S-01…05 are research segmentation, not a selected go-to-market segmentation.
- P-01…04 and O-01…06 remain business frames; they are not a promised feature inventory.
- Never require all counterparties to be registered for RJ-02 at the start without approved value evidence.
- External APIs and official portals can report or acknowledge specific steps only if data rights, signatures, delivery semantics and timestamps are understood.
- Reject apparently useful automation when new data-entry effort, noisy alerts or unreliable sources create worse net customer outcomes.

## 7. Phase-00 documentation review status

**Self-review achieved:** Working index, baseline caveats, BA charter, ten linked candidate BA questions, decision/validation queue, owner roles and QA rule set exist in the package.  
**Still pending:** founder decision DQ-013, founder charter review, formal role assignment, external technical/legal specialist examination, customer observation and all FE/V tests.

**Recommendation:** Start BA-01 Need/Outcome and Business Context analysis *conditionally now*. Keep high-risk data rights, inspection authenticity, external authority and unilateral agent permissions as explicitly unapproved domains until reviewed.
