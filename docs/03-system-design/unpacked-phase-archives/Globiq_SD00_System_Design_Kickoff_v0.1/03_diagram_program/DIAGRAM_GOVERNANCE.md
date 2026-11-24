# Diagram Engineering Standard & Review Contract

## Golden rules
1. Every drawing answers one review question and is traceable to original BA anchors.
2. All diagrams are candidates until reviewed and the relevant authority signs off; header `EXPLORATORY — NO BUILD`.
3. Diagram type matches the question: use case = actor goal; activity = business decision/control flow; sequence = collaboration over time; state = transitions/invariants; class = conceptual domain associations (implementation attributes only after decisions).
4. Professor's requirement as program goal: around 15 sequence plus 15 **distinct** activity scenarios. A sequence isn't repeated as an activity depicting the same scenario. Dependencies can naturally appear in both as supporting context, with separate question IDs.
5. Fail, unknown, no-response, retry, revoked right, duplicate, timeout, partial resolution and human intervention branches are tracked where relevant; no meaningless happy-path-only large flow.
6. Lane A conceptual drawing NEVER claims real API, table, agent autonomy, adopted state machine, global legal rule, verified document or live customs status.
7. Separate RJ01 from RJ02; execution does not require supplier discovery. Distinguish source, fact, claim, permission, status and external effect.
8. Maintain naming consistent with BA origin: no silent invented stage, approval, issuer or business rule.
9. Keep each diagram readable and limited in scope. Split genuine independent responsibility views rather than giant unreadable charts.
10. Every created drawing gets a legend, BA/Discovery IDs, status, source date, open dependencies and reviewer notes in registry.

## Formats
- `.puml`: UML use-case, sequence, activity, state, class; can also support C4-PlantUML when chosen later.
- `.mmd`: conceptual system context, business/process flow, policy/right gate, data flow, integration and option comparisons.
- `.svg` or `.png`: generated view, never sole source of truth; do not manually edit rendered image to change semantics.
- `.md`: design rationale and nonvisual exception/reference explanation.
- `DIAGRAM_CATALOG.csv`: IDs, role, source anchors, status, no-duplication rationale.

## Diagram review procedure
Round 1: source/meaning audit → Round 2: accurate branching & actor/action authority → Round 3: syntax/render and readable layout → Round 4: threat & negative paths, alternative comparator → Round 5: cross-view trace QA → Round 6: founder/SME approval if needed. A diagram renders without syntax errors does not mean its business behavior is true.

## Current generated examples
Seven seed files illustrate distinct *permitted* UML-EX conceptual views. PlantUML/Mermaid renderer binaries were not available in the current runtime; source was checked for structural closure and catalog ID consistency, **not full rendering compatibility**. Their metadata and narrative must be reviewed before treating them as accepted UML.

## Naming convention
`UML-UC-01`, `UML-SQ-01…15`, `UML-AC-01…15`, `UML-ST-01…03`, `UML-CL-01`, `SYS-FL-01…`, source-controlled. Sequence (SQ) vs Activity (AC) are disjoint subjects, not two illustrations of the same exact workflow.
