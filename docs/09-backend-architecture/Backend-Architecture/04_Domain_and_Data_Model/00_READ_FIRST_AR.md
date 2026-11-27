# Globiq Backend Architecture — Stage 4 (Domain & Data Understanding)

**Package:** `Globiq_Backend_S04_Domain_Data_Model_v0.1`  
**Date:** 2026-11-25  
**Status:** `PREPARED — CONDITIONAL LOGICAL BASELINE (SYNTHETIC MVP ONLY)`  
**Owner:** Backend/founder workstream; AI/Data, QA, UI and DevOps review required  
**Physical database / ORM / production storage:** **NOT SELECTED**  
**Source-derived vs model-proposed:** explicit in each file. **No actual runtime tests have been executed.**

## الخلاصة
أكملنا فهم الـDomain والبيانات على ثلاث مستويات: (1) مفاهيم تجارتنا وفرق السلطة عن البيانات؛ (2) كيانات منطقية بهويات وعلاقات وتاريخ ومصادر حقيقة؛ (3) قيود وحالات وحقوق وتبعيات يمكن تحويلها لاختبارات في التصميم التفصيلي. نستخدم المستندات الأصلية كمرجع ولكن **لا** نتعامل مع الرسومات الاستكشافية من BA09/SD02/SD06 كـPhysical Schema مفروضة.

### خريطة القراءة
1. `docs/01_SOURCE_BOUNDARY_AND_PRECEDENCE.md` — الأدلة والنطاق، والموافقة مقابل الترشيح.
2. `docs/02_CONCEPTUAL_DOMAIN_AND_GLOSSARY.md` — لغة العمل، مفهوم الطرف والأدلة والتجارة.
3. `docs/03_LOGICAL_ENTITY_CATALOG.md` — الهويات والكيانات والـAggregate Candidates.
4. `docs/04_RELATIONSHIPS_AND_CARDINALITIES.md` — علاقات وشروط الـMVP والاختلاف عن نماذج التجارة العامة.
5. `docs/05_INVARIANTS_CONSISTENCY_AND_CONCURRENCY.md` — شروط لا يجوز كسرها.
6. `docs/06_LIFECYCLE_AND_STATE_AXES.md` — حالات مستقلة عن بعضها.
7. `docs/07_PROVENANCE_RIGHTS_AND_AUTHORITY.md` — سلطة العملية وحقوق البيانات والاشتقاق.
8. `docs/08_DOCUMENT_GOLDEN_PATH.md` — مسار Invoice/PL واختلاف الإصدارات.
9. `docs/09_MARKETPLACE_BROWSE_ONLY.md` — مصادر trade flows والكتالوج الخيالي، دون بحث.
10. `docs/10_DATA_OWNERSHIP_ACCESS_PATTERNS.md` — من يكتب الحقيقة ومن يقرأها، وما سنقيسه.
11. `docs/11_ERD_AND_DEPENDENCY_GRAPHS.md` — Mermaid diagrams صريحة أنها Candidates.
12. `docs/12_SYNTHETIC_WALKTHROUGHS.md` — سيناريوهات فعّالة وسلبية قابلة للتحقق.
13. `docs/13_RISKS_OPEN_ITEMS_AND_DECISION_GATE.md` — ما يزال مجهولًا ومن يجب أن يقرره.
14. `docs/14_TEST_DESIGN_AND_HANDOFF.md` — اختبارات التصميم وتسليم الفريق.
15. `docs/15_BRIEF_DECISIONS_AR.md` — **ملخص القرارات الهندسية البسيط المطلوب**.
16. `docs/16_QUALITY_GATE_PROGRESS.md` — شرط الخروج وخريطة بقية المراحل.
17. `registers/` — جداول كيانات/علاقات/Invariants/اختبارات/مخاطر قابلة للتصفية.

### ما استقر عليه التصميم ولا يعني استكمال التنفيذ
- Document وDocumentVersion وFieldCandidate وReviewEvent وLink وComparison وFinding سجلات منفصلة.
- مصدر الدليل وإصداره، ومُعدوه الداخليون، وحقوق استخدامه، وحالة أهليته ليست Boolean واحدة.
- حظر اختزال الأدوار القانونية والمورد الحقيقي داخل حساب مستخدم أو عضوية الشركة.
- `Freshness` و`Reliance/Qualification` و`Outcome` محاور مختلفة؛ Hold لا يمحو الماضي.
- Marketplace مستقل عن Trade Case، وبطاقاته خيالية، وبيانات trade flows لا تُعتبر عروضًا حقيقية.

### قرار يحتاج تصعيدًا لاحقًا لا الآن
قبل إدخال **بيانات عملاء حقيقية**: خصوصية Organization-wide Reviewer access، وتعيين شخصين مستقلين فعليًا لاسترداد Admin، وأساس حقوق/معالجة/تخزين/مشاركة البيانات ومورّدي المعالجة. لم نعتبر هذه البوابات منجزة.

### العلاقة بالمراحل السابقة
- `/mnt/data/Globiq_Backend_D1_Conditional_Baseline_v0.1.zip`: 30 Founder-Accepted policies + recommendations ليست موافقة.
- `/mnt/data/Globiq_Backend_S02_S03_Drivers_Quality_Workload_v0.1.zip`: Drivers / Quality Scenarios / Workload unknowns.
- **Next:** Stage 5 — Responsibilities & Ownership، اعتمادًا على هويات البيانات والـConsistency Boundaries هنا.
