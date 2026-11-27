# 22 — OPTIONAL HTTP Mapping Exercise (Not an Endpoint Freeze)

**Stage6 finalizes semantics first.** The following illustrative resource/action URI mapping is a *comparison input for Stage7*, not an approved REST policy, not an implemented server, and not a request to start writing endpoints. For internal commands such as `RecordFindingFromRun` or `EvaluateCurrentReliance`, in-process ports might be preferable.

| Logical operation | Example only | Comment |
|---|---|---|
| `ListTradeCases` | `GET /v1/trade-cases` | Filters and pagination rights-guarded |
| `CreateTradeCase` | `POST /v1/trade-cases` | Case-creator permission still TBD |
| `CommitDocumentVersion` | `POST /v1/trade-cases/{caseId}/document-versions` | Controlled upload refs and expected revisions |
| `GetDocumentVersion` | `GET /v1/document-versions/{versionId}` | Not raw document bytes |
| `GetExtractionAttempt` | `GET /v1/extraction-attempts/{attemptId}` | Technical processing status only |
| `ConfirmFieldReview` | `POST /v1/document-versions/{versionId}/reviews` | Maker–Checker guard |
| `ConfirmVersionScopeLink` | `POST /v1/trade-cases/{caseId}/version-links` | Exact versions+scope |
| `RequestComparison` | `POST /v1/trade-cases/{caseId}/comparisons` | Intent and idempotency |
| `GetComparisonDetail` | `GET /v1/comparisons/{comparisonId}/detail` | Contributor/Reviewer+rights |
| `GetComparisonLifecycleSummary` | `GET /v1/comparisons/{comparisonId}/lifecycle` | Viewer-only output **when qualified**, no outcome |
| `SubmitProvenanceAmendment` | `POST /v1/document-versions/{versionId}/provenance-amendments` | Claim, not approved change |
| `ResolveQualificationHold` | `POST /v1/qualification-holds/{holdId}/resolutions` | Independent Reviewer only |
| `BrowseSyntheticCatalog` | `GET /v1/demo/catalog/items` | No search/filter by query string if violates browse-only policy |
| `GetSyntheticCatalogItem` | `GET /v1/demo/catalog/items/{itemId}` | Must be qualified release |

**Not mapped:** `RecordFindingDisposition` until role policy approved; Recovery physical endpoints until actual trust proofs exist; AI producer callbacks until transport/authentication is selected; object download until source rights/lease controls approved. No `GET /search`, `POST /agent/execute`, `POST /bank/file` or `set-verified` endpoint.

**HTTP-specific semantics deliberately deferred:** status codes, ETags/If-Match, media type, OAuth/OIDC/session vendor, signed upload flow, polling or WebSocket, retry headers, broker/webhook signature details, CORS, file size limits. Design in Stage7/11 with measured constraints and owner review.
