# 08 — Source Documents, Evidence Blobs & Secure File Delivery

## Recommended candidate
Private object storage behind a backend-controlled document/evidence access adapter. Store immutable source bytes with hash/digest, organization and case/document version references, classification, retention/legal hold metadata, upload status, malware scan disposition, origin/right-holder evidence, per-purpose rights evaluation. Relational DB stores metadata and references, **not large PDFs in ordinary audit rows**.

## Options
| Option | Strength | Risk | Stage7 |
|---|---|---|---|
| Private S3-compatible object storage (cloud managed or self hosted) | Versioned blob storage, isolation, potential lifecycle controls | URL delegation, provider region/right obligations, cost | **Preferred abstraction**; vendor deferred |
| Local disk shared with web server | Simpler early dev | Multi-instance replication, backups, accidental public exposure | Only local synthetic development |
| Blob bytes in primary relational DB | Atomic transactions easier | Database size, backup/restore, I/O amplification | Not preferred for source PDFs |

## File access policy
- File upload may begin with short-lived scoped upload grant if rights qualify; **server validates final stored object metadata, hash, size, MIME sniff/scan and immutable version mapping before activation**.
- Download: always recheck `OpenEvidence`/`DownloadOriginal` permission, purpose, source and derived rights, membership/current hold; a `ReadComparisonDetail` permission does not grant bytes.
- Presigned URLs are **bearer-like capabilities valid until expiry/credential revocation/other provider controls** and do not automatically reflect subsequent role revocation; for sensitive/revocation-heavy evidence, prefer backend-authenticated proxy or very short scoped leases after a security spike. Never claim instant revocation without testing.
- Quarantine untrusted uploads until safe handling. Prevent file extension trust, PDF parser exploitation, decompression bombs, unsafe embedded content, and AI prompt injection.
- Separate encryption-at-rest, TLS, key access and key rotation policies; no provider data transfer before approved rights.

## Testing
Cross-org object-key guessing; stale signed URL after role revoke; wrong content digest; multipart upload abandoned; safe rendering and scan bypass; EXIF/PDF metadata; retention expiry while audit reference remains; backup restore preserving evidence references; logging does not disclose URLs.

Official: https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html and https://docs.aws.amazon.com/prescriptive-guidance/latest/presigned-url-best-practices/ .
