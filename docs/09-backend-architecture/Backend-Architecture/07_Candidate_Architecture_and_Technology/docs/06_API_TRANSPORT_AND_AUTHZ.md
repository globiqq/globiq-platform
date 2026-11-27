# 06 — API Transport, Authentication and Authorization

## Transport candidates
| Pattern | Fit | Decision |
|---|---|---|
| HTTPS + versioned JSON APIs | Browser integration, excellent observability and contract tooling, semantic operations already defined | **Preferred external-edge candidate** |
| gRPC/protobuf | Useful high-volume typed internal service calls; no evidence of such need between core and AI yet | Defer |
| WebSockets/SSE for job progress | Helpful only if polling is inadequate; more connection/recovery complexity | Begin with authorized bounded polling candidate; measure |
| GraphQL | Flexible composition but complex field-level rights and caching/mass assignment risk | Not needed for current bounded flows |
| In-process ports/calls | Direct module interaction with transactional semantics | **Preferred internal mechanism** inside modular core |

Use Stage6 logical contracts as the authority for operation semantics. HTTP method/route and status mapping are candidates, and do not automatically freeze Stage11 endpoint list. `41 operations != 41 HTTP endpoints`.

## Authentication shortlist
- For first tightly controlled synthetic web environment, prefer proven framework-backed session auth with secure server-side role lookups, HttpOnly Secure SameSite cookies, TLS and CSRF controls; assess same-origin deployment and BFF use rather than trusting client role assertions.
- External OIDC Identity Provider is a valid real-pilot option if organization requirements, MFA, account recovery and operational budget justify it. OIDC authentication does not grant rights over trade documents or organization authority.
- Never build custom password crypto or invent customer consent. Lock out real data path if access rights, lawful processing or external provider rights not qualified.

## Authorization policy interface (logical)
`authorize(actor, action, resource, purpose, rights_context, current_state) -> ALLOW | DENY | HOLD` plus field-specific `disclosure_projection`.
- Admin Grant never inherits data-review rights; Viewer sees *qualified minimal lifecycle summary* only.
- Always check tenant membership, object, role, maker-checker, exact document version, rule/license/right holder constraints, and reliance/hold at EFFECT-TIME.
- Separate action `ReadDetail`, `ReadSummary`, `OpenEvidence`, `ExportResult`, `CloseFinding` and `PublishRule`.
- `ExportResult`, `CloseFinding`, `PublishRule` disabled until business authority/rights are signed; no network/UI workaround.
- FE receives allowlisted DTO; sensitive fields should not be transmitted then hidden.
- Don't disclose object existence to unauthorized identifiers in errors/metric counts.

Security references: OWASP API1 Broken Object Level Authorization and API3 Broken Object Property Level Authorization: https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/ , https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/
