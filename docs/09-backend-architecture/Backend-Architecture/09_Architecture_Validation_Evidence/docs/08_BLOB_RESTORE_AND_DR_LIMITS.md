# Storage and recovery reference tests

## Local blob reference
A small in-memory synthetic-byte proxy linked a document ID to bytes and checksum; allowed a permitted caller, denied a caller from another org, denied after right revocation, and caught an altered checksum. Tests used dummy bytes, **not customer PDFs**.

**Not tested:** actual object store authorization, presigned URLs existing after role change, malware scanning, link expiry, bucket policy, KMS key rotation, external data retention, object version restoration, upload quarantine.

## SQLite restore reference
A simple SQLite `backup()` restored a local reference database and verified the snapshot retained expected audit counts, exact Invoice/Packing List version references, and historical comparison outcome.

**Not tested:** coordinated DB + Object Storage + Audit + Holds + Outbox point-in-time recovery, missing file reconciliation, RPO/RTO or encrypted backup restoration.

Therefore **SP-03 and SP-08 remain PARTIAL only**. Stage8 RB05/RB07 must be rehearsed with a real integrated runtime before a release.
