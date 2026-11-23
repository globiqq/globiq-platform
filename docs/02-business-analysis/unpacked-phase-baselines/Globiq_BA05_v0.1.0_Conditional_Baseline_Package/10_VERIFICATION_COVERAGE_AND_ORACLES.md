# BA-05.10 — Verification, Acceptance and Test-Oracle Coverage

> **Control statement:** Founder-approved conditional ANALYTICAL baseline. All STQ/FR/QR, AC/UP and owner fields are candidates. No customer source/policy grant or field AS-IS validated, and no TO-BE, MVP, architecture, product backlog, technology, numerical targets or consequential automation approved. G-03 remains OPEN.

## Track A: behavioral correctness and safety
| Area | Candidate scenarios | Proposed Test Oracle |
| --- | --- | --- |
| Context/comparability | AC-001…006 | Applicable contract/document-stage expert |
| Bounded review & case | AC-007/008/011/012/013 | Case/Trade process policy owner |
| Authority/disclosure | AC-014/015/016/020/021 | Actual rights holder/delegation owner |
| Exchange/claim | AC-017/018/019/022/031 | Channel/contract/commercial competent owner |
| Commercial disposition/closure | AC-023…029 | Commercial/case competent owner |
| History | AC-009/030 | Qualified reviewer and period-specific evidence |
| Metric correctness | AC-032/033 | Measurement owner and approved cohorts |
| Value measurement | AC-010 (Track B) | Pilot users + buyer; not feature acceptance |

## Quality of expected outcomes
All scenarios preserve Given/When/Then in register. A source-backed reviewer must set expected result for standard, unknown, conflicting, wrong-scope, revoked-grant, denied-right and new-evidence examples **before** testing any candidate solution. A synthetic analyst-written expected outcome is not customer acceptance.

## Traceability verification warning
Register links from scenario→requirements are candidate coverage, not proof of exhaustive branch coverage. Every FR and QR must be checked for at least one supported scenario, and any uncovered requirement flagged in QA. Current direct-coverage gaps: QR-004 (rights-protected evidence use), QR-014 (standalone adoption), QR-024 (rights-aware reports); see `VERIFICATION_GAP_REGISTER.csv`. No tests have been executed.

## Track B: customer need and measured value
| Probe | Field method | Evidence expected |
| --- | --- | --- |
| V-B05-01 | Observed S-02 interviews/case walkthroughs | Falsify RP-01 process and prioritize actual pain |
| V-B05-02 | Alternatives A/B/C/D on comparable cases | Net human work, false alerts, authorization errors, unresolved outcomes |
| V-B05-03 | Independent use vs optional multi-party collaboration | Measure incremental cross-firm benefit and enrollment burdens |
| V-B05-04 | Owner/rule source workshops | Customer domain competence and policy source |
| V-B05-05 | UX comprehension / review burden | Can reviewers interpret uncertainty without extra costly work? |
| V-B05-06 | Buyer and unit economic interviews | Economic sponsor, WTP, variable cost and commercial feasibility |

## Not performed
No AC was executed. No interviews, user tests, technical QA, or company policy verification are claimed in this package. All client-owned oracles remain unapproved and G05-03..05 are not passed.
