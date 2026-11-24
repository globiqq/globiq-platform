# Five distinct owners and two independent permission gates
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.

## Why owner is overloaded
| Question | Ownership kind | Example | Prohibition |
|---|---|---|---|
| Who owns an obligation or approves a contract change? | External **Business Authority** | qualified buyer/seller representative | App admin or AI cannot inherit it |
| Which candidate logical module writes a recorded state? | **Internal State Ownership** | LM-03 writes evidence revision metadata | Ownership cannot prove document authenticity |
| Who defines when a claim is valid? | **Policy/Rule Authority** | competent jurisdiction/contract owner | No universal law engine assumed |
| Who can access or share this exact material? | **Rights/Disclosure Authority** | named right-holder for use/recipient/purpose | General user login ≠ transfer permission |
| Who maintains service reliability and recovery? | **Operational Ownership** | assigned engineering function after actual deployment | Does not grant commercial power |

## Decision evaluation proposal
For every consequential operation form `principal, represented party, action, resource, source, purpose, recipient, derivative, jurisdiction, applicable context, version, decision-time`. Independently evaluate (a) permission to perform action (LM-07 in context of LM-01/02) and (b) permission to disclose/process protected data (LM-04), **both evaluated at actual effect**. A green result for A cannot grant B and vice versa. If either is **Unknown/Denied/Expired/Revoked**, hold and present qualification path. The enforcement point near the operation must not be bypassed by internal modules, queues, UI or agents.

A possible policy engine is an implementation option; not selected. The platform may record attributed decisions but is not the grantor of commercial authorization or legal data rights. Do not log raw evidence, prompts or derivatives to a globally shared telemetry store by default.

## Rights matrix to study (not presumed permissions)
| Operation | Requires distinct right/policy review | Special issue |
|---|---|---|
| Store/retain original | Yes | retention & deletion |
| Read/display | Yes | party and purpose |
| Extract/OCR | Yes | new derived data |
| Index/search/embeddings | Yes | data retrieval scope |
| Send to external AI processor | Yes | recipient/provider/region/retention/training |
| Train/fine-tune | Yes, distinct | cannot inherit extraction right |
| Summarize/report | Yes | derivative may contain restricted facts |
| Send/disclose/share | Yes | actual recipient and effect-time recheck |
| Audit/metrics export | Yes | aggregation may still leak sensitive data |

## Concrete negative example
User A in Organization X is assigned to fix missing invoice for a shared trade context. They request sending an extracted commercial invoice to Organization Y. Even if task assignment valid and LM-07 finds action eligible, LM-04 must independently evaluate rights for **this invoice, derivative, Y, purpose, scope and current time**. Unknown or revoked rights => no disclosure, explanatory hold and minimal audit. Processing by AI does not bypass the rule.

## Important distinction
Logical modules share a process in O2; an in-process interface **cannot protect against malicious arbitrary code in the same runtime**. Security assurance needs enforcement, test coverage and threat review irrespective of topology.
