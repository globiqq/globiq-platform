# M0 exit record — DRAFT

> **DRAFT — NO DECISION IS RECORDED YET.** This record collects the M0 evidence and proposes decision wording. The Founder's decisions take effect only when the Founder posts a dated approval comment on the closeout PR. They are then appended to the [approval ledger](APPROVAL_LEDGER.md) as new events. Until then, Plan v1.0 acceptance stays **PENDING** (L-001), M0 has **not exited**, and WP-M1-01 is **NOT AUTHORIZED**.

| Field | Value |
| --- | --- |
| Milestone | M0, increment A: source ledger, repository governance, harness, synthetic fixtures, reproducible environments |
| Reviewed commit | `main` at `1db773b` (merge of PR #22), 2026-11-29 |
| Prepared by | Claude Code, at the instruction of Mohamed Ayman (Founder / Backend Lead). AI preparation is assistive only and is not a review. |
| Independent review (GQ-12) | **NOT_PERFORMED**. Gate AG-16 (independent human review availability) stays **OPEN**. |

## 1. Evidence

### Work Packages

| WP | Authorization | Acceptance | PR → merge commit |
| --- | --- | --- | --- |
| [WP-M0-01](WP-M0-01_EXECUTION_RECORD.md) source pins and ledger (`R0-DOCS`) | L-002 | L-008, `ACCEPTED_UNDER_W-001` | #4 → `2a0b133` |
| [WP-M0-02](WP-M0-02_EXECUTION_RECORD.md) branch and review governance | L-010 | L-013, `ACCEPTED_UNDER_R-001` | #5 → `e249186` |
| [WP-M0-03](WP-M0-03_EXECUTION_RECORD.md) test and contract harness (`R1-TEST-TOOL`) | L-014 | L-016, `ACCEPTED_ON_OWNER_VERIFICATION` | #14 → `d4d01f1` |
| [WP-M0-04](WP-M0-04_EXECUTION_RECORD.md) synthetic fixtures and reference oracles (`R1-TEST-TOOL`) | L-017 | L-020, `ACCEPTED_ON_OWNER_VERIFICATION` | #19 → `954c0dd` |
| [WP-M0-05](WP-M0-05_EXECUTION_RECORD.md) local and integration environments (`R1-TEST-TOOL`) | L-021 | L-022, `ACCEPTED_ON_OWNER_VERIFICATION` | #22 → `1db773b` |

Every acceptance records GQ-12 as **NOT_PERFORMED** and uses evidence class `EXECUTED_REFERENCE_ONLY`. All five PRs were merged by the maintainer with merge commits.

### CI on `main` at `1db773b` (push event)

| Workflow | Run | Jobs |
| --- | --- | --- |
| Backend harness | [46207990583](https://github.com/globiqq/globiq-platform/actions/runs/46207990583) | `backend-harness` success; `test-db-lifecycle` success |
| Docs integrity | [46207990578](https://github.com/globiqq/globiq-platform/actions/runs/46207990578) | `docs-integrity` success; the "Main guard" step **ran and passed** |

A local `python scripts/dev/devenv.py smoke` on `1db773b` also exited 0: the config check, six docs-integrity checks and the harness (`REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`). All 103 planned product tests are **NOT_RUN**.

### Plan v1.0 identity

| Item | Value |
| --- | --- |
| Pin key | `plan_v1` in [`SOURCE_PINS.csv`](SOURCE_PINS.csv) |
| File manifest | `FILE_MANIFEST_SHA256.csv`, SHA-256 `d7e0491b0731bdef437c2ab034fd535415334705dad2d835b8365d61baece6f4`. Re-hashed from the Git blob on 2026-11-29; it matches the pin. The source-inventory check confirms every listed file. |
| Upstream package | `Backend-Implementation-Plan.zip`, SHA-256 `1f866ef177a4c6c7402709198cb9b845e77adea41ca0f05a7bf9a9260c9f6496`. Verified locally on 2026-11-28 (see the [source-of-truth README](README.md#upstream-zip-verification-outside-ci)). |
| Architecture reviewed with it | `arch_package`, `Backend-Architecture.zip`, SHA-256 `345bf688840010038434a3a7387eeefbc43606ea3e0c61f6c7807ade3495ca75` |

## 2. Exit criteria

The plan's M0 exit proof is in [`04_MILESTONE_ENTRY_EXIT_AND_NO_GO.md`](../Backend-Implementation-Plan/02_Work_Breakdown/04_MILESTONE_ENTRY_EXIT_AND_NO_GO.md) and [`03_MILESTONE_GO_NO_GO.md`](../Backend-Implementation-Plan/04_Final_Handoff/03_MILESTONE_GO_NO_GO.md).

| Criterion | Evidence | Status |
| --- | --- | --- |
| Verified source SHA and approval ledger | WP-M0-01; source-pins and inventory checks green on `1db773b` | **MET** |
| Protected-branch or manual controls | WP-M0-02: documented manual merge gate and `main-guard`; branch protection is unavailable on GitHub Free | **MET**, with accepted risk L-012 |
| Reproducible test harness | WP-M0-03 | **MET** (reference only) |
| Permitted synthetic fixtures | L-015, L-018. The catalog source stays NOT_QUALIFIED (L-019). | **MET** for Backend test use |
| Reproducible environments | WP-M0-05; CI PostgreSQL lifecycle verified | **MET**; local database `BLOCKED_ENV` |
| "Founder signs plan" (M0 gate) | L-001 | **NOT MET**: PENDING |
| "Each exit requires evidence and independent review" | GQ-12 NOT_PERFORMED on all five WPs | **NOT MET**: needs the exception in section 3 |

**Recorded deviation: entry order.** The M0 entry condition is "Source pinned / Stage12 plan signed", and its NO-GO is "No agent execution until all Stage12 planning accepted". M0 work ran before Plan v1.0 was accepted, under task-scoped go-aheads (L-002, L-010, L-014, L-017, L-021). Accepting the plan later does **not** retroactively authorize that work. Each WP stands on its own authorization and acceptance events.

## 3. Change-control check

[`09_CHANGE_CONTROL_AND_POLICY_EXCEPTIONS.md`](../Backend-Implementation-Plan/03_Agents_Team_Quality/09_CHANGE_CONTROL_AND_POLICY_EXCEPTIONS.md) lists "missing independent human reviewer" as a change-control trigger, and its Exceptions rule says:

> Document waivers only for non-critical tooling issues with authorized human impact acceptance and expiry/retest date. **No waiver for cross-tenant disclosure, unauthorized real data, falsified execution evidence, maker-checker bypass or unqualified protected state mutation.**

[`11_PLAN_CHANGE_CONTROL.md`](../Backend-Implementation-Plan/04_Final_Handoff/11_PLAN_CHANGE_CONTROL.md) adds that "any exception requires actual authority, compensating controls, expiry and follow-up", and gives the minimal exception fields used below.

**Finding: a narrowly scoped exception is permitted.** All M0 changes are documentation, governance configuration and test tooling (`R0-DOCS` and `R1-TEST-TOOL`). There is no product code, auth, tenant or rights logic, migration, real data or provider egress, so none of the non-waivable categories applies. The exception records the Founder's impact acceptance only. It never marks GQ-12 as performed or passed.

**What the exception cannot do.** It cannot cover protected code, sensitive policy code, any WP-G gate or any non-waivable category. It cannot extend W-001, which expired (L-009) and covered WP-M0-01 only. **So M0 can exit only conditionally**; an unconditional exit is not available.

## 4. Proposed decisions (not yet recorded)

On the Founder's approval comment, the closeout commit would append these events. The ledger IDs assume no other event is added first.

### L-023 — Plan v1.0 Founder acceptance (supersedes L-001)

> **Decision:** ACCEPTED AS IMPLEMENTATION PLANNING BASELINE.
> **Actor:** Mohamed Ayman (Founder / Backend Lead).
> **Evidence:** the Founder's dated approval comment on the M0 closeout PR.
> **Accepted package:** Plan v1.0, manifest SHA-256 `d7e0491b…baece6f4`, ZIP SHA-256 `1f866ef1…0c9f6496` (pin `plan_v1`).
> **Effective:** from the UTC time of that comment. **Not retroactive:** it does not authorize, ratify or re-accept any work done before that time. M0 WPs stand on their own events (L-002 to L-022).
> **Scope:** Backend synthetic implementation planning only. It does not grant data rights, approve vendors or ADRs, select a framework, change any D1 or ADR status, or release software. It does not authorize WP-M1-01 or any WP. The plan's separate future decisions stay separate.
> **Independent reviewers and capacity:** none assigned; AG-16 stays OPEN.
> **Original record:** [`FOUNDER_APPROVAL_RECORD.md`](../Backend-Implementation-Plan/00_GOVERNANCE/FOUNDER_APPROVAL_RECORD.md) stays unchanged and still reads PENDING. This event supersedes L-001 in the ledger, as L-001 permits.

### L-024 — Exception W-002: M0 exit without independent review

| Field | Proposed value |
| --- | --- |
| Exception | W-002 |
| Original requirement | GQ-12 independent human review, and "Each exit requires evidence and independent review" (`03_MILESTONE_GO_NO_GO.md`) |
| Requested deviation | Exit M0 on the owner verification already recorded per WP (L-008, L-013, L-016, L-020, L-022), with GQ-12 recorded as NOT_PERFORMED. Also record, without authorizing, the entry-order deviation in section 2. |
| Why | No eligible independent Backend reviewer exists; AG-16 is OPEN. |
| Risk tier | `R0-DOCS` and `R1-TEST-TOOL` only |
| Alternatives | Hold M0 as `BLOCKED_REVIEWER` until a reviewer is available. |
| Affected tests | None. No test is skipped or loosened; the 103 product tests stay NOT_RUN. |
| Data rights | Synthetic only (L-015, L-018); the catalog source stays NOT_QUALIFIED (L-019) |
| Compensating controls | Green CI on every final PR head and on `main`; `main-guard`; protected-tree and pin checks; dated owner verification on each PR |
| Rollback | None needed; documentation-only. Revert by a superseding event. |
| Approver | Mohamed Ayman (Founder / Backend Lead), not independent |
| Expiry | **Proposed:** the earlier of the first authorization of any WP that changes sensitive protected code, or **2027-03-31**. It cannot be extended by editing; a new exception needs a new event. |
| Retest | Retrospective independent review of PRs #4, #5, #14, #19 and #22 when an eligible reviewer is available. |
| Release implication | None. No release, demo or pilot. |
| Plan version | Unchanged (v1.0). No plan edit. |
| Never covers | Any M1+ work, protected or sensitive policy code, migrations, auth, tenant or rights logic, any WP-G gate, D1 or ADR status, or any non-waivable category |

### L-025 — M0 conditional exit

> **Decision:** M0 `EXITED_CONDITIONALLY` (independent review NOT_PERFORMED, under W-002).
> **Conditions:**
> 1. GQ-12 stays **NOT_PERFORMED** and AG-16 stays **OPEN**. This exit never marks independent review as performed or passed.
> 2. **No WP that changes sensitive protected code may be authorized** until a separate review decision is recorded for it. That covers auth, tenant or role logic, rights, maker-checker, migrations and protected state mutation. The decision must name an eligible independent reviewer or a qualifying exception. Owner verification alone does not qualify.
> 3. The items in section 5 are carried forward as open and non-blocking for M0.
> **Does not:** authorize WP-M1-01 or any M1 work, select a framework, or change any D1, ADR or gate status. M1 entry still needs its own WP authorization event.

## 5. Carried forward (open, non-blocking for M0)

| Item | Source |
| --- | --- |
| Retrospective independent review of PR #4 (W-001 retest), now within the W-002 retest | L-008, L-009 |
| Admin access held by two other accounts; no branch protection on GitHub Free | L-012 |
| DevOps (Samar) handoff of the environment | L-021, L-022 |
| AI/Data (Ragab) handoff of the synthetic fixtures | L-017, L-020 |
| Local PostgreSQL `BLOCKED_ENV`; runner PostgreSQL client versions recorded, not pinned | L-022 |
| Catalog source NOT_QUALIFIED (needed from M5, gate GQ-15) | L-019 |
| A Cloudflare Pages integration deploys previews for every PR, including backend-only PRs | Observed on PRs #19 and #22 |

## 6. Gates that stay unresolved

- **AG-01** final plan acceptance: resolved in the ledger only once L-023 is recorded. **AG-02** source index and **AG-03** merge control have M0 evidence (WP-M0-01, WP-M0-02), but the protected register still reads OPEN.
- **AG-16** independent human review availability: **OPEN**. It becomes blocking for sensitive protected code (L-025 condition 2).
- **AG-04** framework A/B, **AG-05** PostgreSQL tenant proof, **AG-06** Stage 9 runtime validation: OPEN, for M1 and M2.
- AG-07 to AG-13: BLOCKED as recorded. AG-14: DEFERRED. AG-15 and AG-17: OPEN.
- `FOUNDER_APPROVAL_RECORD.md` and the protected registers keep their original values by design. The ledger is where the actual state lives.

## Closeout

*Pending the Founder's approval comment on the closeout PR.*
