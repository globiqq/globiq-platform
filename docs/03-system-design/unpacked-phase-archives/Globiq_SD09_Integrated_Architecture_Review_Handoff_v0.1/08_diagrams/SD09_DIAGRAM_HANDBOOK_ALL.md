# SD-09 supplemental diagrams — Review Handbook

These **4** Mermaid diagrams visualize audit workflow, rights gates, diagram QA and controlled change impact; they are **additional to** SD06 canonical 45 and SD08 operational 10. The `.mmd` source and `_EXPLAINER.md` live together under `08_diagrams/`.

- `SD09-FL-01` Source Truth to Handoff: BA09 conditional → candidate SD → independent audit → scoped approval decision, never automatic implementation.
- `SD09-FL-02` Rights and Effect-Time Gates: action and data rights are independent, unknown can never become authorized effect by default.
- `SD09-FL-03` Diagram Release Qualification: static → parser → visual+semantic → rights/oracle → scope-specific approval.
- `SD09-FL-04` Controlled Change Impact: source mutation triggers QAS/module/contract → diagrams → threats/recovery impacts → renewed gates.

**Render:** Not executed. Mermaid diagrams have simple syntax and are editable; must be compiled and visually checked before approval.
