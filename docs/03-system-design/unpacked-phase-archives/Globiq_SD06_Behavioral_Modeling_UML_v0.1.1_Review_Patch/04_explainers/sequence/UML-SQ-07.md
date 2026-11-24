# UML-SQ-07 — Notification send and transport evidence

**Kind:** Sequence · **Layer:** External exchange · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-06;FR-014;QF-02`  
**Editable source:** [`UML-SQ-07`](../../03_diagrams/sequence/UML-SQ-07.puml)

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
