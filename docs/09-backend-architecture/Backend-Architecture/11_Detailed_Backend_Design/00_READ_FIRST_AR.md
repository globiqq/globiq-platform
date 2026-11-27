# Globiq Backend — Stage 11 | Detailed Backend Design — Conditional v0.1

**التاريخ:** 2026-11-25  | **الحالة:** `DESIGN_PREPARED_CONDITIONAL / BUILD_READY_GATE_NOT_MET`  | **النطاق:** Synthetic-first Invoice ↔ Packing List مع Browse-Only Fictional Marketplace.

## أهم نتيجة يا بشمهندس
جهزنا **تصميمًا تفصيليًا مرشحًا** ينقل حدود Stage 4/5/6 وسجل Stage 10 إلى مستوى Ports، وبيانات تخزين مرشحة لـPostgreSQL، وحواجز Authorization عند الـCommit، وHTTP/JSON Candidate Routes، وعقود AI Worker/Outbox، والاسترجاع، والاختبارات وترتيب بناء الـVertical Slice.

**ليس لدينا:** موافقة نهائية على Django/DRF أو FastAPI، أو SQL Migration تم تنفيذها على PostgreSQL، أو Backend منتج مجتازة اختبارات الأمان، أو موافقة لمعالجة مستندات عملاء حقيقية. **Stage 9 = 72 reference/contract PASS + 1 expected XFAIL، و0/80 Stage 8 Product Tests؛ Runtime Gate ما زالت مفتوحة.**

## ماذا تتصفح؟
1. `docs/01_SOURCE_SCOPE_AND_DECISION_LEVELS.md` — ما هو معتمد ومقترح وممنوع.
2. `docs/02_BACKEND_PACKAGE_AND_LAYERS.md` — 12 Module وPorts واتجاه Dependencies.
3. `docs/03_ENTITY_AND_PERSISTENCE_DESIGN.md` — 36 Entity وكيفية حفظها دون 36 جدول تلقائي.
4. `sql/postgresql_candidate_core.sql` — مثال DDL PostgreSQL *مرشح وغير منفذ*، مع قيود قابلة للمراجعة.
5. `docs/04_TRANSACTION_AND_CONCURRENCY_DESIGN.md` — عمليات Review/Link/Compare/Hold/Admin/Upload حرجة.
6. `docs/05_API_ROUTING_AND_DTO.md` و`registers/OPERATION_TO_ENDPOINT_AND_GUARD.csv` — 41 Operation مع Route أو سبب غيابها.
7. `docs/06_IDENTITY_RIGHTS_AND_TRUST_ENFORCEMENT.md` — منع الـAdmin-only access والتسريب وإعادة استخدام Authorization قديمة.
8. `docs/07_DOCUMENT_STORAGE_AND_AI_JOBS.md` — تخزين/AI/worker/outbox/reconciliation.
9. `docs/08_REVIEW_LINK_COMPARISON_AND_FINDINGS.md` — Golden Path وInvariants.
10. `docs/09_PROVENANCE_HOLDS_AND_AUDIT.md` — Late evidence والتأهيل والـHolds.
11. `docs/10_MARKETPLACE_AND_QUALIFICATION.md` — Synthetic data فقط، والتصفح بعد تأهيل إصدار الكتالوج.
12. `docs/11_ERROR_SEMANTICS_AND_CLIENT_COMPAT.md` — Status semantics، Pagination، Idempotency.
13. `docs/12_SECURITY_OPERATIONS_RECOVERY.md` — Security / Telemetry / Restore.
14. `docs/13_TEST_MATRIX_AND_EVIDENCE.md` — اختبارات P0/P1 مرتبطة بالقرارات.
15. `docs/14_OPEN_DECISIONS_RISKS_AND_HANDOFF.md` — بوابات التوقف وأصحابها.
16. `docs/15_DETAILED_EXPLANATION_AR.md` و `docs/16_BRIEF_DECISIONS_AR.md` — الشرح والملخص.
17. `docs/17_STAGE12_HANDOFF.md` — Implementation sequencing and ownership.
18. `STATIC_QA_REPORT.md`, `FILE_MANIFEST_SHA256.csv` — تحقق سلامة التسليم.

## قوانين القراءة
- الملف `source_stage6_contracts/` نسخ **غير معدّلة** من 13 JSON Schemas وأمثلتها من Stage6 للاختبار المرجعي؛ ليست عقود API نهائية.
- الملف `sql/postgresql_candidate_core.sql` **لا يُنفذ في Production** من غير مراجعة DBA وMigration Plan والـD1 authorization tests.
- `proposed_openapi.json` يعرض **subset** من API Candidate Routes وليس ترجمة كاملة لجميع عمليات Stage6 إلى HTTP.
- الأوامر المحجوبة (إغلاق Finding، نشر قواعد المقارنة، استرداد Admin حقيقي، نشر مصدر بيانات غير مؤهل) لا نفتح لها Endpoints للمستخدم في التصميم.

## تسلسل السلطة
1. 30 Founder Policies من D1 = `ACCEPTED` ضمن نطاقها؛ **D1.31 = Recommended فقط**.
2. Stages 4–8 = `CONDITIONAL / PROPOSED` حسب المصدر؛ Stage9 Reference Evidence جزئية.
3. Stage10 Canonical ADRs = `RECOMMENDED/DEFERRED`, لا واحدة `ACCEPTED_ADR` نهائيًا.
4. Stage11 = Detailed Candidate/Design Handoff، لا يرفع أي مستوى موافقة ولا يغيّر الأصل.
