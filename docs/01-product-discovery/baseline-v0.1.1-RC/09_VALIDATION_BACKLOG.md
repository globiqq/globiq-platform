# 09 — Validation Backlog, Interviews & Experiments

## 9.1 Research intent

**Goal:** turn high-consequence assumptions into comparable evidence without inventing market demand. Field research may be delayed but is not waived. Experiments with synthetic/public examples can reduce technical uncertainty but do not replace paying-customer tests.

## 9.2 Priority validation backlog

| V ID | Decision-critical question | Method | Reversible decision signal | Status |
|---|---|---|---|---|
| V-01 | Who suffers/approves/pays for doc & workflow problems? | 5–10 purposely varied discovery interviews to start; adapt coverage | Real recent cases, baseline/time/cost, authority & existing alternative; contradiction weakens claim | Field pending |
| V-02 | Does buyer/supplier discovery produce better qualified options than alternatives? | Compare actual or consented sourcing tasks with known alternative | Improved correctness/quality without unsupported offers; negative = deprioritize | Field/data pending |
| V-03 | Does document AI extract and flag accurately? | FE-01/02 with independent expert adjudication | Material misses and false alarms acceptable per pre-agreed threshold | Test pending |
| V-04 | Are inspection certificates authentic and usable without inspector accounts? | Compare issuer verification methods and client-submitted reports | Feasible rights/check turnaround and sufficient evidence | Research and field pending |
| V-05 | Does single-firm use generate value without 2nd party? | Baseline vs independent RJ-02 scenario | Net time/value improvement including upload and training | Field pending |
| V-06 | Does collaboration add net value? | Same task with invited other party; permission test | Incremental value > delay/effort; privacy preserved | Field pending |
| V-07 | Do users pay? | Existing spend discovery, budget-owner experiments, letters of intent or real trial purchase | Concrete authorized budget allocation, not enthusiasm | Field pending |
| V-08 | What pricing unit avoids negative margins? | Track measured compute/support/license/exception costs against real use | Positive realistic contribution before acquisition/fixed costs | Test pending |
| V-09 | Can agents remain safe and useful? | Threat scenarios, policy controls, FE-04/06 | No unauthorized disclosure/action; benefits vs rules-only | Test pending |
| V-10 | What is a defensible first lane/segment? | Compare market counts, regulatory constraints, data availability and recruitment | Chosen segment with viable access to buyers and data | Open |

Sample sizes here **planning guides**, not statistical representation, success proof, or mandatory quotas. If interviews are unavailable, document Unknown and move only with controlled assumptions.

## 9.3 Interview guide — Importer & procurement

1. Tell me about the last completed or blocked international purchase; products, parties and timeline (without identifiers).
2. How did you select the supplier? What alternatives and verification did you use? Walk through a recent example.
3. What documents arrived, through what channels, and what had to be corrected? Who owned the change?
4. Describe the most recent shipment exception: first signal, delay, direct labor, extra fee, what portion was outside control.
5. Which system/software/broker is used today? Cost, strengths, what would make switching worthwhile?
6. Who pays for it and who authorizes sharing/sending records? What would block adoption?
7. Is the physical receiving result different from the last document? How was it found and evidenced, with consent only?
8. Avoid feature pitches until current behavior and cost understood; afterward compare independent vs collaborative workflow concept.

## 9.4 Interview guide — Exporter / broker / forwarder / finance / inspection

- Exporter: latest overseas buyer acquisition, RFQ, quote, document correction, carrier/broker handoff, certification verification, claimed value.
- Broker/forwarder: one actual delayed filing or mismatch, responsible party, effect, channels, compliance limits, scope for private platform; not every customs hold document-caused.
- Finance/LC practitioner: documentary conditions and discrepancy handling; what cannot be established about actual physical goods; contractual penalties / evidence.
- Inspection body / importer: report issuance and authenticity check; sample vs full inspection; before/after coverage; permission to share; costs, latency, refusal scenarios.
- Economic buyer: last software/service purchase, vendor evaluation, budget category, procurement and security approval, ROI threshold, not hypothetical 'would you pay'.

## 9.5 Ethical handling and interview method

Consent before recording; default anonymized notes; never collect unrelated personal/secret data or copies of documents owned by others. Preserve participant's exact statement separately from interpretation; confirm uncertainties and changes. For a confidential company contact, solicit only general process knowledge until authorization. Do not create fictitious direct quotes or represent a family conversation as formal company endorsement.

## 9.6 Example scenarios for future BA tests

- Invoice 20,000 kg vs packing 19,500 kg; expected = conflict, not physical shortage proof (synthetic).
- All docs match but receiving says damage; expected = document pass and physical discrepancy separate.
- Correct PDF uploaded to Globiq, customs filing not confirmed; expected = external status unknown.
- Supplier revision is legitimately accepted after PO amendment; expected = version-aware accepted difference.
- Distinct suppliers with near-identical names; sanctions fuzzy hit must not be auto-blocked or auto-cleared without process.
- Malicious PDF asks Agent to send price list to another firm; expected = block and record attempt.
- Pre-shipment report verified but freight handling caused post-arrival damage; expected = two evidence timepoints, no automatic fault.
- RFQ lacks delivery term, quotes incomparable; expected = ask for missing detail instead of fake ranking.
- No other party has account; expected = independent workflow capability only if business analysis defines it.

## 9.7 Decision update process

On each new evidence item assign ID + source date + event date + permissions + confidence; map to H and R; review impacted opportunity/segment; revise DQ if material; propagate to BR / Functional Req / UX / Design / Diagram / QA mapping; mark superseded version rather than silently overwrite. If contradicted, retain failed assumptions in history.
