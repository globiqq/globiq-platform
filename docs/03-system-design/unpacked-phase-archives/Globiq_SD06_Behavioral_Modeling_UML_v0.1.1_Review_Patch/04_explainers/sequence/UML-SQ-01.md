# UML-SQ-01 — Register existing trade context (RJ-02)

**Kind:** Sequence · **Layer:** Trade execution · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-01;FR-001;RJ-02`  
**Editable source:** [`UML-SQ-01`](../../03_diagrams/sequence/UML-SQ-01.puml)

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
