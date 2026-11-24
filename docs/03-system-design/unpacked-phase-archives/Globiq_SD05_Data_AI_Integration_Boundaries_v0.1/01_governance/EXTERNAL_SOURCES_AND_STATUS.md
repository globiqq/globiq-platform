# Normative source vs engineering reference

**Project-specific authority:** BA06/BA09 and SD00–SD04 are the source of the conditional business vocabulary. The following are *engineering references*, not Globiq requirements or license grants.

| Reference | Use in SD-05 | Caution |
|---|---|---|
| NIST AI RMF Generative AI Profile (2024) — https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence | Candidate evaluation, accountability and human oversight lens | Not a certification or proof of accuracy |
| OWASP LLM Top 10 2025 — https://genai.owasp.org/llm-top-10/ | Threat inventory: prompt injection, disclosure, improper outputs, excessive agency | Controls must be tested in Globiq conditions |
| AsyncAPI v3 specification — https://www.asyncapi.com/docs/reference/specification/v3.0.0 | Optional future machine-readable asynchronous contract | No broker, delivery SLA or protocol is selected |
| CloudEvents v1.0.2 — https://github.com/cloudevents/spec/tree/v1.0.2 | Envelope naming comparison only | An envelope does not imply exactly-once delivery |
| OpenTelemetry Baggage security considerations — https://opentelemetry.io/docs/concepts/signals/baggage/ | Avoid leaking confidential identifiers into propagated headers/logs | No observability vendor is chosen |
| BA06 DA03 & DA06 | Passport, rights operations, least authority, traceability | Rights by organization and jurisdiction unverified |

**Knowledge labels:** `PROJECT-SOURCE` verbatim preserved fields, `ENGINEERING-PROPOSAL` new SD05 candidate, `OPEN` not validated. Never promote a candidate to committed architecture silently.
