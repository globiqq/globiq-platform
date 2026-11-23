# Diagram-as-code documentation contract — SD-06

**Choice:** one `.puml` / `.mmd` source **and** one paired `.md` explainer per diagram, plus a **generated** single handbook and a machine-readable index. The paired explainer is the editable source of explanation; the handbook is for presentation. Avoid editing generated handbook directly.

## Mandatory diagram/explainer fields
1. Stable diagram ID and title, type and layer, source anchors, review status and no-build warning.
2. System question addressed; exact business reference; assumptions and competence boundaries.
3. Actors / conceptual participants and responsibility: no identity guarantees, no real service decision.
4. Trigger/preconditions/source-validity.
5. Numbered normal path. For Sequence: message order is a **hypothetical coordination**. For Activity: decisions express **candidate** policy; State: independent observational dimensions. UseCase: actor goals; Class: business vocabulary, not database.
6. Negative/unknown paths; retries/cancellation/timeouts relevant to that flow; postcondition and what **must not** be inferred.
7. Requirements/HC anchors, cross-diagram links, QA test idea, outstanding business/rights/oracle decision, reviewer notes.
8. Diagram in source-form; future SVG optional, validated only with an installed renderer.

## Structural conventions
- PlantUML (`.puml`) for UML UseCase / Sequence / Activity / State / Class.
- Mermaid (`.mmd`) for non-UML System, Data, AI and cross-cutting Flow diagrams.
- Paths: `03_diagrams/<kind>/<ID>.puml|.mmd` and `04_explainers/<kind>/<ID>.md`.
- Stable IDs inherited from SD-00: if redraw, increment source package version; don't recycle ID for a different scenario.
- Render readability: narrow horizontal partitions, short labels, no invented database/server actor; diagrams serve the **review** rather than visuals for marketing.
- Link text descriptions to **source anchors** not invented acceptance IDs; source anchors copied from SD-00.
- Label any proposed sequencing, policy gate, or interpretation as candidate; explicitly retain Alternative A/B/C/D and unresolved source dependencies.

## Detailed oral review protocol
Present the visual, then have an engineer narrate each message/decision in the same order as the numbered steps. Challenge the success path with: untrusted document, denial, revocation, wrong deal, outdated version, optional partner refusal, provider timeout, and independent oracle absence. Record findings in `05_review/DIAGRAM_REVIEW_LOG.csv`; do not mark approved based solely on syntax rendering.
