# 07 — Document bytes, extraction intents, worker and outbox detail

## Protected ingest: split storage/DB transaction
1. `InitiateDocumentUpload`: active role/org/case + upload permission + allowed synthetic fixture; bound `UploadIntent` with expiry policy TBD, nonce, intended doc family, maximum allowed size/type from future policy.
2. Bytes land in private staging/quarantine (not public). Validate file signatures/limits/malware controls chosen after threat review; do not run document-embedded instructions; digest contents.
3. `CommitDocumentVersion`: under local DB unit confirm matching intent, digest, rights, scoped reference; append version and uploader MakerContribution and audit; persist extraction outbox intent only if allowed. Never overwrite earlier version bytes.
4. Reconciliation scans orphan staged objects, missing committed objects, digest mismatch and expired intents. A missing/mismatched blob means source-linked review is not eligible, not silent reattachment to a similar file.
5. Read/download from private store only after **current** resource + source-rights check, short-lived access and explicit revocation test. Presigned URLs vs authenticated proxy undecided.

## Proposed job storage
`extraction_attempts`: immutable `attempt_id`, `org_id`, `document_version_id`, `source_digest`, `pipeline_revision`, `rights_decision_ref`, purpose, state, attempt counter, error class and lease revision. `outbox_messages`: durable event intent, transaction ID, payload reference, delivery/attempt status. Worker service identity can only read permitted version refs and publish **candidates** to BE-M05, not ReviewEvent.

## Dispatch timeline
```mermaid
sequenceDiagram
 participant FE as Frontend
 participant BE as Backend
 participant DB as Database candidate
 participant W as AI worker
 FE->>BE: RequestExtraction(version, intent)
 BE->>DB: authorize + commit attempt/outbox/audit
 DB-->>BE: committed attempt_id
 BE-->>FE: 202 Accepted; no human approval
 W->>DB: lease eligible attempt (retryable)
 W->>BE: submit candidates with digest + attempt_id
 BE->>DB: recheck version/rights/attempt, deduplicate
 DB-->>FE: query shows candidate status only
```

## Worker failure semantics
- `429/5xx/timeout` from external provider: transient or unknown outcome; bounded retries with budget and monotonic attempt refs. No provider choice or retry numeric tuning frozen.
- Worker crash after lease: lease expiry candidate, reclaims after recovery, no exactly-once promise.
- Duplicate/out-of-order result: compare stable attempt ID, digest and expected pipeline revision; never write into another document version.
- Rights revoked while job queued: don't start; while processing: prevent further exposure when feasible and prevent newly unauthorized persistence/disclosure; document unavoidable external-in-flight risk.
- Model uncertain or source span missing: `UNAVAILABLE/AMBIGUOUS`, no fabricated page coordinates, confidence not legal proof.
- Source updated to v2: v1 attempt may be archived but may never qualify v2; no cross-version transfer.

## Candidate boundary
`ExtractionAdapter.extract(authorized_blob_ref, family_profile, version_digest, attempt_context) -> CandidateBatch | Failure` inside service boundary; backend validates every field against qualified family/subtype profile and allowed units. No direct FE→AI API keys. AI cannot set `verified=true`, `review_approved`, `hold_resolved` or source rights.

## Conditions still open
Private storage vendor/region, secure URL strategy, OCR provider privacy permissions, queue/broker, isolation, lease TTL, dead-letter policy, maximum payload, retention and external provider cost; Stage9 SP-03/04/05/08 and G10-01/08/09 determine real choices.
