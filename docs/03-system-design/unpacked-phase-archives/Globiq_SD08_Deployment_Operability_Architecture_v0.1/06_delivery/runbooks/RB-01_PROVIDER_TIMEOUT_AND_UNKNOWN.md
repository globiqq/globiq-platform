# RB-01 — Provider timeout after possible effect
**Status:** TEMPLATE ONLY — NOT EXECUTED; **role:** Incident Commander/owner to be assigned.  
**Trigger:** Provider timeout after possible effect. **Source anchors:** SD07-QA-07;HC-06;UML-SQ-07;UML-SQ-14.

## Safety-first response
Freeze automatic non-idempotent retry. Preserve original attempt/correlation and time, determine if qualified external inquiry is permitted. If no reliable result, keep EFFECT_UNKNOWN and assign competent owner. After external evidence arrives, record separate observation; never mark approved from technical ACK.

## Immediate operator record
Start time, affected capability (NOT inferred from traffic alone), impacted permission scope, source/version and approved correlation reference, actual observations vs unknowns, current effect-freeze status and responsible human. Do not copy evidence or prompts into tickets.

## Proof before resume
Synthetic or properly permissioned negative fixture, no unauthorized disclosure/effect, source-aligned historical status, actual external qualified result if relevant, independent operator review. Record who approved restore and any remaining Unknown. No target minutes/hours or service-level guarantee approved.

## Follow-up
Blameless timeline, recurrence prevention, safe alert tuning, rights/region/retention evaluation, affected diagrams/ADRs, and evidence to SD-09 review register.
