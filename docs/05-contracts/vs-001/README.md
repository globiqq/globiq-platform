# VS-001: authenticated workspace — contract baseline

**Design: approved by the product owner. Product: not implemented by this import, and every product check is `NOT_RUN`.** This page records where the contract comes from and how to use it. It grants no authority, changes no Work Package status and is not a ledger entry.

The slice is: sign in, enter my workspace, session end and sign out. The contract files are in [`packages/contracts/vs-001/`](../../../packages/contracts/vs-001/README.md). They are a byte-for-byte import of package v1.1.2. There is one copy; this page only points to it.

## What is in it

| Item | Value |
| --- | --- |
| Stories | 11: US-001, US-047, US-061, US-062, US-063, US-065, US-071, US-072, US-073, US-011, US-010 |
| Acceptance criteria | 188 traced, 187 in scope. AC-EP04-063-16 remains transferred and unfulfilled under US-049, US-051 and US-058 |
| QA scenarios | 266 (258 from the source, 8 derived), plus 49 imported QA entries |
| Verification gates | 217: 211 product gates `NOT_RUN`, 6 team-design gates accepted through the product owner |
| HTTP operations | `GET /auth/csrf/`, `POST /auth/login/`, `GET /auth/session/`, `POST /auth/logout/`, `GET /auth/context/` |

| Contract | Version |
| --- | --- |
| IC-EP01-SESSION | 3.1.0 |
| IC-EP03-CONTEXT | 1.1.0 |
| IC-EP04-061 | 1.0.0 |
| IC-EP04-062 | 1.0.0, Action Registry data 1.1.0 (59 actions; the 1.0.0 registry is kept as history) |
| IC-EP04-063 | 1.0.0 |
| IC-EP04-065 | 1.0.0 |
| IC-EP04-071 | 1.0.0 |
| IC-EP04-072 | 1.0.0 |
| IC-EP05-073 | 1.1.0 |

Start here:

- [OpenAPI 3.1 file](../../../packages/contracts/vs-001/openapi/globiq-vs001.openapi.yaml) for the wire.
- [Contract index](../../../packages/contracts/vs-001/contracts/index.json) for what is HTTP and what is an internal rule. An internal name must never appear in a response.
- [Requirements](../../../packages/contracts/vs-001/traceability/requirements.json) and [criteria to tests](../../../packages/contracts/vs-001/traceability/requirements-to-tests.csv).
- [QA by story](../../../packages/contracts/vs-001/qa/stories/) and [verification gates](../../../packages/contracts/vs-001/qa/verification-gates.json).
- [Synthetic examples](../../../packages/contracts/vs-001/examples/index.json), valid and invalid.

## Provenance

| Fact | Value |
| --- | --- |
| Package | `Globiq_VS001_Implementation_Contract_v1.1.2.zip` (not committed) |
| Package SHA-256 | `ab14bd4218783091cc4912b3bb98ba36ad5764365c3bbcb1dd5090a097db0921` |
| SHA-256 of `CHECKSUMS.sha256` | `9d2e6bacf6093db6a8c9b2edc188858ecfd9355a7e834d9178764e10729ab2bd` (covers the other 83 files) |
| Source repository | `globiqq/globiq-synq` |
| Source commit named by the package | `6e2c073ff24d57ede8c8aa345e40d26eeadd9642` |
| Approved baseline | `fb165ad48b73c05ebe951755f144eeb0708d5b25`, the merge of SynQ PR #14 |
| Tree of both commits | `60bc153e8142b30b977373f8ca5e4e0acd634f34` (identical) |
| Canonical files | 23 of 23 equal the Git blobs of the approved baseline |

Package 1.1.2 corrects the context version in the endpoint guide and OpenAPI extension. IC-EP03-CONTEXT remains v1.1.0. The five wire contracts are unchanged from package 1.0.2. See the [change register](../../../packages/contracts/vs-001/CHANGE_REGISTER.md) and [scope decisions](../../../packages/contracts/vs-001/scope/scope-alignment.json).

## Approvals, exactly as the source records them

- The product owner approved the design, including RD-US001-03, RD-US001-04 and RD-US001-05 of 2026-12-29.
- The team accepted the design through the product owner on 2026-12-29. **No individual independent review is asserted.** Independent review: `NOT_PERFORMED`.
- Each decision keeps its own status word (`approved` or `selected`) in `requirements.json`. This import promotes none of them.

**Not approved wording.** Six texts are marked `SYNQ_WRITTEN`: AC-EP03-047-04, AC-EP04-071-05, and four invariants of US-071 (Semantic Input Validation; Authorization Guards vs Business Preconditions; Complete Response Contract Validation; Frontend Error Interpretation).

**Still open in the source.** OD-EP04-02 is `partial`; OD-EP03-09 and OD-EP05-01 are `deferred`.

**Target values that still need tests before release:** the attempt limits (10 per email and 50 per source in a rolling 15 minutes) and the 3600-second session lifetime.

## Relation to other records in this repository

- The proposed decision notes N-1 (error envelope) and N-3 (frontend authentication) stay PROPOSED. They differ from this contract in places: N-1 adds a `request_id`, and N-3 signs in with a username. Only the Founder can record which text governs.
- The Backend rules of [CLAUDE.md](../../../CLAUDE.md) and [CONTRIBUTING.md](../../../CONTRIBUTING.md) apply to the implementation.

## Rules for changes

- Do not edit a file under `packages/contracts/vs-001/`. A change comes from a new approved package, imported as a whole.
- `.gitattributes` turns off line-ending conversion for that folder, so the checksums hold on every platform. To check them: `cd packages/contracts/vs-001 && sha256sum -c CHECKSUMS.sha256`.
