# Security policy — early engineering repository

## Status
Globiq is at the architecture/repository-foundation stage and **is not a released production service**. No production support or guaranteed vulnerability-response SLA is claimed.

## Private vulnerability reporting
Do **not** disclose security weaknesses, credentials, customer data or exploitation details through a public issue, PR, or discussion.

- If GitHub Private Vulnerability Reporting is enabled for this repository, use its private report mechanism under **Security and quality**.
- Otherwise, contact an organization owner using a previously agreed private communication channel. **A verified dedicated security email has not yet been established**; do not invent one or post sensitive details in public issues.
- If secrets or sensitive documents are exposed, immediately coordinate containment with the repository owner, revoke/rotate credentials as appropriate, review access, and assess Git history.

## Engineering security boundaries
- Server-side authorization and tenant isolation must be enforced independently of AI model output, UI checks and monitoring.
- Apply least privilege to GitHub access, CI tokens, deployments, data storage, OCR and model providers.
- Treat uploads, document text, prompts, retrieved pages and tool outputs as untrusted data. Agent instructions are not authorization.
- Avoid logging confidential document content or credentials; decide retention, access and deletion for any future pilot.
- Use approved synthetic or consented data only; do not assume permission to train on customer documents.
- Verify dependency sources/licenses; pin and restrict CI privileges where appropriate.

## Open governance decisions
Security contact, incident-response owner, retention/deletion policy, data residency, approved external providers, vulnerability response targets, branch protection and deployment security checks are **not yet approved**.
