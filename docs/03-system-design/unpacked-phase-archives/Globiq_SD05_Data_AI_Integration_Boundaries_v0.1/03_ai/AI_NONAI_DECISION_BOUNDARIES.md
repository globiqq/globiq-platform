# AI, deterministic software and human judgment — avoid category errors

The **10 AO-01…AO-10** from BA06 are *opportunities to evaluate*, not ten approved agents. LM-12 is a research/evaluation support responsibility; it does **not** own client protected data by default. A separate worker process is only the SD03 O3 option, subject to measurements. No model, model family, provider, embedding/RAG strategy, agents, vector store, workflow framework, prompts, tool rights, or execution budget is approved.

## Responsibility split
| Domain need | Candidate default | When AI could be justified | Non-delegable outcome |
|---|---|---|---|
| Identify shipment, lot, measurement units | Structured identifiers + deterministic validation | Parse messy text as a **proposal** with source positions | Competent human confirms contextual applicability |
| Exact quantity/field matching | Typed deterministic rules with unit conversions/tolerances approved by domain owner | Extract fields from PDFs and interpret ambiguous labels | AI cannot amend invoice or redefine net/gross |
| Supplier search | Authorized filters, structured profile, dated sources | Natural-language normalization/rerank after offline test | AI recommendation is not supplier vetting or deal acceptance |
| Document review | Version-aware deterministic checks; human spot review | OCR/classification/summarization for unstructured text | Findings are scoped and may be inconclusive |
| Country-specific rules | Competent versioned legal/contractual source | Explain retrieved primary source under reviewer control | No hallucinated customs procedure or automatic filing |
| Communication | Human-approved draft, task and evidence tracking | Rewrite draft text; identify missing info | No model authority to dispatch, approve or close case |
| Compliance monitoring | Least-data audit logging and scoped policy checks | Candidate anomaly detection vs rule baseline | Monitoring does not enforce permissions |

## Candidate proposal contract (not an Agent API)
**Inputs:** named owner-purpose, requestor representation, organization scope, resource refs + exact revisions, applicable stage/lot, rights qualification per operation, model-processing terms, authorized tools (default none), dataset/source timestamps, request correlation ID, independent policy version.

**Outputs:** proposal ID, referenced exact source revisions + spans, task/bounded purpose, extracted typed values (units!), uncertainty reason, conflicts/unknowns, model/tool version and evaluation ID, suggested human next step, `business_authority: none`, external effects: none.

**Denied / unknown:** should be represented as `NOT_EVALUATED_RIGHTS`, `INSUFFICIENT_EVIDENCE`, `OUT_OF_SCOPE`, `CONFLICT`, or task-scoped equivalent; NOT a fabricated confidence number and NOT `PASSED`.

**Boundary enforcement:** model prompt instructions, UI guards and monitoring alone are not adequate. Untrusted content should not grant new tool actions. System-side authorization & disclosure check controls every consequential operation; reviewer competence and delegation are separately determined. Model/tool outputs are untrusted until validated.

## Future AI engineer design freedom
Allowed to propose OCR vs vision-model, single vs multi-agent, retrieval architectures, eval harnesses, caching, fine-tuning and provider mix **after** selecting suitable permitted data and using independent test oracles. Cannot collapse rights to tenant_id alone or turn suggested actions into committed business effects. Feasibility work may use **synthetic or explicitly licensed data** under a separate rights review.
