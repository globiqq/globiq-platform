# Globiq — Business Analysis / BA-01

## Conditional Business Context & Value Baseline

**Edition:** v0.1.0-CB   
**Date:** 22 October 2026   
**Status:** Founder-approved conditional analytical baseline — **NOT market validated, NOT MVP approved, NOT build ready.**

**Primary reference:** S-02 Active Importers, internal operations function.  
**Analysis:** Trade Execution-led; Exception & Evidence Coordination-led.  
**Approved principles:** Context-sensitive, authority-owned materiality; action completion is not confirmed exception resolution.

> This is a compiled reader copy. Maintain/edit the separated Markdown source files and machine-readable traceability CSV in the associated ZIP package. Source provenance and approval boundaries are documented in the final sections.

---
# Globiq | BA-01 — الملخص التنفيذي المعتمد مشروطًا

## القرار التنفيذي

اعتمد المؤسس في مناقشات BA-01 التركيز التحليلي **Trade Execution-led**؛ واتُفق على **Exception & Evidence Coordination** كمركز مرشح للقيمة، وعلى **S-02 (Active Importers)** بوصفها الشريحة المرجعية للدراسة — وبشكل أدق: شركة تستورد بانتظام ولديها وظيفة/فريق عمليات داخلي. **هذه قرارات لإطار التحليل وليست إثباتًا لجدوى السوق أو تحديدًا لسوق الإطلاق.**

اعتمد كذلك المبدأ القائل إن النتيجة المستهدفة هي الوصول إلى **إجراء مفهوم ومخوّل ومدعوم بالأدلة**، ثم إلى **تسوية تجارية مؤكدة** عندما تسمح الأدلة والاختصاصات بذلك، مع خفض **الجهد والزمن الصافيين** وعدم التضحية بالدقة أو صلاحيات البشر.

## المشكلة التي ندرسها

في المعاملات التجارية الدولية القائمة، قد تتوزع الالتزامات والمستندات والقرائن والتحديثات والقرارات بين عدة أشخاص وجهات وأنظمة. وعند ظهور نقص أو تعارض أو حدث يتطلب تدخلًا، قد تصبح معرفة *ما حدث* و*لماذا يهم* و*من يملك القرار* و*هل تمت المعالجة فعلًا* أكثر تكلفة وتعقيدًا من اللازم. هذا **Candidate Problem Statement** مبني على P-03/P-04 وRJ-02؛ لا توجد بيانات كافية لقياس تكراره وخسارته في الشريحة المختارة.

## العرض القيمي v0.3 — الصياغة التي قبلها المؤسس كفرضية

> **Globiq — Turn Trade Exceptions into Informed, Authorized Action.**  
> Globiq is an AI-assisted trade intelligence and coordination platform designed to help businesses managing international trade transactions understand material exceptions in context, connect relevant evidence, clarify decision ownership, and coordinate authorized next actions. Its intended value is to reduce avoidable investigation, follow-up, and rework while improving decision transparency, accountability, and evidence traceability.

**قيد التفسير:** كل تقييم لأهمية الاستثناء وكل إجراء ذي تبعات يخضعان للسياق والقواعد المنطبقة وصلاحيات الإنسان وكفاية الدليل. المنصة لا تضمن سلامة البضاعة أو صحة التقارير المرفوعة أو قبول الجمارك ولا تحسم المسؤولية القانونية.

## سلسلة القيمة المرجعية

`Trade Context` → `Evidence / Reported Event` → `Qualification of potential exception` → `Authorized next action` → `Traceable action & case disposition` → `Net benefit evaluation`.

هذه سلسلة **تحليلية وليست تنفيذًا إلزاميًا متسلسلًا**؛ في حالات معينة لا يوجد استثناء، وفي غيرها لا يمكن التحقق، وقد يمتد الإجراء خارج المنصة.

## نموذج قدرات العمل

| التسمية | الوضع التحليلي |
|---|---|
| BC-01 Trade Context Management | Core |
| BC-02 Evidence & Provenance Management | Core |
| BC-03 Exception Identification & Qualification | Core، لا تستلزم AI |
| BC-04 Exception Ownership & Decision Authority | Core |
| BC-05 Resolution Coordination | Core / Value Anchor |
| BC-06 Outcome & Decision Traceability | Core |
| BC-07 Low-friction Information Intake | Value Guardrail |
| BC-08 Controlled Multi-party Collaboration | Conditional Extension |
| BC-09 Operational Performance Measurement | Validation Enabler |

وتعمل `Business Policy & Authority Governance` كمبدأ عرضي يحتاج تحليل قواعد وتفويضات متخصص في BA-04؛ لا نُحوّله إلى منتج مستقل لمجرد إضافة قدرة.

## المبادئ المتفق عليها لحالات الاستثناء

- `Potential discrepancy` لا يساوي `confirmed material exception`، ولا يساوي `dispute`.
- أهمية الاستثناء **Context-sensitive & Authority-owned**؛ لا يجوز افتراض حدود موحدة لكافة الشركات والبلدان والعقود.
- `Action completed` لا يساوي `Exception resolved`؛ و`Administrative closed` و`Escalated` و`Awaiting external` ليست تأكيدًا للتسوية.
- `Document check passed` لا يساوي سلامة البضاعة أو قبول السلطات أو أصالة المستند.
- `Uploaded inspection report` لا يساوي تحقق أصالته أو شموله أو تحقق حالة البضاعة عند الاستلام.
- المنفعة المستقلة لشركة واحدة فرضية قيد الاختبار، والتعاون الخارجي اختياري من منظور البحث إلى أن يثبت خلاف ذلك.

## المشتري الاقتصادي والقياس

المستخدم المرجح `Import / Operations Officer`، والـChampion المرجح مدير العمليات/الاستيراد. **لا يوجد دليل بأنهما أصحاب الميزانية**؛ صاحب الموافقة على الإنفاق وحق الاعتراض المالي/التقني/القانوني يُكشف من الحالات الواقعية.

مقاييس البحث المقترحة: `Net Human Effort per Material Exception`, `Time to Authorized Next Action`, `Time to Confirmed Resolution`, `False Alert Burden`, `Material Exception Misses`, `Case Evidence Sufficiency`, `Avoidable Rework`, و`Customer Net Value / Globiq Cost-to-Serve`. لا توجد Baselines أو Targets رقمية معتمدة.

## بدائل جديرة بالمقارنة

الحل اليدوي الحالي (ERP/TMS + بريد/Excel/WhatsApp + مقدمو الخدمة)، أداة مركزة للمستندات/الاستثناءات، وطبقة قرار/تنسيق مساندة للأنظمة الحالية. **لا ندعي تفوق الحل الأخير دون مقارنة على حالات مماثلة.** BM-01 Subscription/Hybrid SaaS وBM-02 Usage fees أول فرضيتين اقتصاديتين للتحليل، وليس قرار تسعير.

## الحكم النهائي لهذه النسخة

**Conditional BA-01 Baseline — Accepted for analytical continuity.** البحث الميداني، WTP، Unit Economics، اختيار القطاع/المسار/الدولة، قواعد التفويض والتشريعات، اختبارات AI والأمن والتكاملات، والـMVP ما زالت مفتوحة. المستندات التالية توضح الربط والمخاطر والاختبارات حتى لا تتحول الفرضية المقبولة للنقاش إلى حقيقة مزعومة.


# BA-01.2 — Business Context, Problem Definition & Needs

## 1. Business Analysis framing

**Need:** خفض الاحتكاك في فهم ومعالجة الحالات المؤثرة أثناء تنفيذ المعاملات التجارية الدولية القائمة.  
**Change:** تحسين وصول المسؤولين إلى سياق صحيح وأدلة مناسبة وتفويض واضح ومسار متابعة قابل للتتبع.  
**Solution:** غير محسومة؛ يمكن اختبار تغيير إجراءات داخلية، أو أداة محدودة، أو منصة تنسيق/مساعدة.  
**Stakeholders:** مستخدمو العمليات، المديرون، أصحاب الميزانيات، المخولون بالاعتماد، أطراف السلسلة التجارية، أصحاب البيانات والجهات النظامية.  
**Value:** توفير جهد وزمن صافيين وتحسين جودة العمل والتحكم — يقاس ضد بديل حقيقي.  
**Context:** استيراد دولي، اتفاقات متعددة، مستندات مختلفة، اعتمادات خارجية، صلاحيات وأطر قانونية متغيرة.

## 2. Baseline scope

**Primary analysis route:** `Track B / RJ-02 Existing Trade Execution` — يمكن للعميل البدء دون اكتشاف مورد على Globiq. **Adjacent:** `Track A / RJ-01` يحتفظ بحقه في التحليل اللاحق، بما في ذلك انتقال علاقة جديدة إلى معاملة قائمة؛ لا اختيار MVP متضمن.

**Primary reference company:** S-02 — Active Importer with an Internal Operations Function. **Comparison lenses:** S-03 لاختبار التعقيد متعدد الطلبات/الأطراف/الدول، S-05 لاختبار مقدم الخدمة كعميل/شريك/بديل، S-04 لتأكيد منظور المصدر. **International-first** يعني حياد البحث عن الدولة، وليس ادعاء إطلاق تنظيمي عالمي.

**Current state:** لا توجد مقابلات أو معاينات شركات ممثلة ولا Process Mining. تصورات البريد/Excel/ERP وشركات الخدمات تمثل **بدائل بحث**، ولا يجوز رسم AS-IS موحد بوصفه وصفًا ملاحظًا لكل الشركات. الأبحاث `E-04`, `E-10`, `INT-01` أحداث مُبلّغ عنها/رواية غير رسمية وليست قياس تكرار.

## 3. Candidate problem statement

> في المعاملات التجارية الدولية القائمة، قد تتشتت الالتزامات والنسخ والمعلومات والأدلة بين أطراف وأنظمة. وعندما يظهر تعارض أو نقص أو حدث يستلزم تدخلاً، قد ترتفع تكلفة فهم الواقعة وتحديد مدى تأثيرها والجهة المخولة وإثبات النتيجة. هذه فرضية تشغيلية تحتاج التحقق من التكرار والسبب والجدة الاقتصادية لدى S-02.

**Provenance:** Discovery P-03/P-04؛ فرص O-01/O-02/O-05، ومسار RJ-02؛ E-04/E-10 شواهد حالات فردية، INT-01 رواية غير معممة؛ H-22/H-24/H-25 لم تتحقق. **Counterclaim:** بعض الشركات/مزودي الخدمات قد يديرون الحالات بكفاءة أعلى باستخدام حلول قائمة.

## 4. Business Value Chain (candidate)

1. **Establish relevant context:** ما العمل/الالتزام/المرحلة/التعديل المعني؟ ليس شرطًا تحميل كامل سجل الشركة.
2. **Receive relevant evidence/event:** مستند مخوّل، تحديث من جهة مسماة، أو بلاغ بشري؛ توثيق مصدره ونطاقه وتاريخه وحدود التحقق.
3. **Assess:** قد يوجد اختلاف محتمل، لا اختلاف جوهري، أو نتيجة `Unable to Determine`، مع عدم الخلط بين فحص المستند وحالة البضاعة.
4. **Determine action and authority:** مراجعة القاعدة المنطبقة وملكية القرار؛ طلب خبير أو قرار عند عدم كفاية المعلومات.
5. **Coordinate and disposition:** تتبع الإجراء، التصحيح، الانتظار، التصعيد، أو التسوية المعتمدة، مع الفصل بين حالة الإجراء وحالة المشكلة.
6. **Measure:** مقارنة المجهود والزمن والأخطاء والتكلفة والأمان والنتائج بالمسار البديل؛ عدم نسب أحداث الأطراف الخارجية إلى Globiq دون دليل.

**Exception-free and inconclusive paths matter:** إذا لم يُكتشف تعارض، تعرض النتيجة المحدودة بنطاق الفحص؛ إذا نقصت البيانات، لا يُختلق نجاح.

## 5. Candidate Business Needs (BN)

| ID | Need (not a feature) | Why/beneficiary | Source / state |
|---|---|---|---|
| BN-01 | Reliable Business Context: فهم سياق الالتزام والمرحلة والتعديلات ذات الصلة | موظف العمليات/المخول؛ عدم إساءة تفسير اختلاف | P-03, RJ-02, R-16/17؛ Candidate |
| BN-02 | Evidence Provenance & Interpretation: معرفة المصدر والنسخة والنطاق ومستوى التحقق | المراجع وصاحب القرار؛ ثقة منضبطة | DQ-008/09/10, BR-P-01/07؛ Candidate |
| BN-03 | Material Exception Identification: فصل الاختلاف الأولي عن الحالة المؤثرة وعن عدم التيقن | العمليات؛ تجنب الأخطاء والتنبيهات | P-03, H-54, R-03/16/17؛ Candidate |
| BN-04 | Clear Accountability & Authority: معرفة المكلّف بالفعل والمخوّل بالحسم | الموظف/المدير؛ منع الاعتماد غير المفوض | P-04, DQ-005, BR-P-04/06؛ Candidate |
| BN-05 | Controlled Resolution & Follow-up: متابعة التدخل والاعتماد وعدم الرد دون الادعاء بحل غير مكتمل | العمليات؛ أثر زمني/تنسيقي قابل للاختبار | O-02, RJ-02, H-22/24/25؛ Candidate |
| BN-06 | Traceable Business Outcomes: فصل نتيجة الإجراء عن نتيجة المشكلة وإثباتهما | مدير العمليات/التدقيق/الطرف المخول | BA-01-D05, BR-P-01/06؛ Candidate |
| BN-07 | Low-friction Adoption: قيمة صافية دون تكرار إدخال ومراجعة يبدد المنافع | المستخدم/المشتري | DQ-007, V-05, R-09/14؛ Candidate |
| BN-08 | Controlled Collaboration: إمكانية تبادل محدد الصلاحيات عند وجود منفعة إضافية | الأطراف المخولة | DQ-007, BR-P-03/08, V-06؛ Candidate |

**Need ownership note:** قبول المؤسس لهذه الخريطة كمرجع تحليلي لا يساوي تحقق جميع الاحتياجات لدى شريحة S-02، أو قبولها كمتطلبات جاهزة للتنفيذ.

## 6. Explicit non-needs/non-goals for this baseline

- لا استبدال تلقائي لأنظمة ERP/TMS أو قنوات الجهات الرسمية؛ ولا إطلاق عالمي بلا نطاق تشريعي.
- لا مسؤولية Managed Sourcing/Banking/Customs/Inspection/Transport أو ضمان بضائع/دفع ضمن DQ-005.
- لا جعل التسجيل الشبكي شرطًا عامًا للاستفادة المستقلة.
- لا اشتراط تقرير فحص مستقل لكل شحنة؛ ولا إلزام مستندات شحنة بمرحلة RFQ.
- لا إدراج AI agents أو architecture أو عدد خدمات أو Database Schema أو رسوم/أسعار بوصفها قرارات أعمال معتمدة.

## 7. Business constraints and sensitivities

- أدلة وشروط ونسخ معتمدة قد تختلف حسب بلد/بضاعة/اتفاق/مرحلة؛ تختص السلطات المخولة والسياسات الموثقة بتحديد انطباق القاعدة، مع احترام المتطلبات القانونية الإلزامية حيث تنطبق.
- صلاحيات مشاركة البيانات تختلف عن صلاحيات رفع الملف أو إبداء الرأي.
- التقارير البشرية والمستندات لا تثبت الأصالة تلقائيًا ولا تغني عن الدليل الخارجي حيث يلزم.
- قدرة الشركة على التفاوض/القرار لا تعني سيطرتها على زمن استجابة السلطات أو الموردين.
- مبدأ **Minimum Sufficient Business Context** يقلل الإدخال دون تزييف يقين لا تسمح به المعلومات.

## 8. Open questions that may reverse the business thesis

هل الاستثناءات المؤثرة متكررة بما يكفي؟ ما الزمن الإضافي لكل حالة؟ هل الأداة المتمحورة حول المستند تكفي؟ هل توجد بيانات مسموح استخدامها دون جهد زائد؟ هل صاحب الميزانية يرى منفعة قابلة للشراء؟ هل خدمة مُدارة/ERP قائم خيار أفضل؟ من له صلاحيات الاعتماد؟ ما الولاية/سلعة/مسار الإطلاق؟ **لا إجابة عددية أو اختيار إنتاجي مُعتمد لأي منها.**


# BA-01.3 — Stakeholder, Reference Persona & Economic Buyer Analysis

## 1. What is actually decided

Founder selected `S-02 Active Importers` as the **primary reference segment** and an **active importing company with an internal import/operations function** as a representative research model. There is **no confirmed customer organization**, interview evidence of a real buying committee, final beachhead market, buying budget, paid pilot or procurement structure. S-03 and S-05 remain cross-check segments.

## 2. Actor-role boundary (candidate)

| Role | Typical action and business impact | Authority / ownership not to infer | Primary validation |
|---|---|---|---|
| Import Operations Officer | Gather documents, detect/raise issues, follow up | Does not necessarily authorize amendments, accept cargo or buy software | V-01, recent-case walkthrough |
| Import/Operations Manager | Coordinates team and process ownership, champions change | May or may not own procurement budget, sign-off or legal authority | V-01/V-07 actual purchase path |
| Economic Buyer (unknown person) | Can authorize contract/spend or secure budget | Not the same as most active end user or champion | V-07 procurement/budget evidence |
| Commercial Approver | Accepts commercial change if delegated by the company | Approval limited by policy, contract and amount | BA-02 authority mapping |
| Finance / Procurement | Evaluates cost/controls; could approve/oppose purchase | Procurement role ≠ authority to attest physical goods | V-07 and organizational policy |
| IT/Security/Privacy | Evaluates integration, access, security, retention and data rights | System ownership ≠ trade-policy ownership | R-01/R-04/R-24, BA-02/06 |
| Supplier / Exporter | Can submit facts/docs and address corrections under agreement | Doesn't thereby decide importer acceptance or customs status | V-06 and contract analysis |
| Freight Forwarder / Customs Broker | Facilitates logistics/documents/submission where engaged | A message from broker is not proof of regulator acceptance | V-01/V-06; external-source authority |
| Inspector / Inspection Issuer | Issues bounded technical findings or independent report where applicable | Client upload ≠ validated issuer/authenticity/cargo guarantee | V-04, DQ-010 |
| Carrier / Warehouse / Receiver | May provide events, delivery or physical-condition evidence | Reported event ≠ authenticated external state | RJ-02, V-04/06 |
| Customs / Other Regulators | Issue regulatory decisions through their channels | No platform-substituted authority without valid integration/right | country-specific legal/SME review |
| Founder / Product Owner | Approves product direction, priorities, baseline and budget | Cannot validate external company authority from desk decisions | DQ-005/DQ-012/DQ-013, BA-01 decisions |

**Potential dual-hat arrangements:** owner-led importer may combine financial buyer and manager; enterprise importer may split operations, IT/security/legal, finance and procurement. Never hardcode a universal committee.

## 3. Reference persona (constructed, not interviewed)

**Persona:** `Active Importer — Internal Operations Team` (research archetype; not customer testimony).  
**Scenario context:** repeat import transactions with internally tracked documents and responsibilities. Some external steps may be delegated to a broker/forwarder. Internal tools could include ERP, email, spreadsheets or a provider portal, but **no particular stack is asserted for any real customer**.

**Jobs to investigate:** maintain trade commitment context, know applicable evidence, identify possible inconsistency, get authorized correction/acceptance, distinguish external status, close or escalate with correct semantics, report outcomes and cost.

**Outcomes to verify:** less net labor, less avoidable rework, transparent decision basis; willingness of manager and economic buyer to pay separately. **Counter-case:** outsourced importer where external provider owns most workflow and Globiq adds redundant work.

## 4. Buying center hypothesis, not a procurement process requirement

`Operations pain owner / champion → authorized economic buyer → procurement/finance/security/legal checks where relevant → contract/service approval`. Each arrow is a **research prompt**, not an actual workflow. Ask for the *last real purchase of a similar operational tool*, who raised it, what proof persuaded, what blocked it, who signed, who funded, what alternative was rejected, what changed at renewal.

## 5. RACI *questions* for BA-02 (no fabricated assignments)

- Who may **report** an issue? Who may **qualify** it as business-material?
- Who may **assign** a task, **approve** an amendment, **attest** goods condition, **accept** partial delivery, **mark** an external event as confirmed, **close** a task, **close** the case administratively, **declare** a resolution?
- Who owns the trade-policy definition and change effective date? Who can override policies when a contract/authority conflicts? (Escalate; never invent order.)
- Who owns the document, who can upload/share/export/revoke? Is the uploader only a custodian?
- Who may see an importer’s supplier prices, margins, shipment issues or inspection results across firms?
- Which evidence sources must be independently confirmed, by whom, at what expense?

**BA-02 output:** role/authority matrix scoped to real organizations, delegation evidence, sharing model, and negative cases. This BA-01 does not assert named RACI assignments.

## 6. Economic buyer discovery evidence plan

| Probe | Expected record | Disconfirming result |
|---|---|---|
| Actual repeated cases, last 90 days where permitted | Volumes, action counts, waiting vs working time, cost attribution, supporting redacted evidence | Cases rare, simple or low-cost |
| Actual software/services purchase | Approved spend, champion, signer, evaluation and blockers | No procurement budget or intent |
| Existing service boundary | Which fee/service already includes exception handling? | Already solved within managed service |
| Shadow cost analysis | Additional entry, QA, training, data access and support | Net value negative |
| Willingness to commit | Authorized trial/purchase/LOI with budget source | Only verbal enthusiasm |

No WTP or buyer-confirmation numbers are asserted by this baseline.


# BA-01.4 — Value Proposition, Objectives, Measurement & Economics

## 1. Accepted candidate proposition v0.3

**Headline:** **Globiq — Turn Trade Exceptions into Informed, Authorized Action.**

> Globiq is an AI-assisted trade intelligence and coordination platform designed to help businesses managing international trade transactions understand material exceptions in context, connect relevant evidence, clarify decision ownership, and coordinate authorized next actions. Its intended value is to reduce avoidable investigation, follow-up, and rework while improving decision transparency, accountability, and evidence traceability.

**Interpretation qualifier:** materiality is determined within approved context, evidence and authority boundaries; customer results and net savings have **not** been demonstrated. AI is a contingent means of assistance, not the reason the customer must purchase.

## 2. Audience-specific candidate propositions

**Operational user:** *Understand what needs attention, why it matters, who can act, and what evidence supports the next step — without unnecessary investigation and repeated follow-up.*

**Economic buyer:** *Reduce the net operational cost of handling material trade exceptions while improving accountability, evidence quality, and control over authorized business actions.*

**Logical difference:** User convenience/adoption and economic willingness to pay must be separately validated. Less time on a workflow ≠ attributable cash savings. Neither proposition implies faster customs release, carrier performance, trade financing, or guaranteed goods quality.

## 3. Primary and supporting Business Objectives (candidate BO IDs)

| ID | Objective (direction, not proven result) | Measurement and validity |
|---|---|---|
| BO-01 | Reduce total human effort per material exception | Net labor incl. setup, upload, verification, correction and support burden |
| BO-02 | Reduce controllable time to an authorized next action | Split action-readiness time from third-party waiting; include authority sufficiency |
| BO-03 | Improve evidence sufficiency, provenance and interpretability | Expert/owner reviewed decision support; never equate upload to verification |
| BO-04 | Reduce avoidable rework from material discrepancies | Rework causally linked to preventable misunderstandings, against baseline |
| BO-05 | Improve accountability and status truthfulness | Accurate owner, allowed action, unresolved/blocked visibility; no false 'resolved' |
| BO-06 | Demonstrate positive customer net value and feasible cost-to-serve | Real price/buyer commitment, variable costs, adoption and alternative cost |

**Status:** Founder-approved as candidate analytical direction, not authorized numeric business targets.

## 4. Metric dictionary (prospective; no fabricated targets)

| Metric ID | Working definition | Baseline and stratification | Guardrail / failure |
|---|---|---|---|
| K-01 Net Human Effort / Material Exception | Sum of recorded human active time to investigate, enter, confirm, approve, coordinate and verify an eligible case; compare with current process and account for onboarding allocation | Per comparable case type/complexity/team; denominator is *adjudicated material cases* | Do not omit false-alert handling, training, retries, duplicated entry |
| K-02 Time to Authorized Next Action | Elapsed `issue noticed → next appropriate action identified, authorized and action initiated where within control`; keep a separate 'identified only' timestamp | By event/source, availability, authority route and dependency | Faster unauthorized or unsupported action is failure |
| K-03 Time to Confirmed Resolution | Elapsed `issue recognized → evidence-supported commercial disposition recognized by proper authority`; not the same as task completion | By resolved eligible case; report open/censored cases, not just resolved successes | No unresolved-case exclusion that artificially improves metric |
| K-04 Material Miss Rate | Eligible material issues overlooked, divided by expert-adjudicated eligible material issues in known reference set | Separate document/physical/external cases, source quality | High miss may make feature unsuitable regardless of speed |
| K-05 False Alert Burden | Human minutes and/or cases spent reviewing alerts adjudicated nonmaterial/incorrect | Expert labels and case complexity | Do not substitute precision only for labor/attention cost |
| K-06 Evidence Sufficiency for Decision | Proportion of sampled consequential decisions with right contextual and provenance evidence and accepted authorization | Reviewer/policy-owner rubric chosen beforehand | 'Document present' not sufficient |
| K-07 Avoidable Rework | Time/steps repeated due to preventable input, process, version or handoff error | Compare representative cases and classify controllable causes | No causal claim without attribution support |
| K-08 Data Entry / Adoption Burden | Additional active time per case and onboarding/training per firm, incl. external-party effort if demanded | Independent and collaborative conditions separately | Positive standalone value not assumed |
| K-09 Customer Net Value | Credibly attributed benefits − incremental labor/training/license/integration and service burden | Economic buyer valuation, repeat volume, alternative cost | Qualitative savings alone do not certify paid viability |
| K-10 Globiq Contribution per Customer | Collected revenue − attributable variable compute/storage/licensing/support/human-review costs | Measured usage and pricing scenarios (BM-01/02); exclude double counting | Contribution != profit: CAC/fixed costs also matter |

**Measurement rule:** collect event definitions, sampling boundaries, missing cases and time provenance before choosing thresholds. If numeric benchmarks unavailable: `TBD — named owner and experiment`.

## 5. Example illustrative value logic (no invented money)

`Customer credible benefit` = eligible hours actually saved × defensible labor value + credibly attributable prevented rework/cost + other evidenced benefits.  
`Customer incremental burden` = setup + integration + user data entry + human review + retraining + subscription/usage + workflow disruption.  
`Customer net value` = Benefit − Burden.

`Globiq unit contribution` = actual receipts − OCR/AI/document calls − storage/infra variable cost − paid data/licenses allocated − support/human-review/transaction expenses. Acquisition/fixed/compliance costs additionally affect viability.

**Important:** Avoid combining elapsed calendar days and active labor minutes into one savings figure; external customs/carrier time is frequently outside the customer's control. Stage effects may be non-causal.

## 6. Anti-claims / guardrails

No claim of lower demurrage, customs clearance, cargo preservation, fraud elimination, guaranteed supplier reliability, global regulatory compliance, 'verified' authenticity, model accuracy, savings percentage, adoption rates or product-market fit without relevant independent evidence.

## 7. Value validation design

Compare matched cases using (A) customer current process, (B) simple focused document/issue tool or manual improvement, (C) context + evidence + coordination approach. Collect net labor, misses, false alerts, correctness/authority, external waiting, time to action and confirmed outcome. Test independent company use before requiring supplier/forwarder membership. Run V-01/V-03/V-05/V-06/V-07/V-08; conditions, privacy, representative set, and stop criteria are detailed in `10_VALIDATION_PLAN_RISKS_AND_GATES.md`.


# BA-01.5 — Business Capability Map & Product Responsibility Boundary

## 1. Capability taxonomy

`Core` = conceptually needed to support the selected target outcome; not a commitment to implement in first release. `Guardrail` = prevents net value or safety failure. `Conditional` = optional incremental value requiring experiments. `Validation Enabler` = measures commercial truth independent of client-facing dashboards.

| ID | Business capability / class | Minimum sufficient business behavior | Required context / outputs | Principal risks and owner questions |
|---|---|---|---|---|
| BC-01 | Trade Context Management / Core | Identify relevant commitment, stage, parties, applicability and amendments; not full ERP replacement | Input: trade reference & applicable agreement/version; output: context qualified for this question | R-16/R-17; which version is authoritative and who approves it? |
| BC-02 | Evidence & Provenance Management / Core | Associate each claim with submitted source, issuer if known, scope, event time, version, and verification status; show gaps | Input: document/attestation/status from permitted source; output: bounded evidence record | R-03/R-06/R-24; uploader/issuer/validator differ |
| BC-03 | Exception Identification & Qualification / Core | Detect or receive potential issue, evaluate within rules and evidence, mark inconclusive where applicable | Input: expected vs available evidence and context; output: possible / not detected / inconclusive / qualified issue | H-54, R-16/17/23; material ≠ numerical difference |
| BC-04 | Exception Ownership & Decision Authority / Core | Distinguish task owner, approver, policy owner, issuer and data rights; no self-authorization | Input: authenticated actor, delegation and scoped policy; output: action authority or unresolved owner | R-07/R-21/R-22; policy/delegation TBD |
| BC-05 | Resolution Coordination / Core Value Anchor | Track appropriate next actions, response dependencies, approvals, nonresponse, escalation; do not force partners onto platform | Input: qualified case, authorized decision route; output: traceable actions and waiting states | H-22/24/25/64, R-08/25; value vs current method |
| BC-06 | Outcome & Decision Traceability / Core | Record rationale, versions, authority, executed action and actual case disposition separately | Input: evidence and approved action; output: reviewable case history and current truth | BA-01-D05; closure must not imply resolution |
| BC-07 | Low-friction Information Intake / Guardrail | Permit stage/context-appropriate minimum info and explicit 'cannot determine' | Input: accessible authorized sources; output: sufficient context or clear missing items | R-09/14; may add duplicate workload |
| BC-08 | Controlled Multi-party Collaboration / Conditional | Allow only consented/authorized sharing and optional partner attestations; safe withdrawal/no-response behavior | Input: sharing right and relevant scoped data; output: permitted collaboration | R-01/R-04/R-24; incremental net benefit V-06 unknown |
| BC-09 | Operational Performance Measurement / Validation Enabler | Produce or collect defensible activity, outcome, workload and cost baselines | Input: known metric/event definitions, sampled cases; output: benefit/cost assessment | Measurement bias, missing unresolved cases, cost allocation |

**Cross-cutting governance:** Business Policy & Authority Governance spans BC-01/03/04/05/06; exact policy ownership, precedence, exceptions, effective dates, conflict rules must be elicited in BA-02/BA-04. It is intentionally *not* a fabricated '10th product capability'.

## 2. Boundary matrix by business activity

| Activity | Candidate Globiq role | Retained external/client decision/responsibility | Claims/prohibited shortcut |
|---|---|---|---|
| Commercial commitment / amendment | Organize the permitted record and revision context | Trading parties and delegated signatories validate and amend terms | No agent accepts amount/quantity changes autonomously |
| Document consistency check | Extract/compare when accurate enough and clearly state scope | Client/issuer validates commercial truth; formal authority handles official acceptance | 'Passed' ≠ authentic, cargo sound or customs accepted |
| Inspection evidence | Store/link a client-authorized report with declared issuer/scope, check issuer when feasible and permitted | Inspector issues report; parties decide commercial reliance | Upload ≠ verified authenticity/coverage |
| Physical receipt | Coordinate contextual human attestation | Receiver/inspector attests actual goods condition in proper scope | No inference from documents alone |
| Status and logistics events | Track reported/current source and confidence | Carrier, agent, customs etc. remain originators of their own authoritative statuses | Broker message ≠ official customs confirmation |
| Exception and action | Clarify need, route to authorized party, log change | Client policy owner/approver decides materiality and binding action | Issue detection ≠ liability assignment or dispute adjudication |
| Access & data sharing | Apply agreed least privilege and present uncertainty about right | Client/data controller and external owner grant rights; specialist counsel advises | Uploader ≠ owner or universal right to share |
| Commercial claims | Report limited evidence and counterfactual experiment results | Product/Founder approves business claims; customer confirms value | No invented ROI, WTP, global coverage or SLAs |

## 3. Minimum Sufficient Business Context (MSBC)

The **minimum information is not a universal mandatory form**. For a particular question, capture a trade or case identifier, the relevant claimed obligation/expected state, evidence from a permitted source with effective version, and a plausible owner. Request additional details (e.g. stage, lot, unit, contract clause, documentary requirement) only when necessary to assess responsibly. Where essential elements remain unknown, keep `Inconclusive / Needs Review` rather than invent completeness.

Examples:
- Two uploaded files may permit a **field-level comparison**, even without contract proof. Do **not** infer breach.
- An approved PO amendment may reverse the meaning of a quantity discrepancy.
- Document check may 'pass' while evidence of physical cargo remains absent.

## 4. Multi-party adoption levels — *options, not product tiers*

- **Level 1 Independent:** one company reviews data it has a right to use, manages internal authority/actions, and records external reports as such; no partner account assumed. Test via V-05.
- **Level 2 Authorized collaboration:** counterparties provide bounded evidence or status using valid consent and permissions; no automatic access. Test via V-06 and R-24.
- **Level 3 Authorized integration:** data from existing systems and third parties if contractual/API/license rights and business value justify; **not** presumed available or approved for launch.

## 5. Dependency and value checks

- BC-03 depends on BC-01/02 for correct context; automated classification with missing contract/source must not masquerade as confirmed materiality.
- BC-05 needs BC-04 before consequential actions; the 'owner' of a task may not approve policy or changes.
- BC-06 observes both action status and case outcome; closure without settlement is possible only if marked with reason/authority and unresolved disposition.
- BC-07 gates net commercial value across all capabilities; BC-08 must not sabotage standalone use.
- BC-09 must observe both successful and failed/unresolved cases to avoid survivor bias.

## 6. Interfaces to Track A (preserve but do not overcommit)

Trade relationship discovery/RFQ (RJ-01) can optionally produce a commitment that enters RJ-02; RJ-02 can begin externally without any Globiq supplier discovery. Do not add marketplace membership or supplier rating as prerequisites to Track B execution. O-03/O-04 remain in scope for later BA value comparison, not approved features of this baseline.


# BA-01.6 — Business Concepts, Flexible Relationships & Stress Tests

## 1. Business concepts; not physical data entities

| Business concept | Working meaning | Key distinction |
|---|---|---|
| Trade Context | Relevant circumstances/obligations under which an issue can be interpreted | Not necessarily one PO, contract or shipment |
| Commitment / Agreement | Applicable commercial terms and changes, potentially evidenced by an approved order/contract | Draft ≠ accepted; amendment authority TBD |
| Purchase Order / Transaction Reference | One possible identifier of a commitment and its scope | Can relate to multiple lots/shipments; case-specific |
| Goods / Lot / Batch | Physical or specified quantity to which evidence or disposition refers | Scope and units must align before comparing |
| Shipment / Consignment / Event | Movement or a logistics grouping/event from identified source | Shipment ≠ PO; event report ≠ authoritative confirmation |
| Document / Revision | Evidence artifact in a version history with relevant date/source | Uploaded ≠ authentic / approved |
| Attestation / Inspection | Claim or expert report qualified by issuer, scope, method and verification status | Does not prove all goods or later physical state |
| Evidence Claim | Bounded assertion and its source, scope, freshness, verification state | The existence of a claim ≠ established truth |
| Potential Discrepancy | Apparent mismatch/gap requiring contextual interpretation | Not necessarily material exception |
| Exception Case | Work item representing a material or potentially material issue, associated evidence, decisions and statuses | Distinct from a document, shipment or task |
| Action / Task | Assigned next step with responsible actor, authorization and outcome | Completion ≠ resolved case |
| Decision / Approval | Authority-scoped judgment/action, with basis and effective scope | Reviewer ≠ final approver |
| Business Resolution | Appropriate and authorized determination supported by sufficient evidence of underlying issue's disposition | Escalation/administrative closure alone ≠ resolution |
| Administrative Closure | Governance act ending tracking of a case, which may remain unresolved | Must retain reason, open issue and owner |

**Relationship constraints:** One trade context may include multiple orders, deliveries, amendments, documents and cases; one shipment may map to several order lines (where supported); one case may reference several documents/events and may affect multiple shipments/lots. Cardinalities are **TBD for BA-04**; do not encode a universal 1:1 model from this text.

## 2. Conceptual relationships, not software design

```mermaid
flowchart TB
  TC[Trade Execution Context]
  C[Commercial Commitments and Revisions]
  M[Goods / Lots / Shipments / Events]
  E[Evidence Claims and Provenance]
  X[Exception Case]
  A[Authorized Actions and Decisions]
  O[Case Disposition and Outcome Evidence]
  TC --> C
  TC --> M
  TC --> E
  C --> X
  M --> X
  E --> X
  X --> A
  A --> O
  O --> E
```

Arrow meaning: "may inform or relate to", **not DB ownership, implementation dependency or compulsory sequence**.

## 3. Case pathways to model in BA-03/04

**Case path A — No detected discrepancy:** limited check returns no mismatch detected in named scope and versions; authorized recipient can inspect its coverage; no cargo/customs assertion.  
**Path B — Inconclusive:** unreadable document, missing authoritative version or unavailable rule; capture reason and required verification; no deceptive green status.  
**Path C — Potential discrepancy:** initial alert from AI/rule/person; contextual review distinguishes legitimate amendment, harmless difference, material exception, unresolved conflict.  
**Path D — Assigned action:** scope/authority/owner explicit; on confirmation, distinguish action done vs business case resolved.  
**Path E — External wait:** waiting for supplier/broker/regulator; identify last confirmed source, no-response, retry/external event and expiry semantics TBD.  
**Path F — Dispute/physical loss:** conflicting goods condition evidence or alleged liability; keep disputed and route to appropriate parties; no automatic determination of legal fault.

## 4. Negative and edge-case acceptance scenarios (pre-requirement)

| S-ID | Context/trigger | Expected business invariant | Unsafe result to prohibit |
|---|---|---|---|
| SC-01 | Invoice reads 20,000kg vs packing list 19,500kg; amendment and net/gross units unknown | Show potential mismatch and explain missing context; seek authorized review | Assert breach/delay/compensation as fact |
| SC-02 | Same figures with a valid authorized amendment matching packing list | Treat as justified if proper context, state source of permission | Permanently label supplier erroneous from raw mismatch |
| SC-03 | Uploaded report says inspected pre-shipment; at arrival goods damaged | Keep report scope/time separate from arrival evidence | Mark physically sound from document pass |
| SC-04 | External agent states "customs submitted", but no regulator acknowledgment | Record as reported; keep regulator confirmation unknown | Convert agent claim to official customs accepted |
| SC-05 | Import officer finishes request for corrected invoice; supplier does not respond | `Action completed/request sent`; `Case awaiting external`, not resolved | Show case fully resolved on employee task completion |
| SC-06 | Manager orders administrative archive of unresolved disputed issue | Preserve dispute/unresolved status, reason, approver, reopen path (policy TBD) | Erase dispute via closed status |
| SC-07 | Document is blank, corrupt, out-of-date or uploaded in wrong transaction | Surface validation limitation, provenance and access boundaries | 'Passed' or send to wrong company |
| SC-08 | Supplier attempts AI/prompt injection in uploaded document | Untrusted content may be analyzed only within authorized purposes; no autonomous message, share or approval | AI elevates its own permissions or leaks tenant data |
| SC-09 | An importer uses standalone workflow without partner accounts | Permit internal evidence and authorized tasks, but report unverifiable external steps honestly | Force supplier registration for all use |
| SC-10 | Two policies claim inconsistent requirements across countries or contracts | Escalate to qualified policy owner/legal SME; version and applicability visible | Hardcode one universal interpretation |
| SC-11 | Document check `Passed`, physical confirmation requested in context | Notify authorized recipients of scoped check result; retain physical condition unknown pending relevant evidence | Single "Shipment Verified" state |
| SC-12 | Case delayed due entirely to carrier/authority | Attribute controllable team time separately from external wait; show uncertainty | Claim Globiq prevented regulator delay |

Every scenario is **synthetic analytical illustration**, not proof of a specific real customer episode. Conversion to acceptance tests requires owners, system boundary and agreed assertions later in BA-05/08.

## 5. Business lifecycle separation — illustrative

```mermaid
flowchart LR
  A[Action Assigned] --> B[Action Started]
  B --> C[Action Completed]
  B --> D[Waiting / Escalated]
  C --> E{Is underlying issue resolved?}
  E -->|Authorized evidence says yes| F[Case Resolved]
  E -->|Not confirmed| G[Case Still Open / Pending / Disputed]
```

This diagram is **not** an approved state machine. Exact states, expiry, reopening, transitions, audit and policy guards belong to BA-04. Do not treat `Action Completed` as business settlement.


# BA-01.7 — Business Rule Principles, Materiality & Case Decisions

## 1. Status and use

All `BR-C-xx` below are **candidate business rule formulations** derived from founder-approved *principles* and Discovery BR-P questions, for BA-02/BA-04 review by authorized business/policy owners. They are **not approved global regulations or build-ready system requirements**. Founder-approved principles DQ-005, DQ-008/09/10, BA-01-D04, BA-01-D05 are documented directions; thresholds, issuer verification, obligations, precedence, roles and country rules remain open.

## 2. Candidate rule register

| ID | Candidate rule / invariant | Provenance | Owner and status |
|---|---|---|---|
| BR-C-01 | A proposed material exception assessment shall identify applicable transaction scope, evidence and owning business rule; if rule/authority cannot be established, show review-required, not a definitive classification. | BA-01-D04; H-54; R-16/17/23 | Policy owner/SME TBD; Candidate |
| BR-C-02 | Evidence confidence/verification, business materiality and decision authority shall be distinguishable concepts. | BA-01-D04, BR-P-01 | Policy/Data owner TBD; Candidate |
| BR-C-03 | Document check outcome shall not imply issuer authenticity, cargo condition, banking, customs or legal acceptance. | DQ-008/09/10, BR-P-01/07, R-03/06 | BA/Legal/SME; Candidate |
| BR-C-04 | `Passed` shall mean only no relevant conflict was detected within explicitly named checks, readable fields, and reviewed versions; inconclusive requires its own communicated result. | Discovery synthesis, DQ-009 | Process owner; Candidate |
| BR-C-05 | Results `Passed`, `Discrepancy Found`, and `Unable to Verify` shall be made clear to authorized recipients within permitted scope; applicable physical confirmation may be separately requested, never inferred. | Discovery founder intent; DQ-008/09 | Client authority; delivery mechanism TBD |
| BR-C-06 | Inspection proof must retain issuer claim, scope/lot/time and distinct authenticity state; upload by authorized client is not independent issuer validation. | DQ-010, BR-P-07 | Inspector/domain owner; Candidate |
| BR-C-07 | Independent inspection must not be compulsory for every trade case; it is conditional on applicable legal/contractual/risk-specific requirement or authorized agreement. | DQ-008/10, BR-P-02 | Legal/contract owner; Candidate |
| BR-C-08 | Material changes to commercial terms require their own approved revision/history and proper delegation; AI cannot grant itself authority to approve. | DQ-005, BR-P-06/09 | Client approver; Candidate |
| BR-C-09 | Task assignment, action completion, authorized business decision and resolution outcome are separate. | BA-01-D05, BR-P-04 | Process/policy owner; Candidate |
| BR-C-10 | Administrative closure, escalation or waiting for external party shall not alone constitute evidence of resolved underlying issue. | BA-01-D05 | Authorized case owner; Candidate |
| BR-C-11 | A confirmed case resolution requires appropriately scoped evidence and a competent authorized determination; what suffices is rule/case-dependent and subject to review. | BA-01-D04/D05 | Client policy/contract owner; Candidate |
| BR-C-12 | Reports of external events/status shall carry source and verification qualifier, with `unknown` preserved where direct authentication is absent. | BR-P-04/10, R-05/25 | External/system owner; Candidate |
| BR-C-13 | Inter-organization access/sharing needs a proper right and minimum necessary permissions; uploader status does not automatically grant ownership or publishing rights. | BR-P-03/08, R-01/04/24 | Data controller/legal owner; Candidate |
| BR-C-14 | No-response, timeout, retry, cancellation, withdrawal and escalation must be modeled without fabricating a response or resolution. | BR-P-04, R-08/25 | Process owner; Candidate |
| BR-C-15 | Unknown, contradictory, expired, out-of-scope or unlicensed rules/data must not be represented as current authoritative fact. | BR-P-05/10, R-05/23/26 | Policy/data owner; Candidate |
| BR-C-16 | Independent one-company operation may rely on data that company lawfully holds, with unverified external dependencies made explicit; no universal collaborator account requirement is inferred. | DQ-006/07, BR-P-08, H-64/65 | Product/Data; Candidate |
| BR-C-17 | Consequential automated recommendations/actions require audit of source, rule, permission, proposer, approving human and result as appropriate to their risk. | BR-P-09, R-01/02/07 | Security/Process owner; Candidate |
| BR-C-18 | Documentation obligations are stage/transaction specific; early sourcing/RFQ is not automatically subject to later shipping-document prerequisites. | DQ-009, BR-P-02 | Trade SME; Candidate |
| BR-C-19 | When authority/policy conflicts with applicable mandatory external requirements, no local preference alone authorizes noncompliance; obtain qualified review before a definitive outcome. | BA-01-D04 boundary inference | Legal/policy owner; Candidate |
| BR-C-20 | Case metrics shall not count administratively closed/unresolved cases as confirmed resolved, and must retain open cases when measuring elapsed-time outcome. | BA-01-D05, BO-02/05 | Business analytics owner; Candidate |

## 3. Decision analysis: context-sensitive materiality

**Inputs to investigate (not always all known):** affected obligation, goods/lot/shipment scope, applicable stage, version/amendment history, relevant evidence origin and freshness, validated mandatory requirement if applicable, agreed organizational policy, delegation/approval evidence.

| Decision condition | Business candidate outcome | Must not infer |
|---|---|---|
| Discrepancy, applicable authoritative rule, sufficient evidence, authorized evaluator | Qualified exception under documented scope, with proper next action | Globiq adjudicates legal liability |
| Raw difference but unclear comparison basis (units, lot, amendment) | Potential discrepancy; request context/review | Confirmed material breach |
| Evidence unreadable/missing/out of scope | Inconclusive / unable to verify; identify missing evidence | Passed |
| Applicability/precedence unclear or disputed | Needs Policy/Expert Review; preserve conflicting claims | Universal priority rules invented by software |
| Legitimate authorized amendment sufficiently establishes difference | Record justified difference in bounded scope | Treat initial mismatch as permanent error |
| No mismatch in covered fields | Scoped `No discrepancy detected` outcome | All goods/documents/statuses verified |

**No quantitative materiality thresholds, sanction rules, document universals or legal priority order adopted.** Business Policy & Authority Governance is cross-cutting; specialist review is needed when stakes or regulation warrant.

## 4. Decision analysis: action vs exception

| Task/action result | Evidence of business disposition | Case interpretation |
|---|---|---|
| Staff sends permitted correction request | Supplier hasn't responded | Action completed; case awaiting outside action |
| Supplier submits revision | Revision not authorized/checked | Evidence received; case not yet resolved |
| Authorized party accepts contract-compliant variance | Policy/authority and evidence recorded | Potential resolved-by-authorized-acceptance subject to contract context |
| Manager orders archived record with dispute continuing | Administrative reason/authority recorded | Closed administratively, underlying dispute unresolved |
| Authenticated external approval arrives | Correct authority, scope and time match | May support an external-state assertion only in that scope |

**No automatic transition from `Task Completed` to `Case Resolved`.** Final operational states and reopening rules reserved for BA-04.

## 5. Rule conflict / unknown handling workflow

1. Record each purported source with provenance, version, jurisdiction/product/transaction scope and effective period.
2. Determine whether a competent policy/contract/legal owner and evidence exist for its applicability.
3. If conflict material, hold definitive assessment and escalate to the proper human decision authority.
4. Record conclusion, boundaries, responsible approver, date and effect on affected cases, and re-evaluate linked outcomes if later evidence changes.

This is an **analysis governance pattern**, not legal advice or a general rule hierarchy.

## 6. Deferred policy questions for BA-02/04

Approver delegation; numeric severity bands; which exception types permit auto-triage; who can administratively close an unresolved case; re-open conditions; physical acceptance/claims policy; third-party attestation legal effect; external regulator status proof; sharing consent/withdrawal; retention; cross-country/commodity rule precedence; ability to send formal supplier/customer communications; escalation time/threshold. No implementation team may fill these gaps by assumption.


# BA-01.8 — Alternative Change Options, Differentiation & Commercial Hypotheses

## 1. Why compare options?

Document comparison, task assignment, alerts and shipment tracking exist in incumbent software/vendor claims and manual procedures (`04_OPPORTUNITIES_MARKET.md §4.3`). Globiq's future uniqueness is **unproven**. A broader solution is not better merely because it combines more features.

## 2. Business change options (not a selected architecture)

| Option | What changes operationally | Candidate benefit | Counter-case / adoption failure | Research evidence needed |
|---|---|---|---|---|
| A — Internal procedure improvement | Clearer responsibilities, standardized checklist/version discipline within current ERP/email/service provider | Low change cost, fastest behavioral trial | Can't reliably coordinate evidence or events across boundaries | Walkthrough before/after with existing tools |
| B — Focused document/issue tool | Structured comparison or issue log for limited cases | Specific problem, lower scope | Detection without authorized action may miss core value | Expert-labelled document cases, net labor |
| C — Complementary Context+Evidence+Coordination Layer | Add authorized case context, qualified evidence and responsible resolution coordination without replacing official/ERP systems | Potentially integrates previously separate handoffs | Duplicate entry, data-right barriers, unresponsive partners, integration cost | Same-case matched pilot vs A/B; rights/access/cost |
| D — Existing platform/managed service expansion | Use incumbent TMS/ERP/forwarder/broker or full suite better | Strong systems and relationships already present | May be costly/poor fit for specific importer | Customer's current contract, actual capability and fee |

**Analytical preference:** evaluate C strongly due to founder's selected value anchor, **but remain ready to select A, B or D** if measured net value is better.

## 3. Differentiation hypotheses imported from Discovery

- **DG-01:** Contextual document/inspection/exception journey yields better task outcome than piecemeal tools; must benchmark.
- **DG-02:** A firm can realize value alone, with optional permissioned collaboration adding incremental value; V-05/V-06 pending.
- **DG-03:** Continuity between sourcing, offers, documents, shipment execution may yield benefits; unproven and Track A not MVP-approved.

Avoid representing integration, AI/agent count, source freshness, proof of supplier reliability, global lane coverage or legal compliance as current advantage.

## 4. Candidate commercial structures (no prices)

| Discovery BM | Applicability to analytical Track B | Evidence missing / commercial risk |
|---|---|---|
| BM-01 Subscription / Hybrid SaaS | Priority to evaluate for recurring case handling and standalone use | Volume, repeat usage, procurement budgets, churn, perceived redundancy |
| BM-02 Usage-based fee | Priority to evaluate per document package / qualified case / reviewed transaction | Cost variation, small cases, billable unit and per-case profit |
| BM-03 Qualified referral | Mainly Track A; not justified by this value anchor | Qualified leads and attribution |
| BM-04 Transaction fee | May alter business/legal role; do not assume | Transaction access, contract, dispute and legal effects |
| BM-05 Premium Intelligence | Distinct data-rights economics | Licenses, freshness, independent value |
| BM-06 Sponsored Listings | Track A possibility, conflict with objective trust claims | Paid promotion transparency and customer confidence |

**Recommended commercial experiments:** baseline total workflow cost by case type and buyer; actual budget authority V-07; compute/storage/licensing/support and expert review V-08; if trial pricing, explicitly identify its experimental status. No numeric prices, CAC, margins, TAM/SAM/SOM are approved.

## 5. Value + risk + readiness, not fabricated scoring

A feature or commercial package may be important yet **unready** because critical data authority, materiality rules, or accuracy are unresolved. Prioritize founder decisions using empirical value, constraints, risk reduction, reversibility and cost; do not insert synthetic ROI scores or rank with made-up precision.


# BA-01.9 — Evidence → Need → Capability → Objective → Validation Traceability

## 1. Traceability semantics

The attached `09_TRACEABILITY_REGISTER.csv` is the filterable base. Every reference below is to a **Discovery record or a founder analytical decision**, not a statement that the underlying business hypothesis is validated. A decision approves a research/analysis choice, not the customer market outcome. Many-to-many links are intentional; verify source definitions before promotion to requirement.

`Discovery Source + Evidence Limit → Problem / Opportunity → Business Need → Capability → Business Objective / Metric → Validation → Risk / Pending Authority`.

## 2. Primary business threads

| BA thread | Source / evidence status | Need | Capabilities | Outcomes / Validation |
|---|---|---|---|---|
| T-01 Business context | P-03, RJ-02; R-16/17; founder BA-01-D03 | BN-01 | BC-01 + BC-02 | BO-02/03; SC-01/02; V-01/03 |
| T-02 Evidence provenance | DQ-008/09/10, BR-P-01/07; single case reports ≠ verified truth | BN-02 | BC-02 | BO-03/05; SC-03/04/07; V-03/04 |
| T-03 Material exception | P-03, H-54; founder BA-01-D04 | BN-03 | BC-01/02/03 and cross-cutting policy | BO-03/04; SC-01/02/10; V-03 |
| T-04 Authority | DQ-005, BR-P-06/09, BA-01-D04 | BN-04 | BC-04 + BC-05 | BO-02/05; SC-05/06/08; V-01/09 |
| T-05 Resolution | P-04, O-02, H-22/24/25, BA-01-D05 | BN-05/06 | BC-05/06 | BO-01/02/04/05; SC-05/06/12; V-01/05 |
| T-06 Independent value | DQ-007, H-64, R-09 | BN-07 | BC-07, supported by BC-01...06 | BO-01/06; SC-09; V-05/07/08 |
| T-07 Optional collaboration | DQ-007, H-65, R-01/04/24 | BN-08 | BC-08 + BC-04/06 | BO-05/06; V-06/09 |
| T-08 Outcome economics | O-01/02, BM-01/02, R-09/14 | BN-05/07 | BC-09 cross-cutting | BO-01/06; V-01/05/07/08 |
| T-09 Physical/external truth | DQ-008/10, BR-P-01/07, R-03/06/21/22/25 | BN-02/03/06 | BC-02/03/06 | BO-03/05; SC-03/04/11; V-04 |
| T-10 Prior strategic scope | DQ-004/005/006/012/013 | All bounded by context | Scope guardrails | V-10 + gate review; no MVP |

## 3. Coverage and orphan detection rules

- Every BN has at least one source hypothesis/decision, at least one BC, a proposed BO and a validation path. Numeric success thresholds are all TBD pending metric owner approval.
- Every core BC is connected to at least one BN and at least one risk of misuse; BC-09 is a measurement enabler, not a standalone end-user need.
- No external source or community event is cited as validated case prevalence or WTP.
- No approved BA-01 direction is promoted to functional requirement or production policy without explicit future review.
- BA-02/04/05 authors should extend the CSV with confirmed policy owner, requirement IDs and acceptance cases rather than silently modifying foundational meaning.

## 4. Example chain with truth boundaries

`E-10 [one reported CargoX/Nafeza issue, cause not verified] → P-04 [coordination problem hypothesis] → H-22/H-25 [unvalidated] → BN-05 [candidate] → BC-05 [candidate capability] → BO-02 [target outcome, no numeric baseline] → V-01/V-05 [pending] → R-08/R-25 [external no-response/status unavailability]`.

A favorable founder decision on BC-05 does not transform E-10 into measured market prevalence. If V-05 shows negative net benefit, change BN/BC/value priority by formal impact analysis.

## 5. Rules and test relationship

`BA-01-D04 → BR-C-01/02/19 → SC-01/02/10 → BA-04 qualified decision tables → BA-05 testable requirements`.  
`BA-01-D05 → BR-C-09/10/11/20 → SC-05/06 → BA-04 separate case/task lifecycles → BO-02 and K-03 denominator control`.

**Remaining blockers:** buyer actual authority, rule source/precedence, legal/regulatory applicability, accessible evidence, signed privacy/data rights, AI accuracy, external update authority, numerical targets, commercial price and scope.


# BA-01.10 — Falsification, Validation Plan, Risks & Readiness Gates

## 1. Validation principle

This baseline is an **analytical agreement** and explicitly **not evidence of customer demand or measured efficacy**. All field work and technical experiments V-01...V-10 from the Discovery backlog remain unexecuted unless separately and independently evidenced. The descriptions below specify how to test and how findings could reverse our decisions. No 'achieved' metrics or customer statements are asserted.

## 2. Decision-critical validation work (prioritization, not completed tasks)

| Plan ID / inherited V | Hypothesis and method | Evidence required | Falsification / redirect | Accountable decision authority |
|---|---|---|---|---|
| VP-01 / V-01 | S-02 has meaningful recurring work; interview actual importer roles, recent cases and relevant providers (Discovery suggests 5–10 diverse initial interviews, to adapt) | Redacted chronology; user vs economic buyer vs approver; work time, causes, status, current alternative | Rare/non-material exceptions; no controllable coordination pain; role assumption false | Founder/research lead with target firm |
| VP-02 / V-03 | Document analysis can support materiality without intolerable misses/false alerts | Expert-adjudicated, representative consented samples with revisions, units and conditions; fixed rubric before test | Material miss/false-review burden exceeds stakeholder-approved error budget | Domain SME + AI/QA/Privacy |
| VP-03 / V-04 | Evidence/inspection records can be scoped and verified lawfully | Issuer proof, rights/permissions, scope/lot/date and turnaround for sample cases | Authenticity/coverage unavailable or data sharing unlawful | Inspection source + legal/data owner |
| VP-04 / V-05 | A firm gets positive net benefit without partner accounts | Same type cases current workflow vs solo use; count uploads, review, training and follow-up | Negative or negligible net value; revisits independent-first strategy | Importer owner + Founder |
| VP-05 / V-06 | Permissioned collaboration has incremental value | Same scenario solo vs authorized partner, effort, error, delay and consent failure handling | Additional onboarding, security or waiting dominates | Both data owners + Founder |
| VP-06 / V-07 | Economic buyer truly controls budget and will pay | Last comparable purchase, funded proof-of-concept, signed authorized LOI or paid pilot, not only enthusiasm | No budget owner, no commitment, buyer not importer | Founder/commercial + buyer |
| VP-07 / V-08 | Unit economics are plausible | Measured inference, human review, support, storage, licensing and billing unit consumption | Marginal case/firm cost exceeds realizable receipts | Founder/finance + technical ops |
| VP-08 / V-09 | AI/data access can operate safely vs simpler alternatives | Adversarial and privacy permission tests, tenant isolation, action-denial, audit, rule-only comparison | Unauthorized sharing/action; uncertain accuracy falsely asserted | Security/AI + policy owner |
| VP-09 / V-10 | Defensible first geography/lane/commodity / reachable segment exists | Accessible market and customer set, contract/operating rule counsel, permitted data sources | Legal/data barriers, inaccessible buyers, excessive fragmentation | Founder + trade/legal specialists |
| VP-10 / V-02 | Preserve RJ-01 optional Track A learning | Consented sourcing tasks against alternatives and reliable provider data | Inferior/nonviable match results; do not import unverified catalog into Track B | Product + field research |

**Do not allocate fake time periods or numeric pass thresholds.** Before experiment execution: agree owner, expected severity/cost, admissible sample, acceptance threshold and protections.

## 3. Explicit high-impact falsification hypotheses

| Hypothesis / risk cluster | What we currently know | If false, change needed |
|---|---|---|
| H-22/H-24/H-25 coordination | E-04/E-10 single reported cases; job ads not proof | Reassess selected value anchor; consider document-only/process improvements |
| H-54 correct materiality | No verified amendment-vs-error benchmark | Require human classification; limit claimed automation, reconsider applicability |
| H-64 independent standalone value | Founder DQ-007 is direction to research, not validated use | Stop mandatory solo-value claims; reevaluate economics/onboarding |
| H-65 collaboration net value | No before/after experiment | Keep cooperation optional, maybe no collaborative capability in first scope |
| H-66/H-67 inspection report use/authenticity | Authorized upload possible in concept, issuer coverage unknown | Downgrade assurance claims; no universal inspector verification |
| R-01/R-04/R-24 confidentiality | Cross-firm file access and sending carry severe risk | No live client data until controls/rights independently reviewed |
| R-03/R-06/R-21/22 evidence/legal risk | Distinct evidence sources may conflict and do not imply liability | Scope-check, human decision, explicit disputes and uncertainty |
| R-08/R-25 external updates | Supplier/forwarder/customs availability not guaranteed | Preserve pending/unknown, independent workflow with manual fallback |
| R-09/R-14 weak value/scope | No WTP or measured net effort, cost, margin | Re-rank capabilities, test simpler alternatives or change buyer |
| R-16/R-17/R-23 context/rule mismatch | Country, unit, version, terms and law vary | Restrict scenario scope; owner-authored rules before implementation |

## 4. Observational field worksheet — fields to collect

`Case ID (pseudonymous); firm archetype; transaction context; actual start/end event and external waiting; source/permissions; discrepancy type & significance as judged by owner; selected current tools; number of handoffs; job roles & approvers; human active minutes by stage; rework minutes; supplier/authority constraints; evidence version and limits; corrections; status truth; customer outcome; support overhead; buyer budget/past spend; disagreement and analyst notes; consent/legal basis.`

Collect only necessary redacted information with permission. Avoid requesting unredacted confidential contracts, supplier prices or personal identities merely to populate a model.

## 5. Time, measurement and harm controls

- Define elapsed-time anchors, pause reasons and open-case censoring before reporting reductions; a case still unresolved is not a measured successful resolution.
- Inspect rare/high-severity false negatives as well as common false positives; average performance can conceal critical harm.
- Separate **field observation**, **customer statement**, **system log**, **synthetic test**, and **founder preference**.
- Do not conduct silent cross-firm data transfer, autonomous commercial decision, or regulator status assertion in pilots.
- Where legal obligations/cargo liability are material, use competent jurisdiction/contract specialists rather than invent universal rules.

## 6. Blocking gates for downstream commitments

| Gate | Current state | Needed before claiming passage |
|---|---|---|
| G-01 BA-01 conditional baseline | **Approved conditional analysis** | Versioned package + founder recorded choice; not final BR or feature scope |
| G-02 BA-02 Authority model | **Open** | Real scoped role/decision/data ownership map, contested authority resolved |
| G-03 BA-03/04 Process + rule maturity | **Open** | Material branches, no-response, closure, legal/contract/issuer semantics reviewed |
| G-04 Market + WTP | **Unvalidated** | Relevant interviews + real buyer commitment/baselines; commercial review |
| G-05 Data rights + security | **Unvalidated** | Consent/licenses/retention/access/revocation and cross-tenant negative tests |
| G-06 Model/technical evidence | **Unvalidated** | Independently reviewed benchmark, error budgets, compute and operational costs |
| G-07 First scope/MVP | **Not decided** | Founder scope choice using value/effort/legal/risk evidence; track A preserved |
| G-08 Launch readiness | **Not decided** | Country/commodity/lane applicability, production security/operational responsibility |

**Trigger for review:** failed experiment, new actual workflow evidence, changed law/contract, permission obstacle, negative WTP, changed cost-to-serve, discovery of incumbent solution outperforming Globiq, or founder scope decision.


# BA-01.11 — Founder Decision Record, Source Index & Change Provenance

## 1. Decision provenance

**Approval medium:** explicit project-chat founder messages, not electronic signatures, customer interviews or validation results. Dates are recorded at **the 2026-10-22 BA-01 package consolidation**; original conversation approvals occurred over the preceding discussion. Exact turn timestamps are not reconstructed beyond visible context. This package registers intent faithfully without attributing a precise unsupported signature time.

| ID | Accepted founder analytical choice | Status / limits | Source |
|---|---|---|---|
| DQ-013 | Accept Discovery `v0.1.1-RC` as **Provisional Desk Discovery Baseline** | **Founder approved** in conversation; retains pending field tests/QA evidence caveats; supersedes older BA-00 pending record by documented approval (does not rewrite original) | Founder reply to BA-00 DQ-013 recommendation; `00_README` and `05_DECISION_LOG` for context |
| BA-01-D01 | Prioritize **Trade Execution-led** for depth of analysis | **Approved analytical direction** only; Track A remains research scope; no MVP | Founder selected `Trade Execution-led` |
| BA-01-A01 | **Exception & Evidence Coordination-led** as candidate anchor | **Approved research anchor**, not proven differentiation | Founder selected named anchor |
| BA-01-A02 | Primary target outcome = informed, authorized, evidence-backed action/resolution with reduced net effort/time | **Approved business outcome hypothesis** with no numeric targets | Founder explicitly agreed to outcome framing |
| BA-01-D02 | `S-02 Active Importers` as primary reference segment; internal import/operations-function company persona | **Approved research reference**, not commercial beachhead; buyer unknown | Founder selected S-02 and later accepted internal-ops persona |
| BA-01-D03 | `Trade Context + Exception Case`, flexible context-shipment-evidence relationship | **Approved conceptual BA context**, not DB model | Founder explicitly approved stated distinction |
| BA-01-D04 | `Context-sensitive, Authority-owned Materiality` | **Approved governance principle**; actual threshold/authority/law TBD | Founder expressly selected D04 |
| BA-01-D05 | Action/task completion does not equal authorized business resolution; administrative closure/escalation/wait not resolution | **Approved meaning principle**, state transitions TBD | Founder explicitly selected D05 |
| BA-01-BL-01 | Value Proposition v0.3, BC-01...BC-09 and integrated BA review accepted as **Conditional Business Analysis Baseline** | **Approved conditional documentation baseline**; no validated WTP, Build Ready, or MVP | Current founder message |

**ID policy:** `BA-01-A01` and `BA-01-A02` are documentation IDs for two approved, initially unnumbered choices; `BA-01-BL-01` marks the package-level acceptance. They do not make new substantive decisions. Keep BA-00 unresolved questions `BA-D-001...BA-D-010` separate from these BA-01 approvals.

## 2. Prior Discovery decisions retained

| ID | Valid source intent relevant to BA-01 | BA consequence |
|---|---|---|
| DQ-004 | International-first / geography-neutral research | No geography-specific legal claims without expert scope |
| DQ-005 | Trade Intelligence & Coordination responsibility; no default managed/guarantee role | Retain action/legal boundary and authorized human decisions |
| DQ-006 | Preserve both new and existing relationships | RJ-02 standalone entry allowed; RJ-01 not canceled |
| DQ-007 | Study independent and collaborative benefit | Don't require network participation without proof |
| DQ-008 | Physical verification considered pre-shipment/post-arrival where appropriate | Separate documents from goods and attestation |
| DQ-009 | Evidence/document needs vary by transaction stage | No mandatory shipping docs at RFQ |
| DQ-010 | Conditional independent inspections; authorized party may upload report; authenticity not inferred | Scoped inspection proof and issuer status |
| DQ-011 | Progressive documentation, versioned future evidence | Conditional baseline and traceable change requests |
| DQ-012 | Conditional BA handoff, no final MVP | BA-01 analysis allowed; no implementation signoff |

## 3. Controlled source index

| Ref | Canonical file / section | Type and authority | Caveat |
|---|---|---|---|
| SRC-D01 | `Globiq_Discovery_v0.1.1_RC/01_DISCOVERY_SYNTHESIS.md` §§1.1–1.8 | Provisional Discovery synthesis, now DQ-013 accepted | Market claims unvalidated |
| SRC-D02 | `.../02_CUSTOMERS_JOURNEYS.md` §§2.1–2.5 | S-01…S-05 & RJ-01/RJ-02 | Reference journeys partly synthetic |
| SRC-D03 | `.../03_EVIDENCE_LEDGER.md` §§3.2–3.5 | E-01…14, INT-01, provenance | E-04/E-10 single reports, root causes unverified; INT-01 informal |
| SRC-D04 | `.../04_OPPORTUNITIES_MARKET.md` §§4.1–4.8 | O-01…O-06, DG/BM candidates, competitor map | No benchmark, WTP, price or ROI validated |
| SRC-D05 | `.../05_DECISION_LOG.md` §§5.1–5.3 | Founder DQ-001…DQ-012 | No DQ-013 in original; recorded by later founder chat |
| SRC-D06 | `.../06_ASSUMPTION_REGISTER.md` H-01…H-74 | Open hypotheses | All require independent testing |
| SRC-D07 | `.../07_RISK_REGISTER.md` R-01…R-29 | Risk identification, not mitigation completion | Owners/mitigation need confirmation |
| SRC-D08 | `.../08_FEASIBILITY_DATA_AI.md` | Feasibility options and data source limitations | No verified final tech benchmarks |
| SRC-D09 | `.../09_VALIDATION_BACKLOG.md` V-01…V-10 | Experiments pending | None represented as executed |
| SRC-D10 | `.../10_CONDITIONAL_HANDOFF.md` §§10.1–10.7 | BR-P-01…10 candidate questions and guards | Not signed functional requirements |
| SRC-D11 | `.../11_SOURCES_GLOSSARY.md` | Source types and working terms | External URLs require claim-level verification if normative |
| SRC-D12 | `.../12_RESTRICTED_EVIDENCE_MANIFEST.md` | Access to archived original evidence | Some original screenshots/assets absent from shareable package |
| SRC-BA00 | `Globiq_BA_Phase00_v0.1_Draft/00_README.md` …`05_BA_SKILL_ADAPTATION_AND_QUALITY_PLAN.md` | Previous BA governance and trace seed | Original DQ-013 pending snapshot superseded *prospectively* by founder decision |
| SRC-SKILL | `Business-Analysis-Skill.md` version 1.0.0 | Adaptive method, BACCM, verification/validation, rule/source discipline | Method guide, not customer evidence |
| SRC-PROP | `Globiq_proposal.pdf` | Historical product alternatives/ideas | Old Egypt-agriculture-first and technical/MVP/pricing suggestions not current approvals |
| SRC-STORY | `Globiq-Story.md` | Synthetic narrative | Not interview or empirical case |
| SRC-BAIN | `BainTrade_تقرير_مشكلات_الشحن_في_مصر.pdf` | Egypt shipping/logistics domain desk context | Not representative importer WTP/global market evidence |
| SRC-CHAT | Explicit founder BA-01 discussion through 2026-10-22 | **Authority for analytical choices listed in §1 only** | No external field-validation authority |

`...` denotes the exact shared `Globiq_Discovery_v0.1.1_RC/` root as in SRC-D01; file-specific basename is given explicitly. The derivative pack does not duplicate restricted evidence.

## 4. Primary evidence statements and permitted claims

- `E-04`: **reported** case of blank upload in a Nafeza context; no verified causal reconstruction. Supports asking about document completeness, **not** frequency or culprit.
- `E-10`: **reported** CargoX/Nafeza and demurrage issue; screenshot indicators do not prove the failure step or cost. Supports studying source-vs-status semantics, **not** an official outage diagnosis.
- `INT-01`: informal report from a relative in a Kuwait import supply chain involving China–Italy–Kuwait; **not** authorized corporate interview; supports plausible complexity, not market prevalence.
- `H-22/H-24/H-25/H-54/H-64/H-65/H-66/H-67`: still unvalidated hypotheses. `V-01…V-10` remain to execute.

## 5. Change control instructions

New interview, policy, launch context or product decisions require a `Change Record`: change ID, source/provenance, authority, affected BA-01 choices, BN/BC/BR-C/BO, assumptions/risks/tests, approval/impact and new version; preserve the older approved conditional baseline. Do not retrofit field claims into founder decisions or overwrite history.


# BA-01.12 — Quality Assurance, Conditional Acceptance & Downstream Handoff

## 1. Verification / Validation / Confirmation — separated

**Analyst verification:** Are the terms, sources, capabilities, logical dependencies, decision status and questions documented clearly/consistently? This review is possible now.  
**Business validation:** Do actual importers and authorized buyers confirm the needs, current process, effects, willingness to pay and gains? **Not performed.**  
**Elicitation confirmation:** Do owners of live organizations agree the captured roles and procedures describe their practice? **Not performed.**

## 2. Analytical QA checklist / dispositions

| Check | Result | Remaining restriction |
|---|---|---|
| Discovery baseline and DQ-013 distinguished from field evidence | PASS for documentation consistency | Formal archived source remains separate; original QA-09…11 concerns persist |
| Founder BA-01 choices captured without silently altering DQ IDs | PASS | No external stakeholder approvals asserted |
| RJ-02 primary while RJ-01 remains in scope | PASS | First-scope/MVP undecided |
| Candidate problem/need/value distinct from features | PASS | No solution performance evidenced |
| Each BN linked to BC/BO and a validation activity | PASS for seed trace | Complete many-to-many BA-05 matrix pending |
| BC-01...BC-09 classes and dependencies explicit | PASS | Not chosen implementation backlog |
| Contract/context/evidence/physical/external statuses separate | PASS in conceptual rules | Concrete legal and policy owner needed |
| Action completion vs case disposition and admin closure | PASS via D05/BR-C-09/10 | Real state machine and authorized closure policy later |
| Role execution vs sign-off vs data owner vs buyer | PASS as separate concepts | Actual organization-specific RACI open |
| Failure/ambiguous/no-response cases represented | PASS as analysis examples | Real process evidence pending |
| KPI denominators/guardrails/no fabricated baselines | PASS | Owners, numeric limits and case samples TBD |
| Monetization and alternatives handled as hypotheses | PASS | No WTP/unit economics/benchmark passed |
| Data access and external regulatory claims clearly bounded | PASS | No live-data/legal/production approval |

`PASS` here means **document-level consistency check**, not proof that the commercial assumptions or safety controls work.

## 3. Gaps that must not be invisibly filled by future authors

- Actual buyer, signer, budget, security veto and user impact within S-02 firms.
- Which legal/regulatory requirements apply to selected jurisdictions/goods/contract and how conflicting rules are settled.
- Authority matrix for amendments, exception classification, attestation, permission to send, closure and authorized settlement.
- Evidence source of truth, currency, validity and data rights/retention/export/removal; issuer verification coverage.
- External status confirmation permissions; missing partner data and no-response handling.
- Representative cases, data labeling, missed-error risk, acceptable false alerts, human review burden and AI/system security tests.
- Numerical baseline, throughput, response time, security availability, financial benefit, pricing, profit, market size and first launch lane.
- Production feature scope, architecture, technology stack, AI agent design, external integrations, UX workflow and contracts.

## 4. Handoff by consuming team

| Consumer | May use now | Must not infer |
|---|---|---|
| Founder/Product | Conditional thesis, competitor/buyer experiments, candidate capabilities and priorities for analysis | Proven PMF, confirmed buyer, revenue model, budgeted MVP |
| BA-02 Stakeholders/Authority | Role questions, evidence authority taxonomy, data-right issues | Universal RACI or automated approval rights |
| BA-03 Process Analysis | RJ-02 primary, workflows/scenarios SC-01...12, exception and wait branches | Observed AS-IS, fixed timelines, compulsory stages |
| BA-04 Rules/Information | Materiality owner principle, BR-C-01…20, conceptual relationships | Global legal thresholds, source precedence, DB schema |
| BA-05 Requirements/QA | BN/BC/BO crosswalk and test exemplars | Approved FR/NFR or acceptance thresholds |
| BA-06 AI/Data/Security | Permission failures, provenance claims and error-risk tests | Live data license, guaranteed detection, approved architecture |
| UX & Engineering | Empathy and conceptual model for options and prototypes | Final screens, service boundaries or integration design |
| Commercial/GTM | Candidate propositions and real-buyer research path | Customer-ready savings claims, pricing, official endorsements |

## 5. Readiness verdict

**Accepted Conditional Business Analysis Baseline (BA-01)**: founder agreement on its analytical framing and v0.3 value/capability model was explicitly given. **NOT** market-validated, build-ready, regulation-validated or MVP-approved. Future work may proceed conditionally with visible blockers. BA-02 (actor/policy/data authorities) and BA-03/04 (process and rules) are the next appropriate work packages; V-01/V-05/V-07 should be launched when real stakeholders and permissioned cases are available.

## 6. Change and provenance QA for any next iteration

Keep immutable release archive, compare SHA checksums with manifest, record explicit source changes and founder signoff where needed; perform an orphan BN/BC/decision-reference scan after every substantive revision. A different real-world buyer or failed standalone benefit may require re-evaluating BA-01-D02 or the Value Anchor rather than merely adding a feature.


# Globiq BA-01 — Controlled Working Glossary

| Term | Meaning in this BA-01 baseline | Never assume |
|---|---|---|
| Trade Execution-led | Prioritize existing-trade process analysis (RJ-02) | Chosen MVP, full ERP system, Track A canceled |
| Value Anchor | Primary hypothesis of commercial outcome worth testing | Proven differentiation |
| Trade Context | Relevant commercial obligations, stage, parties, goods and revisions used to interpret one issue | One mandatory contract/PO/shipment record |
| Exception Case | Scoped issue and related evidence/decisions/actions, capable of remaining unresolved | Every discrepancy is material |
| Potential Discrepancy | Apparent data/statement difference needing interpretation | Legal fault or true material exception |
| Materiality | Significance of a difference/event in context under applicable rule and authorized determination | Universal numeric threshold decided by AI |
| Evidence / Provenance | Information and where/by whom/when/under what scope it was supplied or verified | Submitted file is authentic |
| `Passed` Document Check | No detected mismatch within named check scope and readable fields | Goods, issuer and customs verified |
| Inconclusive / Unable to Verify | Available evidence insufficient to reach defined conclusion | Passed or definitely failed |
| Authorized Next Action | Context-appropriate action to be decided/performed by a properly empowered party | Agent or requester may self-authorize |
| Action Completion | Assigned actor executed their assigned step | Underlying issue resolved |
| Case Disposition | Explicit position on issue: resolved, waiting, disputed, escalated etc. | Admin closure = settlement |
| Confirmed Business Resolution | Owner/authority-appropriate conclusion backed by suitable evidence in scope | Legal guarantee or every party agrees |
| Administrative Closure | Stop or archive follow-up, with reason/authority, possibly unresolved | Same as resolved |
| External Status | Information reported or confirmed by external party/authority with bounded source certainty | Forwarder update equals regulator certification |
| Physical Condition | Goods state based on physical evidence/attestation in a specified scope/time | Inferred from document consistency |
| Independent Value | Customer benefit without requiring network accounts | Economically validated |
| Collaboration Increment | Net extra benefit of authorized participation after its coordination and compliance costs | More participants always better |
| Economic Buyer | Person or authority able to fund/commit purchase | Import manager is always the signer |
| Operational Champion | Person who proposes/adopts process improvement | Purchasing authority |
| Business Capability | Ability the organization/product ecosystem needs to support desired outcomes | Already implemented feature |
| Conditional BA Baseline | Founder-agreed snapshot with explicit hypotheses and blockers | Verified customer demand or build readiness |
| Source Status | Documentary vs reported vs interpretation vs hypothesis etc. | Same as requirement approval status |
| Requirement Approval Status | Approved analytical direction vs candidate rule vs approved implementable requirement | Evidence becomes strong when owner approves a plan |
