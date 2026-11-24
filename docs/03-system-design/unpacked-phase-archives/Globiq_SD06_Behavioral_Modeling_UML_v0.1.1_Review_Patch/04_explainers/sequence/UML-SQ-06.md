# UML-SQ-06 — Time-scoped delegated action confirmation

**Kind:** Sequence · **Layer:** Authority · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-04;FR-011;FR-012;QR-015`  
**Editable source:** [`UML-SQ-06`](../../03_diagrams/sequence/UML-SQ-06.puml)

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
