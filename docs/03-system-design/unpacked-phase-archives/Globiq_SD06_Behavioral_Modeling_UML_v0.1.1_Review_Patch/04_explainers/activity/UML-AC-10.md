# UML-AC-10 — Pending deadline and escalation qualification

**Kind:** Activity · **Layer:** Operations policy · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `FR-016;HC-06;UP-018`  
**Editable source:** [`UML-AC-10`](../../03_diagrams/activity/UML-AC-10.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

كيفية التعامل مع مرور الوقت دون رد مع احتفاظ حالة الإخطار بمعناها.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Task owner, Supervisor, Recipient. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

الموعد ونوع الحدث والـSLA (إن وجد) مرجع مؤهل وليست أرقامًا مخترعة.

- **Trigger (scenario framing):** كيفية التعامل مع مرور الوقت دون رد مع احتفاظ حالة الإخطار بمعناها.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Identify candidate task and minimal non-sensitive scope`
- **A02** — `Read permitted task status, due-date source and time zone`
- **A03** — `Distinguish attempted, delivered, responded and unresolved`
- **A04** — `Prepare escalation proposal for qualified human`
- **A05** — `Keep state pending; request manual policy clarification`
- **A06** — `Hold data access; return no protected task details`
- **A07** — `Reassess after qualified source update; no auto breach`

## 5. Decisions and alternate branches

- **D01** — `if (Operator authorized to view status and deadline evidence?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (Competent policy authorizes scoped escalation now?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

عدم الرد ليس إثبات رفض ولا قبول؛ ولا نعتبر provider ack دليل recipient read.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Timeout with provider unknown status does not mark delivered.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من صاحب escalation threshold؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-016 — Qualified waiting and escalation**: إذا اختير حل متابعة، يظهر الانتظار والتصعيد وفق سياسة منطبقة ولا يفترض مهلة عالمية أو أثرًا للصمت.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Task details are no longer presumed readable before current authorization has been demonstrated. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.
