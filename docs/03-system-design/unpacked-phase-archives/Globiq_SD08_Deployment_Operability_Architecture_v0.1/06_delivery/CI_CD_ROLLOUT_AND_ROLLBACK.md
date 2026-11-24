# Deployment and release strategy — candidates only

## Pipeline stages to evaluate
Source peer review → reproducible build / dependencies/license and secrets checks → unit+static module boundary tests → contract/schema compatibility → permission negative tests on synthetic data → deploy to isolated test → smoke including rights-at-effect, unknown-outcome and cross-tenant denial → human change decision → progressive or simple release → monitor user-facing SLI and integrity signals → hold/rollback when violated.

## What to version
Application build, module port contracts, schema migrations, queue envelope versions, policy decision semantics, rights classifications, AI pipeline/model revision if used, source evidence schema and dashboard rule version. A code rollback cannot undo a database migration or external commercial effect: plan compatible expand–migrate–contract transitions, isolate unknown-effect attempts, and specify manual reconciliation.

## Deploy selection
- D-1: simple one-unit restart/rolling release if stateful dependencies safe; health probes and rollback required.
- D-2: worker/core version compatibility and queue drain/hold plan; recheck old jobs after rights change.
- D-3: independent AI worker release only after API/event contract tests, sandbox rights and fallback verified.
- Canary/blue-green can lower rollout blast radius, but need infrastructure, data migration compatibility and sufficient traffic to evaluate; they are techniques, not mandated platforms (EXT-07).

## Stop/rollback criteria (non-numeric until approved)
Cross-org disclosure, unauthorized action, loss of evidence lineage, unknown effect incorrectly marked delivered, revoked grant executed, or failed historical reconstruction => immediate stop and security/business review. Technical error/latency thresholds require qualified SLO and safe rollback path.

## Required release evidence
Commit/build digest; reviewed source changes; migration plan; contract compatibility result; synthetic negative tests; operator and security approvals where applicable; canary result; rollback instructions; incident contact. **None of these tests are marked executed in SD-08.**
