# UML-SQ-15 — Inspection report attribution & scope

**Kind:** Sequence · **Layer:** Physical evidence · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `RJ-02;V-04;HC-02`  
**Editable source:** [`UML-SQ-15`](../../03_diagrams/sequence/UML-SQ-15.puml)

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
