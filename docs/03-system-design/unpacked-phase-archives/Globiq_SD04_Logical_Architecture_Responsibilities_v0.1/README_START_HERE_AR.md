# Globiq — SD-04: Logical Architecture & Component Responsibilities (v0.1)
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.

## الملخص التنفيذي
موافقتك على O2 في SD03 **موافقة على اتجاه الدراسة فقط**. هنا قدمنا **12 حدود مسؤولية منطقية مرشحة**؛ لا تعني 12 Microservices أو 12 تطبيقًا أو 12 جداول بيانات. ظلّت SP-A/B/C/D وSP-C+ وSP-RJ01 بدائل تجارية غير مختارة؛ ولا يوجد MVP أو TO-BE معتمد.

**الحكم المقترح:** نستخدم حدود LM-01…LM-12 لفحص Cohesion/Coupling/State Ownership في SD05، ونسمح بدمجها أو إعادة تجزئتها إذا ظهرت أدلة جديدة. O3 للـdocument/AI workload يحتاج إثبات منفصل؛ O4 ليس ممنوعًا.

## اقرأ هذه الملفات بالترتيب
1. `01_governance/CHARTER_SCOPE_AND_BOUNDARIES.md` — ما يسمح ولا يسمح.
2. `02_modules/MODULE_REGISTER.csv` و`02_modules/MODULE_RESPONSIBILITY_CARDS.md` — حدود وموانع كل Module.
3. `03_ownership/STATE_AND_DOMAIN_OWNER_MATRIX.csv` و`03_ownership/AUTHORITY_AND_RIGHTS_MODEL.md` — فرق الحقيقة الخارجية وملكية النسخة داخل المنصة.
4. `04_interactions/INTERACTION_REGISTER.csv` و`04_interactions/CONTRACT_CANDIDATES.md` — الـCollaborations غير الملزمة.
5. `04_interactions/RUNTIME_CHALLENGE_WALKTHROUGHS.md` — سيناريوهات نجاح وفشل ونتائج غير مؤكدة.
6. `05_diagrams/` و`05_diagrams/DIAGRAM_REGISTER.csv` — source code `.mmd` و`.puml` قابل للتعديل.
7. `06_traceability/` — HC-01…12، AD-01…12، الـ80 Requirements والربط بـ SD00 Catalog.
8. `07_review/` — الـFitness Tests وOpen Decisions وGate.
9. `08_handoff/` — تسليم موجه للأدوار وSD05.

## ملخص منهجي
- **Business authority:** للمورد/المستورد/صاحب الحق أو الجهة المختصة حسب الواقعة، وليس لـGlobiq بمجرد حفظ معلومات.
- **System-of-record candidate:** يعني جهة حفظ وتعديل سجل داخلي على مستوى Logical Responsibility؛ **ليس** معناه إثبات واقعة خارجية أو اختيار DB.
- **Security boundary:** إطار Trust / rights يطبّقه كل مدخل بيانات وتأثير؛ الفصل المنطقي داخل عملية واحدة ليس حاجز أمان بين أكواد غير موثوقة.
- **Audit:** متطلب مشترَك على الـModules، وليس خدمة مستقلة معتمدة.
- **Statuses:** عرض/مراجعة/إرسال/تسليم/استجابة/إغلاق/تسوية تجارية أبعاد منفصلة وفق المصادر.
- **SD-04 outputs:** review-ready desk design، **ليس** component implementation blueprint.

## Review / QA
نتائج الفحص النصي والمطابقة وفحص الحزمة موجودة في `09_quality/STATIC_QA.json`. اختبارات الرسم البصري، وتجارب QAS، واعتماد حقوق البيانات والـDomain Owners غير منفذة. الرسومات المضافة **Supplementary SD04** لا تدّعي استكمال برنامج الـ45 UML.
