# 04 — Multidimensional Ownership and Authority

**Do not collapse** business authority, human decision authority, internal record ownership, software code ownership, and transport ownership.

| Concern | Human/business authority | Internal authoritative state owner | Source of data | Implementation / operations owner | Not implied |
|---|---|---|---|---|---|
| Identity and membership | Authorized organization administrator; secure recovery humans | BE-M01 | Authenticated identities + qualified membership evidence | Founder/Backend | AdminGrant is not Reviewer |
| Data-rights permission | Original issuer/right holder/qualified client or policy authority | BE-M02 records qualified decision | Claim + evidence + purpose/recipient | Founder/Backend, security/privacy review | Backend cannot grant third-party legal rights |
| Private case | Authorized operational actor | BE-M03 | Case input/claims | Founder/Backend | Case existence is not a transaction |
| Document source and version | Uploader acts; external issuer still governs authenticity | BE-M04 | Protected original and evidence refs | Founder/Backend | Upload does not certify contents or right to re-use |
| AI field candidate | AI/Data algorithm/evaluation owner Ragab | BE-M05 stores accepted candidate state | External AI/Data proposals | Founder Backend accepts; Ragab AI/Data produces | Candidate != reviewed truth |
| Field correction/review | Authorized independent Reviewer | BE-M06 | Candidates + human evidence | Founder/Backend | Reviewer privilege alone doesn't bypass maker check |
| Version scope linking | Authorized independent Link Confirmer | BE-M07 | Exact 2 version refs + scoped link evidence | Founder/Backend | Shared PO does not prove comparable scope |
| Comparison rule | Qualified trade domain/rule authority — OPEN | BE-M08 rule registry+run | Reviewed scoped inputs | Founder/Backend | MATCHED is not trade compliance |
| Finding disposition | Qualified human role/policy — **OPEN** | BE-M09 | Immutable run and human reason | Founder/Backend | Closed != matched/physically resolved |
| Provenance hold/reliance | Independent Reviewer / deterministic system guard (guard model recommended) | BE-M10 | Evidence amendment and dependency graph | Founder/Backend | Hold != historical outcome invalidation |
| Synthetic dataset | Ragab/AI Data and source data rights owner | EXT-AI-DATA | Qualified country/product tradeflow dataset | Ragab/AI/Data | Dataset != real supplier registry |
| Published synthetic catalog | Authorized release policy and rights qualification | BE-M11 | Validated versioned synthetic artifact | Founder/Backend | Synthetic offer != actual trade offer |
| Audit decision record | Domain action's authorized human or policy guard | BE-M12 | Minimal decision references and outcomes | Founder/Backend + Samar operations | Audit is not business authority |
| FE presentation | No business-policy authority | No protected backend state | Backend-projected response | Mostafa | Hidden UI field != secure redaction |
| Test evidence | Qualified engineering acceptance/release authority | QA reports, not business state | Executed fixtures and results | Aya | Test plan != passing test |
| Deployment/secrets/ops | Named release/ops approver per policy | Infrastructure state, not ReviewEvent | Runtime telemetry | Samar | DevOps cannot override business decision |

## Owner vocabulary from the Backend Skill
- Responsibility owner: accountable for behavior. Policy owner: competent person determining allowed behavior. Decision actor: specific authorized individual. State/data owner: canonical stored truth. Interaction owner: responsible for contract. These are independent coordinates.
- A single founder-led Backend workstream may implement many modules, but AI/Data changes, FE contracts, QA and operations require cross-role review for changes to interfaces and claims.
- Real customer source/derivative rights and residency/retention are unqualified; do not use synthetic design to imply consent.

## Accountability during code review
Founder/Backend: integration owner and protected state/policy seams. Ragab: extraction/tradeflow producer and evaluation oracle design. Mostafa: UI contract consumer and accessible error states. Aya: independent QA run evidence. Samar: deployability, CI, secrets, rollback and operational observability. Founder alone cannot manufacture legal rights or two independent recovery people.
