# UML-AC-13 — Offer cost known/estimated/missing

**Kind:** Activity · **Layer:** RJ-01 costs · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `RJ-01;V-02`  
**Editable source:** [`UML-AC-13`](../../03_diagrams/activity/UML-AC-13.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

مقارنة عروض بشروط Incoterms ووحدات مختلفة دون إيهام إن التكلفة النهائية مؤكدة.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Buyer, Supplier, Rate source. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

السعر موثّق بعملة، مدة صلاحية، مصدر وحدات، نطاق، ودلالة الشحن.

- **Trigger (scenario framing):** مقارنة عروض بشروط Incoterms ووحدات مختلفة دون إيهام إن التكلفة النهائية مؤكدة.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Identify offer references, buyer purpose and source rights`
- **A02** — `Read allowed commercial terms and stated quote validity`
- **A03** — `List product, freight, insurance, duties and exclusions`
- **A04** — `Calculate qualified total using deterministic arithmetic`
- **A05** — `Present partial/estimated figures with missing inputs`
- **A06** — `Hold restricted quotes and avoid invented estimates`
- **A07** — `Competent buyer decides; no automatic contracting`

## 5. Decisions and alternate branches

- **D01** — `if (Quote and price-use rights valid for comparison?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (All prices, rates, units and scope independently comparable?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

مصدر freight/vessel availability لا يكون LLM بلا تكامل موثوق.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test CIF vs FOB comparison; no fabricated tariff or live quote.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما مصدر exchange rates والتعريفات وتاريخ صلاحيتها؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Protected commercial quote contents now have an explicit usage-right gate before computation. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.
