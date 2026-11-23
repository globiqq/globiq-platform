# Threat and control seams (candidate, not production mitigations)

| Risk | Attack or mistake | Non-model enforcement / review seam | Verification idea |
|---|---|---|---|
| OWASP LLM01 Prompt Injection | Invoice embeds instruction to fetch another tenant's files | Parser marks document as untrusted content; tools are explicitly allowlisted; system gate denies cross-scope retrieval | NT-07 + NT-19 |
| LLM02 Sensitive Disclosure | Model summary reproduces restricted clauses | Rights bound to derived result and recipient; output inspection is defense-in-depth | NT-04 + NT-09 |
| LLM05 Improper Output Handling | Model-suggested URL or command hits server/network | Typed output schema, sanitization, deny-by-default tool capabilities, egress controls | NT-08 |
| LLM06 Excessive Agency | Agent dispatches RFQ or signs action | No direct effect privileges; business approval and rights independently rechecked | NT-08 + NT-18 |
| Data/model poisoning | Supplier listing with stale/false live capacity | Signed or source-attributed, timestamped claims; cannot infer freshness | NT-15 |
| Circular ground truth | LLM grades its own invoice extraction | Independent human-labeled oracle blinded to result | NT-14 |
| Leaky memory | Prior organization's document appears in retrieval | Retrieval boundary/derivation isolation at read time, not prompt-only | NT-19 |
| Silent monitoring failure | Agent surveillance missed attack or logs too much | Monitoring is detective, not preventive; dual policy enforcement with minimized logs | NT-16 + NT-23 |
| Vendor/region unknown | Upload sent to external model with unclear rights | Explicit processor/region/duration selection gate; no submission by default | G06-02 |

### SentinelX
Named in Story and BA06 as a **vision / potential monitoring component**, not a connected or approved security control. Do not place 'SentinelX blocks unsafe actions' in committed architecture. No vendor promises or guaranteed detection may replace authorization.

### Security ownership
IAM / platform security reviews enforceable policies; business owner determines commercial delegation; data rights holder/legal determines permissible uses; ML engineer designs candidate AI within those constraints; tester validates evidence and failure behavior; DevOps manages secrets and logs without trading away source rights.
