# UML-SQ-04 — Optional AI extraction with uncertainty

**Kind:** Sequence · **Layer:** AI & documents · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-02;AO-01;NT-07;G06-04`  
**Editable source:** [`UML-SQ-04`](../../03_diagrams/sequence/UML-SQ-04.puml)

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
