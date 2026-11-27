# 01 — Evidence, source precedence, method and scope

## Source classification
1. Founder-accepted **D1 policies**: 30 decisions through protective risk-qualified hold. D1 recommendations beyond those 30 are `RECOMMENDED`, not founder acceptance.
2. Current MVP Roadmap v1.0 `shared/01_SHARED_SYSTEM_CONTEXT_EN.md` + `shared/03_OWNERSHIP_AND_INTERFACES.md` + `shared/05_ACCEPTANCE_AND_RELEASE_GATES.md`: founder-working direction. Invoice ↔ Packing List vertical slice; browse-only synthetic catalog; 15 targeted families not released by default.
3. Stage4 `36` logical entities, `29` relationship candidates, `32` invariants; these are conceptual/logical, *not* physical tables or final multiplicities.
4. Stage2–3 quality drivers and workload unknowns: quality targets are verification questions, not measured targets.
5. SD03/SD04 exploratory logical building blocks: source status `DRAFT / LANE A / conditional`, originally not approved as service or MVP topology. Reconcile and selectively reuse **principles**, never copy its 12 modules into the current MVP one-for-one.
6. GitHub main and ADR-0001 only as **observed current scaffold + proposed direction**, not a runnable backend.
7. Backend Architecture Skill Stage5: capability → required behavior → responsibility → logical building block, ownership multidimensional; candidate boundaries assessed on cohesion, coupling, transactions, autonomy, failures, trust and split cost.

## Method
- Begin from Stage4 invariants and stage2 drivers, not from folders/services.
- Assign one authoritative **internal record owner** to each logical concept. Distinguish original external issuer, legal/policy qualifier, human decision actor, AI dataset provider, and software state store.
- For each interaction: identify initiator and responsible owner, data and state accessed, trust guard, failure mode and unresolved mechanism.
- Mark hypothetical package locations as suggestions only. One codebase or physical DB can still preserve module-private writes through owned ports.
- Cross-boundary code ownership and build sign-off must be validated by actual team owners.

## Scope restrictions
For synthetic MVP, the back end can hold one private case, versioned Invoice/PL, AI proposals and evidence refs, independent human review/link, qualified scoped explicit comparisons, findings/closure, holds/reliance and browse-only synthetic catalog. No external supplier communication, account linking across companies or legal compliance outcomes.

## Status taxonomy
`SOURCE FACT` = direct documented source. `FOUNDER POLICY` = user-accepted D1. `RECOMMENDED` = current designer proposal; no product authority. `OPEN` = qualified owner needed. `UNKNOWN` = no observed evidence. `NOT RUN` = design/test candidate only.
