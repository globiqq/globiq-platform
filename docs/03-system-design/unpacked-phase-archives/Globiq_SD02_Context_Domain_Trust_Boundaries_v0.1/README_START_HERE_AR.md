# GLOBIQ — SD-02: System Context, Domain Model & Trust Boundaries
**Status:** `DRAFT / LANE A / CONCEPTUAL ONLY / NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25  
**Selected solution / architecture:** `NONE`  
**Authority:** BA-00…BA-09 baseline original; SD-00 and SD-01 are derived studies, not a new business authority.

## النتيجة باختصار
SD-02 يحدد **حدود النقاش المعماري** فقط: من الأطراف، ما المفاهيم التي يجب عدم خلطها، أين نعبر حدودًا تتطلب Rights/Authority مستقلة، وما الذي لا يزال مجهولًا. لا يختار تطبيقًا أو مزودًا أو بنية حاويات أو API أو قاعدة بيانات أو نماذج AI.

هذا الإصدار يُعد تحديثًا استكشافيًا لـ **7 IDs من الـ45 المخطط لها** في SD-00؛ بالإضافة إلى **رسم واحد جديد مُساند** `SD02-TB-01` خارج عدد الـ45، لمنع خلط خارطة المخاطر بخارطة C4. بعض الرسوم الثلاثة `UML-UC-01/02`, `UML-CL-01`, `SYS-FL-01` كان لها Seeds في SD-00؛ الملفات الحالية تنقيحات **ولا تُحسب إضافات منفصلة**.

## ترتيب القراءة
1. `01_governance/SCOPE_AUTHORITY_AND_SOURCES.md` — ما نعرفه وحقوق الاختصاص وحدود الاستنتاج.
2. `02_context/SYSTEM_CONTEXT_AND_ALTERNATIVES.md` + `EXTERNAL_RELATIONSHIP_REGISTER.csv` — الشخص ليس بالضرورة مستخدمًا، والقناة ليست API.
3. `02_context/ACTOR_AND_GOAL_MATRIX.csv` — الممثلين، الأهداف، مصادر الاختصاص، حق الدخول المحتمل، والجهل الباقي.
4. `03_domain/DOMAIN_LANGUAGE_AND_INVARIANTS.md` و`DOMAIN_CONCEPT_REGISTER.csv` — Vocabulary تجاري، ليس DB Schema.
5. `04_trust/TRUST_BOUNDARY_AND_RIGHTS_ANALYSIS.md` و`TRUST_BOUNDARY_REGISTER.csv` — الفصل المستقل لكل عبور وحقوق البيانات.
6. `05_diagrams/` + `06_traceability/DIAGRAM_REVIEW_CATALOG.csv` — 8 رسوم مصدرية نصية ومعايير المراجعة.
7. `07_quality/SD02_REVIEW_GATE_AND_HANDOFF.md`, `NEGATIVE_CASES.csv`, `STATIC_QA.json` — شروط QA وتحويل المشاكل إلى SD-03.

## الانضباط بالـBaseline
- `RJ-01` و`RJ-02` **مستقلتان**، والتحويل من الأولى للثانية اختيار سياقي وليس شرطًا للاستخدام.
- `SP-A`, `SP-B`, `SP-C`, `SP-D` بدائل بحثية للـRJ-02؛ `SP-C+` حالة تعاون اختيارية و`SP-RJ01` مسار مستقل؛ لم يُختَر Winner أو MVP.
- `S-02` Active Importer Operations **مرجع بحثي**، وليس عميلًا مثبتًا أو قرار Launch.
- `Actor`, `Performer`, `Policy Owner`, `Decision Authority`, `Disclosure Authority`, `Issuer`, `Uploader`, `Rights Holder`, `Technical Admin` أدوار مختلفة؛ قد يجمع فرد أدوارًا حين توجد سلطة صحيحة فقط.
- لا نفترض توفر Customs API أو ERP integration أو مصدر بيانات حي أو ربط SentinelX أو Provider AI في الإنتاج.
- أساس الـDomain المفاهيمي هنا مسموح في BA09-06، أما الـClass implementation attributes, cardinality, services, flows of production فهي **غير محددة**.

## ملفات الرسم
`.puml`: Use Case, Conceptual Class, C4-style Context (standalone PlantUML). `.mmd`: process independence, evidence-lineage candidate, multi-axis status, trust abuse cases. كل diagram يصرح أن المحتوى Proposed وأن مسار الـBuild غير مسموح. المصدر النصي قابل للتحرير ويمكن تصدير SVG/PNG بعد توفر renderer.

## حالة الـRelease
`SD02-DESK-PREPARED / MACHINE-CHECKED / HUMAN REVIEW PENDING`. يحتاج مراجعة الـFounder والـBA domain owners والـSecurity/Data/AI specialists؛ ليس اعتمادًا لحل تقني.
