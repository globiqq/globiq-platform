# 09 — Private Files, Upload Security and Source Integrity

## Candidate upload sequence (logical, technology-neutral)
1. Initiate authorized upload for a permitted `TradeCase` and document type, issuer/uploader identity kept separate; allocate scoped upload intent and max size/type policy.
2. Store bytes in **private staging/quarantine** with a bounded lifetime and non-public ACL; never trust filename, MIME, PDF content or embedded hyperlinks.
3. Verify actual file type, checksum/digest, size/pages/parse complexity and malware/sandbox validation as qualified by chosen providers; deny unsupported or suspicious content.
4. Revalidate authorization and **rights to store/derive**, confirm exact digest, atomically commit immutable `DocumentVersion` metadata + audit. Storage operations remain outside DB transaction.
5. Only after qualified commit may a scoped worker read the blob; separately recheck provider egress rights.
6. Restore/verification must check DB version ID ↔ object key/digest ↔ audit lineage. Missing object must show unavailable/quarantined, not fabricated evidence.

## Crash/rollback windows
| Failed step | Safe state | Recoverer |
|---|---|---|
| Staging upload drops midstream | Incomplete uncommitted blob; no version | Staging cleanup only after preservation/retention check |
| Blob scanned/committed but DB transaction fails | Orphan blob; not visible as version | Orphan reconciler with idempotent exact intent |
| DB references object not readable | Missing or corrupt source | Integrity Hold; restore verified object |
| Authorization revoked before final commit | No exposed accepted version | Abort protected commit/quarantine intake evidence |
| Blob restore from wrong snapshot | Hash/revision conflict | Do not make reviewed decision eligible; reconcile |

## Access choices
Strict backend proxy or short-lived server-authorized scoped file delivery. Do not rely solely on presigned link expiry for immediate revocation; verify measured revocation window in SP-03. No public CDN for private trade documents. Minimal metadata and redacted virus/parse alerts; originals should not be copied into logs.

## Data lifecycle is not arbitrary
Retention duration, legal holds, customer deletion obligations, backups retention, training use and country/region constraints remain `TBD` until rights/business owners qualify them. Synthetic data may be used for engineering tests only within permitted fixture rights.
