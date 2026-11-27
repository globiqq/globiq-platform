# Final package index & source precedence

The **three original planning source trees are preserved byte-for-byte** in folders `01_Strategy`, `02_Work_Breakdown`, `03_Agents_Team_Quality`. All final Stage12.4 additions are in `04_Final_Handoff` or `00_GOVERNANCE` and are separately authored synthesis, not edits to earlier stages.

| Authoritative subject | Source in this package | Stage12.4 navigation |
|---|---|---|
| Scope and delivery strategy | `01_Strategy/01_IMPLEMENTATION_STRATEGY.md` | `04_Final_Handoff/02_MASTER_EXECUTION_PLAN.md` |
| Work Packages, IDs, source authority | `02_Work_Breakdown/registers/WORK_PACKAGE_MASTER.csv` | `04_Final_Handoff/task_packets/` + `policy_gates/` |
| Dependencies | `02_Work_Breakdown/registers/DEPENDENCY_EDGES.csv` | `04_Final_Handoff/registers/EXECUTION_ORDER.csv` |
| Trace of Ops/Invariants/Modules/Seams/ADRs/Tests | `02_Work_Breakdown/registers/*TO_WORK_PACKAGE.csv` | `04_Final_Handoff/07_VERIFICATION_EVIDENCE_AND_RELEASE.md` |
| Agent permissions and roles | `03_Agents_Team_Quality/03_CLAUDE_CODE_AGENT_OPERATING_POLICY.md` | `04_Final_Handoff/06_AGENT_IMPLEMENTATION_HANDBOOK.md` |
| Team accountability and independent human review | `03_Agents_Team_Quality/02_TEAM_RACI_AND_REVIEW_AUTHORITY.md` | `04_Final_Handoff/08_TEAM_HANDOFF_AND_ESCALATION.md` |
| Task Quality Gates and future scenarios | `03_Agents_Team_Quality/registers/QUALITY_GATE_REGISTER.csv` | `04_Final_Handoff/07_VERIFICATION_EVIDENCE_AND_RELEASE.md` |
| Founder acceptance | Stage12.4 synthesis | `FOUNDER_APPROVAL_RECORD.md` |

**Conflict rule:** If a synthesized final card disagrees with its preserved source register, treat the register as source and open an exception, **do not silently rewrite source**. For domain/authorization authority, compare the item against the separately delivered Architecture package, D1 founder-accepted policies, and the relevant conditional ADR status. D1.31 mechanics remain recommended, not accepted.
