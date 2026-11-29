# Plan v1.1 Governance Amendment A1 — approval record

**Status: APPROVED** (ledger event [L-024](../../source-of-truth/APPROVAL_LEDGER.md)), effective **2026-11-29 04:07:35 UTC**, **not retroactive**.

The approved files, [`GOVERNANCE_AMENDMENT.md`](GOVERNANCE_AMENDMENT.md) and [`CROSSWALK.csv`](CROSSWALK.csv), are kept **byte-identical** to the content that was approved. That keeps the manifest hash valid, so their text still carries the pre-approval banner "PROPOSED — NOT APPROVED". **This record and L-024 are the authoritative approval status.** This file is not listed in the manifest and does not change the approved identity.

## Verification

| Item | Value |
| --- | --- |
| Approval | [PR #24 comment 7250463529](https://github.com/globiqq/globiq-platform/pull/24#issuecomment-7250463529) by the Founder / Backend Lead (`mohamedayman12oo54-cmd`, the repository owner account), 2026-11-29 04:07:35 UTC |
| Approved manifest SHA-256 (quoted in the comment) | `abe159866bae322c857b38dee181072f064e8a99d92b697cde302d3acb892779` |
| Manifest SHA-256 at PR head `7cfc7f9` (re-hashed from the Git blob) | `abe159866bae322c857b38dee181072f064e8a99d92b697cde302d3acb892779`: **identical** |
| PR head when approved | `7cfc7f9`. There was no commit between the proposal and the approval. |
| CI on `7cfc7f9` | Backend harness [46222609567](https://github.com/globiqq/globiq-platform/actions/runs/46222609567) (`backend-harness`, `test-db-lifecycle`) and Docs integrity [46222609481](https://github.com/globiqq/globiq-platform/actions/runs/46222609481): all succeeded |
| Continuing integrity | CI verifies the manifest on every run (`scripts/docs_integrity/baseline/embedded-manifests.tsv`). Editing either approved file fails the check. |
| Base | Plan v1.0 (L-023), unchanged in its protected tree |

## What the approval confirms (from the comment)

- Mandatory independent human code review is replaced by Founder-Led Verification, FLV-1 to FLV-9.
- The Founder accepts the documented residual risks of the solo-maintainer workflow, including the absence of an independent technical reviewer.
- Historical independent-review statuses stay **NOT_PERFORMED**.
- **AG-16 stays OPEN** as a factual status, and is no longer a mandatory engineering gate.
- Security-sensitive code stays subject to the FLV-7 requirements: applicable P0 tests, PostgreSQL integration evidence, fail-closed authorization, audit verification and per-WP risk acceptance.
- Product maker-checker independence, business authority, legal and data rights, emergency recovery requirements and release gates are unchanged.
- The Plan v1.0 baseline and the historical approval records are preserved.

## Unresolved, and not overridden by this approval

| ID | Requirement that still applies |
| --- | --- |
| C-1 | D1: "bypass tests and code review for internal worker command paths". FLV satisfies this only when the Founder's verification record explicitly covers those paths (FLV-7f). Any reading that requires independent review needs a separate L2 D1 change. |
| C-2 | Two-person emergency recovery (D1 DEC-14, AG-11). Live recovery stays blocked. |
| C-3 | QA-owned approvals (DOR oracle approval, GQ-03 owner, the QA part of R3, S5 QA evidence). Out of scope; decided per task in the WP authorization event. |
| C-4 | S5 "code review and signoff" for the real-data gate. Stays OPEN and blocked. |
| C-5 | Data, provider and legal rights. No governance amendment can create them. |
| C-6 | Self-adoption. The amendment was approved by the person it relieves of independent review. This approval is not independent. |

## Not decided by this approval

- **M0 exit:** stays **PENDING**. It may be proposed under FLV-8 as a separate decision.
- **WP-M1-01:** **NOT AUTHORIZED**. No framework is selected, and no production deployment is permitted.
- **Follow-up documentation:** at approval time, `CONTRIBUTING.md` review rules (R-001), the PR template and `CLAUDE.md` still used the v1.0 review wording. A separate PR (branch `docs/flv-governance-alignment`) aligns them. Where any guidance differs, v1.1 governs from the effective time, as stated in L-024.
