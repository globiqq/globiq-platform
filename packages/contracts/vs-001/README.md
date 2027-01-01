# Globiq VS-001 Implementation Contract, v1.1.2

The approved target contract of the VS-001 slice (sign in, enter my workspace, session end and sign out), for the people who build and test it.

**It is a design, not evidence.** Nothing in this package shows that a product implements it, and every check on the real product is NOT_RUN.

SynQ PR #14 merged the audited source into main. This package corrects metadata only. Product verification remains NOT_RUN.

This package supersedes 1.1.1. The two previous archives remain unchanged. See `CHANGE_REGISTER.md` for the release history.

Different facts, which must not be mixed:

| Fact | State |
|---|---|
| Design approval by the product owner | Approved, with RD-US001-03 to RD-US001-05 of 2026-12-29 and the seven scope decisions RD-VS001-04 to RD-VS001-10 of 2026-12-30 |
| Team design review | Accepted through the product owner on 2026-12-29. No individual independent review is asserted. The seven later decisions are approved by the product owner, and no team review of them is recorded |
| Hosted CI of the product repository | 37 of 37 check runs passed at product revision `ae6b63d2479bd6c79662910e292f7d730fbb4d08`, a draft pull request. This is repository CI only |
| Integrated product QA | Not performed. NOT_RUN |
| DevOps qualification | Not performed. NOT_RUN |
| Founder verification and risk acceptance | Not performed and not recorded |

## Source

| | |
|---|---|
| Repository | `globiqq/globiq-synq` |
| Commit | `6e2c073ff24d57ede8c8aa345e40d26eeadd9642` |
| Merged baseline | `fb165ad48b73c05ebe951755f144eeb0708d5b25`, SynQ PR #14. Both commits share tree `60bc153e8142b30b977373f8ca5e4e0acd634f34` |
| Based on | `0f592e3df492c7ff38d679d60d15fe058ce11ea3`, the merge commit of pull request 13. It contains the source of package 1.0.2, `caa286ad9289515ab21c8ce36deac87a56c586c8` |
| VS-001 baseline in the source | 3.0.0 |
| Package version | 1.1.2 |

The package version is the version of this package. It is not the version of a contract, and the design baseline is a third number.

Package 1.1.0 introduced the scope change and seven decisions. Package 1.1.1 recorded owner confirmation and runtime boundaries. Package 1.1.2 restores the canonical IC-EP03-CONTEXT version label in OpenAPI and this guide. The five HTTP operations and their schemas remain unchanged.

## What changed since package 1.0.2

| Decision | Given as | Result |
|---|---|---|
| RD-VS001-04 | D1 | The public read of a link state stays denied |
| RD-VS001-05 | D2 | The public read of version metadata stays denied |
| RD-VS001-06 | D3 | Administrative lists move to their EP-03 stories |
| RD-VS001-07 | D4 | Reactivation of a suspended member stays blocked |
| RD-VS001-08 | D5 | Django's native psycopg pool, with its operational qualification |
| RD-VS001-09 | D6 | Ten internal operations, closed and synthetic only |
| RD-VS001-10 | D7 | Organization creation and invitation acceptance are trusted entry workflows |

- The criterion AC-EP04-063-16 is **transferred and unfulfilled**. It keeps its ID and text, and US-049, US-051 and US-058 now have to meet it. The package traces 188 criteria: 187 in the acceptance of VS-001, and this one. The receiving stories were explicitly confirmed by the owner on 2026-12-31.
- Five QA scenarios and one gate are new. All are NOT_RUN.
- `scope/scope-alignment.json` holds the decisions, the ten internal operations and the two entry workflows. `scope/evidence-status.json` separates the kinds of evidence.

## Scope

Eleven stories: US-001 Sign In; US-047 View Organization Context; US-061 Resolve Trusted Authorization Context; US-062 Enforce Operational Role Eligibility (RBAC); US-063 Separate Administrative and Operational Authority; US-065 Enforce Tenant Isolation Across Data Paths; US-071 Handle Authorization Denial and Safe UI Guidance; US-072 Record and Verify Authorization Evidence; US-073 Enter My Organization Dashboard; US-011 Session Expiration; US-010 Sign Out.

Five HTTP endpoints:

| Endpoint | Contract | Success | Errors |
|---|---|---|---|
| `GET /auth/csrf/` | IC-EP01-SESSION v3.1.0 | 200 | 500 INTERNAL_ERROR, 503 IDENTITY_UNAVAILABLE |
| `POST /auth/login/` | IC-EP01-SESSION v3.1.0 | 204 | 400 INVALID_REQUEST, 401 AUTHENTICATION_FAILED, 403 CSRF_REJECTED, 429 RATE_LIMITED, 500 INTERNAL_ERROR, 503 IDENTITY_UNAVAILABLE |
| `GET /auth/session/` | IC-EP01-SESSION v3.1.0 | 200 | 401 AUTHENTICATION_REQUIRED, 500 INTERNAL_ERROR, 503 IDENTITY_UNAVAILABLE |
| `POST /auth/logout/` | IC-EP01-SESSION v3.1.0 | 204 | 400 INVALID_REQUEST, 401 AUTHENTICATION_REQUIRED, 403 CSRF_REJECTED, 412 SESSION_BINDING_MISMATCH, 500 INTERNAL_ERROR, 503 IDENTITY_UNAVAILABLE |
| `GET /auth/context/` | IC-EP03-CONTEXT v1.1.0 | 200 | 401 AUTHENTICATION_REQUIRED, 403 CONTEXT_ACCESS_DENIED, 500 INTERNAL_ERROR, 503 CONTEXT_UNAVAILABLE, 503 CONTEXT_INCONSISTENT |

Later stories, public sign-up, Remember Me, background jobs and deployment are outside the package.

## Contracts

| Contract | Version | Kind |
|---|---|---|
| IC-EP01-SESSION | 3.1.0 | HTTP, with internal server and browser rules |
| IC-EP03-CONTEXT | 1.1.0 | HTTP |
| IC-EP04-061 | 1.0.0 | Internal: trusted authorization context |
| IC-EP04-062 | 1.0.0, registry data 1.1.0 (1.0.0 kept as history) | Internal: role eligibility |
| IC-EP04-063 | 1.0.0 | Internal: administrative and operational authority |
| IC-EP04-065 | 1.0.0 | Internal: tenant scope |
| IC-EP04-071 | 1.0.0 | Safe denial. Its public body is for other protected routes, not for these five |
| IC-EP04-072 | 1.0.0 | Internal: authorization evidence |
| IC-EP05-073 | 1.1.0 | Internal: dashboard entry. It has no endpoint |

## Contents

| Path | What it is |
|---|---|
| `openapi/globiq-vs001.openapi.yaml` | OpenAPI 3.1 of the five endpoints |
| `contracts/http/` | Canonical files about the wire |
| `contracts/mixed/` | Canonical files with HTTP parts and internal parts |
| `contracts/internal/` | Canonical files about rules inside the server or the browser client |
| `contracts/index.json` | HTTP or internal, for each part of each file |
| `contracts/extracted/routes.extracted.json` | Route table, limits and contract facts, which the source keeps only in TypeScript |
| `examples/http/`, `examples/internal/` | Valid synthetic examples |
| `examples/http/sign-in-order.json` | Combined faults of sign-in, and waits of a 429 |
| `examples/invalid/` | Values that must be refused |
| `traceability/` | Requirements and their links to tests, 188 criteria |
| `qa/stories/` | Checks, scenarios and gates of each story, for reading |
| `qa/acceptance-scenarios.json`, `qa/verification-gates.json` | The same for tools |
| `scope/` | The seven scope decisions, the transferred criterion, and the state of each kind of evidence |
| `CHANGE_REGISTER.md` | Every change since package 1.0.2 |
| `VALIDATION_REPORT.md` | What was checked, the results and the findings |
| `CHECKSUMS.sha256` | SHA-256 of every other file |

## How to use it

1. Read the endpoints: open the YAML file in Swagger UI or Swagger Editor. "Try it out" needs a server of your own on the same origin. A browser does not let a page set the cookie by hand.
2. Build the wire from the OpenAPI file, `contracts/http/` and the parts that `contracts/index.json` marks HTTP, for example the 412 body in `contracts/mixed/`. Build the behaviour from `traceability/requirements.json` and `contracts/internal/`.
3. Use `examples/` as contract test data. Refuse everything in `examples/invalid/`.
4. Run `qa/stories/` on the real product and record the evidence for each gate.

## HTTP contract or internal rule

An **HTTP contract** is what another party can see: path, method, header, cookie, status, code and body. An **internal rule** is how the server or the browser client behaves: locks, transactions, registries, evidence, tab states. An internal name such as `PATH_NOT_ENABLED`, `SESSION_INVALID` or `ELIGIBLE` must never appear in an answer.

Four rules that are easy to get wrong:

- A 401 of a protected route clears private state and starts one confirmation with `GET /auth/session/`. Only a current 401 `AUTHENTICATION_REQUIRED` of that read leads to sign-in. `AUTHENTICATION_FAILED` of the sign-in form is outside this flow.
- Sign-in and sign-out have no idempotency header and no automatic retry (RD-VS001-03).
- The CSRF cookie and the token never look the same. Compare their secret, not the text.
- No sign-out answer carries `Set-Cookie`. The old cookie stays and authorizes nothing. Only a successful sign-in writes the session cookie.

## Labels

- **REVIEWED**, **REVIEW_KEPT_EARLIER_WORDING**, **STORY_REVIEW**, **IMPORTED**: where the wording of a requirement comes from.
- **SYNQ_WRITTEN**: six texts that SynQ wrote to keep the stories consistent. They are **not approved wording**: AC-EP03-047-04, AC-EP04-071-05, and four invariants of US-071 (Semantic Input Validation; Authorization Guards vs Business Preconditions; Complete Response Contract Validation; Frontend Error Interpretation).
- **Derived**: made for this package. That is the OpenAPI prose, the class of each contract part, the link from a criterion to an endpoint, IDs that start with `CHECK-`, `GATE-` or `DERIVED-`, and the English of the gates, whose source text is Arabic and is kept beside it.
- The words `proposed`, `selected` and `approved` in the status fields are those of the source.
- The attempt limits (10 and 50 in 15 minutes) and the lifetime are target values that still need tests before release.

D4: US-054 reactivation is blocked; US-055 direct removal of a suspended member remains unresolved. The shared product HEAD 52253221c357bdde6f6f310f27e9d5c4df126b32 is a subsequent CI revision, not product QA.
