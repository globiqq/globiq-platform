# Baseline / Source / Traceability Contract

## Source priority
1. Original file+version+source-ID in BA01…08 immutable source baseline is primary source for that phase.
2. BA09 registries reconcile and index without overwriting origin. Proposed links must remain labeled `PROPOSED`.
3. Discovery evidence retains its limitations and separate decisions; storytelling/proposal is NOT validated domain policy.
4. Skill/generic patterns provide methods, not new business rules.

## Diagram → decision chain
`Discovery evidence / BA-ID → HC / FR / QR / IR / DS / AO → architectural question → candidate alternative → diagram ID → risk / QAS / negative-path → ADR (proposed) → competent owner & validation → scoped decision`.

## Every diagram must track
`id, name, diagram type, lane, source version, original BA IDs, option, assumption, actors, authority owner, data-right status, open gate, failure/unknown branch, visual QA, reviewer, last-modified, change reference`.

## Change control
If QF/CP, new field evidence, material jurisdiction, legal source or effective delegation changes a premise: mark impacted diagrams `NEEDS REVIEW`, record scope/version, trace affected requirements and all downstream drawings/contracts, reopen ADR as proposed, do not silently edit the frozen BA artifact.

## Defect vs missing evidence
A syntactically correct diagram can be semantically wrong. Diagram review therefore separately checks syntax/render, meaning/semantics, authority/rights, requirements coverage, negative paths, and production readiness; visual success cannot close a business gate.
