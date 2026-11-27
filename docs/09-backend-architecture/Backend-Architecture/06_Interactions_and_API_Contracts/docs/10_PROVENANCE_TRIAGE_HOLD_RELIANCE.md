# 10 — Provenance Amendments, Triage, Protective Holds and Reliance

## D1 policy preserved
- D1.26 qualified in-platform maker attribution: source uploader + known preparers; unknown external staff alone not a blocker; unknown implicated in-platform contributor or conflict ⇒ hold affected independence.
- D1.27 new material evidence affects **current reliance**, not immutable history. Trace Review → Link → Comparison → Finding.
- D1.28 qualified independent Reviewer leads requalification; cannot adjudicate their own conflict. Confirmed actual self-maker conflict requires fresh qualified review/link; disproved suspicion may permit hold release with evidence.
- D1.29 authorized Contributor/Reviewer may submit claims/evidence, not qualify it by submission.
- D1.30 credible material risk triggers scoped protective hold; weak report alone no blanket hold.
- D1.31 deterministic trusted guard + independent human triage **RECOMMENDED only**, not recorded as founder accepted.

## Commands
1. `SubmitProvenanceAmendment`: append claim with evidence refs and exact DocumentVersion; `PENDING_TRIAGE`, no MakerSet rewrite.
2. `RecordTriageAssessment`: independent authorized reviewer (or defined trusted system guard for proved deterministic conflict) decides materiality and scope; decision audit.
3. `ActivateProtectiveHold`: persist authoritative hold with affected decision refs/dependency coverage + audit before reporting reliance safe.
4. `EvaluateCurrentReliance`: derived decision for relevant review/link/run at protected effect time; e.g. `QUALIFIED`, `HELD`, `UNKNOWN`.
5. `ResolveQualificationHold`: independent reviewer, qualified evidence & expected revision; no other holds auto-released.

## No-gap propagation rule
If hold committed at time T but projection worker updates at T+5 sec, a new comparison at T+2 sec must still fail effect-time `reliance` validation. Reliable central/source-of-truth guard is necessary; underlying transaction strategy deferred. Unknown dependency coverage ⇒ cannot assert qualified current reliance. Duplicate events/retries must not create duplicate hold release.

## Non-trust of allegations
Not every accepted report changes qualified maker set. False reports remain auditable; allow safe `NO_HOLD` after qualified triage, and review on new material evidence. No AI autonomous accusation triggers final hold. No Admin-only document override. `insufficient evidence` not automatically `false allegation`.

## Example history
`ReviewEvent R01` made by Mona; new evidence at T2 shows Mona prepared Invoice v1. At T2, R01 no longer eligible for reliance. Historical R01 and C01 outcome remain visible to authorized audit, but dependent link and result reliance HELD. Qualified Sara may assess and provide fresh review/link; explicit new re-check required. Even after requalification, C01 must not be relabeled with new reviews as if it originally used them.
