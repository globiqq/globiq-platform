# Role-based review — no one needs to read every file

| Role | Read first | Review / deliver to SD06 |
|---|---|---|
| Founder / Product | README; 08_review/OPEN_DECISION_AND_BLOCKERS.csv; ADR-002 | Select scope/priority and accountable business owners; **do not** infer MVP selection |
| Business Analyst | 02_data/DATA_OWNERSHIP_AND_LIFECYCLE.md; 07_traceability/HC_12_TO_SD05_MAP.csv | Confirm business meanings, competent approvers, states, lot/revision/official claims; reopen BA mismatches |
| Backend Engineer | 04_integrations/IC_26_INTERACTION_BOUNDARY_REGISTER.csv; failure matrix; schemas | Challenge ports/contracts, local atomicity, idempotency and external unknown; no final API yet |
| AI Engineer (1) — Document | AO_10 crosswalk; Evaluation plan; data Passport | Examine OCR/classification baseline, source grounding, doc/lot versioning; no external data without rights |
| AI Engineer (2) — Agent / Tool Safety | AI threat seams; `SD05-AI-SQ-01` | Define permitted tool surfaces with default no effect; injection/overreach regression test cases |
| AI Engineer (3) — Eval / Retrieval | AO_10; Data rights; oracle plan | Stratify benchmarks, independent labels, cross-org isolation, non-AI comparisons |
| Data Analyst | DS/IR crosswalk; DQ source & 52 IR map; evaluation | Source fitness and provenance; quantify baseline gaps and sampling bias |
| Full-stack / UI-UX | Status distinctions and data rights, flow diagrams | Separate uncertain/blocked/claimed statuses; show source/time and approval role without 'verified' blanket badge |
| QA / Testing | `NT_24_NEGATIVE_CASE_CROSSWALK.csv`; `FITNESS_TEST_CANDIDATES.csv` | Convert all to executable tests after approved policies; negative-path first |
| DevOps / Security (can be separate reviews) | `OBSERVABILITY...md`; `FAILURE...md`; threat seams | Logging minimization, secrets, queue candidates, incident recovery, trace privacy; no vendor authorization |

## Team synchronization contract
Every handoff includes `source_version`, `scenario_id`, `rights_state`, `decision_authority`, `unknown_behavior`, `interface_status`, and `owner`. An engineer can propose a better option but must open an ADR/change request if it modifies authority, data rights, known status or RJ01/RJ02 independence.
