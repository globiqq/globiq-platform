# Globiq — SD-05 | Data, AI & Integration Boundaries
**Version:** v0.1 | **Date:** 2026-10-25 | **Status:** `LANE A — CONDITIONAL DESIGN EXPLORATION / NOT APPROVED FOR BUILD`

## القرار المعماري الموروث (لا يتم ترقيته هنا)
- وافق المؤسس على **O2 (Modular Monolith) كـ Exploration Baseline فقط**؛ O3 Hybrid Worker خيار مشروط بتجارب، وO4 Full Microservices مسار تطور إن ثبتت حاجته.
- **لا يوجد MVP أو TO-BE أو SP-A/B/C/D مختار**، ولا بلد/منتج/شريحة إطلاق معتمدة؛ RJ-01 مستقل عن RJ-02 مع Handoff اختياري.
- BA00–BA09 وSD00–SD04 مراجع **مشروطة**. هذا الإصدار يضع *عقودًا مفهومية قابلة للفحص* لا API أو DB أو Event Bus أو Framework معتمد.
- **حقوق بيانات العملاء الحقيقية، التراخيص، Ground Truth، الإجراءات القانونية، صلاحية المفوض، التكاملات الموصلة، ونتائج التقييم = غير مثبتة**.

## ما الجديد في المرحلة؟
حصر مستويات ملكية البيانات والنسخ، تفكيك Read/Extract/Derive/Model-processing/Share/Retain إلى قرارات حقوق مستقلة، رسم مسار AI آمن لا يتخذ قرارًا تجاريًا، ووصف إرسال خارجي يتعامل مع `UNKNOWN` بدل ادعاء النجاح. تأكيد مسؤولية 12 LM كمرشحين، لا كـ12 Microservices.

## دليل القراءة للفريق
1. `01_governance/` الحدود، الأدلة، الانضباط والقرار المستمد.
2. `02_data/` Source classes DS-01…14، IR-001…052، المفاهيم DOM-01…26، Source of Truth وEvidence Passport وRights.
3. `03_ai/` AO-01…10 فرص بحث فقط، non-AI baseline، AI proposal & independent oracle، التهديدات والتقييم.
4. `04_integrations/` العلاقات IC-01…26، مصدر الحالة الخارجية، إعادة المحاولة والتعامل مع الفشل.
5. `05_contracts/` 3 JSON Schemas تجريبية + أمثلة اصطناعية موجبة وسالبة؛ ليست API Production.
6. `06_diagrams/` 8 رسومات Mermaid/PlantUML مصدرية + catalog، **Supplementary** خارج 45 مخطط SD00.
7. `07_traceability/` Crosswalk إلى 80 Requirement و12 HC و24 NT.
8. `08_review/` 10 مراجعات سيناريو + 14 Fitness Checks وقرارات مفتوحة/Exit Gate.
9. `09_handoff/` مسؤوليات الدور وتسليم SD-06 ونتائج QA.

## اعتماد المرحلة
**Documentation prepared** ≠ `Review passed` ≠ `Rights approved` ≠ `Deployment authorized`. اختبارات Schema وTraceability محلية، لا تختبر نظامًا جاريًا أو نماذج AI أو مزودي خدمة حقيقيين. لا يجوز وصف Scenario مقترح بأنه متحقق في Production.
