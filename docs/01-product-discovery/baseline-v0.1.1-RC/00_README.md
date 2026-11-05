# Globiq — Product Discovery / Desk Discovery Baseline v0.1.1-RC

**Product:** Globiq — AI-Powered Global Trade Intelligence & Coordination Platform  
**Version:** 0.1 — Provisional Desk Discovery Baseline  
**Baseline date:** 21 October 2026  
**Decision:** DQ-012 approved — Conditional Handoff to Business Analysis using RJ-01 / RJ-02; no final MVP.  
**Owner:** Globiq product initiative — working discovery material, not independently audited.  
**Status:** Release candidate for formal baseline review; DQ-012 approved authoring and conditional BA handoff, not acceptance of document quality; customer/field validation pending.  
**Intended audience:** Founder / Product / BA / UX / Backend / Frontend / ML / Data / QA / Security / Delivery.

## قراءة الملف

هذه حزمة **وثائق Discovery مبدئية قابلة للتطوير**. لا يعني اكتمال تحريرها إثبات ملاءمة المنتج للسوق أو نتائج اختبارات تقنية. المرجع الموحد للمفاهيم والقرارات هو مجموعة الملفات التالية؛ تُقرأ قبل اعتماد أي Requirement أو Technology:

| ملف | المحتوى | المراجع التي يعتمد عليها |
|---|---|---|
| `01_DISCOVERY_SYNTHESIS.md` | القرار التنفيذي، الرؤية، المشكلة، نطاق البحث والحدود | DQ-004…DQ-012، E، H |
| `02_CUSTOMERS_JOURNEYS.md` | الشرائح، الأطراف، Jobs، الرحلتان RJ-01/RJ-02 | S، P، DQ |
| `03_EVIDENCE_LEDGER.md` | الأدلة الأساسية وتقييم قوتها وقيودها | E-01…E-14، INT-01، SRC |
| `04_OPPORTUNITIES_MARKET.md` | الفرص والمنافسون والـBusiness Model وحجم السوق | O، BM، DG، H |
| `05_DECISION_LOG.md` | قرارات واستيضاحات DQ-001…DQ-012 | DQ |
| `06_ASSUMPTION_REGISTER.md` | 74 فرضية وصفية، المستوى، طرق الاختبار | H-01…H-74 |
| `07_RISK_REGISTER.md` | 29 خطرًا وسبل المعالجة وسجل الموانع | R-01…R-29 |
| `08_FEASIBILITY_DATA_AI.md` | المصادر الـ11، الاختبارات، ضوابط الـAgent | DS، FE، H، R |
| `09_VALIDATION_BACKLOG.md` | برنامج مقابلات وتجارب ومقاييس وقواعد اتخاذ القرار | V، T، H |
| `10_CONDITIONAL_HANDOFF.md` | تسليم BA وحدوده والتتبع وإدارة تغيير الأدلة | RJ، BR-P، DQ |
| `11_SOURCES_GLOSSARY.md` | سجل المصدر والتعريفات وحدود المصطلحات | SRC، GL |

## سياسة المعرفة والتوثيق

1. **Approved direction** = قرار مؤسس/صاحب المنتج بخصوص النطاق أو المبدأ؛ لا يساوي Market Validation.
2. **Source-supported** = مستند/مصدر رسمي يدعم ادعاء محدودًا ضمن سياقه، مع قابلية تغيّر المصدر بمرور الوقت.
3. **Reported** = إفادة مقابلة أو منشور عن تجربة؛ غير مدققة من سجلات أصلية أو أطراف مستقلة.
4. **Hypothesis** = اعتقاد/فرصة أو تفسير لم يُختبر بعد؛ لا يُنقل بوصفه نتيجة مثبتة.
5. **Synthetic / narrative** = أمثلة مختلقة لأغراض الشرح والاختبار وليست معاملات حقيقية.
6. **Pending test** = ليس لدينا قياس أداء أو اختبار تجاري مكتمل؛ لا نعطيه علامة Passed.

## شؤون النسخ والتغيير

- هذه النسخة **v0.1.1-RC** هي حالة المعرفة حتى 21 أكتوبر 2026؛ خطّ أساس وليس نسخة production-approved.
- الملفات المرجعية القديمة التي تحمل أسماء مشروعات تاريخية تُحفظ كمصادر بحثية؛ الاسم الوحيد في هذه الحزمة **Globiq**.
- مقابلات الشركات لم تتم بصورة كافية؛ لا تُستبدل بالـcommunity posts أو Synthetic data.
- أي مستند BA/Design لاحق يربط Requirement ID بمصدره، Decision ID، Hypothesis ID، وRisk ID.
- أمثلة التسعير والأرقام السوقية في المقترح الأقدم افتراضات تاريخية **غير معتمدة**.
- **Formal baseline sign-off pending:** approval of DQ-012 did not waive source review or document QA.
- v0.1.1-RC corrects hypothesis evidence attribution. H-01/H-02 and H-20 particularly have no direct incident evidence in E-05/E-06/E-11 or E-04/E-10 respectively.
- الشهادات التجارية السرية لقريب المؤسس غير متاحة/غير مصرح بمشاركتها؛ لا تُطلب أو تُختلق.

## Definition of Done — لهذه النسخة بالذات

- تغطية القضايا البحثية والأدلة وقرارات النطاق والافتراضات والمخاطر، وتوثيق ما لم يُختبر.
- تحديد اتجاهين بحثيين ورحلتين مرجعيتين وقرار مشروط بالانتقال إلى BA.
- عدم ادعاء حسم First Customer، WTP، Revenue Model، Launch Geography، MVP، Architecture، أو Model Accuracy.
- خطة تحديث محددة عند أول مقابلات ميدانية/اختبارات جدوى.

**حالة القرار:** يمكن بدء BA وتصميم *مقترح مشروط*؛ لا يعني ذلك التصريح بالتعامل مع بيانات حقيقية دون تفويض واختبارات حماية ومراجعات التزام مناسبة.
