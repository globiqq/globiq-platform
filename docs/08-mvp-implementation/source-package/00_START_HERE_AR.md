# Globiq — MVP Implementation Roadmap v1.0 | اقرأ ده الأول
**Status:** WORKING IMPLEMENTATION PLAN — ready for engineering planning, **not** a claim that features are implemented, tested or production-ready.
**Prepared:** 2026-11-06 | **Approach:** Lean / build → test → improve → document.

## الهدف
دي حزمة تسليم عملية لكل عضو في تيم Globiq **وللـLLM اللي بيشتغل معاه**. مش إعادة لمرحلة الـBusiness Analysis، ومش فرض Architecture أو Tech Stack قبل فحص الـRepository.

## تقسيمة الفريق — دي المرجعية الحالية
| صاحب المسؤولية | المجال | حدود المسؤولية |
|---|---|---|
| **Founder (إنت يا بشمهندس)** | **Backend & backend integration lead** | الـBackend، صلاحيات الـAPI، البيانات المخزنة، versioning، review decisions، rules gating، والتكامل مع بقية الأجزاء. لم يعد محمد أيمن مُعرَّفًا هنا كصاحب الـBackend؛ تم تحديث الملكية حسب توجيه المؤسس الأخير. |
| **Mohamed Ragab + his AI/Data team** | **AI/Data end-to-end owner** | المكوّنات والتقييم والبيانات الخاصة بالـDocument Intelligence والـMarketplace dataset. **رجب وحده** يختار الـAI architecture ويقسم التاسكات بين أعضاء فريقه؛ مفيش أي توزيع داخلي مفروض في الحزمة. |
| **Mostafa** | **Frontend / UI** | تجربة الاستخدام والشاشات والتكامل مع Backend؛ لا يحفظ قرارات الاعتماد محليًا باعتبارها مصدر الحقيقة. |
| **Aya** | **Testing / QA** | اختبار الـContracts والرحلات والسيناريوهات السلبية والـregression؛ تسجل نتائج تنفيذ حقيقية، لا «Passed» بناءً على الورق. |
| **Samar** | **DevOps** | بيئات التشغيل، إعدادات التطوير/التجربة، CI/CD، أسرار التشغيل، النشر والرجوع، بالتنسيق مع Backend/AI. |

## بالضبط أي نسخة من الرؤية هننفذ؟
1. **Document Intelligence / Agent**: رفع Commercial Invoice وPacking List كبداية تنفيذ، استخراج + Evidence، مراجعة بشرية، ربط نسخ مستندات، مقارنة مؤهلة، Findings، نسخ جديدة + `STALE` + `Re-check` صريح. **15 عائلة مستندات مستهدفة** بعد إضافة Credit Note وReceipt وGRN؛ تأهيل كل نوع/فرع قبل إعلان دعمه. مش كل الـ15 لازم يتبرمجوا في نفس أول Vertical Slice.
2. **Marketplace = Browse-Only**: رجب وفريقه يحللوا بيانات تجارة من مصدر مصرح به (دولة → منتج → دولة)، ثم يولدوا Dataset لشركات وعروض **افتراضية** قابلة للتصفح، مع lineage وتسميات `Synthetic/Demo`؛ Backend يخدم الـCatalog وFrontend يعرض القوائم والتفاصيل. **لا Search، ولا semantic ranking، ولا chatbot في الـMVP الحالي.**
3. **Synthetic-first**: لا رفع مستندات عملاء حقيقية أو إدخالها في مزود OCR/LLM خارجي دون تصريح وحقوق معالجة وضوابط مناسبة. لا نشر أسماء شركات مُختلقة كأنها شركات حقيقية.

## استخدم الحزمة إزاي؟
- **كل مهندس/LLM يقرأ:** `shared/01_SHARED_SYSTEM_CONTEXT_EN.md` ثم `shared/02_IMPLEMENTATION_ROADMAP.md` ثم `shared/03_OWNERSHIP_AND_INTERFACES.md` ثم ملفه تحت `roles/`.
- **لإطلاق جلسة LLM:** استخدم `shared/04_LLM_COLLABORATION_PROMPT.md` مع دورك. اطلب منه يبدأ بـRepository Inventory ثم Task 1، **مش يولّد نظام ضخم من غير كود المشروع**.
- **أمثلة البيانات:** `examples/CONTRACT_SHAPES.synthetic.json` أمثلة توضيحية **غير مجمدة**؛ ليست OpenAPI نهائية ولا Dataset ناتجة عن التحليل.
- **لمعرفة إننا خلصنا:** `shared/05_ACCEPTANCE_AND_RELEASE_GATES.md`.
- **التاريخ والقرارات:** `shared/06_DECISION_TRACE_AND_OPEN_ASSUMPTIONS.md`.

## تسليم خفيف مش بيروقراطي
كل صاحب دور يلتزم بـ3 مخرجات متكررة فقط: **(أ) ماذا بنيت/غيرت؟ (ب) كيف اختبرته؟ (ج) ماذا يحتاج من الآخرين/ما المعطل؟** مع رابط commit/PR أو دليل فعلي عند وجوده.

## ملاحظة مهمة للـLLMs
دي **خطة عمل وتنسيق** وليست أمرًا لبناء خدمات/جداول/مجلدات بأسماء مفروضة. لو Repository أو تصميم قائم يخالف التفصيل المقترح بدون ما يخالف قرار المنتج أو الأمان، حافظ على القائم واستشر صاحب الدور. الأولوية: أحدث قرار مؤسس → هذه الحزمة → Mock v0.2 للتوضيح → Lean Baseline v1.6 للـDocument Agent → Gate B Draft v0.1 كنقطة استرشاد، وليس كـAPI مجمدة.
