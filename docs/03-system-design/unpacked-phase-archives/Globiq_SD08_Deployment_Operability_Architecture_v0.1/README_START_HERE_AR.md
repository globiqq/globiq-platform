# Globiq — SD-08 Deployment & Operability Architecture | v0.1
**الحالة:** DRAFT / LANE A / EXPLORATION ONLY / NOT APPROVED FOR BUILD  
**التاريخ:** 2026-10-25  
**الأساس:** BA00–BA09 Conditional Baseline + SD00–SD07 + SD06 v0.1.1 patch.  
**قرار المستخدم السابق:** O2 Modular Monolith اتجاه استكشافي فقط؛ O3 Hybrid مشروط؛ O4 Microservices مسار مستقبل محتمل. **لا يوجد قرار استضافة أو إطلاق إنتاجي.**

## ماذا أنجزت هذه الحزمة؟
هذه دراسة تشغيل ونشر مشروطة للـGlobiq وليست Manifest استضافة أو IaC أو إعلان جاهزية. فصلنا بين (1) Logic modules LM-01..12 و(2) runtime/deployment units و(3) الموارد التشغيلية. النتائج تشمل بدائل نشر، سياسات فشل آمنة، مراقبة تحترم الحقوق، أهداف SLO/RTO/RPO غير محسومة، اختبارات Recovery، Release/rollback، وRunbooks للتيم.

## ترتيب القراءة المقترح
1. `01_framing/SD08_SCOPE_AND_SOURCE_OF_TRUTH.md` ثم `02_topology/OPTION_EVALUATION.md`.
2. `02_topology/TOPOLOGY_COMPARISON.csv` و`03_runtime/SAFE_DEGRADATION_AND_CONSISTENCY.md`.
3. `04_observability/SLI_SLO_AND_ALERT_POLICY.md`، ثم `05_recovery/RECOVERY_STRATEGY_AND_DATA_INTEGRITY.md`.
4. `07_diagrams/DIAGRAM_HANDBOOK_ALL.md` للمناقشة بالرسم مع الشرح.
5. `08_review/ADR-004_CANDIDATE_DEPLOYMENT_OPERABILITY.md` و`08_review/OPEN_DECISIONS.csv` للقرارات الناقصة.
6. `09_handoff/TEAM_REVIEW_AND_NEXT_PHASE.md` للمراجعة مع التيم وSD-09.

## ما الذي **لم** ننفذه؟
- لم ننشر أي نظام أو نحدد Cloud Vendor/Region أو Provider أسعار.
- لم نختبر حملًا حقيقيًا ولا Backup/Restore فعليًا أو نفعل CI/CD أو Telemetry.
- لم نعتمد RTO/RPO/SLO أو تكلفة/On-call أو Storage/Queue تقني.
- لم نُثبت صلاحيات البيانات والتكاملات أو نغيّر قرارات BA.
- لم ننفذ Renderer لـPlantUML/Mermaid أو موافقة بشرية متخصصة على الرسومات.

## قواعد إلزامية للاستخدام
- `Candidate` ≠ approved infrastructure; diagram lines ≠ integrations allowed.
- Action authority and disclosure rights separate; effect-time reauthorization.
- `Sent` ≠ `Delivered` ≠ `Responded` ≠ `Approved`. Timeout after possible transmission → `EFFECT_UNKNOWN` pending externally sourced reconciliation.
- AI Proposal ≠ trade authority. Telemetry, backups and provider processing each require scoped lawful rights and minimized data.
- استنتاج من مصادر المشروع: RTO/RPO وميزانية الاستضافة **غير معتمدة**؛ لا نختلقها.
