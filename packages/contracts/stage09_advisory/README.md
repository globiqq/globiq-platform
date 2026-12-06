# Stage 09 advisory boundary contract — CANDIDATE (not approved, not published)

**Status: candidate, per [`packages/contracts/README.md`](../README.md): "no contract is approved or published here yet". Nothing in this folder is a Backend approval, a verification or a risk acceptance, and nothing in it grants the Backend or any reviewer new authority.** It is the machine-verifiable form of the Phase 02 work; the specification, mapping rules and open decisions are in `docs/05-contracts/stage-09-human-review/phase02/`.

## What it is
A small, versioned boundary that lets a Stage 08 `cmp-0.1` result be **checked and represented as advice** at the Backend boundary:

| File | Purpose |
|---|---|
| `advisory-boundary.schema.json` | JSON Schema (draft 2020-12) of the advisory document, version `stage09-advisory/1` |
| `source.py` | `validate_source()`: structural and semantic checks of a `cmp-0.1` result (stable error codes) |
| `vocabulary.py` | the five-status mapping taxonomy and the explicit, deterministic mapping rules |
| `adapter.py` | `adapt()`: pure conversion of a valid result into an advisory document; invalid input yields errors and **no** document |

Standard library only. No I/O, network, database, clock or randomness; it never calls the Backend, never writes, never generates a Backend id.

```python
import sys; sys.path.insert(0, "packages/contracts")
import json, stage09_advisory as s09
result = s09.adapt(json.load(open("path/to/some.cmp.json", encoding="utf-8")))
result.valid        # False -> result.errors lists {"code", "path", "message"}; result.advisory is None
result.advisory     # a document that validates against advisory-boundary.schema.json
```

## What it guarantees
* **Advice, never authority.** Every document carries `authority.class = ADVISORY_NON_AUTHORITATIVE` with `backend_comparison_run`, `backend_finding`, `human_review_completed` and `relationship_independently_verified` all constant `false`, and `granted_authority = NONE`. The schema rejects any other value and any approval-like attribute (`approved`, `verified`, `certified`, `compliant`, `decision`, `success`, `disposition`, `approved_by`, `verified_by`) anywhere.
* **Original semantics preserved.** Raw, interpreted and normalized values, extraction states, outcomes, reason codes, qualifiers and evidence ids are copied verbatim. Absence stays absence (never `0`), ambiguity stays ambiguity, unverified stays unverified, `processed` is never `approved`, `MISMATCH` is never a Backend finding.
* **Unresolved stays explicit.** Each mapping is `MAPPED`, `UNMAPPED`, `UNSUPPORTED`, `POLICY_BLOCKED` or `REQUIRES_DECISION`. `packing_slip` is `POLICY_BLOCKED` (owner decision Q8) and is never `PACKING_LIST`. The Backend document-version binding is always `UNRESOLVED` with `document_version_id: null`.
* **Strict inputs.** Unknown source contract versions, malformed or missing digests, bad evidence ids, a relationship claimed as verified, and decision-like keys are rejected before anything is produced.

## Versioning policy
* The advisory version is `stage09-advisory/<N>`. The schema fixes it with a constant, so a document of any other version is **rejected, not interpreted**.
* The schema is closed (`additionalProperties: false`). Adding, removing or retyping any property, or adding a mapping status, is a **breaking change** and requires a new `N`, new tests and consumer review. There is no "compatible minor" within a major.
* Only the source contract `cmp-0.1` is accepted. Supporting another source version means new code and tests; nothing is guessed for an unknown version.
* Backwards compatibility is not promised while the contract is a candidate. Publishing it needs the Founder's decision on D-01, D-04 and D-05 (see the Phase 01 decision sheet).

## Tests
`python3 -m unittest discover -s tests/contracts/stage09_advisory -v` (44 tests; needs `jsonschema` for the schema cases, which are skipped without it).
