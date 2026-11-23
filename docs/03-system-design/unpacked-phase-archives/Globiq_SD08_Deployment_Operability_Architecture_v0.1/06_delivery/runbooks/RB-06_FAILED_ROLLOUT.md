# RB-06 — Deployment integrity or migration failure
**Status:** TEMPLATE ONLY — NOT EXECUTED; **role:** Incident Commander/owner to be assigned.  
**Trigger:** Deployment integrity or migration failure. **Source anchors:** SD03-ET-07;SD07-QA-04;HC-02;HC-06.

## Safety-first response
Stop rollout; determine blast radius and pending worker compatibility, do not rollback schema blindly, hold external effects if status truth uncertain, follow compatible forward-fix/rollback plan, run business-state smoke and owner approval before unfreeze.

## Immediate operator record
Start time, affected capability (NOT inferred from traffic alone), impacted permission scope, source/version and approved correlation reference, actual observations vs unknowns, current effect-freeze status and responsible human. Do not copy evidence or prompts into tickets.

## Proof before resume
Synthetic or properly permissioned negative fixture, no unauthorized disclosure/effect, source-aligned historical status, actual external qualified result if relevant, independent operator review. Record who approved restore and any remaining Unknown. No target minutes/hours or service-level guarantee approved.

## Follow-up
Blameless timeline, recurrence prevention, safe alert tuning, rights/region/retention evaluation, affected diagrams/ADRs, and evidence to SD-09 review register.
