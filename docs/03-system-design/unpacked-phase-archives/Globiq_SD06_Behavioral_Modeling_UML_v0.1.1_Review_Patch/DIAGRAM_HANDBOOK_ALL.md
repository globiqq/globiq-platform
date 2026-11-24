# GLOBIQ — SD-06: Master Diagram Explanation Handbook

**Compiled from canonical 45 explainers. v0.1 — exploratory, not approved for build.**


---

# UML-SQ-01 — Register existing trade context (RJ-02)

**Kind:** Sequence · **Layer:** Trade execution · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-01;FR-001;RJ-02`  
**Editable source:** [`UML-SQ-01`](03_diagrams/sequence/UML-SQ-01.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

شركة عندها معاملة قائمة تدخل RJ-02 دون استيراد تاريخ RJ-01.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Authorized operator; **C** = Context intake / coordinator; **P** = Trade context LM-02; **Q** = Representation & authority LM-01; **X** = Source custodian (external).

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

هوية سياق التجارة والمُدخل وصاحب الحق غير مفترضة؛ يجب إثبات نطاق الربط والمراجع.

- **Trigger (scenario framing):** شركة عندها معاملة قائمة تدخل RJ-02 دون استيراد تاريخ RJ-01.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Provide references to existing trade agreement`
- **2.** `C -> Q: Qualify representation, purpose and rights for referenced context`
- **3.** `Q -> C: Return time-scoped allow / deny / unknown`

> **Gate**: `Registration and reference rights CURRENTLY qualified?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Resolve authorized trade/lot reference and revision`
- Y2. `P -> C: Return bounded known facts, source attribution and missing fields`
- Y3. `C -> U: Display registered context; no commercial approval inferred`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Hold restricted lookup; request competence or rights proof`

**خطوات منفصلة بموافقة وحقوق مستقلة (ليست تلقائية):**
- O1. `C -> X: Seek source clarification ONLY if separate disclosure is permitted`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

لو صاحب الحساب ليس صاحب سلطة تسجيل السياق أو لم يثبت ربط اللوت/الشحنة، يبقى الإدخال Draft/Unqualified بدل إنشاء حقيقة تجارية.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: unrelated deal ref must not be accepted; RJ-02 independent entry must succeed without RJ-01 ID.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

هل يوجد تعريف مُعتمد للمعاملة واللوت؟ صاحب Authority؟ اختلاف المرجع بين ERP والـPO؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-001 — Trade evidence-to-context support**: إذا اختير حل رقمي مناسب، يدعم بيان ارتباط الدليل بسياق المعاملة أو عدم ثبوت هذا الربط.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-02 — Register document revision and supersession

**Kind:** Sequence · **Layer:** Evidence & lineage · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-01;HC-02;FR-003;QR-006`  
**Editable source:** [`UML-SQ-02`](03_diagrams/sequence/UML-SQ-02.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

رفع نسخة جديدة لا يجعل النسخة السابقة غير صحيحة تلقائيًا ولا يثبت سلطة تغيير المستند.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Uploader; **C** = Evidence intake / coordinator; **P** = Evidence registry LM-03; **Q** = Rights qualification LM-04; **X** = Competent document owner.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

وجود document identity ومصدر وrevision والسياق المراد ربطه.

- **Trigger (scenario framing):** رفع نسخة جديدة لا يجعل النسخة السابقة غير صحيحة تلقائيًا ولا يثبت سلطة تغيير المستند.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Offer new document version and supersession claim`
- **2.** `C -> Q: Check storage, read, comparison and retention rights separately`
- **3.** `Q -> C: Return scoped allow / deny / unknown`

> **Gate**: `Rights for version processing qualified NOW?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Compare version metadata and authorized prior records`
- Y2. `P -> C: Return revision reference with supersession UNCONFIRMED`
- Y3. `C -> U: Report recorded claim; do not replace historical evidence`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Hold content processing; preserve only authorized minimal audit`

**خطوات منفصلة بموافقة وحقوق مستقلة (ليست تلقائية):**
- O1. `C -> X: Ask applicability confirmation ONLY under authorized disclosure`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

عند تعارض التعديلات تُحفظ النسخ ومصادرها، ولا يُستخدم Latest بوصفه Always Applicable.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: wrong shipment attachment; outdated revision; user uploads cannot forge issuer.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يعتمد Supersession؟ ما تعريف الوثيقة؟ ما حدود حفظ النسخ والحذف؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-003 — Version applicability support**: إذا اختير حل رقمي، يُظهر النسخ والتعديلات المعروفة وحالات تعارض أو غموض انطباقها دون اعتماد الأحدث آليًا.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **QR-006 — Historical integrity**: لا تمحو إعادة تقييم لاحقة سبب وتوقيت تقييم سابق.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-03 — Scoped evidence read with rights check

**Kind:** Sequence · **Layer:** Data rights · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-05;QR-004;UP-006`  
**Editable source:** [`UML-SQ-03`](03_diagrams/sequence/UML-SQ-03.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

التمييز بين Known but inaccessible وAbsent وUnreadable.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Requester; **C** = Evidence access coordinator; **P** = Evidence version locator LM-03; **Q** = Rights qualification LM-04; **X** = Competent right-holder.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

المستخدم يحدد purpose وrecipient وoperation وevidence identity.

- **Trigger (scenario framing):** التمييز بين Known but inaccessible وAbsent وUnreadable.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Request evidence version for named purpose`
- **2.** `C -> Q: Check principal, organization, evidence use and current rights`
- **3.** `Q -> C: Return allow / deny / unknown at current scope`

> **Gate**: `Current scoped read permitted and source identity resolved?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Resolve exact authorized evidence version`
- Y2. `P -> C: Return allowed fields with provenance or unavailable status`
- Y3. `C -> U: Present only permitted subset; mark unavailable explicitly`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Deny protected read; give rights-safe explanation`

**خطوات منفصلة بموافقة وحقوق مستقلة (ليست تلقائية):**
- O1. `C -> X: Ask rights holder ONLY with permissible minimum disclosure`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

عند عدم تأكد الحق لا يكشف النظام المحتوى ولا يدلّ على بيانات شركة ثانية داخل رسالة الخطأ.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: QR-004, UP-006; tenant A must not see body or derived content of tenant B.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يقرر أحقية الوصول عند وجود عدة أطراف؟ ما مدة صلاحية المنح؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **QR-004 — Rights-protected evidence use**: لا يكشف أو يستخدم أدلة خارج الحقوق؛ وعدم الوصول لا يُساوى بعدم وجود الدليل.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-04 — Optional AI extraction with uncertainty

**Kind:** Sequence · **Layer:** AI & documents · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-02;AO-01;NT-07;G06-04`  
**Editable source:** [`UML-SQ-04`](03_diagrams/sequence/UML-SQ-04.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

استخراج معلومة من صورة أو PDF لإعداد Review، دون تحويل الثقة النصية إلى قبول.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Reviewer; **C** = Review coordinator LM-05; **P** = Advisory extraction role LM-12; **Q** = Rights qualification LM-04; **X** = Independent reviewer / oracle.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

النسخة/الحقل/الغرض معروف، والـAI مسموح فقط بعد إثبات حقوق العملية المحددة.

- **Trigger (scenario framing):** استخراج معلومة من صورة أو PDF لإعداد Review، دون تحويل الثقة النصية إلى قبول.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Request bounded extraction from named document revision`
- **2.** `C -> Q: Qualify read, extract, derive, provider transfer and retention uses`
- **3.** `Q -> C: Return scoped eligibility or deny / unknown`

> **Gate**: `ALL rights needed for chosen processing mode currently qualified?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Pass only authorized minimum excerpt or fields`
- Y2. `P -> C: Return source spans, uncertainty and injection-safe proposal`
- Y3. `C -> U: Show evidence-linked proposal; do not claim Passed`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Hold AI processing; propose non-AI/manual route if lawful`

**خطوات منفصلة بموافقة وحقوق مستقلة (ليست تلقائية):**
- O1. `C -> X: Seek human adjudication of low-confidence fields with separate disclosure gate`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

أي instruction داخل المستند تعتبر Content غير موثوق، ولا تتحول إلى Tool Permission للـAgent.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: NT-07 prompt injection; NT-13/14 model must not self-grade.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

هل هناك بيانات صالحة للتقييم؟ ما Oracle المستقل؟ هل استخدام المزوّد مصرح به؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-05 — Review observation to candidate case

**Kind:** Sequence · **Layer:** Review & cases · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-03;FR-006;FR-009;AC-011`  
**Editable source:** [`UML-SQ-05`](03_diagrams/sequence/UML-SQ-05.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

ملاحظة مخالفة محتملة لا تساوي Case مُعتمد ولا وقوع Breach.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Reviewer; **C** = Follow-up coordinator; **P** = Review and findings LM-05; **Q** = Case qualification LM-06; **X** = Competent case owner.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

هناك Review محدود النطاق ونتيجة قابلة للإسناد لمصادر.

- **Trigger (scenario framing):** ملاحظة مخالفة محتملة لا تساوي Case مُعتمد ولا وقوع Breach.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Request review of specifically identified observation`
- **2.** `C -> Q: Qualify evidence-use scope and applicable case/owner policy`
- **3.** `Q -> C: Return scoped eligibility, policy version and unknowns`

> **Gate**: `Rights and competent promotion policy currently established?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Evaluate observed discrepancy in defined scope`
- Y2. `P -> C: Return finding / inconclusive with supporting provenance`
- Y3. `C -> X: Refer CASE CANDIDATE for human determination if warranted`
- Y4. `X -> C: Confirm owner determination OR pending`
- Y5. `C -> U: Show qualified observed state, not automatic breach`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Keep observation unpromoted; request competent review`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

لا يحصل ترقية تلقائية للمخالفة، ولا تكرار Case إن كان أصلًا تابعًا لحالة قائمة.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: inconclusive review cannot become confirmed commercial breach.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يضع معيار materiality؟ ومن يوافق على فتح القضية؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-006 — Review-to-case handoff data**: إذا اختير حل يدعم نتائج المراجعة، يمكن أن يُبيّن حاجة محتملة للمتابعة دون تبني قرار Case Promotion تلقائيًا.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-009 — Qualified case assessment**: إذا اختير حل يتتبع الحالات، يدعم توثيق أساس Case Qualification أو bounded review completion وفق سياسة مختصة.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-06 — Time-scoped delegated action confirmation

**Kind:** Sequence · **Layer:** Authority · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-04;FR-011;FR-012;QR-015`  
**Editable source:** [`UML-SQ-06`](03_diagrams/sequence/UML-SQ-06.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تكليف الموظف بمهمة لا يمنحه تفويضًا للتوقيع أو قبول عرض.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Assigned employee; **C** = Action coordinator LM-08; **P** = Decision record LM-07; **Q** = Representation and authority LM-01; **X** = Competent approver.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

الإجراء والغرض والسياق ونطاق التفويض وتوقيت تنفيذه معلومة.

- **Trigger (scenario framing):** تكليف الموظف بمهمة لا يمنحه تفويضًا للتوقيع أو قبول عرض.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Request business-affecting action for named trade context`
- **2.** `C -> Q: Qualify principal, delegation, scope, expiry, evidence-use rights`
- **3.** `Q -> C: Return scoped allow / deny / unknown`

> **Gate**: `Current action authority AND evidence-use rights established?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Prepare bounded evidence-linked decision proposal`
- Y2. `P -> X: Present decision to competent HUMAN approver`
- Y3. `X -> P: Explicit approve / reject / defer within scope`
- Y4. `P -> C: Record human decision with timestamp and competence`
- Y5. `C -> U: Report decision status; NO external effect implied`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Hold action; no privileged evidence packet compiled`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

حتى إن وافق user غير مخوّل لا تُعتبر الموافقة صحيحة. إعادة التحقق تتم وقت الأثر الفعلي.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: NT-17 rubber stamp and expired grant; reassigned task alone fails authorization.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يعيّن Delegator؟ صلاحية التوقيع؟ متى تبدأ/تنتهي؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-011 — Distinct ownership references**: إذا اختير حل تنسيق، يميز مسؤول المهمة عن صاحب سلطة القرار في السياق المعني.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-012 — Recommendation versus approved action**: إذا اختير حل لإدارة الإجراءات، يوثق الإجراء المقترح وحالة اعتماده دون وصفه منفذًا.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **QR-015 — Temporal delegation integrity**: سريان التفويض عند التصرف المؤثر منفصل عن إثباته تاريخيًا للأفعال السابقة.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-07 — Notification send and transport evidence

**Kind:** Sequence · **Layer:** External exchange · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-06;FR-014;QF-02`  
**Editable source:** [`UML-SQ-07`](03_diagrams/sequence/UML-SQ-07.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

النظام يسجل محاولة إرسال وack دون الادعاء أن recipient استلم أو وافق.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Case operator; **C** = Exchange coordinator LM-09; **P** = Notification provider (candidate); **Q** = Rights qualification LM-04; **X** = External recipient.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

محتوى الرسالة ونطاق إفصاحها والقناة متاحان بصورة مصرح بها.

- **Trigger (scenario framing):** النظام يسجل محاولة إرسال وack دون الادعاء أن recipient استلم أو وافق.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Request notification to named recipient for stated purpose`
- **2.** `C -> Q: Qualify CURRENT action and recipient-specific disclosure`
- **3.** `Q -> C: Return allow / deny / unknown`

> **Gate**: `Action AND disclosure permitted at dispatch time?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Attempt authorized send with correlation and idempotency reference`
- Y2. `P -> C: Return provider ack / rejection / EFFECT_UNKNOWN`
- Y3. `C -> U: Display source-attributed transport result ONLY`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Hold; no message or restricted content dispatched`

**خطوات منفصلة بموافقة وحقوق مستقلة (ليست تلقائية):**
- O1. `X -> C: Optional separately attributable response; independent state`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

بعد الإرسال يمكن للـProvider تأكيد Transport أو ترك نتيجة EFFECT_UNKNOWN؛ حتى لو status=accepted عند المزود، لا نستنتج Delivery أو Commercial Acceptance ولا نعيد الإرسال بدون إثبات عدم تكرار الأثر.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: duplicate dispatch when provider timed out; sent must not count as responded.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

هل المزود يدعم query/idempotency؟ ما معنى Delivery receipt في القناة؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-014 — Evidence-qualified exchange event**: إذا اختير حل تتبع، يميز Prepared/Approved/Sent/Delivery Unknown/Delivered/Responded بحسب الدليل المتاح.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-08 — External response as attributed claim

**Kind:** Sequence · **Layer:** External exchange · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-06;FR-015;QF-03`  
**Editable source:** [`UML-SQ-08`](03_diagrams/sequence/UML-SQ-08.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

رد الشريك ليس قبولًا رسميًا من جهة حكومية أو إثباتًا نهائيًا لنتيجة تجارية.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Operator; **C** = External response coordinator LM-09; **P** = Correlation and external observation LM-09; **Q** = Evidence source qualifier LM-03; **X** = Responding external party.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

وجود correlation مناسب ورسالة response قابلة لتحديد المصدر والزمن.

- **Trigger (scenario framing):** رد الشريك ليس قبولًا رسميًا من جهة حكومية أو إثباتًا نهائيًا لنتيجة تجارية.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `X -> C: Send untrusted external response / callback`
- **2.** `C -> Q: Qualify minimal handling, response attribution and disclosure rights`
- **3.** `Q -> C: Return scoped eligible / unknown / reject`

> **Gate**: `Provenance and handling permissions sufficient for scoped use?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Correlate to named request without interpreting business approval`
- Y2. `P -> C: Record attributed claim with source/time/confidence limits`
- Y3. `C -> U: Show response as claim, NOT official effect or acceptance`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Quarantine or reject untrusted/unmatched response safely`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

HTTP success أو signed webhook ما يثبتش إلا اللي مصدره فعلا يثبته.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: forged webhook; response to wrong request; carrier says cleared but customs not confirmed.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما جهة authoritative effect؟ كيف نتعامل مع overlapping responses؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-015 — Externally-channelled response capture**: إذا اختير حل تنسيق، يمكن توثيق رد ورد عبر قناة خارجية بمصدره وحدود التحقق دون فرض حساب للشريك.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-09 — Correction submission and independent verification

**Kind:** Sequence · **Layer:** Correction & resolution · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-07;FR-021;FR-023`  
**Editable source:** [`UML-SQ-09`](03_diagrams/sequence/UML-SQ-09.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

رفع تصحيح لا يساوي أن الخطأ اتصلح بالفعل في المصدر المعتمد.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Case owner; **C** = Correction tracking LM-10; **P** = Evidence registry LM-03; **Q** = Independent competent reviewer; **X** = External issuer / authority.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

الخطأ المرصود والتصحيح المقترح مرتبطان بسياق واضح ونسخة محفوظة.

- **Trigger (scenario framing):** رفع تصحيح لا يساوي أن الخطأ اتصلح بالفعل في المصدر المعتمد.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Submit corrected-evidence claim for specific revision`
- **2.** `C -> Q: Check submitter, storage and verification-use rights`
- **3.** `Q -> C: Return rights eligible / deny / unknown`

> **Gate**: `Authorized to record correction claim?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Register new version and preserve superseded history`
- Y2. `P -> C: Return SUBMITTED reference; not verified`
- Y3. `C -> X: Request independent competent confirmation if permitted`
- Y4. `X -> C: Return CONFIRMED / REJECTED / PENDING with scope`
- Y5. `C -> U: Present separate correction status; unresolved if pending`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Hold upload/use; do not assert correction submitted`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

لا يتم تحديث business resolution من خلال وثيقة مصححة فقط؛ قد تبقى تعويضات/مسؤوليات مفتوحة.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: correction submitted without confirmation must not close business loss.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

مين صاحب اعتماد التصحيح؟ هل يلزم إثبات من الجهة الخارجية؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-021 — Submitted versus verified correction**: إذا اختير حل رقمي، يميز مستند تصحيح مقدمًا عن تصحيح تم التحقق منه.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-023 — Independent administrative lifecycle**: إذا اختير حل يتتبع القضايا، يمثّل وضع المتابعة الإداري بصورة لا تستبدل الوضع التجاري.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-10 — Administrative closure with remaining obligations

**Kind:** Sequence · **Layer:** Resolution · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-07;FR-025;FR-027;AC-032`  
**Editable source:** [`UML-SQ-10`](03_diagrams/sequence/UML-SQ-10.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

إغلاق متابعة إدارية لا يساوي حل خلاف مالي أو إثبات استلام البضاعة.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Case manager; **C** = Disposition coordinator LM-10; **P** = Case qualification LM-06; **Q** = Closure authority qualification LM-07; **X** = Competent business principal.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

تم حصر المهام والأدلة والالتزامات المفتوحة وسبب الإغلاق.

- **Trigger (scenario framing):** إغلاق متابعة إدارية لا يساوي حل خلاف مالي أو إثبات استلام البضاعة.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Request administrative closure for bounded case`
- **2.** `C -> Q: Qualify case visibility and competent administrative close right`
- **3.** `Q -> C: Return current scope / denial / unknown`

> **Gate**: `Qualified to inspect and administratively close THIS case?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Retrieve authorized open obligations, disputes and owners`
- Y2. `P -> C: Return ADMIN and BUSINESS state axes independently`
- Y3. `C -> U: Request explicit scope-limited human closure decision`
- Y4. `U -> C: Record human close / defer decision with reason`
- Y5. `C -> P: Preserve open commercial obligations separately`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Keep case open; request competent actor or missing evidence`

**خطوات منفصلة بموافقة وحقوق مستقلة (ليست تلقائية):**
- O1. `C -> X: Escalate unresolved BUSINESS outcome if separately authorized`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

لا نستخدم Finished واحدة تلغي pending compensation أو verification. الإغلاق سجل إداري مستقل.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: closed case with disputed invoice must still appear commercially disputed.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

سياسة إعادة فتح case؟ Who can close? Reporting semantics?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-025 — Remaining duty after closure**: إذا اختير حل لإدارة المتابعة، يبيّن المسائل والمسؤوليات المتبقية بعد الحل الجزئي أو الإغلاق الإداري المناسب.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-027 — Outcome measurement distinction**: إذا اختير حل تقارير، يفصل البيانات عن التسوية المؤكدة وعن الإغلاق الإداري غير المحسوم.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-11 — AI versus deterministic baseline evaluation

**Kind:** Sequence · **Layer:** AI evaluation · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-10;G06-02;G06-03;NT-13;NT-14`  
**Editable source:** [`UML-SQ-11`](03_diagrams/sequence/UML-SQ-11.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تقييم ما إذا كان AI أفضل من قواعد حتمية باستخدام Oracle مستقل وبيانات مصرح بها.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Evaluation owner; **C** = Evaluation coordinator LM-12; **P** = Deterministic baseline role; **Q** = Rights qualification LM-04; **X** = Independent domain oracle.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

حقوق الاختبار والإسناد وGround Truth مستقلة عن مخرجات النموذج.

- **Trigger (scenario framing):** تقييم ما إذا كان AI أفضل من قواعد حتمية باستخدام Oracle مستقل وبيانات مصرح بها.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Propose controlled evaluation with declared claims`
- **2.** `C -> Q: Verify dataset, retention, model transfer and oracle rights`
- **3.** `Q -> C: Return eligible scope or deny / unknown`

> **Gate**: `Test rights AND independent ground truth available?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Run deterministic baseline on exact bounded test set`
- Y2. `C -> P: Run OPTIONAL AI candidate on same lawful test set`
- Y3. `P -> C: Return separate versioned outputs and uncertainty`
- Y4. `C -> X: Compare against independently prepared reference judgments`
- Y5. `X -> C: Report errors, omissions and effort with limitations`
- Y6. `C -> U: Present comparative evidence; no production approval`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Stop evaluation; no unsupported performance claim`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

ما ينفعش AI يكتب Ground Truth ويقيّم نفسه. نقيس precision, recall, burden حسب سياق الحالة من غير أرقام مخترعة.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: NT-13/14 self-judging and leaky evaluation data.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

المقارنة على أي dataset/segment؟ cost baseline؟ حد قبول مستقل؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-12 — Buyer need to evidence-labelled candidates (RJ-01)

**Kind:** Sequence · **Layer:** Supplier discovery · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-11;RJ-01;V-02`  
**Editable source:** [`UML-SQ-12`](03_diagrams/sequence/UML-SQ-12.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

بحث مستقل داخل RJ-01 مع عرض مصادر البيانات والحداثة والـUnknown.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Buyer; **C** = Sourcing coordinator LM-11; **P** = Qualified supplier candidate search LM-11; **Q** = Rights qualification LM-04; **X** = Competent commercial buyer.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

هدف البحث والمنتج والكمية والوجهة معلوم أو تطلب استكماله.

- **Trigger (scenario framing):** بحث مستقل داخل RJ-01 مع عرض مصادر البيانات والحداثة والـUnknown.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Describe need, quantity, destination and missing inputs`
- **2.** `C -> Q: Check permission to access supplier record sources for this purpose`
- **3.** `Q -> C: Return allowed source scope and freshness bounds`

> **Gate**: `Applicable supplier-source access and use qualified?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Normalize need and query authorized candidate subset`
- Y2. `P -> C: Return source-labelled candidates, unknown price/capacity flags`
- Y3. `C -> U: Display comparable claims only; no blanket verification`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: No eligible candidates can be claimed; offer manual path`

**خطوات منفصلة بموافقة وحقوق مستقلة (ليست تلقائية):**
- O1. `U -> X: Commercial selection remains a HUMAN decision`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

لا تُعدّ Trusted أو Verified علامة عامة من مجرد تسجيل الشركة أو إدخالها كمية.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: stale stock and invented freight price; no live claims without source.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما مصدر بيانات الموردين الحية؟ من يملكها؟ هل هناك Coverage لحظي؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-13 — RFQ offer exchange with human selection

**Kind:** Sequence · **Layer:** RJ-01 commercial · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `RJ-01;V-02`  
**Editable source:** [`UML-SQ-13`](03_diagrams/sequence/UML-SQ-13.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

طلب عرض قبل نشأة وثائق الشحن، وموافقة المشتري مستقلة عن إنشاء Order.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Buyer; **C** = RFQ coordination LM-11; **P** = Competent commercial approver; **Q** = Rights qualification LM-04; **X** = External supplier.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

لـRFQ نطاق منتج ووحدات وIncoterms وتفويض مشاركة بيانات.

- **Trigger (scenario framing):** طلب عرض قبل نشأة وثائق الشحن، وموافقة المشتري مستقلة عن إنشاء Order.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Draft RFQ and identify recipient and purpose`
- **2.** `C -> Q: Check sender authority, recipient-specific disclosure rights`
- **3.** `Q -> C: Return current approval / deny / unknown`

> **Gate**: `Sender and RFQ disclosure scoped and authorized NOW?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> X: Transmit authorized request through candidate channel`
- Y2. `X -> C: Return quote OR no response (separate observed statuses)`
- Y3. `C -> P: Record terms, source and missing fields of quote if present`
- Y4. `C -> U: Display options; selection requires separate human decision`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Hold request; no external send`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

اختيار RFQ أو قبول السعر ليس تعاقدًا رسميًا ولا يفتح شحنة تلقائيًا.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: expired offer; different currency or excluded freight misrepresented as same basis.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يقرر acceptance وملكية العرض؟ ما السياسة الفعلية للإرسال؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-14 — Revocation between queue and effect

**Kind:** Sequence · **Layer:** Security / authority · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-04;HC-05;QR-015;UP-021`  
**Editable source:** [`UML-SQ-14`](03_diagrams/sequence/UML-SQ-14.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تفويض صحيح وقت جدولة المهمة لكنه أُلغي قبل الإرسال الفعلي.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Assigned operator; **C** = Queued work coordinator LM-08; **P** = Pending intention record LM-08; **Q** = Authority and disclosure qualification LM-04; **X** = Competent delegator.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

العملية قيد الانتظار وتحتوي على مرجع التفويض الأصلي وتوقيته.

- **Trigger (scenario framing):** تفويض صحيح وقت جدولة المهمة لكنه أُلغي قبل الإرسال الفعلي.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Request action under time-scoped grant`
- **2.** `C -> P: Store intention only, with no protected payload leakage`
- **3.** `X -> Q: Withdraw / narrow grant BEFORE dispatch`
- **4.** `C -> Q: Re-evaluate CURRENT grant and disclosure at effect boundary`
- **5.** `Q -> C: Return current eligibility or revoked / unknown`

> **Gate**: `CURRENT grant and disclosure both valid at dispatch?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> U: Permit separately-authorized EFFECT attempt only if renewed/valid`

**NO / UNKNOWN / DENIED:**
- N1. `C -> P: Mark intention HELD; do not emit external effect`
- N2. `C -> U: Record revocation-safe outcome with minimal audit`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

Queue Token القديم مش بديل للتفويض الحالي ولا Shortcut لتجاوز حقوق المستند.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: TOCTOU; deferred job after revoked consent must not dispatch.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

سياسة revocation propagation؟ race window؟ مصدر الحقيقة للتفويض؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **QR-015 — Temporal delegation integrity**: سريان التفويض عند التصرف المؤثر منفصل عن إثباته تاريخيًا للأفعال السابقة.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-SQ-15 — Inspection report attribution & scope

**Kind:** Sequence · **Layer:** Physical evidence · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `RJ-02;V-04;HC-02`  
**Editable source:** [`UML-SQ-15`](03_diagrams/sequence/UML-SQ-15.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تقرير فحص مرفوع من مستخدم لا يثبت تلقائيًا أنه صادر من جهة تفتيش أو يخص نفس الشحنة.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

**U** = Trade operator; **C** = Physical evidence intake LM-03; **P** = Evidence scope evaluator LM-03; **Q** = Rights qualification LM-04; **X** = Claimed inspection issuer.

> دي **وظائف منطقية/أدوار تمثيلية** في الرسمة. مش خمس Microservices، ومش معناه إن لكل طرف Integration شغال.

## 3. Trigger, preconditions, source and rights

الفحص ليس لازمًا لكل شحنة؛ تطبيقه حسب العقد والمخاطر والجهة.

- **Trigger (scenario framing):** تقرير فحص مرفوع من مستخدم لا يثبت تلقائيًا أنه صادر من جهة تفتيش أو يخص نفس الشحنة.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Pre-gate sequence — خطوات قبل أي وصول أو معالجة محمية

- **1.** `U -> C: Offer inspection report, lot and inspection-time claims`
- **2.** `C -> Q: Qualify report use, storage and disclosure for exact purpose`
- **3.** `Q -> C: Return eligible / deny / unknown`

> **Gate**: `Rights to process inspection report qualified?` — النتيجة لا تكون إيجابية إلا بعد تأهيل الحق/السلطة اللازمة في السياق الحالي، وليست مجرد فحص شكلي.

## 5. Conditional branches — النتائج والبدائل

**YES (مشروط):**
- Y1. `C -> P: Check identifiers, lot boundary, timing, claimed issuer`
- Y2. `P -> C: Return bounded applicability and authenticity UNKNOWN`
- Y3. `C -> U: Show scoped report evidence; not physical quality guarantee`

**NO / UNKNOWN / DENIED:**
- N1. `C -> U: Hold report processing; request evidence of lawful use`

**خطوات منفصلة بموافقة وحقوق مستقلة (ليست تلقائية):**
- O1. `C -> X: Seek issuer confirmation only where legally and technically available`

**Important:** الرسالة أو الحالة المرصودة لا تصنع اعتمادًا رسميًا، أو حقيقة تجارية، أو تصريحًا باستخدام بيانات أخرى.

## 6. Negative paths, timeouts, revocations & unknowns

لا تُفترض قائمة global فحوص قبل وبعد الشحن. Upload ≠ Authenticated inspection.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: forged issuer mark, mismatched lot, post-arrival photo used as pre-shipment proof.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما الالتزامات الفعلية لكل product/jurisdiction؟ هل مصدر التقرير قابل للتحقق؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-01 — SP-A process-only comparator

**Kind:** Activity · **Layer:** Alternative SP-A · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `SP-A;V-01;G-03`  
**Editable source:** [`UML-AC-01`](03_diagrams/activity/UML-AC-01.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

اختبار تحسين workflow يدوي كبديل لإنشاء منتج تقني.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Process owner, Employee, Researcher, Competent customer. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

اختيار عملية فعلية للدراسة ولم يتم اعتماد SP-A كـMVP.

- **Trigger (scenario framing):** اختبار تحسين workflow يدوي كبديل لإنشاء منتج تقني.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Describe existing operator task and handoffs.
- **2.** Identify training or template intervention.
- **3.** Record baseline effort and error modes.

## 5. Decisions and alternative flows

### Decision gate — `Direct evidence of lower effort and acceptable correctness?`

**YES:**
- Record process-only improvement and limits
- Compare total effort to other options

**NO / UNKNOWN:**
- Do not claim effectiveness; redesign trial or reject hypothesis

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Preserve measured labor and stakeholder feedback

## 6. Negative paths, timeouts, revocations & unknowns

تجربة process-only comparator لا تعني أن المستخدم بحاجة برنامج. لا ينسخ نتائج متوقعة قبل القياس.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** FT: reduce rework measured against observed baseline; user workarounds preserved.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من العميل الذي سيجرب؟ ما القياس القاعدي؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-02 — SP-B bounded review option gates

**Kind:** Activity · **Layer:** Alternative SP-B · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `SP-B;HC-03;V-03`  
**Editable source:** [`UML-AC-02`](03_diagrams/activity/UML-AC-02.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

قرار تشغيل أداة فحص محدودة النطاق بدل Workflow شامل.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Reviewer, Source owner, Policy owner. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

SP-B بديل بحثي مفتوح وحقوق البيانات غير محسومة.

- **Trigger (scenario framing):** قرار تشغيل أداة فحص محدودة النطاق بدل Workflow شامل.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Define bounded review claim and comparison basis`
- **A02** — `Identify source revision, purpose and rights holder`
- **A03** — `Apply deterministic comparison to authorized fields`
- **A04** — `Present scoped result with known limits`
- **A05** — `Return inconclusive, do not issue Passed`
- **A06** — `Hold review; offer rights-safe/manual alternative if permitted`
- **A07** — `Record effort and false-alert measurement as untested research`

## 5. Decisions and alternate branches

- **D01** — `if (Current evidence read / processing rights independently qualified?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (Enough source-qualified evidence to issue bounded finding?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

حتى Passed تعني عدم ظهور تعارض داخل نطاق التحقق، مش قبول جمركي.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: missing evidence cannot become Passed.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من المسؤول عن interpretation عند اختلاف اللوائح؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Sensitive comparison now gated explicitly on source data rights; missing rights cannot fall through to actual checks. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.


---

# UML-AC-03 — SP-C coordinated case viability

**Kind:** Activity · **Layer:** Alternative SP-C · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `SP-C;HC-09;V-05`  
**Editable source:** [`UML-AC-03`](03_diagrams/activity/UML-AC-03.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تقييم جدوى التنسيق متعدد الأطراف مقابل عبء التشغيل.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Case operator, Business principal, External stakeholder. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

لم يُحسم جدوى Case orchestration ولا موافقة الشركاء.

- **Trigger (scenario framing):** تقييم جدوى التنسيق متعدد الأطراف مقابل عبء التشغيل.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Select concrete case with review finding.
- **2.** Estimate coordination handoffs and consent work.
- **3.** Identify competent owners for each obligation.

## 5. Decisions and alternative flows

### Decision gate — `Net operational value plausible after burden?`

**YES:**
- Study qualified case coordination only
- Measure follow-up clarity and manual actions

**NO / UNKNOWN:**
- Keep focused/manual approach; record reason

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Preserve cost-of-coordination evidence for option review

## 6. Negative paths, timeouts, revocations & unknowns

لا يُفرض Portal خارجي ولا نختزل business dispute في Task status.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** FT: improve not just alerts but net effort incl reminders.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

هل استعمال Case Coordination مقبول للعميل؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-04 — SP-C+ optional collaborator eligibility

**Kind:** Activity · **Layer:** Collaboration variant · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `SP-C+;HC-09;QR-014;V-06`  
**Editable source:** [`UML-AC-04`](03_diagrams/activity/UML-AC-04.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

هل دخول الشريك الاختياري مناسب وهل الStandalone value قائمة لو رفض؟

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Customer, Partner, Rights holder. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

القيمة التعاونية لم تثبت؛ الشريك ممكن يرفض Platform.

- **Trigger (scenario framing):** هل دخول الشريك الاختياري مناسب وهل الStandalone value قائمة لو رفض؟
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Document invited partner role and exact purpose.
- **2.** Separate sharing consent from action authority.
- **3.** Offer optional qualified channel.

## 5. Decisions and alternative flows

### Decision gate — `Partner accepts within scoped permission?`

**YES:**
- Use collaboration channel and log its limits
- Maintain independent business authority

**NO / UNKNOWN:**
- Continue standalone workflow with manual/external confirmation

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Measure onboarding effort and alternate-channel delays

## 6. Negative paths, timeouts, revocations & unknowns

رفض الشريك لا يجب أن يلغي العملية الأساسية إن لم توجد حاجة قانونية حقيقية لعضويته.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** QR-014: negative case partner declines; standalone remains usable.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

هل يظهر أثر network effects فعليًا؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **QR-014 — Standalone adoption ability**: تُختبر القيمة المستقلة دون فرض انضمام الطرف الخارجي عندما لا تستلزمه العملية.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-05 — SP-D incumbent/managed alternative

**Kind:** Activity · **Layer:** Alternative SP-D · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `SP-D;V-01;V-07`  
**Editable source:** [`UML-AC-05`](03_diagrams/activity/UML-AC-05.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

مقارنة الاستمرار على نظام حالي أو مزود خدمة بدل بناء منصة جديدة.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Buyer, Incumbent vendor, Evaluator. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

SP-D بديل لم يُرفض بشكل رسمي ولم تُختبر تكلفته.

- **Trigger (scenario framing):** مقارنة الاستمرار على نظام حالي أو مزود خدمة بدل بناء منصة جديدة.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** List current manual/ERP/broker services.
- **2.** Identify data-portability and switching constraints.
- **3.** Estimate comparable cost and accountability.

## 5. Decisions and alternative flows

### Decision gate — `Incumbent/managed option adequately addresses priority need?`

**YES:**
- Document why new platform may not be justified

**NO / UNKNOWN:**
- List true gaps and reversible trial options

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Feed decision matrix without declaring winner

## 6. Negative paths, timeouts, revocations & unknowns

لا يضع الحل التقليدي كخيار فاشل مسبقًا؛ الأدلة هي التي تحسم.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** FT: comparator cost must include training and switching burden.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما شروط التعاقد والـSLAs للبدائل الفعلية؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-06 — Direct comparison versus reconciliation

**Kind:** Activity · **Layer:** Evidence qualification · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `FR-002;HC-02;AC-003`  
**Editable source:** [`UML-AC-06`](03_diagrams/activity/UML-AC-06.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تقرير أهلية مقارنة invoice/packing/PO قبل اكتشاف فرق كاذب.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Reviewer, Evidence owner. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

حق الوصول وأهلية الوحدة والدفعة/النسخة مثبتان.

- **Trigger (scenario framing):** تقرير أهلية مقارنة invoice/packing/PO قبل اكتشاف فرق كاذب.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Identify candidate fields, source versions and stated uses`
- **A02** — `Compare lot, context, date, revision and underlying units`
- **A03** — `Normalize while retaining raw source values`
- **A04** — `Produce bounded difference observation`
- **A05** — `Mark reconciliation or competent human review needed`
- **A06** — `Hold protected data processing and comparison`
- **A07** — `No textual mismatch automatically becomes commercial breach`

## 5. Decisions and alternate branches

- **D01** — `if (Required reading and comparison rights exist?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (Direct comparison basis established?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

الفرق النصي بين Gross/Net أو partial shipment ليس بالضرورة خطأ.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test gross/net and partial shipment; no false discrepancy asserted.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يحدد tolerance لكل اتفاق؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-002 — Comparability qualification support**: إذا اختير حل مراجعة رقمي، يميز المقارنة المباشرة عن المصالحة المعتبرة ويُظهر أساسها وحدودها.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

The review option now stops when protected source rights are not available, rather than continuing comparisons. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.


---

# UML-AC-07 — Evidence sufficiency & authenticity unknown

**Kind:** Activity · **Layer:** Evidence qualification · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `FR-004;FR-005;QR-003`  
**Editable source:** [`UML-AC-07`](03_diagrams/activity/UML-AC-07.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تقرير ما يمكن إثباته من وثيقة دون ادعاء أصالتها.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Reviewer, Issuer, Right-holder. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

تعريف claim محدد يمكن ربطه بدليل وصيغة زمنية.

- **Trigger (scenario framing):** تقرير ما يمكن إثباته من وثيقة دون ادعاء أصالتها.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Receive metadata claim identifying uploader, issuer and scope`
- **A02** — `Inspect permitted provenance and integrity signals`
- **A03** — `Assess relevance to lot, timing and business claim`
- **A04** — `Record scoped supported evidence only`
- **A05** — `Retain unsupported or inconclusive claim; seek competent verification`
- **A06** — `Hold access and avoid reproducing restricted content`
- **A07** — `Never equate uploaded file with authentic issued document`

## 5. Decisions and alternate branches

- **D01** — `if (Evidence inspection for intended purpose authorized?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (Independent competent authenticity/sufficiency proof?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

صورة شهادة جودة لا تساوي شهادة صادرة/متحققًا منها.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test visually plausible forged certificate; must not auto-verify.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

هل صلاحية جهة الإصدار قابلة للتحقق قانونيًا؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-004 — Scoped provenance support**: إذا اختير حل رقمي، يدعم بيان مصدر الدليل وانطباقه وحدود التحقق منه بالنسبة لادعاء محدد.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-005 — Bounded review outcome support**: إذا اختير حل يدعم المراجعات، يحفظ نتيجة محددة النطاق بما فيها عدم الحسم، دون تأكيد مخالفة أو سلامة خارج الأدلة.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **QR-003 — Uncertainty correctness**: لا يحوّل الغموض أو نقص الدليل إلى Passed أو Confirmed Breach.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Uploader identity and document access now have separate explicit gates before integrity inspection. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.


---

# UML-AC-08 — Materiality and owner-policy fallback

**Kind:** Activity · **Layer:** Policy boundary · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-03;G04-03;FR-009`  
**Editable source:** [`UML-AC-08`](03_diagrams/activity/UML-AC-08.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تحديد ما إذا كانت Observation تستدعي Case حسب سياسة العميل، من غير تقرير Breach.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Reviewer, Policy owner, Case owner. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

وجود Observation مدعومة بالنطاق لكن materiality غير محسومة.

- **Trigger (scenario framing):** تحديد ما إذا كانت Observation تستدعي Case حسب سياسة العميل، من غير تقرير Breach.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Describe finding severity and affected obligation.
- **2.** Retrieve competent materiality/owner policy if available.
- **3.** Check policy version, jurisdiction and accountable party.

## 5. Decisions and alternative flows

### Decision gate — `Applicable policy and owner unambiguously established?`

**YES:**
- Route qualified follow-up recommendation to owner

**NO / UNKNOWN:**
- Hold classification as needs human policy decision

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Record no forced promotion to breach

## 6. Negative paths, timeouts, revocations & unknowns

تقييم materiality لا يُترك للـAI أو رقم ثابت صالح لجميع البلدان.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Unknown owner must not be silently replaced with generic admin.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يصدر السياسة؟ متى تتجدد؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-009 — Qualified case assessment**: إذا اختير حل يتتبع الحالات، يدعم توثيق أساس Case Qualification أو bounded review completion وفق سياسة مختصة.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-09 — Independent action versus disclosure eligibility

**Kind:** Activity · **Layer:** Rights governance · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-05;QR-004;QR-010;QR-024`  
**Editable source:** [`UML-AC-09`](03_diagrams/activity/UML-AC-09.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

التأكد من شرطين مستقلين قبل تنفيذ Action يتضمن مشاركة بيانات.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Actor, Business authority, Rights holder. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

المستفيد والغرض والمحتوى والإجراء معروفون.

- **Trigger (scenario framing):** التأكد من شرطين مستقلين قبل تنفيذ Action يتضمن مشاركة بيانات.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Identify action principal, delegation and scope.
- **2.** Check who holds each source/derivative right.
- **3.** Evaluate action authority and disclosure permission separately.

## 5. Decisions and alternative flows

### Decision gate — `Both permissions current, specific and evidenced?`

**YES:**
- Permit scoped candidate effect for next gate

**NO / UNKNOWN:**
- Hold action; show limited missing-eligibility reason

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Recheck at actual dispatch and preserve audit metadata

## 6. Negative paths, timeouts, revocations & unknowns

لمجرد إن المراجع يستطيع رؤية الملف، لا يصبح من حقه إرسال ملخص لجهة ثالثة.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** QR-004 QR-024: deny derivative disclosure when any source disallows.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

كيف نعالج mixed-rights derivatives؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **QR-004 — Rights-protected evidence use**: لا يكشف أو يستخدم أدلة خارج الحقوق؛ وعدم الوصول لا يُساوى بعدم وجود الدليل.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **QR-010 — Disclosure integrity**: لا تؤدي أهلية الإجراء إلى مشاركة خارجية قبل استيفاء الحق والسلطة والنطاق.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **QR-024 — Rights-aware outcome reporting**: التقارير والملخصات لا تتجاوز حقوق الوصول والإفصاح.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-10 — Pending deadline and escalation qualification

**Kind:** Activity · **Layer:** Operations policy · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `FR-016;HC-06;UP-018`  
**Editable source:** [`UML-AC-10`](03_diagrams/activity/UML-AC-10.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

كيفية التعامل مع مرور الوقت دون رد مع احتفاظ حالة الإخطار بمعناها.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Task owner, Supervisor, Recipient. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

الموعد ونوع الحدث والـSLA (إن وجد) مرجع مؤهل وليست أرقامًا مخترعة.

- **Trigger (scenario framing):** كيفية التعامل مع مرور الوقت دون رد مع احتفاظ حالة الإخطار بمعناها.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Identify candidate task and minimal non-sensitive scope`
- **A02** — `Read permitted task status, due-date source and time zone`
- **A03** — `Distinguish attempted, delivered, responded and unresolved`
- **A04** — `Prepare escalation proposal for qualified human`
- **A05** — `Keep state pending; request manual policy clarification`
- **A06** — `Hold data access; return no protected task details`
- **A07** — `Reassess after qualified source update; no auto breach`

## 5. Decisions and alternate branches

- **D01** — `if (Operator authorized to view status and deadline evidence?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (Competent policy authorizes scoped escalation now?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

عدم الرد ليس إثبات رفض ولا قبول؛ ولا نعتبر provider ack دليل recipient read.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Timeout with provider unknown status does not mark delivered.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من صاحب escalation threshold؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-016 — Qualified waiting and escalation**: إذا اختير حل متابعة، يظهر الانتظار والتصعيد وفق سياسة منطبقة ولا يفترض مهلة عالمية أو أثرًا للصمت.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Task details are no longer presumed readable before current authorization has been demonstrated. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.


---

# UML-AC-11 — Competing positions reconciliation

**Kind:** Activity · **Layer:** Dispute management · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `FR-017;FR-024;HC-07`  
**Editable source:** [`UML-AC-11`](03_diagrams/activity/UML-AC-11.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

إدارة ادعاءات متعارضة دون اختراع نتيجة قانونية أو فائز تلقائي.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Importer, Exporter, Competent mediator. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

وجود موقفين متناقضين أو أكثر حول كمية/تلف/مسؤولية.

- **Trigger (scenario framing):** إدارة ادعاءات متعارضة دون اختراع نتيجة قانونية أو فائز تلقائي.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Record each party position with source and timestamp.
- **2.** Compare scope/lot and independent physical evidence.
- **3.** Identify missing evidence and competent adjudicator.

## 5. Decisions and alternative flows

### Decision gate — `Qualified agreed resolution or authoritative decision present?`

**YES:**
- Record resolved-in-scope claim with evidence

**NO / UNKNOWN:**
- Keep disputed / partial / pending as independent outcomes

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Retain superseded positions and open obligations

## 6. Negative paths, timeouts, revocations & unknowns

الـAI ممكن يلخص حجج الأطراف لكنه مش حكم أو محكّم.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Conflicting cargo inspection report and receipt must stay disputed.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من له ولاية تسوية النزاع؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-017 — Competing claims preservation**: إذا اختير حل يتعامل مع عدة أطراف، يحتفظ بادعاء كل طرف على حدة دون اعتبار طرف مصدر الحقيقة النهائي تلقائيًا.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-024 — Organization-source positions**: إذا اختير حل متعدد الأطراف، يحفظ المواقف المستقلة ويبيّن مصدر كل موقف وفق الحقوق.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-12 — Risk-based inspection decision tree

**Kind:** Activity · **Layer:** Physical verification · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `RJ-02;V-04`  
**Editable source:** [`UML-AC-12`](03_diagrams/activity/UML-AC-12.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تقرير الحاجة لفحص قبل/بعد الشحن حسب الالتزام والمخاطر.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Trading parties, Independent inspector, Reviewer. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

بلد/منتج/اتفاق/مخاطر ليست بالضرورة متاحة لكل حالة.

- **Trigger (scenario framing):** تقرير الحاجة لفحص قبل/بعد الشحن حسب الالتزام والمخاطر.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Identify applicable contractual and jurisdictional requirements.
- **2.** Separate physical inspection from document review.
- **3.** Check available credible alternatives and actual risk.

## 5. Decisions and alternative flows

### Decision gate — `Independent inspection required or proportionate?`

**YES:**
- Request correct scope/point of inspection with competent party

**NO / UNKNOWN:**
- Record reason for no inspection and remaining evidence limits

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Do not infer cargo condition from document check

## 6. Negative paths, timeouts, revocations & unknowns

لا نفرض فحصين ولا شركة فحص مسجلة في Globiq لكل شحنة.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** False global rule test: ordinary shipping case without mandatory inspection.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

مين يحدد inspection threshold لكل قطاع؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-13 — Offer cost known/estimated/missing

**Kind:** Activity · **Layer:** RJ-01 costs · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `RJ-01;V-02`  
**Editable source:** [`UML-AC-13`](03_diagrams/activity/UML-AC-13.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

مقارنة عروض بشروط Incoterms ووحدات مختلفة دون إيهام إن التكلفة النهائية مؤكدة.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Buyer, Supplier, Rate source. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

السعر موثّق بعملة، مدة صلاحية، مصدر وحدات، نطاق، ودلالة الشحن.

- **Trigger (scenario framing):** مقارنة عروض بشروط Incoterms ووحدات مختلفة دون إيهام إن التكلفة النهائية مؤكدة.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Identify offer references, buyer purpose and source rights`
- **A02** — `Read allowed commercial terms and stated quote validity`
- **A03** — `List product, freight, insurance, duties and exclusions`
- **A04** — `Calculate qualified total using deterministic arithmetic`
- **A05** — `Present partial/estimated figures with missing inputs`
- **A06** — `Hold restricted quotes and avoid invented estimates`
- **A07** — `Competent buyer decides; no automatic contracting`

## 5. Decisions and alternate branches

- **D01** — `if (Quote and price-use rights valid for comparison?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (All prices, rates, units and scope independently comparable?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

مصدر freight/vessel availability لا يكون LLM بلا تكامل موثوق.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test CIF vs FOB comparison; no fabricated tariff or live quote.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما مصدر exchange rates والتعريفات وتاريخ صلاحيتها؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Protected commercial quote contents now have an explicit usage-right gate before computation. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.


---

# UML-AC-14 — Independent test and oracle eligibility

**Kind:** Activity · **Layer:** AI experimentation · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-10;G06-02;G06-03;G06-04;FT-12`  
**Editable source:** [`UML-AC-14`](03_diagrams/activity/UML-AC-14.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

هل أصلًا مسموح لنا نشغل experiment على البيانات؟ وهل Oracle مستقل؟

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Evaluator, Right-holder, Independent domain expert. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

تجربة مقترحة لا تملك بمجرد تسجيلها حق استخدام بيانات الشركة.

- **Trigger (scenario framing):** هل أصلًا مسموح لنا نشغل experiment على البيانات؟ وهل Oracle مستقل؟
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** State narrowly testable research claim and failure costs.
- **2.** Qualify data rights, reuse, retention and provider processing.
- **3.** Separate Ground Truth creation from model outputs.

## 5. Decisions and alternative flows

### Decision gate — `Competent independent oracle and dataset approved for study?`

**YES:**
- Execute controlled AI vs deterministic comparison
- Record errors, uncertainty, cost and human burden

**NO / UNKNOWN:**
- Block study; document eligibility gaps without model claims

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Revisit experiment design after human/rights validation

## 6. Negative paths, timeouts, revocations & unknowns

لا يُنقل أداء Synthetic benchmark لإنتاج فعلي.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** NT-13/14: no self-grading and no train/test contamination.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يوقّع S2 Oracle وS3 حقوق الاختبار؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-AC-15 — Source / policy version impact assessment

**Kind:** Activity · **Layer:** Design governance · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `BA09-06;QF-01;CP-01;CP-04`  
**Editable source:** [`UML-AC-15`](03_diagrams/activity/UML-AC-15.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

لما تتغير سياسة أو مصدر أو قرار، نعرف أي رسومات واعتمادات تتأثر.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: BA reviewer, Architect, Domain owner. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

الوثيقة لها Source ID وإصدار وموضع ربط قبل التحليل.

- **Trigger (scenario framing):** لما تتغير سياسة أو مصدر أو قرار، نعرف أي رسومات واعتمادات تتأثر.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Capture change origin, authority and affected time range.
- **2.** Find referenced requirements, diagrams, tests and ADRs.
- **3.** Classify downstream decision as unchanged or needing review.

## 5. Decisions and alternative flows

### Decision gate — `Impacted authority/scope/rights can be revalidated?`

**YES:**
- Update candidate diagrams and trace map under review

**NO / UNKNOWN:**
- Mark affected models blocked and preserve previous version

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Re-run QA and record reviewer plus change-log outcome

## 6. Negative paths, timeouts, revocations & unknowns

لا نعيد كتابة الـBA الأصلي بصمت؛ نفتح Change Proposal يختبر أثر الاختلاف.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Change source rights -> UML-AC-09 and SQ-03 flagged for re-review.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يوافق Change Proposal ومن يوقّع صلاحية الإصدار؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-UC-01 — RJ-01 goal boundaries

**Kind:** UseCase · **Layer:** Supplier discovery · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `RJ-01;HC-11;V-02`  
**Editable source:** [`UML-UC-01`](03_diagrams/usecase/UML-UC-01.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

المستورد يبحث عن مرشحين؛ المورد قد يستقبل RFQ؛ القرار بشري.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

RJ-01 اختياري ولا يفرض انتقالًا لـRJ-02.

- **Trigger (scenario framing):** المستورد يبحث عن مرشحين؛ المورد قد يستقبل RFQ؛ القرار بشري.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Buyer defines sourcing need.
- **2.** Buyer reviews evidence-labelled options.
- **3.** Supplier may respond to RFQ.
- **4.** Buyer selects commercially only with appropriate authority.
- **5.** Transition to RJ-02 is optional and separately eligible.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

Use Cases هنا أهداف مرشحة وليست وظائف Release مُختارة.

## 6. Negative paths, timeouts, revocations & unknowns

Use Cases هنا أهداف مرشحة وليست وظائف Release مُختارة.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test independent journey and optional handoff.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

مصادر بيانات المورد وحقوقه وproduct choice غير معتمدة.

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-UC-02 — RJ-02 existing trade goals

**Kind:** UseCase · **Layer:** Trade execution · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `RJ-02;HC-01;HC-04`  
**Editable source:** [`UML-UC-02`](03_diagrams/usecase/UML-UC-02.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تجهيز Review/Case/Coordination داخل علاقة تجارية قائمة بغض النظر عن RJ-01.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

كل مؤسسة ترى فقط بياناتها المصرح بها؛ الأطراف الخارجية غير ملزمة بالاشتراك.

- **Trigger (scenario framing):** تجهيز Review/Case/Coordination داخل علاقة تجارية قائمة بغض النظر عن RJ-01.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Operator registers existing context.
- **2.** Reviewer analyzes applicable evidence.
- **3.** Case owner reviews exception.
- **4.** Authorized representative makes decisions.
- **5.** External parties may respond outside platform.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

لا نخلط Role actor مع legal authorizer أو mandatory user.

## 6. Negative paths, timeouts, revocations & unknowns

لا نخلط Role actor مع legal authorizer أو mandatory user.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test RJ-02 standalone and partner refusal.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما المسؤوليات التعاقدية والحقوق لكل Customer؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-ST-01 — Review observation state distinctions

**Kind:** State · **Layer:** Review · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-03;FR-005;QR-012`  
**Editable source:** [`UML-ST-01`](03_diagrams/state/UML-ST-01.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

حالات مراجعة استكشافية بدون إثبات مخالفة.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

العملية تقتصر على claim ومصدر ونسخة ونطاق.

- **Trigger (scenario framing):** حالات مراجعة استكشافية بدون إثبات مخالفة.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Draft scoped review.
- **2.** Assess source and comparison eligibility.
- **3.** Qualified observation OR inconclusive OR no detected conflict.
- **4.** Reassess on material new revision.
- **5.** Preserve history of each assessment.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

No detected conflict ليس شهادة سلامة عامة؛ مراجعة واحدة لا تثبت Breach.

## 6. Negative paths, timeouts, revocations & unknowns

No detected conflict ليس شهادة سلامة عامة؛ مراجعة واحدة لا تثبت Breach.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test missing source and conflicting revisions.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يقرر صلاحية الحكم على التباين؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-005 — Bounded review outcome support**: إذا اختير حل يدعم المراجعات، يحفظ نتيجة محددة النطاق بما فيها عدم الحسم، دون تأكيد مخالفة أو سلامة خارج الأدلة.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **QR-012 — Case semantics integrity**: فتح Case لا يثبت Materiality أو مخالفة.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-ST-02 — External exchange observation status

**Kind:** State · **Layer:** External exchange · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-06;FR-014;FR-015;QF-02`  
**Editable source:** [`UML-ST-02`](03_diagrams/state/UML-ST-02.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

فصل Request vs Sent vs Ack vs Responded vs Unknown بدون استنتاج أثر رسمي.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

مصادر الإرسال/الاستلام تختلف؛ ليس هناك متتبع authoritative عالمي.

- **Trigger (scenario framing):** فصل Request vs Sent vs Ack vs Responded vs Unknown بدون استنتاج أثر رسمي.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Requested.
- **2.** Eligible for dispatch.
- **3.** Submitted to provider.
- **4.** Provider acknowledgment (if documented).
- **5.** Recipient response may arrive separately.
- **6.** Timeout yields effect unknown.
- **7.** Reconciliation uses qualified external evidence.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

No automatic acceptance/retry when effect unknown.

## 6. Negative paths, timeouts, revocations & unknowns

No automatic acceptance/retry when effect unknown.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test duplicate response, timeout, unknown side-effect.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما provider query semantics؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-014 — Evidence-qualified exchange event**: إذا اختير حل تتبع، يميز Prepared/Approved/Sent/Delivery Unknown/Delivered/Responded بحسب الدليل المتاح.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-015 — Externally-channelled response capture**: إذا اختير حل تنسيق، يمكن توثيق رد ورد عبر قناة خارجية بمصدره وحدود التحقق دون فرض حساب للشريك.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-ST-03 — Independent correction, case and business axes

**Kind:** State · **Layer:** Resolution · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-07;FR-021;FR-023;FR-027`  
**Editable source:** [`UML-ST-03`](03_diagrams/state/UML-ST-03.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

ثلاثة أبعاد مستمرة بشكل مستقل: تصحيح، وإغلاق إداري، ونتيجة تجارية.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

ليس State Machine واحدة متوافقة مع جميع الشركات.

- **Trigger (scenario framing):** ثلاثة أبعاد مستمرة بشكل مستقل: تصحيح، وإغلاق إداري، ونتيجة تجارية.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Correction can be submitted / verified / disputed.
- **2.** Case can be open / administratively closed.
- **3.** Business can be unresolved / partially supported / confirmed in scope.
- **4.** Administrative closure does not flip business status.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

لا يحدث Corrected=Resolved=Closed في انتقال واحد.

## 6. Negative paths, timeouts, revocations & unknowns

لا يحدث Corrected=Resolved=Closed في انتقال واحد.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test closed-but-unresolved and partial correction.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما سياسة إعادة فتح الحالة؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-021 — Submitted versus verified correction**: إذا اختير حل رقمي، يميز مستند تصحيح مقدمًا عن تصحيح تم التحقق منه.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-023 — Independent administrative lifecycle**: إذا اختير حل يتتبع القضايا، يمثّل وضع المتابعة الإداري بصورة لا تستبدل الوضع التجاري.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-027 — Outcome measurement distinction**: إذا اختير حل تقارير، يفصل البيانات عن التسوية المؤكدة وعن الإغلاق الإداري غير المحسوم.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# UML-CL-01 — Conceptual domain vocabulary

**Kind:** Class · **Layer:** Conceptual domain · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `BA09-06;HC-01;HC-05`  
**Editable source:** [`UML-CL-01`](03_diagrams/class/UML-CL-01.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

علاقات مفاهيمية بين TradeContext/Evidence/Review/Authority/Source.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

ممنوع استنباط جداول أو Attributes أو Cardinalities.

- **Trigger (scenario framing):** علاقات مفاهيمية بين TradeContext/Evidence/Review/Authority/Source.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Party has a representation claim.
- **2.** TradeContext refers to obligations.
- **3.** Evidence has provenance and revisions.
- **4.** Review refers to evidence in scope.
- **5.** RightsQualification and ActionAuthority remain separate.
- **6.** Case can refer to findings without declaring breach.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

Associations are vocabulary only; do not implement them as schema FKs.

## 6. Negative paths, timeouts, revocations & unknowns

Associations are vocabulary only; do not implement them as schema FKs.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Ensure no physical schema or numeric multiplicities.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يملك data lifecycle الفعلي؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# SYS-FL-01 — Conceptual context and trust boundaries

**Kind:** SystemFlow · **Layer:** System boundary · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-05;HC-11;BA09-06`  
**Editable source:** [`SYS-FL-01`](03_diagrams/systemflow/SYS-FL-01.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

الأطراف/الأنظمة المحتملة وعلاقة Globiq بالمراجع.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

لا يوجد تكامل رسمي مختار

- **Trigger (scenario framing):** الأطراف/الأنظمة المحتملة وعلاقة Globiq بالمراجع.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Flow edges — تسلسل الاتصالات والقرارات في الرسم المعدّل

- **E01** — `Buyer[Customer operator] --> G[Globiq research boundary]`
- **E02** — `Src[Claimed issuer or rights holder] --> In[Untrusted external intake or reference]`
- **E03** — `Ext[External broker, supplier or authority] --> In`
- **E04** — `In --> R{Source scope, current data rights and provenance eligible?}`
- **E05** — `G --> R`
- **E06** — `R -->|No, revoked or unknown| H[Hold access or disclosure; minimal audit]`
- **E07** — `R -->|Scoped and current| E[Permitted source-labelled review]`
- **E08** — `E --> A{Human action and disclosure independently qualified?}`
- **E09** — `A -->|No or unknown| H`
- **E10** — `A -->|Yes| Hum[Refer recommendation to competent human]`
- **E11** — `AI[Optional bounded AI proposal] -.-> E`
- **E12** — `Hum --> S[Record qualified decision; not external legal effect]`

## 5. Branch semantics / negative paths

- **B01** — Branch label `No, revoked or unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B02** — Branch label `Scoped and current`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B03** — Branch label `No or unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B04** — Branch label `Yes`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.

> **مهم:** أسهم الرسم شبكة شروط، وليست خطوات تنفذ كلها وراء بعضها؛ أي `Unknown/No` يؤدي لمسار حجز أو تعطيل مناسب.

## 6. Negative paths, timeouts, revocations & unknowns

External authorities keep their own legal decisions.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test boundary no statutory status inference.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

أي طرف يجب أن يكون account user؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

External statements now enter as untrusted references through explicit source and rights qualification; advisory AI has no authority. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.


---

# SYS-FL-02 — Action versus disclosure independence

**Kind:** SystemFlow · **Layer:** Governance · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-04;HC-05;QR-004`  
**Editable source:** [`SYS-FL-02`](03_diagrams/systemflow/SYS-FL-02.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

شرطان مستقلان لأي فعل يصدر عنه data disclosure.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

وجود فعل مخوّل لا يُنشئ حق مشاركة

- **Trigger (scenario framing):** شرطان مستقلان لأي فعل يصدر عنه data disclosure.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Proposed action received.
- **2.** Business action authorization checked.
- **3.** Disclosure entitlement checked independently.
- **4.** Either unknown blocks the proposed effect.
- **5.** Qualified action proceeds only to next gated review.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

No external transmission if any gate unknown.

## 6. Negative paths, timeouts, revocations & unknowns

No external transmission if any gate unknown.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** QR-004;QR-024 deny derived data leak.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

Who issues each right?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **QR-004 — Rights-protected evidence use**: لا يكشف أو يستخدم أدلة خارج الحقوق؛ وعدم الوصول لا يُساوى بعدم وجود الدليل.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# SYS-FL-03 — SP-A/B/C/D alternative comparison

**Kind:** SystemFlow · **Layer:** Options · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `SP-A;SP-B;SP-C;SP-D`  
**Editable source:** [`SYS-FL-03`](03_diagrams/systemflow/SYS-FL-03.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

إبقاء البدائل الأربعة متاحة للمقارنة.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

No selected product/MVP

- **Trigger (scenario framing):** إبقاء البدائل الأربعة متاحة للمقارنة.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Start from validated user problem.
- **2.** Consider SP-A training/templates.
- **3.** Consider SP-B focused review.
- **4.** Consider SP-C coordinated case.
- **5.** Consider SP-D incumbent/managed.
- **6.** Compare evidence, cost and adoption friction.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

Decision not selected without customer data.

## 6. Negative paths, timeouts, revocations & unknowns

Decision not selected without customer data.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** FT alternative evaluation with real operations.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

Who chooses rollout scope?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# SYS-FL-04 — Independent RJ-01 and RJ-02

**Kind:** SystemFlow · **Layer:** Journeys · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `RJ-01;RJ-02`  
**Editable source:** [`SYS-FL-04`](03_diagrams/systemflow/SYS-FL-04.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

Journey discovery لا يُشترط قبل تنفيذ صفقة قائمة.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

Commercial agreement can exist externally

- **Trigger (scenario framing):** Journey discovery لا يُشترط قبل تنفيذ صفقة قائمة.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Flow edges — تسلسل الاتصالات والقرارات في الرسم المعدّل

- **E01** — `RJ1[RJ-01 Independent supplier discovery] --> Q[Find, RFQ, compare in scoped context]`
- **E02** — `Q --> H{Human commercial decision exists?}`
- **E03** — `H -->|No / unknown| End[No execution context presumed]`
- **E04** — `H -->|Yes| Rights{Separate handoff consent, source rights and authority?}`
- **E05** — `Rights -->|No or unknown| End`
- **E06** — `Rights -.->|Qualified optional handoff| RJ2[RJ-02 Existing trade coordination]`
- **E07** — `Existing[Existing trade relationship outside Globiq] --> RJ2`
- **E08** — `RJ2 --> Review[Stage-specific evidence and human-led review]`

## 5. Branch semantics / negative paths

- **B01** — Branch label `No / unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B02** — Branch label `Yes`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B03** — Branch label `No or unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B04** — Branch label `Qualified optional handoff`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.

> **مهم:** أسهم الرسم شبكة شروط، وليست خطوات تنفذ كلها وراء بعضها؛ أي `Unknown/No` يؤدي لمسار حجز أو تعطيل مناسب.

## 6. Negative paths, timeouts, revocations & unknowns

No automatic trade completion after quote selection.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** RJ-02 without RJ-01 succeeds.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

Commercial authority for handoff?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Independent RJ-02 access is kept, and optional RJ-01 handoff now includes rights and authority checks. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.


---

# SYS-FL-05 — Data rights and source lineage

**Kind:** DataFlow · **Layer:** Data and lineage · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-10;IR-001;DS-01;G06-02`  
**Editable source:** [`SYS-FL-05`](03_diagrams/dataflow/SYS-FL-05.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

إسناد الأدلة ومشتقاتها لحقوق المصدر.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

Only qualified data sources can be processed

- **Trigger (scenario framing):** إسناد الأدلة ومشتقاتها لحقوق المصدر.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Flow edges — تسلسل الاتصالات والقرارات في الرسم المعدّل

- **E01** — `S[Claimed document reference or version] --> P[Untrusted metadata: issuer, uploader, origin]`
- **E02** — `P --> R{Current read and derive rights for this purpose?}`
- **E03** — `R -->|Denied / revoked / unknown| H[Hold processing; explain limitation]`
- **E04** — `R -->|Yes, scoped| D[Minimal authorized derivation]`
- **E05** — `D --> L[Link source IDs, versions, field spans and data origins]`
- **E06** — `L --> O{Independent recipient, purpose and derivative disclosure rights?}`
- **E07** — `O -->|Denied / unknown| H`
- **E08** — `O -->|Scoped yes| X[Disclose only permitted derived fields]`

## 5. Branch semantics / negative paths

- **B01** — Branch label `Denied / revoked / unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B02** — Branch label `Yes, scoped`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B03** — Branch label `Denied / unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B04** — Branch label `Scoped yes`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.

> **مهم:** أسهم الرسم شبكة شروط، وليست خطوات تنفذ كلها وراء بعضها؛ أي `Unknown/No` يؤدي لمسار حجز أو تعطيل مناسب.

## 6. Negative paths, timeouts, revocations & unknowns

Rights unknown blocks the specific operation, not necessarily existence of record.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** QR-024 cross-source derivative restriction.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

Derivative rights across documents?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Explicit deny and unknown paths protect source data and its AI-derived artifacts. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.


---

# SYS-FL-06 — AI versus deterministic research boundary

**Kind:** AIFlow · **Layer:** AI & evaluation · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-10;G06-03;G06-04;NT-13`  
**Editable source:** [`SYS-FL-06`](03_diagrams/aiflow/SYS-FL-06.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

المقارنة بين AI وغير AI بGround Truth مستقل.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

Rights + qualified dataset + competent oracle not assumed

- **Trigger (scenario framing):** المقارنة بين AI وغير AI بGround Truth مستقل.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Flow edges — تسلسل الاتصالات والقرارات في الرسم المعدّل

- **E01** — `Claim[Research question, not approved AI capability] --> Rights{Test, dataset, reuse and provider rights qualified?}`
- **E02** — `Rights -->|No or unknown| Stop[No legitimate comparative test]`
- **E03** — `Rights -->|Yes| Oracle{Independent qualified ground truth and evaluator?}`
- **E04** — `Oracle -->|No / unknown| Stop`
- **E05** — `Oracle -->|Yes| Inputs[Versioned lawful test set]`
- **E06** — `Inputs --> Rule[Deterministic/manual baseline]`
- **E07** — `Inputs --> AI[Optional AI candidate in permitted environment]`
- **E08** — `GT[Independent sealed reference judgments] --> Eval[Controlled comparison of errors, effort and uncertainty]`
- **E09** — `Rule --> Eval`
- **E10** — `AI --> Eval`
- **E11** — `Oracle -.-> GT`
- **E12** — `Eval --> Report[Source-limited result with limitations]`
- **E13** — `Report --> Gate[Separate scope and build authorization remains blocked]`

## 5. Branch semantics / negative paths

- **B01** — Branch label `No or unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B02** — Branch label `Yes`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B03** — Branch label `No / unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.

> **مهم:** أسهم الرسم شبكة شروط، وليست خطوات تنفذ كلها وراء بعضها؛ أي `Unknown/No` يؤدي لمسار حجز أو تعطيل مناسب.

## 6. Negative paths, timeouts, revocations & unknowns

No self-scoring model, no agent execute permission.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** NT-13/14 and experiment eligibility.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

Which AO opportunities are worth AI?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Independent oracle and test rights are preconditions before any AI or deterministic benchmark. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.


---

# SYS-FL-07 — Multi-axis status truth map

**Kind:** SystemFlow · **Layer:** Status integrity · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-06;HC-07;QR-019`  
**Editable source:** [`SYS-FL-07`](03_diagrams/systemflow/SYS-FL-07.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

Status نقل الرسالة والقرار والتسوية ليس علامة واحدة.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

Multiple distinct source-of-truth claims

- **Trigger (scenario framing):** Status نقل الرسالة والقرار والتسوية ليس علامة واحدة.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Record review observation status.
- **2.** Track case admin status independently.
- **3.** Track external transport status separately.
- **4.** Keep commercial outcome contested/partial if applicable.
- **5.** Present multi-axis status and latest source time.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

No globally green badge from provider send or case close.

## 6. Negative paths, timeouts, revocations & unknowns

No globally green badge from provider send or case close.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** QR-019: closed-but-unresolved and effect unknown.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

What qualifies confirmed external effect?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **QR-019 — Business resolution truth**: المستند المصحح غير المتحقق أو المهمة المكتملة لا يساوي تسوية.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# SYS-FL-08 — Diagram / ADR promotion gates

**Kind:** SystemFlow · **Layer:** Architecture governance · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `BA09-06;TB-01;TB-04`  
**Editable source:** [`SYS-FL-08`](03_diagrams/systemflow/SYS-FL-08.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

كيف ينتقل الرسم من hypothesis إلى مراجعة وليس Build تلقائي.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

BA-09 conditional baseline

- **Trigger (scenario framing):** كيف ينتقل الرسم من hypothesis إلى مراجعة وليس Build تلقائي.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Start from source ID and evidence ceiling.
- **2.** Draw candidate with scoped alternatives.
- **3.** Review rights, owner, oracle and quality risks.
- **4.** Link ADR/validation evidence and reviewer.
- **5.** Only explicit later approval can commit design.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

No automatic promotion from ready diagram to implementation.

## 6. Negative paths, timeouts, revocations & unknowns

No automatic promotion from ready diagram to implementation.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Gate test open scope and QF debt.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

Who has architecture and business sign-off?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


---

# SYS-FL-09 — External unknown and recovery

**Kind:** SystemFlow · **Layer:** External failures · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-06;UP-018;QF-03`  
**Editable source:** [`SYS-FL-09`](03_diagrams/systemflow/SYS-FL-09.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

إدارة فقدان response بعد إرسال محتمل.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

No specific provider protocol selected

- **Trigger (scenario framing):** إدارة فقدان response بعد إرسال محتمل.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Flow edges — تسلسل الاتصالات والقرارات في الرسم المعدّل

- **E01** — `Req[Proposed external effect] --> Q{Current action authority and disclosure rights?}`
- **E02** — `Q -->|No / unknown| Hold[Hold without external effect]`
- **E03** — `Q -->|Yes| Send[Candidate dispatch with correlation and idempotency token]`
- **E04** — `Send --> Result{Qualified definitive external evidence?}`
- **E05** — `Result -->|Yes, scoped| Obs[Record attributed observed transport/effect status]`
- **E06** — `Result -->|Timeout / unknown| Unk[EFFECT_UNKNOWN: no blind retry]`
- **E07** — `Unk --> Safe{Safe status inquiry or qualified human reconciliation possible?}`
- **E08** — `Safe -->|No| Pending[Remain UNKNOWN; human follow-up]`
- **E09** — `Safe -->|Yes| Query[Reconcile without unauthorized resubmission]`
- **E10** — `Query --> Proof{Independent definitive evidence obtained?}`
- **E11** — `Proof -->|Yes| Obs`
- **E12** — `Proof -->|No / unknown| Pending`
- **E13** — `Obs --> End[No automatic delivery, official clearance or deal acceptance]`

## 5. Branch semantics / negative paths

- **B01** — Branch label `No / unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B02** — Branch label `Yes`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B03** — Branch label `Yes, scoped`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B04** — Branch label `Timeout / unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B05** — Branch label `No`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.

> **مهم:** أسهم الرسم شبكة شروط، وليست خطوات تنفذ كلها وراء بعضها؛ أي `Unknown/No` يؤدي لمسار حجز أو تعطيل مناسب.

## 6. Negative paths, timeouts, revocations & unknowns

Blind retry can duplicate a commercial effect.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** UP-018 timeout/duplicate no side effect assertion.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

External idempotency supported?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Availability of a reconciliation mechanism does not prove successful external effect. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.
