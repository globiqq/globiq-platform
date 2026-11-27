# 08 — Identity, Membership, Grant & Recovery Contract Cards

## D1 accepted boundary
`User`, `Organization`, `Membership`, `AdminGrant`, `Invitation`, `RecoveryCase` are distinct. At most one ACTIVE membership per user in MVP. Founder bootstrap Admin Grant+Contributor. Ordinary invitation cannot grant Admin. AdminGrant doesn't imply operational reviewer/document permissions. REMOVED Membership terminal; rejoin uses new membership identity; stable User/person attribution preserved. Active last Admin protected, security lock distinct from ordinary suspension/removal.

## Proposed FE/backend calls
| Operation | Principal/required checks | Input/revision | Committed effect | Critical failure |
|---|---|---|---|---|
| `CreateOrganization` | qualified founder bootstrap | proposed name, org slug if any, idempotency | org, founder membership role, separate AdminGrant, audit | competing bootstrap, duplicate|
| `IssueInvitation` | ACTIVE AdminGrant, no self-admin invite | invitee reference, initial Viewer/Contributor/Reviewer, expiry | scoped invitation, audit | grant revoked, forbidden AdminGrant |
| `AcceptInvitation` | authenticated invitee, token bound to invitee | invitation token, expected status | membership ACTIVE only if user has none active; audit | replay/expired/other ACTIVE org |
| `ChangeNonAdminRole` | AdminGrant, not target self, target ACTIVE non-admin | target membership, one operational role, expected revision | only operational role changes; audit | target is Admin holder, concurrent change |
| `SuspendOrRemoveMember` | AdminGrant, target non-admin | expected revision, reason | suspension or terminal removal; audit | last admin/admin holder target |
| `Reactivation` | qualified AdminGrant, target SUSPENDED non-admin | new role revalidation, revision | ACTIVE if allowed; no automatic restored Admin Grant | security lock, removed ID |

### Recovery case — restricted internal workflow
Human verifier A and approver B must be **two distinct actual persons**. Verify person identity and organization authority separately; approver executes immutable plan exactly. Target may be existing qualified member or new verified org representative; new representative receives AdminGrant **only**, no implicit operational role. No support staff universal override. Detailed proofs/named operators **not available in current sources**, so production operation stays GATED.

### Race controls
- Two admins simultaneously remove each other ⇒ last Admin invariant checked at protected commit, not via stale UI.
- Two invite acceptances across orgs ⇒ at most one ACTIVE membership; enforce atomic/unique mechanism chosen in Stage11.
- Two accounts mapped to same human do not bypass maker-checker or recovery two-person rule when person linkage is qualified.
- Grant change or security lock during processing ⇒ effect-time revalidation.

### Disclosure
Membership list and role data are sensitive organization information; `List` endpoints require explicit entitlement and response allowlists, not assumed from being Viewer. Do not put invitation tokens or recovery evidence in logs.
