# UML-SQ-05 — Review observation to candidate case

**Kind:** Sequence · **Layer:** Review & cases · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-03;FR-006;FR-009;AC-011`  
**Editable source:** [`UML-SQ-05`](../../03_diagrams/sequence/UML-SQ-05.puml)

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
