# BA-06.06 — DA-04 Data Quality, Semantic Consistency & Risk-tiered Validation

> **CONTROL — CONDITIONAL ANALYTICAL BASELINE:** Founder approval applies only to BA-06-D01…D04 analytical strategy and controlled documentation. All IR/DS/DQ/AO/GT/EV/NT/UP/OD, rights, policies, datasets and test outcomes remain unvalidated candidates. Inherited G-03 and BA-04/05 gates open. No models, agents, tech architecture, MVP, accuracy targets, live automated actions or verified client permissions.



## 1. Three layers plus independent rights

L-A **technical** correctness of read/format; L-B **semantic/contextual** applicability, units, revision, issuer/time; L-C **decision-specific fitness** for a named claim. Rights and business decision authority are independent gates. Technical extraction of `20,000 kg` and `19,500 kg` can both be correct while a comparison is meaningless for a partial shipment.

## 2. Candidate quality dimension catalogue

| DQ | Dimension | Meaning in Arabic | Known failure |
| --- | --- | --- | --- |
| DQ-01 | Extraction Correctness | صحة نقل القيمة من المستند أو المصدر | Wrong digits in quantity |
| DQ-02 | Semantic Correctness | فهم المعنى الوحدات Gross/Net وOrdered/Shipped | Gross vs net conflated |
| DQ-03 | Context Applicability | نطاق المعاملة والشحنة والدفعة | Wrong lot associated |
| DQ-04 | Version & Temporal Validity | النسخة وتاريخ ونطاق الانطباق | Superseded amendment treated applicable |
| DQ-05 | Completeness for Purpose | الحد الأدنى من المعلومات حسب الادعاء المستهدف | Shipment allocation missing |
| DQ-06 | Provenance & Verification | جهة الإصدار والنقل وفحوص المصدر | Uploader assumed issuer |
| DQ-07 | Consistency & Conflict | الاختلاف بين المصادر والمواقف دون أفضلية تلقائية | Last writer overwrites dispute |
| DQ-08 | Derivation Traceability | إرجاع المشتق وملخص AI إلى مصدره والحقوق | Summary without source and data right |
| DQ-09 | Decision Fitness | مدى كفاية الدليل لقرار بعينه | Supplier claim used as importer assent |


## 3. Semantic differentiation map

| Semantic distinction | What must remain separate |
| --- | --- |
| Ordered / Shipped / Received | Obligation total is not shipment or receipt proof |
| Gross / Net | Weight bases require explicit comparison condition |
| Current / Applicable | Latest file is not necessarily effective |
| Issuer / Uploader / Rights Holder | Provenance roles and access/ownership not interchangeable |
| Signal / Discrepancy / Materiality / Case | Detected issue, proven impact and coordination decision differ |
| Recommended / Approved / Executed | Distinct proof and authority |
| Prepared / Sent / Delivered / Responded | Do not create receipt proof from send confirmation |
| Party Claim / Competent Determination | Source claim cannot bind unrelated party automatically |
| Business Resolution / Admin Closure | Closed tracking not confirmed settlement |


## 4. Risk-tiered validation factors

Qualitatively consider *consequence*, *reversibility*, *disclosure exposure*, *decision effect*, *detectability before harm*, and *propagation scale*. R1 informational support; R2 decision advisory; R3 consequential/sensitive. These are **research triage classes**, not approved security categories, numerical thresholds or permission exemptions. A simple extraction can be sensitive if it uses restricted data or directly drives an action.

## 5. Data quality cannot determine authority

A `DQ-09:Fit-for-Decision` assessment must not itself declare contractual acceptance. It indicates evidence suitability under a client policy whose source and competent owner still need qualification. An averaged quality score can mask fatal wrong-transaction, no-rights or expired-grant conditions and is therefore not recommended as universal readiness.

## 6. Representative horizontal tests

Include partial shipments, multiple lots, net/gross, competing amendments, wrong-document matches, unreadable scans, missing official evidence, cited but inaccessible sources, restricted AI summaries, outdated supplier offers and duplicated case signals. Synthetic cases validate bounded guardrail logic, not field prevalence or model performance.
