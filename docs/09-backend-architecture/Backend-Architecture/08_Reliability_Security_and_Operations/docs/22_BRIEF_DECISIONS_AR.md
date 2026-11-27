# 22 — ملخص القرارات الهندسية (سريع)

| # | الاتجاه المرشح | بالمصري |
|---|---|---|
| 1 | Fail Closed on protected effects | لو مش قادرين نثبت الصلاحية أو الـHold أو Audit، ما نطلعش موافقة جديدة. |
| 2 | Idempotency + Reconciliation | إعادة نفس الطلب بعد Timeout ما تعملش قرار جديد بالغلط. |
| 3 | Durable OCR Intents + Optional Worker | معالجة الـAI ما تعطلش الـAPI، والشغل ما يضيعش بعد Crash. |
| 4 | Current Holds checked at effect time | الشاشة القديمة ما تتغلبش على حالة الحجب الفعلية. |
| 5 | Tenant/Object/Field + Derived Rights | صلاحية Role لوحدها مش كفاية، وحق القراءة غير حق المشاركة. |
| 6 | Private Immutable Files + Digest | ملفات الفواتير خاصة ومرتبطة بإصداراتها، مع فحص واسترجاع صحيح. |
| 7 | No AI Authority | أي OCR أو LLM يقدّم Candidates فقط، ولا يعتمد أو ينشر بيانات حقيقية. |
| 8 | DB + Blob + Audit Recovery | الـBackup لازم ترجع المستندات وسجل القرارات مع بعض. |
| 9 | Redacted Observability | نراقب النظام من غير ما نسرّب محتويات التجارة والأسرار في Logs. |
| 10 | Bounded Retries/Backpressure | تمنع Retry Storm واستهلاك API/AI غير محدود. |
| 11 | Runbooks + Independent Verification | الحوادث لها خطوات ومسؤوليات واختبارات، من غير تجاوز الصلاحيات. |
| 12 | Stage9 Execution Gate | التصميم جاهز للاختبار؛ لا ندّعي نجاح أمني/تشغيلي قبل تنفيذ التجارب. |

**الحالة:** جميع اختيارات Stage8 **Proposed / Conditional** للـSynthetic MVP؛ قرارات D1.01–30 فقط مؤسسية معتمدة من Founder، أما SLO/RPO/RTO، Framework وCloud/Queue وحقوق العملاء الحقيقية فما زالت غير معتمدة.
