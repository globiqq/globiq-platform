# Globiq — Backend Architecture (حزمة موحدة)

**النسخة:** v0.1 (تجميع وثائق المراحل المتاحة) — 27 نوفمبر 2026  
**الحالة:** `CONDITIONAL DESIGN CONSOLIDATION` — لا تعني قبول معماري نهائي، نجاح اختبار Backend حقيقية، أو تصريح Pilot.

## ما الذي تسلّمه هذه الحزمة؟
- جميع ملفات حزم **D1 وStages 02–11** الأصلية، مع الحفاظ على النصوص والأدلة والـSchemas والـDiagrams والـRegisters.
- ملفات سياق وفهرسة صريحة لمرحلتَي **00 و01**؛ وهما **Context Consolidation وليستا Stage Sign-off**.
- إعادة تنظيم أسماء المجلدات بالترتيب الهندسي، مع فهرس يوضح قراءة كل مرحلة.
- سجل يميّز القرارات المعتمدة والتوصيات والتقنيات المؤجلة وشروط جاهزية التنفيذ.
- Manifest للملفات وSHA-256 للنسخ الأصلية.

## مهم جدًا: نوعان مختلفان من "النهائي"
1. **نهائي بمعنى حزمة معمارية موحدة ومناسبة للمراجعة والرفع للمستودع:** نعم، هذه هي النسخة المجمعة.
2. **نهائي بمعنى Production-Validated / كل المراحل معتمدة:** لا. Stage 9 ما زالت Partial Validation، وStages 10/11 Conditional، وقرارات تجارية وأمنية حاسمة ما زالت مفتوحة.

## Scope الحالية
Document Agent: Invoice + Packing List، مراجعة بشرية مستقلة وربط ومقارنة مؤهلة، وإصدارات غير قابلة للاستبدال. Marketplace: Synthetic Browse-Only مستقل؛ لا Search / Chatbot / Autonomous Workflow ضمن أول MVP.

## التسلسل المتفق عليه
**أولًا:** Architecture ZIP المنظمة (هذه الحزمة). **ثانيًا:** تجهيز Documentation كاملة لخطة Stage 12، بمراحل ومهام واعتماديات واختبارات وشروط قبول. **ثالثًا فقط:** تنفيذ Claude Code خطوة بخطوة بناءً على الخطة، لا قبلها.

**ابدأ:** `00_GOVERNANCE/ARCHITECTURE_STAGE_INDEX.md` ثم `00_GOVERNANCE/DECISION_STATUS_AND_VALIDATION_GATES.md`.
