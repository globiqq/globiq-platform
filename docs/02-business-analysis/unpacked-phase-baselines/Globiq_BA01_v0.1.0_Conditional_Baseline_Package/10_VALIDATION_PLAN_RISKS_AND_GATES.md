# BA-01.10 — Falsification, Validation Plan, Risks & Readiness Gates

## 1. Validation principle

This baseline is an **analytical agreement** and explicitly **not evidence of customer demand or measured efficacy**. All field work and technical experiments V-01...V-10 from the Discovery backlog remain unexecuted unless separately and independently evidenced. The descriptions below specify how to test and how findings could reverse our decisions. No 'achieved' metrics or customer statements are asserted.

## 2. Decision-critical validation work (prioritization, not completed tasks)

| Plan ID / inherited V | Hypothesis and method | Evidence required | Falsification / redirect | Accountable decision authority |
|---|---|---|---|---|
| VP-01 / V-01 | S-02 has meaningful recurring work; interview actual importer roles, recent cases and relevant providers (Discovery suggests 5–10 diverse initial interviews, to adapt) | Redacted chronology; user vs economic buyer vs approver; work time, causes, status, current alternative | Rare/non-material exceptions; no controllable coordination pain; role assumption false | Founder/research lead with target firm |
| VP-02 / V-03 | Document analysis can support materiality without intolerable misses/false alerts | Expert-adjudicated, representative consented samples with revisions, units and conditions; fixed rubric before test | Material miss/false-review burden exceeds stakeholder-approved error budget | Domain SME + AI/QA/Privacy |
| VP-03 / V-04 | Evidence/inspection records can be scoped and verified lawfully | Issuer proof, rights/permissions, scope/lot/date and turnaround for sample cases | Authenticity/coverage unavailable or data sharing unlawful | Inspection source + legal/data owner |
| VP-04 / V-05 | A firm gets positive net benefit without partner accounts | Same type cases current workflow vs solo use; count uploads, review, training and follow-up | Negative or negligible net value; revisits independent-first strategy | Importer owner + Founder |
| VP-05 / V-06 | Permissioned collaboration has incremental value | Same scenario solo vs authorized partner, effort, error, delay and consent failure handling | Additional onboarding, security or waiting dominates | Both data owners + Founder |
| VP-06 / V-07 | Economic buyer truly controls budget and will pay | Last comparable purchase, funded proof-of-concept, signed authorized LOI or paid pilot, not only enthusiasm | No budget owner, no commitment, buyer not importer | Founder/commercial + buyer |
| VP-07 / V-08 | Unit economics are plausible | Measured inference, human review, support, storage, licensing and billing unit consumption | Marginal case/firm cost exceeds realizable receipts | Founder/finance + technical ops |
| VP-08 / V-09 | AI/data access can operate safely vs simpler alternatives | Adversarial and privacy permission tests, tenant isolation, action-denial, audit, rule-only comparison | Unauthorized sharing/action; uncertain accuracy falsely asserted | Security/AI + policy owner |
| VP-09 / V-10 | Defensible first geography/lane/commodity / reachable segment exists | Accessible market and customer set, contract/operating rule counsel, permitted data sources | Legal/data barriers, inaccessible buyers, excessive fragmentation | Founder + trade/legal specialists |
| VP-10 / V-02 | Preserve RJ-01 optional Track A learning | Consented sourcing tasks against alternatives and reliable provider data | Inferior/nonviable match results; do not import unverified catalog into Track B | Product + field research |

**Do not allocate fake time periods or numeric pass thresholds.** Before experiment execution: agree owner, expected severity/cost, admissible sample, acceptance threshold and protections.

## 3. Explicit high-impact falsification hypotheses

| Hypothesis / risk cluster | What we currently know | If false, change needed |
|---|---|---|
| H-22/H-24/H-25 coordination | E-04/E-10 single reported cases; job ads not proof | Reassess selected value anchor; consider document-only/process improvements |
| H-54 correct materiality | No verified amendment-vs-error benchmark | Require human classification; limit claimed automation, reconsider applicability |
| H-64 independent standalone value | Founder DQ-007 is direction to research, not validated use | Stop mandatory solo-value claims; reevaluate economics/onboarding |
| H-65 collaboration net value | No before/after experiment | Keep cooperation optional, maybe no collaborative capability in first scope |
| H-66/H-67 inspection report use/authenticity | Authorized upload possible in concept, issuer coverage unknown | Downgrade assurance claims; no universal inspector verification |
| R-01/R-04/R-24 confidentiality | Cross-firm file access and sending carry severe risk | No live client data until controls/rights independently reviewed |
| R-03/R-06/R-21/22 evidence/legal risk | Distinct evidence sources may conflict and do not imply liability | Scope-check, human decision, explicit disputes and uncertainty |
| R-08/R-25 external updates | Supplier/forwarder/customs availability not guaranteed | Preserve pending/unknown, independent workflow with manual fallback |
| R-09/R-14 weak value/scope | No WTP or measured net effort, cost, margin | Re-rank capabilities, test simpler alternatives or change buyer |
| R-16/R-17/R-23 context/rule mismatch | Country, unit, version, terms and law vary | Restrict scenario scope; owner-authored rules before implementation |

## 4. Observational field worksheet — fields to collect

`Case ID (pseudonymous); firm archetype; transaction context; actual start/end event and external waiting; source/permissions; discrepancy type & significance as judged by owner; selected current tools; number of handoffs; job roles & approvers; human active minutes by stage; rework minutes; supplier/authority constraints; evidence version and limits; corrections; status truth; customer outcome; support overhead; buyer budget/past spend; disagreement and analyst notes; consent/legal basis.`

Collect only necessary redacted information with permission. Avoid requesting unredacted confidential contracts, supplier prices or personal identities merely to populate a model.

## 5. Time, measurement and harm controls

- Define elapsed-time anchors, pause reasons and open-case censoring before reporting reductions; a case still unresolved is not a measured successful resolution.
- Inspect rare/high-severity false negatives as well as common false positives; average performance can conceal critical harm.
- Separate **field observation**, **customer statement**, **system log**, **synthetic test**, and **founder preference**.
- Do not conduct silent cross-firm data transfer, autonomous commercial decision, or regulator status assertion in pilots.
- Where legal obligations/cargo liability are material, use competent jurisdiction/contract specialists rather than invent universal rules.

## 6. Blocking gates for downstream commitments

| Gate | Current state | Needed before claiming passage |
|---|---|---|
| G-01 BA-01 conditional baseline | **Approved conditional analysis** | Versioned package + founder recorded choice; not final BR or feature scope |
| G-02 BA-02 Authority model | **Open** | Real scoped role/decision/data ownership map, contested authority resolved |
| G-03 BA-03/04 Process + rule maturity | **Open** | Material branches, no-response, closure, legal/contract/issuer semantics reviewed |
| G-04 Market + WTP | **Unvalidated** | Relevant interviews + real buyer commitment/baselines; commercial review |
| G-05 Data rights + security | **Unvalidated** | Consent/licenses/retention/access/revocation and cross-tenant negative tests |
| G-06 Model/technical evidence | **Unvalidated** | Independently reviewed benchmark, error budgets, compute and operational costs |
| G-07 First scope/MVP | **Not decided** | Founder scope choice using value/effort/legal/risk evidence; track A preserved |
| G-08 Launch readiness | **Not decided** | Country/commodity/lane applicability, production security/operational responsibility |

**Trigger for review:** failed experiment, new actual workflow evidence, changed law/contract, permission obstacle, negative WTP, changed cost-to-serve, discovery of incumbent solution outperforming Globiq, or founder scope decision.
