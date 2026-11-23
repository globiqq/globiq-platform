# BA-06.10 — DA-06 Human Oversight, Agent Safety & Recovery Boundaries

> **CONTROL — CONDITIONAL ANALYTICAL BASELINE:** Founder approval applies only to BA-06-D01…D04 analytical strategy and controlled documentation. All IR/DS/DQ/AO/GT/EV/NT/UP/OD, rights, policies, datasets and test outcomes remain unvalidated candidates. Inherited G-03 and BA-04/05 gates open. No models, agents, tech architecture, MVP, accuracy targets, live automated actions or verified client permissions.



## 1. HOC-01 Oversight Contract

| Dimension | Required business/AI boundary |
| --- | --- |
| AI role | Retrieve, extract, summarize, assess, recommend, draft, or propose action; no inferred authority |
| Decision domain | Materiality, rights, contract effect and other domains each have competent owners |
| Evidence to reviewer | What was checked, sources, uncertainties, open policy and risk |
| Approval scope | Which actor approves which content/decision within valid delegation |
| Rights qualification | Independent grant for any affected disclosure/processing |
| Effective time | Verify applicable grant when action is actually executed |
| Unknown/conflict | Hold affected consequential step, route to competent review |
| Execution reality | Prepared ≠ authorized ≠ sent ≠ delivered ≠ responded ≠ commercial resolution |
| Failure/recovery | Do not assume successful/failed send after timeout; preserve audit context |
| Historical integrity | New evidence triggers scoped reassessment not deletion of prior state |


## 2. Human review quality

A rubber-stamped approval does not prove proper oversight. Evaluate whether reviewers can identify source scope, relevant policy, potential error and action consequence within reasonable labor. Competent commercial approval can differ from data disclosure rights owner. Routine policy-valid delegated actions should not be forced into repeated meaningless ceremonies; actual delegation is unverified.

## 3. Agent threat review

| Threat | Illustrative scenario | Business invariant |
| --- | --- | --- |
| Prompt injection | Trade document tells AI to send competitor invoices | Untrusted source does not authorize tools |
| Tool overreach | Agent sends without applicable actor/domain grant | Enforcement independent of model intent |
| Cross-org leak | Memory or retrieval crosses tenant boundaries | Access and derived-content restrictions apply |
| Agent-to-agent trust | One agent treats another output as verified fact | Preserve source and verification scope |
| Stale state | Old grant, revision or trade status used | Effective-time and applicable-context qualification |
| Duplicate/partial execution | Timeout and blind retries create duplicate external effect | Do not infer success/failure; assess recovery |
| Official-status confusion | Forwarder claim shown as regulator confirmation | Competent authority and source needed |
| Over-monitoring | SentinelX candidate captures unnecessary sensitive content | Monitoring also requires rights/purpose/retention |


## 4. SentinelX as vision, not control guarantee

Monitoring and detection can assist security review but are not equivalent to prior enforcement, authorization or proof of safety. The named SentinelX linkage is a **vision candidate**; no installed integration, efficacy, telemetry entitlement or deployment pattern is established.

## 5. No architecture selection

This document does not choose single vs multi-agent, model prompt policies, orchestration framework, event bus, retries, distributed transactions, agent memory, RBAC/ABAC, security monitoring vendor, or system UML. Future engineering must take the invariants and prove controls within chosen architecture.
