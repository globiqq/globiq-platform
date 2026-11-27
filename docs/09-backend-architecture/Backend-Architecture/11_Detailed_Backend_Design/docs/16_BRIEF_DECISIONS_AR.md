# 16 — Stage11 قرارات هندسية مختصرة (مش موافقات مؤسس جديدة)

| # | القرار المرشح | المعنى البسيط | الحالة |
|---|---|---|---|
| 1 | Domain-Modular Core | 12 مسؤولية منطقية داخل Backend واحدة بدل Microservices مبكرة | Recommended |
| 2 | Ports & Adapters | نبدّل Django/FastAPI أو storage/worker adapter من غير تغيير قواعد الـDomain | Proposed |
| 3 | PostgreSQL Candidate | حفظ الحالات والعلاقات والقرارات في DB مترابطة مع Constraints وTenant Scope | Unvalidated |
| 4 | Immutable Document Version | لا تعديل PDF الأصلي، أي ملف جديد = Version جديدة | D1 policy + candidate physical enforcement |
| 5 | Commit-time Authorization | لا اعتماد Review/Link/Compare بصلاحية أو Hold قديمة | D1 accepted invariant, design proposed |
| 6 | Independent Reviews/Links | Maker لا يعتمد نفسه؛ Review على إصدار محدد، Link على نسختين ونطاق معلوم | D1 accepted |
| 7 | Safe Comparison | RuleVersion مؤهلة + Explicit Compare؛ Outcome/Freshness/Reliance منفصلة | D1 accepted + detail proposed |
| 8 | No unsafe endpoint | Finding Closure/Rule Publish/Admin Recovery لا تُفعّل بدون سلطة مؤهلة | Policy gate |
| 9 | Durable AI Jobs | OCR تقترح Candidates فقط؛ retries/unknown reconciliation بدقة | Proposed |
| 10 | Private Source Storage | PDF/Evidence في private bytes مع Digest وحقوق وصول مستقلة | Proposed |
| 11 | Mandatory Audit & Idempotency | القرار المؤثر وسجل تدقيقه ينجحان معًا، والتكرار لا يكرر الأثر | Proposed enforced design |
| 12 | Viewer DTO separate | Viewer حالة التنفيذ/الحداثة فقط، بلا نتيجة/قيم/عدد اختلافات | D1 accepted |
| 13 | Synthetic Marketplace | Fictional Browse Only وبإصدار مؤهل للنشر، بلا Search | Founder scope + candidate release design |
| 14 | Final Stack OPEN | Django/DRF vs FastAPI وRLS وCloud/Queue محتاجين اختبارات فعلية | Deferred |

**مهم:** Stage11 = Conditional Detailed Design؛ Stage9 Runtime Gate لا تزال `NOT_MET`، وقرارات Stages7–10 لا تتحول Approved لأننا كتبنا SQL وRoutes.
