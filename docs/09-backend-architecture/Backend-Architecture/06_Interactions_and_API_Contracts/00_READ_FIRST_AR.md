# Globiq Backend Architecture — Stage 6: Interactions & API Contracts

**Version:** v0.1 | **Date:** 2026-11-25 | **Status:** PREPARED / CONDITIONAL DESIGN BASELINE — SYNTHETIC MVP ONLY

## لماذا المرحلة مهمة؟
بعد Stage 4 (Domain/Data) وStage 5 (Responsibility Ownership)، هذه المرحلة تحول **16 interaction seam** إلى عقود واضحة بين FE وBackend وAI/Data وبين الوحدات الداخلية دون فرض REST أو microservices أو queue.

## ما الذي تم تجهيزه؟
- سجل **41 Logical Operations** مصنفة بحسب المالك، نوع العمل، السلطة، والـseam؛ **ليست 41 endpoints**.
- ربط جميع **16 seams** بالعقود المقترحة، مع معاني request/response/errors/rights/retries.
- JSON Schemas وsynthetic fixtures **قابلة للفحص تقنيًا** للتراكيب المختارة (لا تمثل API منشورة).
- مصفوفات Error/Contract Tests وقرارات ومخاطر وبوابات اعتماد، مع Sequence diagrams تفصيلية.
- FE↔BE، BE↔AI/Data، وإصدار الكتالوج الخيالي، والتفويض والاسترداد والـHolds والـAudit.

## ترتيب القراءة
1. `docs/21_DETAILED_EXPLANATION_AR.md`: شرح مفصل مناسب للفريق والمؤسس.
2. `docs/20_BRIEF_DECISIONS_AR.md`: خلاصة القرارات ببساطة.
3. `docs/02_INTERACTION_ARCHITECTURE_AND_16_SEAMS.md`: من يتحدث مع من ولماذا.
4. `docs/04_CONTRACT_CONVENTIONS_AUTHZ_RIGHTS.md`: قاعدة جميع العقود.
5. `docs/05_FRONTEND_BACKEND_CONTRACTS.md` حتى `docs/10_PROVENANCE_TRIAGE_HOLD_RELIANCE.md`: تفاصيل الأعمال.
6. `docs/11_ERRORS_IDEMPOTENCY_CONCURRENCY.md` و`docs/12_CONTRACT_VERSIONING_AND_EVOLUTION.md`.
7. `contracts/schemas/` و`contracts/examples/`: بنية وحالات Synthetic.
8. `docs/17_TEST_STRATEGY_AND_ACCEPTANCE.md` و`registers/`.
9. `docs/19_QUALITY_GATE_AND_NEXT_STAGE.md`: شروط العبور لـStage 7.

## مرجعية وصلاحية
- D1 DEC-01..30: **Founder-accepted policy**؛ DEC-31: **engineering recommendation only**.
- Stage 4 وStage 5: **conditional logical design candidates**، وليست قواعد بيانات أو وحدات منشورة.
- رخص/حقوق ملفات العملاء وExternal OCR/LLM، وعزل سرية حالات الـReviewers، وRecovery trust، ومَن يُغلق Findings ويعتمد Rule Versions: **OPEN / gated**.
- لا Backend runnable verified على GitHub `main` عند inventory SHA `a5a6f8caef088f29b29d09f69c780457b4127505`؛ احتمال وجود فروع أخرى/كود محلي قائم.
- **لا تدعي هذه الحزمة تشغيل API أو اختبار تكاملي أو توقيعًا نهائيًا.** فحوص الـQA الثابتة للملفات شيء مختلف.

## حدود النطاق
Commercial Invoice ↔ Packing List versioned document-agent golden path؛ 15 families هدف qualification وليس كلهم مدعومين. Browse-Only Marketplace synthetic/demo؛ No Search, Chatbot/RAG, Agentic Workflow, real supplier claims, external bank/customs acceptance.
