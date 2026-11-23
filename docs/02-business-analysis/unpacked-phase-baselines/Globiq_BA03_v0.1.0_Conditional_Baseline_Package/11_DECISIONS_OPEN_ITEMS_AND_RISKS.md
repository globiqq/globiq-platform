# BA-03.11 — Approved Analytical Decisions, Open Decisions & Dependencies

## 1. Founder decisions

| ID | Decision | Founder approval | Not approved |
|---|---|---|---|
| BA-03-D01 | L0 Trade Execution + L1 Exception Handling | Approved analytical approach | Scope of build |
| BA-03-D02 | RP-01 first deep-dive reference | Approved analytical approach | Observed AS-IS; MVP feature |
| BA-03-D03 | Bounded Review → Qualified Exception Case two-stage distinction | Approved analytical direction | Mandatory two-record workflow |
| BA-03-D04 | Risk-/coordination-based qualification | Approved principle without thresholds | Automated rules; legal materiality |

The founder also approved **BA-03 integrated review and CONDITIONAL documentation** on 2026-10-22. No third-party business approver, rights holder or real importer supplied validation. Original BA-00/01/02 baselines stay unchanged.

## 2. Open decisions register

| ID | Question | Proposed competent owner | Impacts / gating |
|---|---|---|---|
| BA03-OD-01 | Actual chronology, actors and entry/exit of RP-01 in S-02 | Import Operations + BA Research | Verified AS-IS gate OPEN |
| BA03-OD-02 | Which process variants are frequent and costly? | Pilot process owner + BA | Generalization and prioritization OPEN |
| BA03-OD-03 | Client-specific qualification/materiality criteria and policy owner? | Competent client policy owner + BA-04 | Executable Case Promotion BLOCKED |
| BA03-OD-04 | Approved semantics/transitions for Review/Case/Action/Exchange/Decision? | BA-04 + competent process owner | Detailed workflow BLOCKED |
| BA03-OD-05 | Timeouts, follow-up and escalation ownership including delivery failure? | Process owner + contract/policy authority | Operational SLA/actions BLOCKED |
| BA03-OD-06 | Verified root causes, controllability and actual process cost? | Pilot + BA Research | Causal value claims OPEN |
| BA03-OD-07 | Which TO-BE option A/B/C/D offers superior net value? | Founder/Product + Economic Buyer | TO-BE selection and MVP OPEN |
| BA03-OD-08 | Rights to source documents, cross-org exchange and authorized data availability? | BA-02 owners + Rights/Legal/Security | Live data/disclosure BLOCKED |
| BA03-OD-09 | AI extraction/semantic-check error, false/miss rates and safe agency? | Independent SME + ML/Data/Security | AI auto-action BLOCKED |
| BA03-OD-10 | Does a real economic buyer approve budget and plausible economics? | Actual buyer + Founder/Commercial | Paid viability OPEN |

**Note:** proposed owner ≠ accepted assignment. Blocking applies to the **named consequential action**, not to drafting a conditional research baseline.

## 3. Primary inherited risks and failure signals

- `R-01/R-04/R-24`: unauthorized cross-firm evidence disclosure or derivative leakage.
- `R-02/R-07`: AI or workflow acts beyond valid authority.
- `R-03/R-06/R-21/R-22/R-25`: wrong external/physical/authenticity inference or unavailable partner data.
- `R-08`: non-response, false delivery, stalled external dependency.
- `R-09/R-14`: unproven net economics/Adoption and viability.
- `H-54` exception materiality, `H-64` independent value, `H-65` collaboration added value, `H-22/H-24/H-25` coordination burden remain research hypotheses from Discovery, not proven causes.

## 4. Reopen / version triggers

Revisit D01/D02/D03/D04 in a **new version** if real customers show no meaningful two-stage distinction, cases begin only after confirmed materiality for competent reasons, the model produces overwhelming false promotions, coordinated handling adds negative net burden, or authority constraints make the candidate procedure unlawful/unusable in target context. Preserve dissenting evidence and previous decision; don't backdate approval or rewrite source discovery.
