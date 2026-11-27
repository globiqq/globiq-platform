# Globiq — Stage 12.1 | Implementation Strategy

**Version:** 0.1 — 2026-11-27  
**Status:** `IMPLEMENTATION_STRATEGY_PREPARED_FOR_FOUNDER_REVIEW`  
**Product:** Synthetic-first Document Intelligence (Invoice / Packing List) + separate synthetic browse-only Marketplace.  
**Canonical Repository:** `globiqq/globiq-platform` (founder-confirmed).  
**No code execution / no coding-agent invocation / no GitHub changes performed in this stage.**

## الهدف
حسم **طريقة** تحويل التصميم المعماري إلى تنفيذ تدريجي قابل للاختبار، **قبل** كتابة Work Breakdown Structure التفصيلية أو تشغيل Claude Code.

## اقرأ بالترتيب
1. `01_IMPLEMENTATION_STRATEGY.md` — الوثيقة الرئيسية: الهدف، الحدود، التسلسل، الاعتماديات، حالات الرفض، والـRelease Gates.
2. `02_SIMPLE_EXPLANATION_AR.md` — شرح مبسط مخصص للمؤسس.
3. `03_DECISION_REGISTER.csv` — القرارات الاستراتيجية وحالات اعتمادها.
4. `04_SOURCE_AND_ASSUMPTION_TRACE.md` — المصادر الدقيقة والفصل بين حقائقها واقتراحات Stage12.1.
5. `05_STAGE12_2_HANDOFF.md` — ما ينبغي إنجازه في Stage12.2 دون تفريع زائد.
6. `STATIC_QA_REPORT.md` و`FILE_MANIFEST_SHA256.csv` — فحوص الحزمة والتطابق.

## قواعد مهمة
- **Stage12.1 هنا منجزة كخطة مقترحة للمراجعة، لا كاعتماد المؤسس على التنفيذ.**
- حزمة `Backend-Architecture.zip` مستقلة، ووضعها `CONSOLIDATED_CONDITIONAL`، وليست معماريّة مثبتة للـProduction.
- D1.01–D1.30 قرار مؤسس ضمن نطاقه؛ D1.31 توصية فقط.
- Stage9: 72 PASS + 1 XFAIL على Reference/Contracts فقط؛ Product-Level P0 Gate مفتوحة.
- لا نجعل `Finding Closure` أو `Commercial Rule Publishing` أو `Emergency Admin Recovery` أو معالجة بيانات عميل حقيقية فعّالة بلا تفويض.
- **Claude Code لن تُستدعى الآن.** تصميم قواعد استخدام الوكلاء جزء لاحق من خطة Stage12، ثم التنفيذ يأتي بعد اعتماد الخطة الكاملة.
