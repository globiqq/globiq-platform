# 02 — Operational Context and Criticality

## Trust and state boundaries
1. Browser/frontend: hostile until authenticated; only displays rights-filtered responses; UI hide is never authorization.
2. Backend domain core: authoritative commands, version/tenant/resource/purpose/rights checks, domain state and required audit transaction.
3. PostgreSQL candidate: relational records, explicit revisions, uniqueness/foreign keys, idempotency intents, hold truth and audit references; SQL transaction does not include object store/provider automatically.
4. Private file store: original immutable version bytes and evidence objects. A successful DB commit does not imply blob availability; consistency verified and reconciled.
5. AI worker: scoped, authenticated job, no ambient cross-tenant credentials, returns **candidates** only. Its success never confirms field review.
6. External AI provider (future): optional, untrusted remote dependency requiring separately qualified rights and egress; no real-document egress currently allowed.
7. Synthetic catalog: read-only release boundary independent of private Trade Cases; publishing requires qualified rights and accurate fictional labeling.

## Critical operations and degradation
| Class | Examples | Failure posture | Safe functions remaining |
|---|---|---|---|
| P0 protected mutations | ConfirmFieldReview, ConfirmVersionScopeLink, RequestComparison, ApplyProtectiveHold, ResolveQualificationHold, CommitDocumentVersion | Fail-closed on missing authority/rights/audit/current hold; reconcile unknown commit | Qualified historical authorized reads when their rights can be checked |
| P0 private reads | GetDocumentVersion, ReadEvidenceArtifact, GetComparisonDetail | Deny without current tenant+rights+object proof; no raw blob fallbacks | Generic permitted metadata summary only |
| P0 identity/recovery | ChangeNonAdminRole, SuspendOrRemoveMember, last-admin RecoveryCase | No unapproved bypass; last admin protection and dual-human recovery gate | Other unaffected authorized operations when source-of-truth available |
| P1 AI extraction | RequestExtraction, SubmitExtractionResult | Durable pending/failure/unknown; never fabricated approval | Case navigation, existing qualified reviews |
| P1 browse-only catalog | Browse/Get Item | Empty/unavailable or last **qualified** synthetic release if safe; no deceptive real supplier claims | Protected document paths independent |
| Blocked business mutations | RecordFindingDisposition, unapproved RuleVersion publication, real-provider calls | Not enabled | Review and synthetic demo flows that do not require blocked mutation |

## Failure dimensions are separate
Technical attempt (`QUEUED/RUNNING/FAILED/UNKNOWN` candidate), source version freshness (`CURRENT/STALE`), provenance qualification (`QUALIFIED/HELD/UNKNOWN` candidate), comparison outcome (`MATCHED/POTENTIAL_DISCREPANCY/NOT_RUN/INCONCLUSIVE`) and Finding disposition. No `verified=true` shortcut.
