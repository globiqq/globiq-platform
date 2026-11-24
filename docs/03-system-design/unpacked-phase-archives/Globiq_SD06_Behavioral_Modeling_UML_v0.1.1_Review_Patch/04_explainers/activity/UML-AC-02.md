# UML-AC-02 — SP-B bounded review option gates

**Kind:** Activity · **Layer:** Alternative SP-B · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `SP-B;HC-03;V-03`  
**Editable source:** [`UML-AC-02`](../../03_diagrams/activity/UML-AC-02.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

قرار تشغيل أداة فحص محدودة النطاق بدل Workflow شامل.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Reviewer, Source owner, Policy owner. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

SP-B بديل بحثي مفتوح وحقوق البيانات غير محسومة.

- **Trigger (scenario framing):** قرار تشغيل أداة فحص محدودة النطاق بدل Workflow شامل.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Define bounded review claim and comparison basis`
- **A02** — `Identify source revision, purpose and rights holder`
- **A03** — `Apply deterministic comparison to authorized fields`
- **A04** — `Present scoped result with known limits`
- **A05** — `Return inconclusive, do not issue Passed`
- **A06** — `Hold review; offer rights-safe/manual alternative if permitted`
- **A07** — `Record effort and false-alert measurement as untested research`

## 5. Decisions and alternate branches

- **D01** — `if (Current evidence read / processing rights independently qualified?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (Enough source-qualified evidence to issue bounded finding?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

حتى Passed تعني عدم ظهور تعارض داخل نطاق التحقق، مش قبول جمركي.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Negative: missing evidence cannot become Passed.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من المسؤول عن interpretation عند اختلاف اللوائح؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Sensitive comparison now gated explicitly on source data rights; missing rights cannot fall through to actual checks. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.
