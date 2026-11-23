# BA-00.2 — Business Analysis Charter, Workstreams & Governance

**Project:** Globiq — AI-Powered Global Trade Intelligence & Coordination Platform  
**Charter status:** **Proposed for founder review**; this is a BA process artifact, not a signed product scope, contractual statement or implementation directive.  
**Source lineage:** Discovery DQ-004…DQ-012; RJ-01/02; P-01…P-04; O-01…O-06; BR-P-01…10; `Business-Analysis-Skill.md` v1.0.0.

## 1. Mission and decision to enable

Develop a traceable business definition that distinguishes **actual trading needs and authority** from candidate solution ideas. Define business actors, boundaries, processes, decisions, evidence, quality, data requirements and acceptance logic enough to enable **responsible System Definition and candidate solution design**, while preventing untested assumptions from becoming production commitments.

The decision to support is **what Globiq should do, for whom, under which commercial/operational conditions, with what provable value, evidence, responsibilities and limitations**. This analysis must also support a subsequent founder-led first-scope/MVP decision; it must not silently take that decision now.

### Business outcomes sought (measurement hypotheses, not confirmed gains)

- More useful, comparable and appropriately qualified trade partner / offer options.
- Less net rework in authorized trade-document preparation/reconciliation.
- Clearer ownership, status, exception escalation and cross-organization handoffs.
- Better separation of documentation outcomes and real-world delivery/inspection evidence.
- Faster *reliable* business decisions at acceptable total human, software, legal and commercial cost.

**Measurement approach:** define present process baseline, total user effort, false/missed errors, decision quality, rework/elapsed time, adoption and cost to serve. Target values remain **TBD** until justified and authorized. Negative results will be recorded.

## 2. Problem and opportunity boundaries

| Track | Journey | Candidate needs to analyze (not approved feature scope) | High-impact uncertainty |
|---|---|---|---|
| Track A — Trade Discovery & Trust | RJ-01: new relationship | Buyer/supplier search, eligibility and trust claims; RFQs, options, structured comparisons and human selection | Reliable/current supplier data; buyer/vendor cooperation; relative value vs existing market channels |
| Track B — Trade Execution & Assurance | RJ-02: existing relationship | Authorized deal context, stage-specific evidence, document checking, appropriate physical attestations, task/exception coordination and closeout | Workflow accuracy vs added effort; roles/rights; document/evidence feasibility; net paid value |
| Cross-cutting | Both | Identity and authorities, evidence provenance, permissions, conditional regulation, AI security, data rights, decision and audit | Cross-company data access, legal/local variations, safe AI actions and sustainable cost |

**Approved strategic boundary from DQ-005:** information, decision-support and coordination. Do not assume Globiq becomes merchant of record, freight operator, customs filer, bank, insurer, quality guarantor, indemnifier, or legal arbiter. Explore integration/managed-service options only as separately governed hypotheses if supported later.

**International-first** describes investigation posture, not simultaneously supported global countries, languages, rules, live freight or tariffs. Geography, commodity, first segment and pilot lane are open decisions.

**Out of scope as commitments during BA-00:** definitive software architecture, programming language, database, number of AI agents, provider selection, technical API contracts, production SLA, regulatory interpretation for all countries, financing/escrow/guarantees, unconditional inspector requirement, first MVP/revenue model, autonomous legally/financially consequential agent actions.

## 3. Stakeholder and authority hypothesis (names/decision rights require confirmation)

| Function | Expected BA contribution | What they may decide, subject to actual organizational authority |
|---|---|---|
| Founder / Product Owner | Value, product direction, target segment and scope tradeoffs | Product-level scope, risk posture and budget; **not** external legal/customs decisions |
| Business Analyst | Elicit, distinguish evidence, model processes/rules, trace requirements, identify conflicts | Recommendation only; cannot self-approve customer business policy |
| Import procurement / exporter sales | RJ-01 sourcing, prices, RFQ and decision practices | Their organization's commercial choices if delegated |
| Import/export operations & supply-chain | RJ-02 work, versions, responsibilities, receipt/discrepancy | Their organization's operating approvals within authority |
| Forwarder / broker / carrier | Shipping and customs handoffs; milestones; external status sources | Own service execution; platform does not control third-party governments |
| Inspectors / independent issuers | Physical verification scope, report identity and verification pathways | Attest only to scope actually inspected; issuer ≠ uploader |
| Trade/commercial legal / bank SMEs | Jurisdiction, contracts, Incoterms, regulated document/LC boundaries | Specialist interpretation/review when engaged; not presumed participating |
| Security & privacy / data owners | Rights, tenant separation, consent, retention and access | Security/privacy policy approvals within organizational authority |
| Engineering / AI / QA | Feasibility estimates, quality measurements, acceptance and risk of implementation | Architecture and tests after business decisions; cannot invent business policy |

**Important:** actual individuals and formal approval delegates are **TBD**. A person who uploads/reviews a document is not necessarily the approval authority, issuer, beneficiary, or owner of rights.

## 4. BA operating model — flexible work packages

We retain the agreed BA-00…BA-09 map as a **coordination convention**, not a fixed waterfall. Work packages can run iteratively or in parallel where upstream business meaning is sufficiently clear.

| WP | Analytical objective | Decision / output | Readiness condition |
|---|---|---|---|
| BA-00 Baseline & governance | Accept source limits; plan analysis and provenance controls | Charter, source audit, first traceability/decision queue | No source/authority confusion for next work |
| BA-01 Need, business context, options | Business objectives, value chains, economic buyer, alternatives | Need/outcome map, capability/value hypothesis, objective metrics | Candidate values distinguishable from verified gains |
| BA-02 Actors, authority & operating models | User vs buyer vs approver vs data/issuer roles | Actor/authority map, RACI candidates, permission questions | No implicit platform-user or decision ownership assumptions |
| BA-03 AS-IS and future business process | Reconstruct available current practices; propose RJ paths and branches | Context maps, current-state evidence flags, TO-BE candidates | Material handoffs/exceptions enumerated |
| BA-04 Rules, decisions & business information | Conditional rules, deal/lot/evidence semantics and state separation | Rule/decision catalog, domain glossary, conceptual information model | No fabricated legal thresholds or universal document list |
| BA-05 Requirements | Transform justified needs into structured BR/StR/FR/NFR/transition | Requirements register, use cases, quality scenarios, acceptance criteria | Atomic, source-linked, verifiable and status-controlled |
| BA-06 Data/AI/integration | Data rights and freshness, source-of-truth, AI limits, failure modes | Data/AI/quality and dependency requirements | Unavailable source/unsafe AI action explicitly blocked |
| BA-07 Options/value/scope | Prioritize by benefit, confidence, reversibility and dependencies | Alternatives, cost-to-serve hypotheses, candidate first-scope packages | No automated numeric priority masquerading as owner choice |
| BA-08 Quality verification & validation | Check models/requirements and targeted stakeholder/SME reviews | Conflict, exception and orphan checks; test-plan links | Relevant reviewers understand unknowns and quality |
| BA-09 Baseline & handoff | Version, approve justified subset, transfer open constraints | Conditional BA baseline and design handoff, change control | Recipient knows what must *not* be inferred |

## 5. Evidence, requirement and authority policy

### Epistemic labels (evidence truth status)
- `Documented (scoped)`, `Reported`, `Observed`, `Corroborated`, `Interpretation`, `Hypothesis`, `Unknown`, `Conflicted`.
- `Validated` only with method, result, context and reviewer. Synthetic scenarios can validate **logical consistency of a proposed workflow**, not customer demand.

### Lifecycle labels (governance, separate from epistemic status)
- `Candidate` → `Draft` → `Under Review` → `Approved for Conditional Baseline` → `Approved for Build` or `Blocked / Rejected / Superseded`.
- A product principle can be *founder-approved* while the operational implementation requirement remains *candidate*.

### Essential fields for consequential requirements
`ID; revision; statement; category; source + pinpoint / evidence class; need/outcome; applicable journey/segment/lane; roles and decision authority; business rule; constraints; assumptions; dependencies; exception paths; acceptance/verification scenarios; owner; priority rationale; epistemic status; lifecycle status; decision link; changed-at/by; test link`.

### Rule precedence policy
Do **not** prescribe universal conflict precedence now. Document applicable jurisdiction, contract, commodity, stage, version/effective date, authority, source and conflict. If precedence is missing, mark **Owner Decision Required**, and prohibit a workflow from resolving the legal/business meaning automatically.

### Security/AI business invariants (source directions to refine)
- No cross-company access without proper authority; tenant isolation, recipient eligibility and withdrawal semantics need explicit decisions.
- No autonomous signing, commercial acceptance, external filing or bank/customs attestation without separately approved legal/policy basis; default to not authorized.
- Results must disclose scope, source, missing data, version and uncertainty; no blanket `Verified` or liability conclusion.
- No sensitive pilot data use without authorized source-rights, suitable security and data-handling controls.

## 6. Verification, validation and confirmation are distinct

- **Verify:** Does a requirement/model have clear, noncontradictory, complete, testable formulation?
- **Validate:** Is this the needed business outcome in the actual customer/context, with an acceptable cost/risk trade-off?
- **Confirm elicitation:** Does the artifact accurately reflect a participant's actual report/document/decision?

Each can fail independently. Record reviewers, method, results, disagreements and follow-up. No field contact is invented to bypass a gate.

## 7. Change control & escalation

`New evidence / legal change / business proposal → source & claim record → affected H/R/DQ/O/RJ/BR-P → impact analysis (need/process/rule/permission/data/quality/test/scope) → authorized decision → revision + supersession → notify downstream consumers`.

Lightweight editorial correction can be reviewed by the document owner. A changed approval authority, data-rights scope, requirement forcing legal liability, selected launch market, changed business model, or AI autonomy requires explicit approval and appropriate expert review.

## 8. BA-00 exit criteria (conditional)

- [x] Accessible core Discovery package and new skill inspected; working baseline named.
- [x] Known DQ-012 scope, DQ-013 status and unvalidated assumptions distinguished.
- [x] RJ-01 and RJ-02 preserved as separate entries; neither is declared MVP.
- [x] Known risks, provenance and pending tests have an initial owner **role** and validation path.
- [x] Initial traceability seed and decision backlog prepared.
- [ ] Founder confirms proposed charter and any modifications.
- [ ] Founder disposition of DQ-013 recorded **if formal baseline acceptance is intended now**.
- [ ] Role/accountability owners confirmed when concrete individuals are available.

**Provisional conclusion:** BA-01 analytical work can start in parallel with founder charter review under DQ-012; do not publish an `Approved` BA baseline before approval.
