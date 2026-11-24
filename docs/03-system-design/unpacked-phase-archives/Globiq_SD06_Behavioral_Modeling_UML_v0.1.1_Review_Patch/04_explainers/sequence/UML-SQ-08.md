# UML-SQ-08 — External response as attributed claim

**Kind:** Sequence · **Layer:** External exchange · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25 · **Patch:** v0.1.1 — pre-gate behavior alignment

**Source anchors (inherited from SD-00):** `HC-06;FR-015;QF-03`  
**Editable source:** [`UML-SQ-08`](../../03_diagrams/sequence/UML-SQ-08.puml)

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
