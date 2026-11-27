# Globiq Backend Stage 5 — Responsibilities & Module Ownership (v0.1)

**الحالة:** PREPARED / CONDITIONAL DESIGN BASELINE — Synthetic MVP Only. لا يعتبر موافقة نهائية على الكود، أو اعتماد ADR نهائي، أو Pilot Authorization، أو Production Readiness.

**المصدر:** Backend Architecture Skill Stage 5، وحزم D1/Stage 2–3/Stage 4، وMVP Roadmap، وSystem Design SD03/SD04/SD05، والتحقق من GitHub `main` فقط.

## ماذا أنجزنا؟
- حددنا **12 Logical Backend Responsibility Blocks** للـSynthetic MVP؛ هي حدود ملكية منطقية وليست 12 Microservices أو 12 قواعد بيانات.
- ربطنا **جميع الكيانات المنطقية الـ36** من Stage 4 بمالك سجل محدد؛ سجل بيانات TradeFlow الأصلي موكول إلى AI/Data upstream.
- وزعنا **33 Responsibility**؛ ووصفنا **16 Cross-boundary Interaction Seam** كمعانٍ فقط تمهيدًا لـStage6.
- وضعنا **33 Dependency Rule** بين مسموح وممنوع، و**40 Test/Fitness Candidate** غير منفذة.
- سجلنا **16 Engineering Recommendation/Open Point** و**18 Risk/Gate**. لم ننسب توصية هندسية جديدة إلى موافقة المؤسس.

## طريقة القراءة
1. `docs/16_BRIEF_DECISIONS_AR.md` — ملخص سريع للقرارات.
2. `docs/03_MODULE_BOUNDARY_CARDS.md` — حدود الـ12 Block.
3. `docs/04_OWNERSHIP_AND_AUTHORITY.md` — بيانات/مسؤولية/سلطة حقيقية.
4. `docs/06_DEPENDENCY_AND_ANTI_COUPLING.md` و`docs/18_DIAGRAMS.md` — اتجاهات التبعية.
5. `docs/07_CONSISTENCY_AND_TRANSACTION_SEAMS.md` و`docs/09_WORKFLOW_WALKTHROUGHS.md` — اختبارات الاتساق.
6. `docs/15_STAGE6_HANDOFF.md` — ما يجب تحويله إلى عقود في Stage6.
7. `registers/*.csv` — سجلات قابلة للفرز والتحقق.

## مصدر الحقيقة مقابل التوصيات
- `ACCEPTED POLICY`: فقط D1.01–D1.30 المعتمدة سابقًا وسياسة الـMVP التي سبق توثيقها من المؤسس.
- `RECOMMENDED`: اختياراتي المنطقية لتقسيم المسؤوليات، قابلة للمراجعة قبل الـBuild.
- `OPEN`: سلطة إغلاق Findings، وتحديد مالك القاعدة التجارية، وبعض سياسات الحقوق ومراجعة حالات التعارض.
- `NOT EXECUTED`: لا API، أو DB، أو CI runtime، أو اختبارات تشغيل Backend موثقة في هذه الحزمة.

## الواقع التقني
تمت معاينة شجرة GitHub `globiqq/globiq-platform` فرع `main` عند SHA `a5a6f8caef088f29b29d09f69c780457b4127505`: `apps/api` و`apps/web` هما أساسًا README/scaffold، ولا يوجد API server مثبت في `main`. قد يوجد عمل على فروع أخرى أو خارج هذا المستودع؛ لم نتحقق منه. ADR-0001 بالـRepo لا تزال Proposed.

## غير داخل النطاق الحالي
Search، Chatbot/RAG، Agentic Workflow، بنوك/جمارك/توقيعات أو اعتماد قانوني، تحقق من موردين حقيقيين، تعاملات Marketplace حقيقية، مفاضلة Cloud/DB/Framework/Queue، وتحديد SLAs رقمية دون قياسات.

## الخطوة التالية
**Stage6 — Interactions & Contracts**: تحويل الـ16 Seam إلى عقود semantics ودقة التحقق والإيدمبوتنسي والأخطاء والحقول/الإصدارات، مع استمرار تأجيل اختيار transport أو topology حتى Stage7. بوابات البيانات الحقيقية لا تُعتبر مغلقة.
