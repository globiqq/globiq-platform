# UML-SQ-03 — Scoped evidence read with rights check

**Kind:** Sequence · **Layer:** Data rights · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-05;QR-004;UP-006`  
**Editable source:** [`UML-SQ-03`](../../03_diagrams/sequence/UML-SQ-03.puml)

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
