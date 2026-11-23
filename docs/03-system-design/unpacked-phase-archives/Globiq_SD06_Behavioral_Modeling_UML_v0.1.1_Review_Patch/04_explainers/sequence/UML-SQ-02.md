# UML-SQ-02 — Register document revision and supersession

**Kind:** Sequence · **Layer:** Evidence & lineage · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-01;HC-02;FR-003;QR-006`  
**Editable source:** [`UML-SQ-02`](../../03_diagrams/sequence/UML-SQ-02.puml)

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
