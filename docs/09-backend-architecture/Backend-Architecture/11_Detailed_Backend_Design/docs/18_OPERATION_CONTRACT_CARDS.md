# 18 — Operation-by-operation implementation cards (all 41 source operations)

These cards **inherit Stage6 semantics**. They are not deployed APIs. Route/transport and authorization choices stay conditional; operations with BLOCKED status have no public activation.

## O01 — CreateOrganization
- **Owner:** BE-M01 / **Seams:** S01 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/organizations` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** Organization. Org + AdminGrant + Contributor membership
- **Initiator/source state:** Authenticated founder candidate; bootstrap policy.
- **Authorization guard:** Founder bootstrap, uniqueness, audit. **Additional Stage11 guard:** identity/current_membership + admin_grant + self-restrictions and last-admin transactional guard; Bootstrap auth.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** conflict, rights unknown; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O02 — IssueInvitation
- **Owner:** BE-M01 / **Seams:** S01 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/organizations/current/invitations` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** Invitation. Invited role; no admin grant
- **Initiator/source state:** AdminGrant holder; accepted D1.
- **Authorization guard:** Admin authority, target eligibility. **Additional Stage11 guard:** identity/current_membership + admin_grant + self-restrictions and last-admin transactional guard; Admin grant + active member.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** denied, duplicate invitation; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O03 — AcceptInvitation
- **Owner:** BE-M01 / **Seams:** S01 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/invitations/accept` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** Membership. One ACTIVE membership per user
- **Initiator/source state:** Invitee; accepted D1.
- **Authorization guard:** Token, person, concurrency, active org. **Additional Stage11 guard:** identity/current_membership + admin_grant + self-restrictions and last-admin transactional guard; Invitee-bound token; active-org uniqueness.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** expired, membership conflict; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O04 — ChangeNonAdminRole
- **Owner:** BE-M01 / **Seams:** S01 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `PATCH /api/v1/memberships/{membership_id}/operational-role` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** Membership. Versioned role change + audit
- **Initiator/source state:** AdminGrant holder; accepted D1.
- **Authorization guard:** Not self/admin target; effect time. **Additional Stage11 guard:** identity/current_membership + admin_grant + self-restrictions and last-admin transactional guard; Admin grant; not self/admin-holder.
- **Concurrency:** membership_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** revision conflict, denied; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O05 — SuspendOrRemoveMember
- **Owner:** BE-M01 / **Seams:** S01 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/memberships/{membership_id}/status-transitions` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** Membership. Protected state change
- **Initiator/source state:** AdminGrant holder; accepted D1.
- **Authorization guard:** No last-admin; removed terminal. **Additional Stage11 guard:** identity/current_membership + admin_grant + self-restrictions and last-admin transactional guard; Admin grant + last-admin guard.
- **Concurrency:** membership_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** last admin, conflict; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O06 — ProposeRecoveryPlan
- **Owner:** BE-M01 / **Seams:** S15 / **Kind:** COMMAND / **P0/P1:** P1.
- **Surface (candidate):** `— —` — `BLOCKED_INTERNAL_DESIGN`.
- **Business meaning:** RecoveryCase. Draft immutable scope plan
- **Initiator/source state:** Authorized recovery actor; real authority GATE.
- **Authorization guard:** Organization authority and actor identity. **Additional Stage11 guard:** identity/current_membership + admin_grant + self-restrictions and last-admin transactional guard; No real recovery case until authority proof.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** hold/denied; Stage11: DENY / POLICY_GATE; no activated endpoint.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O07 — VerifyRecoveryPlan
- **Owner:** BE-M01 / **Seams:** S15 / **Kind:** DECISION / **P0/P1:** P1.
- **Surface (candidate):** `— —` — `BLOCKED_INTERNAL_DESIGN`.
- **Business meaning:** RecoveryCase. Verified plan revision
- **Initiator/source state:** Independent verifier; real authority GATE.
- **Authorization guard:** Distinct actual person, evidence. **Additional Stage11 guard:** identity/current_membership + admin_grant + self-restrictions and last-admin transactional guard; Two humans not named.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** hold/denied; Stage11: DENY / POLICY_GATE; no activated endpoint.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O08 — ApproveAndExecuteRecoveryPlan
- **Owner:** BE-M01 / **Seams:** S15 / **Kind:** COMMAND / **P0/P1:** P1.
- **Surface (candidate):** `— —` — `BLOCKED_INTERNAL_DESIGN`.
- **Business meaning:** RecoveryCase. Exactly once approved plan
- **Initiator/source state:** Independent approver; real authority GATE.
- **Authorization guard:** No universal bypass, revision, audit. **Additional Stage11 guard:** identity/current_membership + admin_grant + self-restrictions and last-admin transactional guard; No emergency execution activation.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** hold/conflict; Stage11: DENY / POLICY_GATE; no activated endpoint.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O09 — CreateTradeCase
- **Owner:** BE-M03 / **Seams:** S01 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/trade-cases` — `PROPOSED_SCOPE_GATED`.
- **Business meaning:** TradeCase. Private case in trusted tenant
- **Initiator/source state:** Contributor or Reviewer [proposal for create]; case create role TBD.
- **Authorization guard:** Active role, rights, purpose. **Additional Stage11 guard:** org+case rights; current membership and disclosure scope; Contributor/Reviewer create role tentative.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** denied/conflict; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O10 — ListTradeCases
- **Owner:** BE-M03 / **Seams:** S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/trade-cases` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** TradeCase. Only permitted visible cases
- **Initiator/source state:** Authorized user; read projection role-qualified.
- **Authorization guard:** Rights and tenant at read. **Additional Stage11 guard:** org+case rights; current membership and disclosure scope; Tenant-scoped cursor pagination.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** not found/denied; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O11 — GetTradeCase
- **Owner:** BE-M03 / **Seams:** S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/trade-cases/{case_id}` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** TradeCase. Authorized case projection
- **Initiator/source state:** Authorized user; read projection role-qualified.
- **Authorization guard:** Do not reveal other tenant. **Additional Stage11 guard:** org+case rights; current membership and disclosure scope; Resource-specific rights.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** not found/denied; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O12 — InitiateDocumentUpload
- **Owner:** BE-M04 / **Seams:** S02 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/trade-cases/{case_id}/document-uploads` — `PUBLIC_SYNTHETIC_ONLY`.
- **Business meaning:** DocumentVersion. Scoped upload intent
- **Initiator/source state:** Contributor or Reviewer; synthetic/approved source rights.
- **Authorization guard:** Rights, file type, size, purpose. **Additional Stage11 guard:** org+case+exact version+source/derivative rights+immutable bytes/digest; Rights checked before staging.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** source not permitted; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O13 — CommitDocumentVersion
- **Owner:** BE-M04 / **Seams:** S02,S16 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/document-uploads/{upload_intent_id}/commit` — `PUBLIC_SYNTHETIC_ONLY`.
- **Business meaning:** DocumentVersion. New immutable version+maker+audit
- **Initiator/source state:** Contributor or Reviewer; accepted version invariant.
- **Authorization guard:** Exact file ref/digest, org/case, roles. **Additional Stage11 guard:** org+case+exact version+source/derivative rights+immutable bytes/digest; Atomic version + maker + audit.
- **Concurrency:** upload_intent_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** revision/unsafe upload; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O14 — GetDocumentVersion
- **Owner:** BE-M04 / **Seams:** S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/document-versions/{version_id}` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** DocumentVersion. Rights-filtered metadata only
- **Initiator/source state:** Authorized role; field/source rights TBD.
- **Authorization guard:** Separate evidence/file download grant. **Additional Stage11 guard:** org+case+exact version+source/derivative rights+immutable bytes/digest; Metadata projection only.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** denied/not found; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O15 — ReadEvidenceArtifact
- **Owner:** BE-M04 / **Seams:** S13 / **Kind:** QUERY / **P0/P1:** P1.
- **Surface (candidate):** `GET /api/v1/evidence/{evidence_id}/content` — `DISABLED_WITHOUT_RIGHTS`.
- **Business meaning:** EvidenceArtifact. Scoped evidence view not unrestricted link
- **Initiator/source state:** Qualified recipient; separate rights GATE.
- **Authorization guard:** Source/purpose/recipient authorization. **Additional Stage11 guard:** org+case+exact version+source/derivative rights+immutable bytes/digest; Read/derivative rights independent.
- **Concurrency:** read-time access and disclosure. **Idempotency:** n/a pure derivation.
- **Failure oracle:** denied/source not permitted; Stage11: DENY / POLICY_GATE; no activated endpoint.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O16 — RequestExtraction
- **Owner:** BE-M05 / **Seams:** S03 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/document-versions/{version_id}/extraction-attempts` — `PUBLIC_SYNTHETIC_ONLY`.
- **Business meaning:** ExtractionAttempt. New attempt tied to version
- **Initiator/source state:** Backend orchestration; permitted synthetic input only.
- **Authorization guard:** Rights before provider processing. **Additional Stage11 guard:** source rights, immutable version attempt, candidate-only, service identity; Durable intent; rights recheck.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** not permitted, timeout; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O17 — GetExtractionAttempt
- **Owner:** BE-M05 / **Seams:** S03,S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/extraction-attempts/{attempt_id}` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** ExtractionAttempt. Status separate from review
- **Initiator/source state:** Authorized user; limited statuses.
- **Authorization guard:** Tenant/rights projection. **Additional Stage11 guard:** source rights, immutable version attempt, candidate-only, service identity; No raw provider errors to FE.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** not found/denied; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O18 — SubmitExtractionResult
- **Owner:** BE-M05 / **Seams:** S04 / **Kind:** PROPOSAL / **P0/P1:** P0.
- **Surface (candidate):** `— INTERNAL_WORKER_ADAPTER` — `INTERNAL_ONLY`.
- **Business meaning:** FieldCandidate. Versioned immutable candidate set
- **Initiator/source state:** Authenticated AI producer; non-authoritative candidate.
- **Authorization guard:** Worker identity, attempt/version, evidence. **Additional Stage11 guard:** source rights, immutable version attempt, candidate-only, service identity; Worker credential+attempt/digest.
- **Concurrency:** attempt_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** late/unknown/invalid; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O19 — ListFieldCandidates
- **Owner:** BE-M05 / **Seams:** S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/document-versions/{version_id}/field-candidates` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** FieldCandidate. Permitted evidence-aware candidate DTO
- **Initiator/source state:** Authorized user; field rights TBD.
- **Authorization guard:** No approval by AI status. **Additional Stage11 guard:** source rights, immutable version attempt, candidate-only, service identity; Field source rights.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** denied/hold; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O20 — ProposeFieldCorrection
- **Owner:** BE-M06 / **Seams:** S05 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/document-versions/{version_id}/field-corrections` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** FieldCorrectionProposal. Correction proposal only
- **Initiator/source state:** Authorized operational actor; D1-candidate correction.
- **Authorization guard:** No original mutation. **Additional Stage11 guard:** Reviewer role, independent person from maker set, qualified rights+evidence+revision; Proposal != review.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** denied/revision; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O21 — ConfirmFieldReview
- **Owner:** BE-M06 / **Seams:** S05 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/document-versions/{version_id}/reviews` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** ReviewEvent. Append-only qualified review
- **Initiator/source state:** Independent Reviewer; accepted D1.
- **Authorization guard:** Maker set, exact version, rights, holds. **Additional Stage11 guard:** Reviewer role, independent person from maker set, qualified rights+evidence+revision; Independent Reviewer + revision.
- **Concurrency:** provenance_revision,review_revision,hold_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** self-review, hold; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O22 — ConfirmVersionScopeLink
- **Owner:** BE-M07 / **Seams:** S06 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/trade-cases/{case_id}/version-scope-links` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** VersionScopeLink. Exact pair and scoped link
- **Initiator/source state:** Independent Reviewer; accepted D1.
- **Authorization guard:** Independent of both, review refs, mapping. **Additional Stage11 guard:** Reviewer independent of both makers, exact reviewed versions and shipment/lot/line; Independent from both makers.
- **Concurrency:** review_revision,provenance_revision,hold_revision,scope_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** link invalid, review needed; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O23 — RequestComparison
- **Owner:** BE-M08 / **Seams:** S07 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/trade-cases/{case_id}/comparison-requests` — `PUBLIC_RULE_GATED`.
- **Business meaning:** ComparisonRequest. Explicit intent and scoped outcome
- **Initiator/source state:** Contributor or Reviewer; qualified rule owner GATE.
- **Authorization guard:** Exact link/rule/unit/rights/hold. **Additional Stage11 guard:** Contributor/Reviewer request, exact link and qualified rule/units, no holds; No qualified rule => NOT_RUN.
- **Concurrency:** link_revision,rule_revision,hold_revision,rights_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** not run/inconclusive; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O24 — RequestExplicitRecheck
- **Owner:** BE-M08 / **Seams:** S07,S16 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/comparison-runs/{run_id}/rechecks` — `PUBLIC_RULE_GATED`.
- **Business meaning:** ComparisonRequest. Distinct new comparison intent
- **Initiator/source state:** Contributor or Reviewer; accepted D1.
- **Authorization guard:** New version and link qualified. **Additional Stage11 guard:** Contributor/Reviewer request, exact link and qualified rule/units, no holds; Fresh intent and eligible new snapshot.
- **Concurrency:** link_revision,rule_revision,hold_revision,rights_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** not run, conflict; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O25 — GetComparisonDetail
- **Owner:** BE-M08 / **Seams:** S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/comparison-runs/{run_id}` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** ComparisonRun. Qualified detailed projection
- **Initiator/source state:** Contributor or Reviewer; rights-filtered detailed.
- **Authorization guard:** Fields/evidence rights; hold not hidden. **Additional Stage11 guard:** Contributor/Reviewer request, exact link and qualified rule/units, no holds; Contributor/Reviewer detail projection.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** denied/held; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O26 — GetComparisonLifecycleSummary
- **Owner:** BE-M08 / **Seams:** S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/comparison-runs/{run_id}/lifecycle-summary` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** ComparisonRun. Lifecycle/freshness-only projection
- **Initiator/source state:** Viewer (qualified case); accepted D1 minimal only.
- **Authorization guard:** No outcome/counts/values/ids. **Additional Stage11 guard:** Contributor/Reviewer request, exact link and qualified rule/units, no holds; Dedicated Viewer DTO.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** denied/hold; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O27 — RecordFindingFromRun
- **Owner:** BE-M09 / **Seams:** S08 / **Kind:** FACT / **P0/P1:** P0.
- **Surface (candidate):** `— INTERNAL_DOMAIN_EFFECT` — `INTERNAL_ONLY`.
- **Business meaning:** Finding. Append finding tied to run
- **Initiator/source state:** Backend qualified run; accepted finding separation.
- **Authorization guard:** No comparison outcome mutation. **Additional Stage11 guard:** finding detail access; disposition policy open; Only from qualified run; same authoritative boundary.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** invalid run; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O28 — GetFinding
- **Owner:** BE-M09 / **Seams:** S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/findings/{finding_id}` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** Finding. Finding detail if qualified
- **Initiator/source state:** Authorized Contributor or Reviewer; rights and role filtered.
- **Authorization guard:** No evidence rights inheritance. **Additional Stage11 guard:** finding detail access; disposition policy open; Restricted detail.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** denied/held; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O29 — ProposeFindingDisposition
- **Owner:** BE-M09 / **Seams:** S09 / **Kind:** COMMAND / **P0/P1:** P1.
- **Surface (candidate):** `— —` — `BLOCKED_POLICY`.
- **Business meaning:** FindingDispositionEvent. Suggestion/intent not closure
- **Initiator/source state:** Authorized operational actor [proposal]; founder GATE.
- **Authorization guard:** No implied authority to close. **Additional Stage11 guard:** finding detail access; disposition policy open; Finding disposition authority not approved.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** denied; Stage11: DENY / POLICY_GATE; no activated endpoint.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O30 — RecordFindingDisposition
- **Owner:** BE-M09 / **Seams:** S09 / **Kind:** COMMAND / **P0/P1:** P1.
- **Surface (candidate):** `— —` — `BLOCKED_POLICY`.
- **Business meaning:** FindingDispositionEvent. Closure event with reason
- **Initiator/source state:** Authorized closer TBD; founder GATE BLOCKED.
- **Authorization guard:** Role/rights unresolved; deny for now. **Additional Stage11 guard:** finding detail access; disposition policy open; No endpoint for closure until competent decision.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** not authorized; Stage11: DENY / POLICY_GATE; no activated endpoint.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O31 — SubmitProvenanceAmendment
- **Owner:** BE-M04 / **Seams:** S10 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `POST /api/v1/document-versions/{version_id}/provenance-amendments` — `PUBLIC_CONDITIONAL`.
- **Business meaning:** ProvenanceAmendment. Submitted claim, no silent maker rewrite
- **Initiator/source state:** Contributor or Reviewer; accepted D1.
- **Authorization guard:** Version and evidence rights; audit. **Additional Stage11 guard:** org+case+exact version+source/derivative rights+immutable bytes/digest; No direct maker qualification.
- **Concurrency:** provenance_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** conflict/invalid; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O32 — RecordTriageAssessment
- **Owner:** BE-M10 / **Seams:** S10,S11 / **Kind:** DECISION / **P0/P1:** P1.
- **Surface (candidate):** `— INTERNAL_QUALIFICATION_PORT` — `INTERNAL_CONDITIONAL`.
- **Business meaning:** QualificationHold. Materiality assessment
- **Initiator/source state:** Independent Reviewer; recommended deterministic+human.
- **Authorization guard:** Cannot adjudicate own conflict. **Additional Stage11 guard:** independent assessment/system proven guard, hold revision, authoritative reliance; Independent human triage; DEC-31 recommended.
- **Concurrency:** amendment_revision,hold_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** hold/denied; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O33 — ActivateProtectiveHold
- **Owner:** BE-M10 / **Seams:** S11 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `— INTERNAL_HOLD_PORT` — `INTERNAL_CONDITIONAL`.
- **Business meaning:** QualificationHold. Authoritative scoped hold+audit
- **Initiator/source state:** Qualified Reviewer or deterministic system guard; D1.31 RECOMMENDED.
- **Authorization guard:** Server-derived scope, version checks. **Additional Stage11 guard:** independent assessment/system proven guard, hold revision, authoritative reliance; Trusted rule or qualified reviewer; non-public.
- **Concurrency:** hold_revision,dependency_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** conflict/unknown; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O34 — ResolveQualificationHold
- **Owner:** BE-M10 / **Seams:** S11 / **Kind:** COMMAND / **P0/P1:** P1.
- **Surface (candidate):** `— INTERNAL_HOLD_PORT` — `INTERNAL_CONDITIONAL`.
- **Business meaning:** QualificationHold. Evidence-based resolution, remaining holds persist
- **Initiator/source state:** Independent Reviewer; accepted D1.28.
- **Authorization guard:** Actor independent, rights, revisions. **Additional Stage11 guard:** independent assessment/system proven guard, hold revision, authoritative reliance; Independent requalification, revision/audit.
- **Concurrency:** hold_revision,evidence_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** hold/conflict; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O35 — EvaluateCurrentReliance
- **Owner:** BE-M10 / **Seams:** S11 / **Kind:** DECISION / **P0/P1:** P0.
- **Surface (candidate):** `— INTERNAL_POLICY_PORT` — `INTERNAL_ONLY`.
- **Business meaning:** ComparisonReliance. Qualified/held/unknown decision
- **Initiator/source state:** Protected domain command; accepted trust invariant.
- **Authorization guard:** Authoritative holds at effect time. **Additional Stage11 guard:** independent assessment/system proven guard, hold revision, authoritative reliance; Strong effect-time authoritative check.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** unknown/held; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O36 — AssessComparisonFreshness
- **Owner:** BE-M08 / **Seams:** S16 / **Kind:** DERIVATION / **P0/P1:** P0.
- **Surface (candidate):** `— INTERNAL_DERIVATION` — `INTERNAL_ONLY`.
- **Business meaning:** ComparisonRun. Current/stale derived from dependency refs
- **Initiator/source state:** Backend trusted version fact; accepted D1 v2.
- **Authorization guard:** No auto re-check; no outcome rewrite. **Additional Stage11 guard:** Contributor/Reviewer request, exact link and qualified rule/units, no holds; Derived freshness, no auto recheck.
- **Concurrency:** read-time access and disclosure. **Idempotency:** n/a pure derivation.
- **Failure oracle:** unknown lineage; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O37 — SubmitSyntheticCatalogRelease
- **Owner:** BE-M11 / **Seams:** S12 / **Kind:** PROPOSAL / **P0/P1:** P0.
- **Surface (candidate):** `— INTERNAL_CATALOG_IMPORT` — `INTERNAL_RIGHTS_GATED`.
- **Business meaning:** SyntheticCatalogRelease. Quarantined candidate release
- **Initiator/source state:** Authenticated AI/Data producer; source rights and dataset GATE.
- **Authorization guard:** Fixture vs trade-derived distinction. **Additional Stage11 guard:** qualified fictional catalog release, source publication rights, demo labels; Only approved synthetic data provenance.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** reject unqualified; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O38 — QualifyAndPublishCatalogRelease
- **Owner:** BE-M11 / **Seams:** S12 / **Kind:** COMMAND / **P0/P1:** P0.
- **Surface (candidate):** `— INTERNAL_CATALOG_PUBLISH` — `BLOCKED_UNTIL_RIGHTS`.
- **Business meaning:** SyntheticCatalogRelease. Immutable qualified catalog release
- **Initiator/source state:** Authorized Backend + qualified rights owner; source rights GATE.
- **Authorization guard:** No real supplier/offer claims. **Additional Stage11 guard:** qualified fictional catalog release, source publication rights, demo labels; G10-11 publication/rights gate.
- **Concurrency:** release_revision,rights_revision. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** reject/hold; Stage11: DENY / POLICY_GATE; no activated endpoint.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O39 — BrowseSyntheticCatalog
- **Owner:** BE-M11 / **Seams:** S12,S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/demo/catalog` — `PUBLIC_AFTER_RELEASE`.
- **Business meaning:** FictionalProductCard. Read-only demo list, no search
- **Initiator/source state:** Visitor or authorized viewer [publication TBD]; publication scope GATE.
- **Authorization guard:** Synthetic labels, source rights. **Additional Stage11 guard:** qualified fictional catalog release, source publication rights, demo labels; No search; qualified immutable release only.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** catalog unavailable; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O40 — GetSyntheticCatalogItem
- **Owner:** BE-M11 / **Seams:** S12,S13 / **Kind:** QUERY / **P0/P1:** P0.
- **Surface (candidate):** `GET /api/v1/demo/catalog/items/{item_id}` — `PUBLIC_AFTER_RELEASE`.
- **Business meaning:** FictionalProductCard. Demo detail for qualified release
- **Initiator/source state:** Visitor or authorized viewer [publication TBD]; publication scope GATE.
- **Authorization guard:** No verified supplier claims. **Additional Stage11 guard:** qualified fictional catalog release, source publication rights, demo labels; No real supplier assertions.
- **Concurrency:** read-time access and disclosure. **Idempotency:** N/A stateless read.
- **Failure oracle:** not found; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** privacy-safe access metadata; per-purpose audit if required; P0 negative tenant/rights/version test; runtime NOT_RUN.

## O41 — RecordRequiredDecisionAudit
- **Owner:** BE-M12 / **Seams:** S14 / **Kind:** FACT / **P0/P1:** P0.
- **Surface (candidate):** `— INTERNAL_AUDIT_PORT` — `INTERNAL_ONLY`.
- **Business meaning:** AuditDecisionRecord. State change and audit commit together
- **Initiator/source state:** Protected operation owner; accepted D1/S4.
- **Authorization guard:** No raw docs in audit. **Additional Stage11 guard:** minimal mandatory audit in same transaction; redacted operational logs; Mandatory audit same protected transaction.
- **Concurrency:** current policy+resource revision at effect time. **Idempotency:** candidate; same key + digest + identity/tenant/action, reconcile unknown.
- **Failure oracle:** audit commit failed; Stage11: denied or safely absent on auth; conflict on revision; unavailable on unknown dependency; NO blind retry.
- **Audit/test:** protected state+required audit atomic; P0 negative tenant/rights/version test; runtime NOT_RUN.
