# Change control, escalation and exceptions

## Levels
- **L0**: within approved task interfaces/test-only refactoring; lead may approve small adjustments with evidence; still independent review as needed.
- **L1**: proposed ADR/framework/schema/API contract change; record impact/alternatives and owner signoff before affected implementation; no automatic architecture acceptance.
- **L2**: D1 accepted policies, role/right eligibility, commercial rule authority, sensitive data, external provider egress, emergency recovery; stop affected operation and seek eligible founder/business/rightsholder and security/QA approval. No technical agent substitute.
- **L3**: live data exposure/security incident or possible secret exfiltration; stop related work, contain privately, notify designated human, revoke/rotate and preserve audit where appropriate.

## Trigger examples
Conflict between D1 and a draft SQL migration; new endpoint to close Finding; plan to claim a synthetic vendor as verified; new stage-independent real document OCR; 'temporary' allow on unknown hold; missing independent human reviewer; deleting tests to green CI; unapproved external package or GitHub action; dataset rights unresolved.

## Escalation packet
Task/WP ID, blocked decision ID, source/status/hash, action proposed, current denial, risk and affected resources/users, possible alternatives, test failures, recommended safe default, signatory identity/scope/time and reopened dependencies. If no signed decision, remain blocked. Agent may not pre-fill a signature or commit authority status.

## Exceptions
Document waivers only for non-critical tooling issues with authorized human impact acceptance and expiry/retest date. **No waiver for cross-tenant disclosure, unauthorized real data, falsified execution evidence, maker-checker bypass or unqualified protected state mutation.** All architecture changes versioned, with backward compatibility and test plan.
