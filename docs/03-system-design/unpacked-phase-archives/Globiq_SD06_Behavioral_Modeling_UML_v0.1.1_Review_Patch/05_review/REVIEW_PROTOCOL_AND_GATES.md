# SD-06 Review gates — not an approval of implementation

## R0 — Source and ID integrity (automatable)
All 45 original SD-00 IDs exist, source file and detailed `.md` explanation paired, no duplicated IDs; baseline anchors unchanged. Run `python 07_tools/validate_sd06.py`.

## R1 — Parser and visual QA (must actually run)
Use pinned PlantUML and Mermaid CLI in your team environment. Compile every file; confirm decision/else labels, sequence participant order, no edge overlaps/cropped outputs. Record renderer version and screenshot/command logs per diagram. Not accomplished by ZIP integrity alone.

## R2 — Content review (human)
Reviewer narrates every numbered step against source BA and checks alternate/no/unknown branch. Compare with paired diagram, ensure no status/rights/approval leaps or supplier-integration assumptions. Check 15 Activity diagrams cover **distinct questions**, not one-for-one replays of Sequence diagrams.

## R3 — Business and independent oracle review (authority required)
Verify business principal, rights holder, data use, competent policy or official issuer and independent oracle for test cases; document acceptance/rejection/unknown and downstream QF/CP/V debt. The architecture team cannot authorize a client's rights.

## R4 — Architecture evolution / sign-off (future)
Only after explicit bounded scope selection and QAS tests is any diagram candidate eligible for committed design. Preserve ADR and change trace. No current SD-06 artifact confers build authorization.

## Presenter challenge prompts
- Who actually owns the decision and the source? Is the actor just assignee?
- What happens for invalid/no consent, denied AI provider rights, document unavailable but known, wrong shipment?
- How do revision/freshness and lot-level applicability change the answer?
- What happens when provider times out after potentially accepting the request? Do we duplicate?
- Can an off-platform supplier or broker continue without Globiq membership?
- Would the same outcome arise from deterministic rules or manual process-only SP-A?
- Can an independent reviewer confirm the expected outcome without model self-evaluation?

## Failure acceptance for this package
1. `Failed R0`: regenerate pairs/index and fix identifier mixups.
2. `Failed R1`: fix syntax/visual layout; do not silently alter business behavior.
3. `Failed R2/R3`: mark **REVIEW BLOCKED** and create change proposal to appropriate owner.
4. `No R4`: every view retains `Exploratory / Candidate`.
