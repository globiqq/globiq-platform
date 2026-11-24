# Globiq — SD-03 Architecture Strategy & Trade-off Analysis
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

## القرار الرئيسي المقترح
**لا نعتمد Microservices شاملة من البداية بسبب احتمال النمو وحده.** ترجّح مقارنة الخيارات، بصفة **Research Recommendation وليست قرار Build**، تجربة **Modular Monolith محكوم الحدود** (O2) مع قابلية فصل عمليات AI/الـDocument Processing الثقيلة إلى Worker مستقل (O3) عند وجود أدلة تشغيلية/أمنية تبررها. Microservices كاملة (O4) تظل خيارًا استراتيجيًا مشروطًا بوجود bounded contexts ناضجة، فرق تشغيل، مبررات نشر/توسع مستقل، وميزانية تشغيل وقياسات.

## تنبيه مهم جدًا
- **قرار طريقة النشر غير قرار اختيار المنتج:** SP-A/B/C/D وSP-C+/SP-RJ01 بدائل تدخل تجاري من BA07؛ O1–O4 هنا *بدائل تنظيم برمجي* فقط، ولا تعني أن SP-C مثلًا تم اختياره.
- نستطيع تنظيم **الـDomain Modules من أول يوم** من غير إعلانها Microservices. وحدات منطقية ليست خدمات مبنية ولا وعدًا بواجهات API.
- مخرجات الدراسة ليست Infrastructure Diagram معتمدة ولا اختيار Django/Node/Kafka/Kubernetes/Cloud ولا إثبات قابلية حمل فعلية.
- اختبار سيناريوهات SD01 لم ينفذ؛ لا تمثل الخانات النوعية أدلة أداء أو تكاليف مقاسة.

## مسار القراءة للقرار
1. `01_framing/DECISION_QUESTION_AND_EVIDENCE.md` — القرار وحدود الأدلة.
2. `02_options/ARCHITECTURE_OPTIONS.md` — O1/O2/O3/O4 بتفاصيلها.
3. `03_evaluation/TRADEOFF_MATRIX.csv` و `03_evaluation/DECISION_RATIONALE.md` — مقارنة بدون نقاط مُختلَقة.
4. `03_evaluation/QUALITY_SCENARIO_CHALLENGES.md` — اختبار الخيارات أمام SD01 QAS.
5. `04_evolution/EXTRACTION_TRIGGERS_AND_READINESS.md` — متى نتحرك للخدمات المستقلة؟
6. `04_evolution/MODULE_AND_DATA_BOUNDARY_HYPOTHESES.md` — أمثلة حدود مقترحة غير ملزمة.
7. `05_diagrams/` و `05_diagrams/DIAGRAM_REGISTER.csv` — رسومات بدائل/قرار وليس UML تنفيذية نهائية.
8. `06_decisions/ADR-001_CANDIDATE_TOPOLOGY.md`, `06_decisions/FOUNDER_DECISION_BRIEF.md` — طلب اعتماد *اتجاه البحث* فقط.
9. `07_quality/QA_AND_EXIT_GATE.md`, `07_quality/VALIDATION_BACKLOG.csv`, `07_quality/OPEN_QUESTIONS.csv` — ما الذي ينقصنا.
10. `08_handoff/TEAM_REVIEW_AND_NEXT_PHASE.md` — انتقال SD04 وحدود أصحاب الأدوار.

## قراءة النتيجة بصورة صحيحة
`O2 recommended as reversible architecture exploration base` + `O3 subject to separate worker justification` + `O4 conditionally possible later` + `No Lane B approval`.

## Validation status
Manifest/hash/CSV/IDs validated statically. PlantUML/Mermaid rendering not executed unless explicitly reported; diagram layout and semantics still require human review. All synthetic scenario outcomes are expected assertions, not successful runtime tests.
