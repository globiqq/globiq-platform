# 07 — Consolidated Risk Register (R-01 … R-29)

**Interpretation:** Risk *priority* تقدير نوعي للقرار، لا probability محسوبة ولا خسائر مُقاسة. وجود mitigation مقترح لا يعني تطبيقه أو نجاح اختبار أمني. **Treatment status: Proposed / Not implemented** ما لم تثبت وثيقة اختبار لاحقة خلاف ذلك.

| ID | Risk | Qualitative priority | Proposed treatment | Related assumptions |
|---|---|---|---|---|
| R-01 | وصول Agent إلى مستندات شركة أخرى | حرج | Least privilege، policy enforcement، tenant isolation | H-56/H-73 |
| R-02 | Prompt Injection عبر PDF ورسائل | حرج | Treat sources as untrusted data; tool call policy; injection red teaming | H-56/H-58 |
| R-03 | الخلط بين نتيجة فحص AI والضمان | حرج | Claim-level statuses + visible scope/uncertainty | H-53/H-54/H-60 |
| R-04 | إرسال ملف أو إشعار إلى جهة خاطئة | حرج | Recipient resolution, permissions and approvals | H-57/H-73 |
| R-05 | أسعار/لوائح/حالة بيانات قديمة | مرتفع | Provenance, timestamp, validity period | H-21/H-52/H-55 |
| R-06 | تقرير فحص غير أصيل أو غير متعلق بالشحنة | حرج | Source check + inspection coverage + shipment binding | H-60/H-66/H-67 |
| R-07 | تصحيحات/اعتمادات تجارية غير مفوضة | حرج | Human confirmation and action allowlist | H-56/H-73 |
| R-08 | انقطاع مصدر بيانات أو عدم رد طرف | مرتفع | Pending/timeout/retry/escalation states | H-22/H-25 |
| R-09 | غياب مستعد للدفع رغم وجود مشكلة | حرج | Economic-buyer validation and paid signals | H-39/H-42 |
| R-10 | Marketplace cold start / insufficient counterpart data | مرتفع | Independent value & consented provider sourcing experiment | H-43/H-46/H-51 |
| R-11 | البدائل الحالية تحقق نفس القيمة بجهد أقل | مرتفع | Baseline vs real competitor capability comparison | H-41/H-42 |
| R-12 | تكلفة AI/البيانات/الدعم تفوق الإيراد | مرتفع | Measured unit economics and load assumptions | H-47/H-69/H-74 |
| R-13 | تضارب حوافز sponsored rankings مع الثقة | مرتفع | Transparent paid placement, separate objective ordering | H-45/H-50 |
| R-14 | توسع النطاق دون قرار قيمة واضح | مرتفع | Scope decision gates; avoid all-features MVP | H-38/H-48/H-59 |
| R-15 | بيانات المورد والمخزون غير متاحة أو قديمة | مرتفع | Verified permitted supplier source and freshness | H-05/H-51 |
| R-16 | مقارنة خطأ بين نسخة أو وحدة أو SKU | مرتفع | Version, unit, SKU, incoterm normalization and expert tests | H-18/H-32/H-54 |
| R-17 | تمييز خاطئ بين تعديل مشروع وتعارض | مرتفع | Approved amendment lineage and test cases | H-53/H-54 |
| R-18 | Landed cost / quote غير شامل أو منتهي | مرتفع | Included/estimated/excluded/expiry status | H-08/H-11/H-52 |
| R-19 | Data shift والتعلم من بيانات غير ممثلة | مرتفع | Cross-company/country/language evaluation | H-53/H-71 |
| R-20 | خرق رخص مصدر بيانات/إعادة توزيع | حرج | Purpose-by-purpose rights/legal review before live use | H-55/H-72 |
| R-21 | إقرار المورد يناقض المستلم أو المفتش | مرتفع | Evidence lineage, disputed status, never auto-assign liability | H-36/H-37/H-60 |
| R-22 | غموض المسؤولية عن التلف أو النقل أو التعويض | مرتفع | Contract/incoterms/inspection context; specialist review | H-17/H-37 |
| R-23 | اختلاف فحص وشروط شحنة حسب الدولة والمنتج | مرتفع | Country+lane+product+contract rules scoped | H-20/H-21/H-55 |
| R-24 | مشاركة تقرير/ملف دون حق أو موافقة | حرج | Consent/legal basis, owner approval, access and retention review | H-57/H-66/H-72 |
| R-25 | مصادر الشركاء لا تقدم تحديثات أو تكامل | مرتفع | Fail-safe manual status, integrations only with agreement | H-22/H-25/H-65 |
| R-26 | فحص العقوبات أو الهوية يُفهم كضمان شامل | مرتفع | Restricted claim wording, due diligence workflow | H-04/H-50 |
| R-27 | تحويل فرضيات Discovery إلى requirements نهائية | مرتفع | Epistemic status & evidence trace per requirement | H-39/H-41 |
| R-28 | عدم تعديل الوثائق بعد مقابلات متناقضة | مرتفع | Versioned impact assessment across BA/Design/Tests | H-39/H-60 |
| R-29 | ضغط 3 أيام يؤدي لوثائق متناقضة/متسرعة | مرتفع | Reference journeys, coverage checklist, consistency review | DQ-011/DQ-012 |

## 7.1 Gates and ownership

**BA / Design may proceed conditionally:** R-09…R-19/R-25/R-27…R-29 إذا وُسمت المتطلبات *candidate* والنتائج *not validated*؛ لا تتجاوز المخاطر ولا تفترض انعدام أثرها.

**Do not process real clients or perform consequential agent actions until controls are tested:** R-01/02/03/04/06/07/20/24/26 and lane-specific R-22/23. Owner: product/business, security, data protection/legal, engineering, and domain specialist as appropriate. Assignment below is proposed, not accepted.

| Domain | Provisional accountable role | Evidence before live operation |
|---|---|---|
| Permissions & isolation | Security + Backend lead | Threat model, access-control tests, audit log review |
| Agent actions | Product + Security + ML lead | Tool/action allowlist, human approval, injection tests |
| Data license/privacy | Legal/data protection + Data lead | Signed entitlement, purpose mapping, retention decisions |
| Trade & inspection legal boundaries | Trade specialist + Legal | Jurisdiction/commodity review; contract responsibility |
| Commercial viability | Founder + Product | Actual buying signals, measured delivery costs |
| Workflow accuracy | BA + QA + domain experts | End-to-end exception scenario acceptance test |

## 7.2 Emerging details to avoid losing in BA

1. Document uploaded by whom ≠ issued by whom; approved version vs draft and withdrawn, expired or corrected document.
2. Proof of receipt by platform ≠ proof of customs/bank acceptance; external acknowledgment must not be invented.
3. Pre-shipment independent inspection ≠ physical condition upon arrival, and sample checks ≠ item-by-item inspection.
4. No response / inability to authenticate / ambiguous OCR need explicit terminal or escalation states; fail-closed for consequential approvals.
5. Disputes are logged and sent to authorized parties; not adjudicated by AI.
6. Evidence disclosure: commercial confidentiality, cross-border transfer, legal basis, retained copies, revision history and audit rights.
7. Fast-changing regulations: version, territory, direction of movement, product classification and effective date.
8. Multi-agent approach itself is H-59, not an approved mitigation for complexity.

## 7.3 Risk review triggers

New sample evidence, failed document test, false supplier assurance claim, added geography, new integration, changes in data license, new Agent tool permission, incident, significant cost or architecture commitment, first real-client trial.
