# D1 Role × Action × Resource Permission Matrix — Draft for synthetic planning

## Policy model
**Effective allow** requires ALL of: authenticated stable principal; security lock clear; ACTIVE membership with at most one ACTIVE org; explicit current operational role and/or scoped Admin Grant; same-org and case/resource relationship; operation + field/derivative rights for purpose/recipient; object status/revision/hold guards; independent reviewer where consequential; version/current-policy qualification; authorization evaluated at effect. `UNKNOWN` never becomes `ALLOW` for protected operations.

Symbols: **A*** = founder-approved basic role permission, **C** = founder-approved but only upon all guards, **P** = conservative architecture proposal pending team/founder policy review, **D** = deny/no inherent authority, **H** = conditional hold pending specific competent approval. Asterisk on role permission means rights do not follow automatically. Admin column means **Admin Grant only**; an admin with a separate operational role may exercise that role's permissions subject to all guards.

## Membership and administration
| Action | Viewer | Contributor | Reviewer | Admin Grant only | Status / scope |
|---|---|---|---|---|---|
| Create initial organization and founder membership | D | D | D | D | **A** bootstrap by trusted system registration, grants founder Admin + Contributor; no self-assignment endpoint |
| Invite new member | D | D | D | C | **A**, initial operational role only; target uniqueness/identity, valid invitation |
| Assign initial Viewer/Contributor/Reviewer on invite | D | D | D | C | **A**; grant never Admin via invite |
| Change another ACTIVE non-admin role | D | D | D | C | **A**; not own role, not admin-holder target |
| Change own Operational Role | D | D | D | D | **A** deny including Admin |
| Change ADMIN-holder's Operational Role | D | D | D | H | **A** separate secure flow; mechanism not approved |
| Promote existing member to Admin Grant | D | D | D | H | **A** secure promotion only, no direct role change; precise safeguards unresolved |
| Suspend/remove non-admin membership | D | D | D | C | **A**, protect no last admin loss, active-target guards |
| Suspend/remove Admin-holder membership | D | D | D | H | **A** separate secure flow, never ordinary admin action |
| Reactivate SUSPENDED non-admin member | D | D | D | P | **A** role revalidation mandatory, actor exact authority to finalize TBD |
| Restore revoked Admin Grant on reactivation | D | D | D | D | **A** no automatic restoration |
| Rejoin after REMOVED | D | D | D | H | **A** new Membership ID via onboarding/recovery, not mutation of terminal old membership |
| Force bypass last-admin guard | D | D | D | D | **A** ordinary operation forbidden |
| Contain compromised account immediately | D | D | D | H | **A** containment allowed independently; authorized security mechanism TBD |
| Manual recovery verify plan | D | D | D | H | **A** qualified independent human verifier, NOT ordinary role grant |
| Manual recovery approve + execute exact plan | D | D | D | H | **A** distinct qualified human approver; two-person separation, immutable plan |
| Universal support superuser grant | D | D | D | D | **A** forbidden |

## Document operations
| Action | Viewer | Contributor | Reviewer | Admin Grant only | Notes |
|---|---|---|---|---|---|
| Create/open permitted Trade Case | H | C | C | D | **A/MVP** for Contributor/Reviewer; Viewer list read profile TBD, not presumptively allowed |
| Upload a permitted DocumentVersion | D | C | C | D | **A/MVP**, synthetic or specifically permitted; immutable source/version; uploader becomes Maker for that version |
| Read original document for internal work | D | P | P | D | **P** source/operation/purpose rights needed; viewer's summary right does not imply source right |
| Download original/source or cross-system export | H | H | H | D | **H** default deny until separately qualified; preview/read ≠ download/share |
| Read AI candidate values/evidence snippets | D | P | P | D | **P** protected derived data, rights-scoped; uncertainty preserved |
| Propose a candidate correction | D | P | P | D | **A/MVP** contributor proposal not approval; reviewer correction during review allowed |
| Approve field candidates for version | D | D | C | D | **A DEC-21/26**, independent from all qualified in-scope Makers, exact version |
| Confirm exact-version/lot/line link | D | D | C | D | **A DEC-22**, confirmer independent from Makers of BOTH versions |
| Request compare / explicit re-check | D | C | C | D | **A DEC-23**, after qualified reviews, link, rights, rule; no automatic run |
| Read detailed comparison/finding | D | C | C | D | **A DEC-24**, field-level rights; detailed ≠ unrestricted source access |
| Read minimal comparison lifecycle summary | C | P | P | D | **A DEC-25** for Viewer; P same minimal view optional for others; exact field allowlist only |
| Read MATCHED/discrepancy outcome | D | C | C | D | **A DEC-24/25**; Viewer summary may NOT contain outcome |
| Read counts, merchant names, raw values, lot mappings | D | C | C | D | **A DEC-25** Viewer denied; details still resource/right constrained |
| Create or close finding with reason | D | H | P | D | **P** Reviewer closes with reason, Contributor may propose; business ownership requires confirmation |
| Export/share comparison/finding externally | D | H | H | D | **H** separate recipient/purpose/source rights + commercial authority |
| Set `VERIFIED` or `COMPLIANT` for whole shipment | D | D | D | D | **A/MVP** forbidden generalization |

## Provenance, triage and holds
| Action | Viewer | Contributor | Reviewer | Admin Grant only | Status / scope |
|---|---|---|---|---|---|
| Submit provenance evidence/amendment | D | C | C | D | **A DEC-29**; no direct mutation qualified set |
| Read evidence for assigned qualifying review | D | P | C | D | **P**, rights independently qualified, no general read-all grant |
| Directly edit qualified maker history | D | D | D | D | **A DEC-27/29**, append-only amendment + assessor instead |
| Risk-qualified human triage | D | D | P | D | **P DEC-31** independent qualified Reviewer; subject to COI and evidence rights |
| Deterministic policy guard | — | — | — | — | **P DEC-31** trusted backend system operation, never externally callable user role |
| Activate scoped protective hold by discretionary assessment | D | D | P | D | **A DEC-30 risk gate; P actor** independent qualified Reviewer |
| Remove an established Hold | D | D | C | D | **A DEC-28**, independent qualified Reviewer; no self-resolution |
| Requalify independent review/link | D | D | C | D | **A DEC-28**, does not rewrite historical decision |
| Trigger automatic re-comparison on hold resolution | D | D | D | D | **A DEC-23/27** forbidden, explicit new request required |

## Marketplace — separate read boundary
| Action | Anonymous | Any authenticated operational member | Backend | Policy |
|---|---|---|---|---|
| Browse qualified synthetic catalog list/detail | P | P | C | Separate catalog dataset rights; `is_synthetic` true; never infer real firm/origin/offer verification. Whether anonymous access is offered is **TBD**. |
| Search/semantic matching/chatbot | D | D | D | Explicitly out of current MVP. |
| Modify trade-source derived catalog as live verified offers | D | D | D | Forbidden without new scope, data qualification and release gate. |

## Non-implications
- A Reviewer may have organization-wide resource reach under DEC-10, **but cannot bypass case ownership, source rights, field rights, approval independence, identity lock or hold**.
- An Admin + Contributor inherits ONLY Contributor operations due to the separate active Operational Role, never due to Admin Grant.
- Ability to submit a report is **not** authority to decide its credibility, impose a broad hold, remove it, approve a document, export evidence or conclude legal compliance.
- A role change does not retroactively erase historical maker identity or version-specific ReviewEvents.
- `TBD/H` should be implemented **deny/hold** for synthetic scope, not secretly upgraded to allow.

## Required follow-up before API freeze
Define object actions `read:case`, `read:doc:preview`, `read:doc:download`, `read:candidate`, `write:correction_proposal`, `approve:field`, `confirm:link`, `execute:compare`, `read:comparison:detail`, `read:comparison:lifecycle`, `read:provenance_evidence`, `submit:amendment`, `qualify:amendment`, `activate:hold`, `resolve:hold`, `export:result` and explicit time/scope/rights checks. Each needs allow/deny/unknown tests across tenants, lifecycle and roles.
