# UML-SQ-14 — Revocation between queue and effect

**Kind:** Sequence · **Layer:** Security / authority · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-04;HC-05;QR-015;UP-021`  
**Editable source:** [`UML-SQ-14`](../../03_diagrams/sequence/UML-SQ-14.puml)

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
