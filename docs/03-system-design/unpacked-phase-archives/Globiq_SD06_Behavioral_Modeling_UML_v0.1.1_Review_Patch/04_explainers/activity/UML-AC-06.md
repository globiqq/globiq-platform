# UML-AC-06 — Direct comparison versus reconciliation

**Kind:** Activity · **Layer:** Evidence qualification · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `FR-002;HC-02;AC-003`  
**Editable source:** [`UML-AC-06`](../../03_diagrams/activity/UML-AC-06.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تقرير أهلية مقارنة invoice/packing/PO قبل اكتشاف فرق كاذب.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Reviewer, Evidence owner. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

حق الوصول وأهلية الوحدة والدفعة/النسخة مثبتان.

- **Trigger (scenario framing):** تقرير أهلية مقارنة invoice/packing/PO قبل اكتشاف فرق كاذب.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Identify candidate fields, source versions and stated uses`
- **A02** — `Compare lot, context, date, revision and underlying units`
- **A03** — `Normalize while retaining raw source values`
- **A04** — `Produce bounded difference observation`
- **A05** — `Mark reconciliation or competent human review needed`
- **A06** — `Hold protected data processing and comparison`
- **A07** — `No textual mismatch automatically becomes commercial breach`

## 5. Decisions and alternate branches

- **D01** — `if (Required reading and comparison rights exist?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (Direct comparison basis established?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

الفرق النصي بين Gross/Net أو partial shipment ليس بالضرورة خطأ.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test gross/net and partial shipment; no false discrepancy asserted.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يحدد tolerance لكل اتفاق؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-002 — Comparability qualification support**: إذا اختير حل مراجعة رقمي، يميز المقارنة المباشرة عن المصالحة المعتبرة ويُظهر أساسها وحدودها.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

The review option now stops when protected source rights are not available, rather than continuing comparisons. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.
