# D1 Identity, Membership, Admin Grant & Recovery Control Model

**Accepted foundation:** DEC-01…20. **Details below marked candidate** unless explicitly adopted. No actual identity provider or account recovery operation implemented.

## 1. Identity model
- Stable `User` identity distinct from `Membership` and human-person resolution; multiple user accounts may correspond to the same person, so two account IDs never prove independence.
- Single **ACTIVE membership across organizations** in MVP. Historical, invited/suspended/removed memberships may coexist only subject to explicit lifecycle policy; cannot create two active memberships through race.
- `AdminGrant` is non-inheriting authorization for membership management; `OperationalRole` is optional. Admin-only user cannot read or approve private trade documents. Admin+Contributor exercises Contributor rights from role only, with rights guard.
- Org creation founder bootstrap: system issues Admin Grant+Contributor; no general self-assign endpoint. Remove/lock founder in ordinary operation must not strand organization without an admin path.

## 2. Secure onboarding and role mutation
**Create Organization:** allocate org and founder membership atomically with trusted identity and bootstrap audit; guard duplicate active membership.

**Invite:** Admin only, choose Viewer/Contributor/Reviewer preset, invitation bound to org/recipient, expiration and acceptance constraints (specific TTL TBD), no ordinary invitation Admin Grant; audit. Do not leak another org's membership when invitation conflicts with uniqueness.

**Change role:** only ACTIVE non-admin target, different user than actor; re-check active Admin Grant, target and expected role revision at commit. No self role change; if target holds Admin Grant, separate secure flow applies. Historical ReviewEvents retain old membership and effect-time role; change is prospective.

**Suspend/remove:** non-admin target through ordinary Admin flow; admin-holder through secure flow; last-admin guard. `SUSPENDED` account cannot execute protected actions through that membership, but does not imply physical deletion of history. `REMOVED` is terminal. A rejoining user has a NEW Membership ID, not a reverted removed one.

**Reactivate suspended:** re-evaluate whether prior role still valid, re-evaluate single active membership, account security lock and any revoked grant independently. Do not auto-restore Admin Grant. Whether admin is permitted to initiate/execute each part of reactivation beyond DEC-18 needs a guard review; recommended separately permissioned action and event.

## 3. Last-admin containment vs emergency recovery
A security **containment lock** prevents compromised principal from exercising authority immediately without necessarily deleting its Admin Grant record, which may remain historically active but ineffective because account lock takes precedence. Protect last admin from normal removal and auto-promotion of unrelated users.

**Manual emergency recovery requires:** verified person identity AND current organization authority, two distinct qualified humans (verifier and approver), immutable exact recovery plan, independent approval, approver execution at effect-time, required audit and reconciliation. No self-verification or same-human via alternate accounts. No privileged universal support account; service operators do not inherit organization/commerce authority.

## 4. Recovery target and grant
- Existing current Membership (may be suspended subject to role/status/security requalification); do not automatically restore previously revoked Admin Grant.
- New verified organizational representative: create valid fresh membership and **Admin Grant only**, with OperationalRole `NONE` until separately assigned under correct policy. No transfer of another org ACTIVE membership.
- Recovering User with previously REMOVED membership cannot mutate old member record; create new membership under authorized recovery, maintaining historical person refs.
- Exact target and actions approved in plan, bound to version. No approver edits a plan during execution; change demands new verification/approval.

## 5. Recovery safety and logical proof
```text
ContainCompromisedUser (security-sensitive):
  verify containment authority and qualifying risk evidence
  lock effective operations immediately; audit and monitor

VerifyRecoveryPlan (human A):
  verify target stable person and independent org authority;
  freeze exact proposed actions and expected revisions; audit

ApproveAndExecuteRecovery (human B != human A != beneficiary where conflict):
  revalidate plan, source, purpose, member status and uniqueness,
  existing grants, identity/authority proof and security lock
  execute ONLY exact immutable approved actions with one-time guard
  commit recovery change + audit and recover unknown outcome on timeout
```
Whether verifier/approver must also be outside organization, how organizational authority is independently proven and how identities are assured are **not** supplied. Do not fill with simple email confirmation as purportedly sufficient.

## 6. Important unavoidable solo-workspace limit
A solo Founder cannot satisfy DEC-14 independently through two accounts controlled by the same human. For an MVP synthetic workspace, document recovery as **not operationally enabled until two competent independent humans and proofs exist**, and rely only on safe containment/operational backup as technically possible. Never claim emergency recovery capability merely because a UI form exists.

## 7. Threat & negative tests
- Last Admin removed/suspended via ordinary member tool: denied/special secure flow.
- Founder tries self-promote to Reviewer or self-change: denied.
- Admin tries change a different admin-holder's role through normal endpoint: denied.
- Suspending a Contributor during upload/review/compare: no new protected effect after suspension.
- Removed member rejoined with same user/old maker provenance: maker-checker still denies own old version.
- Two accounts same human used as verifier+approver: independence fails.
- Recovery of another org current ACTIVE member: blocked until valid membership change; no hidden transfer.
- Approved recovery plan modified by approver in transit: revision/signature mismatch, no execution.
- Timeout after executing recovery: reconcile before second effect; no multiple uncontrolled grant events.
- Compromised Admin account locked while sole admin: containment survives, recovery remains independently verified rather than auto-unlocked.

## 8. Escalations for real pilot (material)
1. Identify competent recovery verifier and approver humans + independently defensible evidence standards for organizational authority.
2. Decide whether org-wide Reviewer case access accepted in synthetic MVP (DEC-10) is also acceptable for real third-party documents or whether case-level access must be introduced.
3. Confirm invitation and upload privacy/data storage/retention rights before processing external personally/commercially sensitive data.
4. Finalize delegated representative proofs and safety operations with competent stakeholder; no legal or corporate authority can be conferred by backend role alone.
