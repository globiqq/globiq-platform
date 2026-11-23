# Candidate security architecture — seams before technologies

## Boundary and responsibilities

The actor who logs in, the person authorized to decide commercially, and the source owner may differ. The **authorization decision** is prospective and scope-bound, not a legal license invented by software. For each operation, distinguish:
- `actor` / representative / organization and trade context;
- `operation`: read, store, extract, derive, send-to-model, share, retain, delete, approve, dispatch;
- `resource`: exact document revision/lot, quote, review, derived summary or state;
- `purpose`, `recipient`, `time`, source/right-holder, applicable policy version;
- `allow`, `deny`, or `unknown` (unknown never becomes allow).

**Tentative policy enforcement locations:** at a protected read; before generating/retaining any derivation; before external provider transfer; before generating recipient-visible reports; and again at the *actual external effect*. Enforcement belongs to deterministic code or qualified human process; AI classification cannot mint privileges.

## Identity and tenancy
Object-level authorization is mandatory as a *design invariant*, but the mechanism (roles, attributes, relationships, tenant partition scheme) remains an ADR candidate. Distinguish organization membership from agency/competent delegation; prohibit cross-org ID-based access. Local caching requires invalidation/expiry policy and recheck on consequential effect.

## Evidence/provenance
Issuer, uploader, reporter and right-holder are distinct claims. Store enough versioned provenance for independent review; 'source claimed' is not 'issuer authenticated'. Retain record of supersession, applicability and time without default full-document replication into logs.

## AI/Agents
AI inputs are untrusted; separate tool-use policy evaluation from model inference. Research mode should compare deterministic/manual baseline and qualified independent oracle on a permitted dataset. No unlimited tool namespace, no default training/retrieval on uploaded confidential customer docs, no claim that embeddings are source-rights neutral. Allow deny, hold, and manual fallback as first-class outcomes. Model-specific model selection, architecture and sandboxing follow in specialized AI phase.

## External effects
At effect time validate action authority and disclosure separately. Use request correlation and candidate idempotency only if provider semantics confirmed; do not falsely claim exactly-once delivery. Unknown state invokes reconciliation or human review, not automatic resubmit.

## Event logging and operations
Capture actor, organization, purpose, object/version pseudonymous reference, policy version, decision, timestamp, correlation, and failure class **only if permissible**. Redact source contents, secrets, full prompts and personal data by default. Detection workflows, incident ownership, retention and regulator reporting obligations require separately scoped policy and deployment context.

## What this document does NOT authorize
It does not select JWT/OAuth/OIDC/ABAC/RBAC, cloud accounts, database row policies, secrets managers, KMS, message brokers, LLM providers, SIEM/WAF products, backup technology or incident on-call guarantees. Those decisions require scoped ADRs, tests, operators and budget.
