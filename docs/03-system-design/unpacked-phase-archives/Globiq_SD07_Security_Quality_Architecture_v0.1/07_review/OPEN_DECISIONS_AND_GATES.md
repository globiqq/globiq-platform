# SD-07 Decision debt & exit criteria

| Decision / gate | What is missing | Competent owner (TBD) | Blocked promotion |
| --- | --- | --- | --- |
| SD07-G01 Selected product scope | Segment, SP-A/B/C/D, permitted capabilities and dependencies | Founder/business principal | Build architecture |
| SD07-G02 Customer rights | Legal/contractual authorization for source read, store, derive, model and share | Right holder/legal authority | Real client data testing |
| SD07-G03 Security policy | Company partition rules, delegation validity, opt-out, exception handling | Domain owner and security reviewer | Enforcement semantics |
| SD07-G04 Independent test oracle | Named competent reviewers and signed expected outcomes | Independent domain QA owner | Security/AI validation |
| SD07-G05 Provider integration proof | Provider APIs, capabilities, callback proof and idempotency | External provider/DevOps | Real external effects |
| SD07-G06 Operational targets | Workload, confidentiality classifications, SLO, budget, RTO/RPO | Business+DevOps | Reliability signoff |
| SD07-G07 AI choice and data rights | Model/tool policy, provider permissions, training/evaluation licenses | AI owner+rights holder | AI design commitment |
| SD07-G08 Render+visual QA SD-06 | PlantUML/Mermaid actual compile and human review | System architecture review | Diagram-level signoff |
| SD07-G09 Human security review | Threat priority, tolerable residual risk, legal/regulatory applicability | Security/legal/business | Security design approval |

**Done in SD-07 v0.1**: threat enumeration, concept trust seams, test design, quality design. **Not done**: controls implementation, penetration test, production audit, official integration, signed risk acceptance, load/chaos evaluation, approved security standards target.
