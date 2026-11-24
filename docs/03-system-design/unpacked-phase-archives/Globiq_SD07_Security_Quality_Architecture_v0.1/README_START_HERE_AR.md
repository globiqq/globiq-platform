# Globiq SD-07 — Security & Quality Architecture (v0.1)

**Date:** 2026-10-25 | **Status:** `LANE A — CANDIDATE / NOT APPROVED FOR BUILD`

## ملخص المخرجات
- **24** Threat Scenarios مخصصة لـGlobiq (مخاطر فعلية مرشحة؛ ليست حوادث منفذة ولا ثغرات مثبتة).
- **10** Asset/Trust Concerns و**12** Control Seams مرشحة، ليست مكونات Deploy مختارة.
- **24** سيناريو اختبار سلبي/موجب/Unknown — كلها لم تنفذ.
- **14** Quality Fitness Candidates تربط التصميم بنوع الدليل المطلوب، بدون SLAs مخترعة.
- **5** Diagram Source ملفات `.mmd` + 5 ملفات شرح مستقلة + Handbook واحد.

## ابدأ منين؟
1. `01_baseline/SOURCE_BOUNDARIES_AND_REFERENCES.md` لفهم المصدر وما ليس معتمدًا.
2. `02_threat_model/THREAT_SCENARIOS_24.csv` للمخاطر وسيناريوهات الاستغلال والفشل؛ مع `THREAT_MODEL_METHOD_AND_ABUSE_CASES.md` لتتبع قصص الفشل.
3. `03_security_controls/CONTROL_SEAMS_12.csv` لفصل التحكم الأمني عن اختيار أداة تقنية.
4. `05_diagrams/SD07_DIAGRAM_HANDBOOK_ALL.md` لمناقشة الـFlows وشرح كل رسم.
5. `06_verification/SECURITY_NEGATIVE_TEST_PLAN_24.csv` + `ORACLE_AND_TEST_EXECUTION_PROTOCOL.md` لتجهيز الـTest Engineer.
6. `07_review/OPEN_DECISIONS_AND_GATES.md` و`08_handoff/TEAM_REVIEW_MATRIX.md` لقرارات المهندسين والمؤسس.

## أثر مراجعة SD-06
هذا الإصدار مبني على SD06 v0.1.1 التي صححت 26 رسمًا (25 تعديلًا سلوكيًا وواحد توضيح حالة)، **لكن Render وBusiness Oracle ما زالوا مفتوحين**. رسومات SD07 إضافية Security/Quality وليس جزءًا من الـ45 UML الأصلية.

## حدود غير قابلة للتفاوض
- Unknown ≠ Allow؛ Sender ≠ Rights Holder؛ AI proposal ≠ Commercial decision؛ Provider ack ≠ Recipient acceptance؛ Admin close ≠ Business resolution.
- RJ-01 وRJ-02 مستقلان، والحضور خارج المنصة ممكن؛ لا نُجبر كل الأطراف على Accounts.
- O2 Modular Monolith اختيار استكشافي فقط؛ لا Network deployment أو Security Product مختار.
- لا تعتبر سجلات الاختبارات أو مصفوفة المخاطر دليلًا على اختبار ناجح أو امتثال.
