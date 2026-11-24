# Architecture Decision Records (ADRs)

An ADR records **one consequential engineering decision**: context, options, trade-offs, authority, status, consequences and conditions to revisit. ADRs do not silently override business-analysis requirements or founder decisions.

## Status vocabulary
`Proposed` → `Accepted` (with accountable approver) → `Superseded` or `Deprecated`, as appropriate. Do not mark an ADR Accepted just because its file is committed.

## Current entries
| ID | Subject | Status |
| --- | --- | --- |
| [0000](0000-template.md) | Template | Template |
| [0001](0001-monorepo-modular-core.md) | Monorepo and modular core with optional worker separation | **Proposed** |

## Process
1. Copy the template and assign the next free sequential ID.
2. Reference affected requirements, source evidence and versioned design options.
3. Identify who can approve it; request actual review.
4. Record the decision date/approver only once they have approved it.
5. Supersede via a new ADR, linking both directions and evaluating impact.

Any trade/compliance obligations or customer authorization rules require appropriate separate domain/legal review; an ADR cannot supply that authority.
