# Candidate dashboards and owner-specific views
| Viewer | What to see | Prohibited by default | Owner signoff |
|---|---|---|---|
| Product/Business operations | User-facing availability for selected journey, pending/manual burden, unknown external-effect trend | Cross-org raw trade data, blanket shipment truth from technical ACK | Business/product owner — TBD |
| Backend | Request latency/error by operation category, DB errors, retry/outbox consistency, release revision | Entire documents and unauthorized tenant IDs in logs | Backend lead — TBD |
| AI/Data | OCR extraction error classes, processor cost/latency, queue waiting, evaluation status including inconclusive | Real client prompts/training datasets absent license | AI/Data lead + rights owner — TBD |
| DevOps/SRE | Resource saturation, deployment health, backup freshness, restoration drill and provider incidents | Arbitrary high-privilege reads on trade evidence | DevOps + security — TBD |
| Security | Denied access patterns, revoked-effect prevention, key/secret expiry, telemetry leak fixture | Universal unrestricted access to evidence solely by admin role | Security + competent authority — TBD |

Every drill dashboard must explicitly distinguish `TECHNICAL_SIGNAL` from `BUSINESS_CLAIM` and have purpose/retention control. Monitoring aggregation must not be promoted to a human adjudication decision.
