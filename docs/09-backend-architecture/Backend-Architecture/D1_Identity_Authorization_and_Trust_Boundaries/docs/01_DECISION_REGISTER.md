# D1 Decision Register — Authority and Status

## Conventions
`ACCEPTED/FOUNDER`: chosen in prior D1 conversation. `RECOMMENDED/ARCH`: architect recommendation, **not** an approved product change. `BLOCKED/FOUNDER`: consequential scope/rights/authority choice requiring founder or competent authority. Revisit an accepted policy only if new facts genuinely conflict with it.

| ID | Status | Decision and invariant |
|---|---|---|
| DEC-01 | ACCEPTED | User has at most one ACTIVE Organization membership in MVP; data design remains extensible. |
| DEC-02 | ACCEPTED | Onboarding supports Create Organization and Invite Members. |
| DEC-03 | ACCEPTED | Workspace Admin alone issues invitations. |
| DEC-04 | ACCEPTED | Inviter assigns initial Viewer, Contributor or Reviewer role; Admin Grant never via normal invitation. |
| DEC-05 | ACCEPTED | Existing member promotion to Admin via separate secure process, details not frozen. |
| DEC-06 | ACCEPTED | Admin Grant and optional Operational Role are separate; no inherited operational permissions. |
| DEC-07 | ACCEPTED | No user self-assignment of Operational Role; system-provisioned founder bootstrap is narrow exception. |
| DEC-08 | ACCEPTED | Founder bootstrap receives Admin Grant plus Contributor. |
| DEC-09 | ACCEPTED | Solo Preview vs independent two-person Full Review; no solo qualified approvals. |
| DEC-10 | ACCEPTED | Reviewers have organization-wide case scope in MVP, **subject to rights and object checks**, no Case Assignment. Explicit real-pilot confidentiality revisit. |
| DEC-11 | ACCEPTED | Admin can suspend/remove ACTIVE non-admin members; admin-holder targets require separate secure process. |
| DEC-12 | ACCEPTED | Last-admin protection plus independently verified emergency recovery; immediate account compromise containment distinct from removal. |
| DEC-13 | ACCEPTED | Restricted manual emergency recovery, no universal super-admin bypass; verify identity and organization authority separately. |
| DEC-14 | ACCEPTED | Two independent human recovery approvals (verifier A, approver B), no same human via multiple accounts. |
| DEC-15 | ACCEPTED | Approver executes exactly the approved immutable recovery plan, under effect-time checks and audit. |
| DEC-16 | ACCEPTED | Recovery target: existing member or new verified authorized representative; preserve single active membership constraint. |
| DEC-17 | ACCEPTED | New representative receives Admin Grant ONLY; existing member keeps own operational role if eligible. |
| DEC-18 | ACCEPTED | SUSPENDED reactivation revalidates role; no implicit restored revoked Admin Grant. |
| DEC-19 | ACCEPTED | REMOVED terminal; rejoin creates new membership and grants; stable user identity and old audit remain. |
| DEC-20 | ACCEPTED | Admin changes operational roles of other ACTIVE non-admin members only; admin-target uses secure flow. |
| DEC-21 | ACCEPTED | Exact DocumentVersion maker/checker separation. Reviewer candidate corrections are allowed, changing original document creates version and maker impact. |
| DEC-22 | ACCEPTED | Link confirmer must be Reviewer independent from both versions' maker sets, exact versions/scope. |
| DEC-23 | ACCEPTED | Contributor/Reviewer may request explicit Compare / Re-check; cannot bypass qualifying gates. |
| DEC-24 | ACCEPTED | Contributor/Reviewer eligible for detailed results; Viewer gets only qualified summary; admin-only no document rights. |
| DEC-25 | ACCEPTED | Viewer summary restricted to qualified lifecycle/freshness; no outcomes, difference counts, source values, supplier identities or evidence. |
| DEC-26 | ACCEPTED | Qualified in-platform maker provenance; unknown external supplier staff not a standalone blocker; unknown internal maker/conflict holds independence. |
| DEC-27 | ACCEPTED | Late material provenance: hold affected decisions and requalify without rewriting historic results. |
| DEC-28 | ACCEPTED | Independent qualified Reviewer leads requalification/hold resolution; conflicted reviewer cannot resolve self; genuine conflict requires new qualified human review/link. |
| DEC-29 | ACCEPTED | Authorized Contributor/Reviewer may submit amendment; independent Reviewer qualifies; submit does not mutate qualified maker set. |
| DEC-30 | ACCEPTED | Risk-qualified triage: protective holds for credible material risk, not every weak submission. |
| DEC-31 | **RECOMMENDED** | Deterministic *qualified-system* guards for provable identity/policy failures + independent human Reviewer triage for discretionary evidence materiality. No admin document override or AI-issued Hold. |

## Engineering recommendations — no new founder policy silently accepted
| ID | Status | Recommended disposition | Review trigger |
|---|---|---|---|
| E-01 | RECOMMENDED | Treat deny/unknown/revoked rights as no affected read/effect; preserve minimum permitted investigation. | Rights authority disagrees, real-document pilot. |
| E-02 | RECOMMENDED | Check identity, ACTIVE membership, role, resource, source operation rights at effect-time; never trust client org/role. | Repo implementation constraints. |
| E-03 | RECOMMENDED | Version-scoped, append-only decision events with separate current qualification/freshness axes. | Data design review. |
| E-04 | RECOMMENDED | Intake evidence as untrusted, classify/store safely, audit immutable references; human qualifier cannot hide or erase prior claims. | Retention/rights source qualification. |
| E-05 | RECOMMENDED | Case-specific qualified dependency holds must be authoritative before asynchronous projections update. | Transaction boundary/consistency tests. |
| E-06 | RECOMMENDED | Independent Reviewer human-triages meaningful ambiguity; object-level deterministic policy violations automatically block new consequential uses. | Competent rights owner; emergent false-positive pattern. |
| E-07 | RECOMMENDED | Use explicit per-role server DTO allowlists, not client-side hiding. | FE/API contract review. |
| E-08 | RECOMMENDED | For synthetic increment: prohibit external sharing/export and actual source-file download unless separately qualified; allow controlled internal review access via protected views. | Need pilot/export/download. |
| E-09 | RECOMMENDED | Reviewer only can close qualified Findings with reason; Contributor may propose a reason, no implied commercial settlement. | Founder-defined Finding operational policy. |
| E-10 | RECOMMENDED | In-process PEP/PDP logical seam fits modular-monolith *study baseline*, with per-command/resource enforcement; no gateway-only policy. | Actual repo/topology and threat tests. |
| E-11 | RECOMMENDED | Require explicit, bounded idempotency keys for sensitive commands; replay same request returns prior outcome, new rerun has new intent key. | API contract acceptance. |
| E-12 | RECOMMENDED | No production-grade emergency recovery unless named independent verifier and approver are truly available, and organization authority proof is defined. | Founder real-pilot readiness. |
| E-13 | RECOMMENDED | Audit protected commands atomically with authoritatively committed state; separate telemetry, notifications, projections. | Persistence choice and actual tests. |

## Material policy/authority gates
- **G-D1-01 Real customer pilot confidentiality:** DEC-10 organization-wide Reviewer visibility is accepted for MVP. Confirm whether real-customer pilot can actually allow all authorized org Reviewers full case access, or needs case-level isolation. **Existing synthetic scope continues under current policy; do not unilaterally revoke DEC-10.**
- **G-D1-02 Recovery trust/governance:** DEC-14 requires 2 distinct human approvers with independent qualification. Who are they, who verifies the organization's authority, and what is the evidence standard? Without them, deny actual recovery; never create an emergency support superuser.
- **G-D1-03 Rights/real documents:** qualified use/retention/provider/disclosure rights and independent oracle are not granted by these documents; require explicit competent approval for real uploads.
- **G-D1-04 Finding disposition/export:** exact business roles for `close finding with reason`, protected file download and external sharing need founder+rights-owner decision before exposure. Candidate synthetic defaults are deny (except Reviewer internal finding closure proposal).

## Change discipline
Any change to accepted DEC-01…30 needs a new explicit founder decision with rationale, source conflict and affected contracts/tests; proposed E rules can be adopted/revised during backend design review by accountable owners provided they do not change product/access/rights boundaries.
