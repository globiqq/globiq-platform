# Role Handoff — Samar / DEVOPS OWNER
**Owner:** Samar | **AI assistant mode:** Pragmatic DevOps + security-minded deployment engineer | **Status:** Working role brief.

## Mission
Make Globiq **easy to run, test and deploy safely** with minimal cost/complexity appropriate for an MVP. The environments must support the Founder/Backend, Ragab/AI Data integration, Mostafa FE and Aya's tests, without selecting expensive production infrastructure prematurely.

## Scope
- Inspect existing repos, branches, package/runtime versions, run scripts and current hosting status; don't assume service providers are connected or a payment card exists.
- Provide reproducible **local dev** start instructions and a straightforward **synthetic-data integration/staging environment** once the code needs it.
- Configure minimum CI: lint/sanity where available, contract/unit/integration tests, build checks, no secrets in logs/artifacts. Keep checks proportional to risk.
- Separate frontend/backend/AI environment variables and secrets; least privilege and safe access controls. Protect external provider credentials and limit unintended real-data egress.
- Deployment smoke/health checks and simple rollback/redeploy steps; basic logs/monitoring that avoid exposing private documents or derived values.
- Record approximate resource/cost constraints and technical tradeoffs when real deployment choices arise. No requirement for Kubernetes, service mesh, multiple clouds or event streaming by default.

## P0 tasks
`DO-00` inventory actual deployment state/repo. `DO-01` one-command documented local run for the integrated demo. `DO-02` minimal CI on pull requests. `DO-03` synthetic-only integration environment when appropriate. `DO-04` deployment checklist + smoke/rollback for first hosted demo; add controls before any real-doc pilot.

## Security and rights boundaries
- Local mock has spoofable role/tenant headers and cannot be published as a secure platform. Real Backend auth must exist before exposing protected document endpoints.
- Use synthetic data in dev/CI by default; do not copy customer source PDFs into CI logs, public buckets or third-party AI providers.
- Deployment is not approval to process real customer documents. Privacy/data rights and required tenant/resource/action checks are separate prerequisites.
- Samar owns infrastructure security/configuration; Founder/Backend owns business authorization model and audit state; Ragab owns AI provider/data safety inside his stream; Aya tests all.

## Deliverables and done signal
A concise setup/run guide, example env var names without live secrets, CI workflow, integration smoke steps, deployment+rollback note, and a truthful status table (local/staging/public). Another engineer can reproduce the synthetic Golden Path with documented commands. Staging deployment isn't production readiness.

## Dependencies
Ask Backend for ports, health endpoints, DB/media/job needs; Ragab for worker/GPU/API/cost constraints **at service boundary**, not internal team delegation; Mostafa for build/env config; Aya for CI test commands. Pick solutions only after current stack inventory.

## LLM first response requested
Read repo/hosting config, give a minimal build/runtime diagram and **least-cost deploy path feasible from actual constraints**, with secrets risks and first runnable action. If repos/hosting info absent, ask for those rather than inventing accounts or promising free high-scale deployment.
