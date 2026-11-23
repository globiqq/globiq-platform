# Globiq — SD-00 | System Design Kickoff & Controlled Exploration

**الإصدار:** v0.1 — 25 October 2026  
**الحالة:** `WORKING DRAFT / EXPLORATORY / NOT APPROVED FOR BUILD`  
**المصدر الحاكم:** Globiq Final BA BA00-BA09 / BA09 (25 October 2026); Discovery v0.1; System Design Skill v1.0.0  
**مصدر الحقيقة:** حزمة BA النهائية الأصلية؛ هذه الحزمة تسجل handoff جديدًا ولا تستبدل أو تعدل الـBA.

## لماذا أُنشئت هذه الحزمة؟
تحديد نطاق الدخول إلى الـSystem Design، وضبط قرار التصميم، وتقديم برنامج رسومات متدرج ومقسم حسب الهدف والاختصاص. تختلف جاهزية التوثيق عن التحقق من احتياجات العميل والحقوق والقرارات النهائية؛ لا يتم إعطاء أي رسم صفة Approved Architecture ضمن SD-00.

## قراءة أولى
1. `01_governance/SD00_CHARTER_AND_BASELINE.md`: السياق، ما هو مسموح وممنوع، وحقيقة الحزمة.
2. `01_governance/SOURCE_AND_TRACEABILITY_POLICY.md`: التعامل مع baseline وأثر التغييرات.
3. `02_architecture/SD_PHASE_MAP.md`: خطة SD-00…SD-09 المشروطة مع مخرجات ومعايير مراجعة.
4. `02_architecture/ARCHITECTURE_DRIVER_SEED.md`: drivers مستنبطة لا NFRs مقاسة.
5. `03_diagram_program/DIAGRAM_CATALOG.csv`: 45 رسمًا مرشحًا، بينها 15 Sequence و15 Activity غير مكررة من حيث السيناريو الأساسي.
6. `03_diagram_program/DIAGRAM_GOVERNANCE.md`: المعايير الإلزامية لكل رسم، وملحوظات التحقق.
7. `04_diagrams/`: **7 أمثلة استكشافية أولية** في `.puml` و`.mmd`، وليست النسخة النهائية للـUML.
8. `05_quality/SD00_GATE_AND_RISKS.md` و`06_handoff/TEAM_RESPONSIBILITIES.md`.

## ملفات الرسم
`04_diagrams/uml` = ملفات PlantUML، `04_diagrams/flows` = Mermaid؛ المصدر النصي هو الـeditable artifact. سجّل `Render status` بعد التصدير المرئي. هذه الحزمة لا تدّعي أنها اختبرت الرندرة في PlantUML/Mermaid محليًا.

## قرار مهم
**لا يتم اعتماد SP-C كحل نهائي تلقائيًا لمجرد أن المشروع اسمه Globiq.** BA07 يقارن SP-A process-only، SP-B focused review، SP-C coordinated، SP-D incumbent/managed، SP-C+ optional collaboration، وSP-RJ01 مسار موردين مستقل. لا يوجد اختيار MVP أو TO-BE معتمد حتى الآن.

## نطاق الاستكشاف الحالي
RJ-02 (التعامل مع صفقة قائمة / مراجعة الأدلة والاستثناءات) هو مرجع التحليل الأعمق حاليًا، وRJ-01 (اكتشاف شريك جديد) مستقل، وليس جزءًا إلزاميًا من رحلة RJ-02. S-02 importer operations مجرد فرضية مرجعية، لا عميل مؤكَّد.

## منهجيات مستخدمة
C4 لخرائط السياق والتفكيك عند الحاجة؛ arc42 للوثائق المعمارية؛ UML للسلوك والحالات/الأهداف؛ ADRs للقرارات، وquality scenarios لاختبار النتائج. ليس معيارنا كثرة الملفات أو فرض microservices.
