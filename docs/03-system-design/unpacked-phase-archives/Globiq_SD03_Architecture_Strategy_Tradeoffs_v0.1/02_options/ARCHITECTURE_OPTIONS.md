# Architecture deployment options — O1…O4
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

> جميعها **شكل نشر مرشح** لخدمات رقميّة قد تُختار لاحقًا؛ إذا فاز SP-A (process-only)، فالقرار الأساسي قد يكون **لا تبنِ منصة أصلاً**. فصل O1–O4 عن خيارات BA07 إلزامي.

## O1 — Unstructured monolith / big ball of mud (comparison baseline only)
- تطبيق واحد، عملية ونشر واحد، لكن دون boundaries داخلية حاكمة.
- **مزايا:** أسرع تركيب عرض أولي، اختبار وتشغيل أبسط.
- **عيوب:** تسرب قواعد الحقوق بين الوحدات، coupling وأثر تغييرات واسع، يصعّب الفصل لاحقًا.
- **حكم:** غير موصى به حتى كنقطة انطلاق بسبب AD-01/02/03/04؛ المقارنة تقيس قيمة الانضباط الداخلي، لا تشيطن Monolith جيد التنظيم.

## O2 — Disciplined modular monolith (strongest initial exploration baseline)
- تنفيذ قابل للنشر كوحدة واحدة **ولكن** مسؤوليات معزولة Logical Modules بمنافذ صريحة، اختبارات boundaries، وملكيات واضحة للبيانات والسياسات.
- **مزايا:** معاملات محلية أبسط، تشغيل/Tracing أقل صعوبة، تعديل مبكر لحدود domain قبل توزيعها، تكلفة منصة أقل مبدئيًا.
- **عيوب:** التوسع والنشر كوحدة واحدة؛ bad modular discipline قد يرجع coupling؛ تعطل العملية قد يؤثر على وظائف أخرى.
- **شروط النجاح:** architecture fitness tests، no direct cross-module data access except intentional read models with authorization، clear ownership، تفويض محلي لا يتخطاه AI، metrics per module، exit plan.
- **لا نقرّر هنا** namespace أو DB schema أو framework أو عدد modules.

## O3 — Modular core + independently isolated background/AI workloads (hybrid candidate)
- O2 كنواة **مع worker execution منفصل منطقيًا وربما نشرًا** لمعالجة المستندات أو AI / computational jobs المصرح بها، باستخدام واجهة مهمة معزولة؛ يمكن أيضًا أن يبدأ كعامل خلفي داخل نفس منظومة النشر إذا لم توجد ضرورة لعزله.
- **مزايا:** حدود موارد/طوابير ومنع تأثير workloads متغيرة أو AI latency على الواجهات الحساسة؛ عزل أسرار الـmodel/tool واختبار workload مستقل؛ يفتح باب استقلال نشر لعمليات ثقيلة إن بررت الأدلة.
- **عيوب:** دخول partial failures وqueue semantics واحتمال تكرار التسليم وstale authorization، تكاليف monitoring ونقاط تشغيل إضافية.
- **قيد صارم:** worker لا يمتلك تفويضًا تجاريًا؛ كل Action/Disclosure يُراجع عند effect boundary ومع الحقوق الصالحة؛ output=proposal/claim وليس proof أو approval.
- **الحكم:** مرشح تجربة إذا ظهر عنق زجاجة/حاجة عزل حقيقية، ليس Service AI إلزامية اليوم.

## O4 — Full microservices from day one (future/conditional candidate)
- خدمات مستقلة في lifecycle، deployments وdatastores مستقلة منطقيًا حسب bounded contexts قابلة للاختبار، وعقود API/event مع ownership منفصل.
- **مزايا:** نشر وتوسع وفشل جزئي حسب bounded context؛ حدود ملكية أقوى *إذا كانت الحدود صحيحة*؛ إمكانية اختلاف تكوين الموارد.
- **عيوب:** distributed consistency، network fallacies، auth propagation وcross-service consent/revocation races، diagnostics/testing وCI/CD متعددة، تبعات deployment وon-call/cost.
- **مهم:** Microservices وحدها لا تضمن scalability أو confidentiality أو security؛ ولا يعني تعدد 10 agents أننا نحتاج 10 microservices.
- **معيار القبول المستقبلي:** real bounded contexts مستقرّة + استقلال deploy/load مُثبت + ملكية data + contract tests + rollback/failure recovery + operations ownership + قرار ميزانية.

## Option independent principles (لا تحدد topology)
- Access/authority/disclosure = independent least-privilege gates with `unknown` available.
- Versioned evidence and decision-time snapshots; no forced event sourcing.
- Distinguish review/case/exchange/external effect/admin closure/business disposition statuses.
- Prohibit forged customs acceptance, guessed live supplier rates or autonomous commercial decisions.
- Graceful degradation and reconciliation for uncertain external effects.
- Public API and AI tasks must not bypass domain ownership.

## External architectural references
- Microsoft Azure Architecture Center, *Microservices architecture style*: https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices
- Martin Fowler, *Microservice Trade-Offs*: https://martinfowler.com/articles/microservice-trade-offs.html
- Martin Fowler, *Monolith First*: https://martinfowler.com/bliki/MonolithFirst.html
- Stefan Tilkov, *Don't start with a monolith*: https://martinfowler.com/articles/dont-start-monolith.html (legitimate dissent; not a universal rule)
- AWS, *Strangler Fig*: https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/strangler-fig.html
