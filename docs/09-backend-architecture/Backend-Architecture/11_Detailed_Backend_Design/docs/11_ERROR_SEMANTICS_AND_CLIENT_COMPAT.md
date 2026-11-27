# 11 — Failure, error and client contract handling

## Error vs business outcome
`NOT_RUN` = qualified comparison was not attempted due to absent business eligibility; `INCONCLUSIVE` = rule evaluated appropriately but could not decide. `FAILED` = processing attempt failure. `UNKNOWN` = client/system cannot know whether effect finished without reconciliation. `HELD` = current reliance cannot be asserted. `STALE` = results tied to earlier versions. These are **different axes** and must not be represented by one `status` boolean.

## Candidate public status semantics
- Authentication absent → `401`; unauthorized hidden resource may return `404` or neutral `403` based on disclosure policy.
- `VERSION_CONFLICT` or same idempotency key with changed request → `409`; conditional HTTP `412` after final If-Match contract choice.
- `QUALIFICATION_HELD` → meaningful protected business response to qualified recipient; avoid leaking sensitive hold metadata to unauthorized Viewer.
- `SOURCE_NOT_PERMITTED` → denial, never request provider processing.
- `REVIEW_REQUIRED`, `LINK_NOT_CONFIRMED`, `RULE_NOT_QUALIFIED` → no false positive comparison result.
- Extraction job accepted → `202` + attempt link, not approved review.
- Provider transient timeout/429 → bounded retry; no fabricated success.

## Idempotency response behavior
Same key + canonical payload + user/org/action/target/purpose ⇒ previously committed reference only after new read authorization. Same key changed digest ⇒ conflict. If remote outcome or local commit acknowledgement unknown, keep `UNKNOWN` with secure intent-lookup; don't generate a second comparison just to give user a response. No permanent TTL is claimed; record retention design pending.

## FE user copy examples (English candidate)
- `PENDING`: “Processing requested; no review has been completed.”
- `REVIEW_REQUIRED`: “A qualified reviewer must confirm these fields.”
- `LINK_NOT_CONFIRMED`: “The invoice and packing list have not been linked for this shipment scope.”
- `STALE`: “A newer document version exists. This result belongs to earlier versions.”
- `HELD`: “This decision is not currently eligible for reliance.”
- `UNKNOWN`: “We cannot confirm the operation outcome. Check its status before trying again.”
Never “customs compliant”, “bank approved”, or “verified supplier”.

## Compatibility
Changes to meaning of `verified`, `MATCHED`, `HELD`, `STALE` or default rights are **breaking** even if JSON schema looks similar. Version APIs and document/rule/model policies independently; consumer contract tests for FE, AI and QA before rollout. Publish OpenAPI spec only after Stage11 candidate routes/field-level rights approved; don't treat generated schema as security implementation.
