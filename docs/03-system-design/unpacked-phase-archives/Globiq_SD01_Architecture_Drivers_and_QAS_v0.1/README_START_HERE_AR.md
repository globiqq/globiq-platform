# GLOBIQ — SD-01 / Architecture Drivers & Quality Attribute Scenarios

**v0.1 • 25 October 2026 • Desk-prepared for review • Lane A only • Architecture NOT selected**

يا بشمهندس، دي أول حزمة بحث هندسي فعلية بعد SD-00. هدفها توصيل **BA & Discovery → Architecture Driver → Testable Scenario → Architectural Question → Decision/Gate** من غير ما نختار Technology أو ندّعي Scope/Customer Validation.

## إيه الموجود؟
- **12 Driver** كل واحد موصل بـHC/QR/FR/NT/Gates، والـImpact بتاعه سؤال معماري مش حل جاهز.
- **24 QAS** مرتبطة واحد لواحد بالـ24 Quality Requirement الأصلية، بنفس QR IDs والتسمية المرجعية.
- **6 QAS إضافية** لـPerformance/Availability/Recoverability/Capacity/Modifiability/Observability لكن **دي أسئلة هندسية جديدة وليست متطلبات BA معتمدة**، ومفيهاش SLA مخترع.
- **80/80 requirements** mapping للحفاظ على شمول مراجعة المتطلبات، مع توضيح إن الربط الجديد analyst-proposed، مش تعديل في الوثائق المعتمدة.
- **5 Test Walkthroughs** توضح مخاطر التسريب والتفويض والـtimeout والـclosure والـAI.
- **2 Mermaid maps** للتفاوض على Drivers/Gates فقط، **مش من ضمن 45 Diagram في خطة SD-00**.
- سجل مخاطر وقرارات مفتوحة، Gate and QA، وملف Handoff للتيم.

## اقرأ بالترتيب
1. `01_foundation/SD01_CHARTER_AND_EVIDENCE_BOUNDARY.md` — إيه المعتمد وإيه المشروط.
2. `02_drivers/DRIVER_ANALYSIS_AND_ARCHITECTURE_QUESTIONS.md` + `ARCHITECTURE_DRIVER_REGISTER.csv` — إيه اللي بيشكل التصميم.
3. `03_quality_scenarios/QAS_FULL_SCENARIO_CARDS.md` + `QAS_REGISTER.csv` — صياغة كل اختبار.
4. `03_quality_scenarios/FOCUSED_WALKTHROUGHS_AND_ORACLE_PLAN.md` — النقاشات المعقدة.
5. `04_risks_decisions/DECISION_AND_UNCERTAINTY_LOG.md` — القرارات اللي تستلزم أصحاب اختصاص.
6. `06_diagrams/` — ناقش بالرسم؛ لا تعتبره Architecture مختارة.
7. `07_review_handoff/SD01_GATE_AND_QA.md` — إيه المؤهل فعلاً للانتقال لـSD-02.

## نتيجة المرحلة الحالية
**SD01-DESK-COMPLETE / REVIEW PENDING / NOT IMPLEMENTATION APPROVED.** نقدر نستكشف SD-02 Conceptually على Lane A، بينما Evidence/rights/oracles/customer gates لسه مفتوحة حسب الـBA.

## Sources and methods
- User's BA00-BA09 release with original BA01…08 frozen baselines and BA09 source-preserving registers.
- User's Discovery v0.1 baseline (conditional) and SD-00 documented starting map.
- System-Design-Skill v1.0 (flexible reasoning guide).
- SEI Quality Attribute Workshop six-element scenario structure and ISO/IEC 25010:2023 reference taxonomy, and OWASP LLM Top 10:2025 (external methodological **not business authority**).
