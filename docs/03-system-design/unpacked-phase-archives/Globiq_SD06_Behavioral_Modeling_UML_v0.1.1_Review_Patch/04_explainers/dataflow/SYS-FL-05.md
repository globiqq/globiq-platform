# SYS-FL-05 — Data rights and source lineage

**Kind:** DataFlow · **Layer:** Data and lineage · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-10;IR-001;DS-01;G06-02`  
**Editable source:** [`SYS-FL-05`](../../03_diagrams/dataflow/SYS-FL-05.mmd)

## 1. الرسم بيجاوب على سؤال إيه؟

إسناد الأدلة ومشتقاتها لحقوق المصدر.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

Only qualified data sources can be processed

- **Trigger (scenario framing):** إسناد الأدلة ومشتقاتها لحقوق المصدر.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Flow edges — تسلسل الاتصالات والقرارات في الرسم المعدّل

- **E01** — `S[Claimed document reference or version] --> P[Untrusted metadata: issuer, uploader, origin]`
- **E02** — `P --> R{Current read and derive rights for this purpose?}`
- **E03** — `R -->|Denied / revoked / unknown| H[Hold processing; explain limitation]`
- **E04** — `R -->|Yes, scoped| D[Minimal authorized derivation]`
- **E05** — `D --> L[Link source IDs, versions, field spans and data origins]`
- **E06** — `L --> O{Independent recipient, purpose and derivative disclosure rights?}`
- **E07** — `O -->|Denied / unknown| H`
- **E08** — `O -->|Scoped yes| X[Disclose only permitted derived fields]`

## 5. Branch semantics / negative paths

- **B01** — Branch label `Denied / revoked / unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B02** — Branch label `Yes, scoped`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B03** — Branch label `Denied / unknown`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.
- **B04** — Branch label `Scoped yes`؛ يُفسَّر ضمن العقدة السابقة كما تظهر في الرسم، ولا يتحول إلى تصريح تلقائي.

> **مهم:** أسهم الرسم شبكة شروط، وليست خطوات تنفذ كلها وراء بعضها؛ أي `Unknown/No` يؤدي لمسار حجز أو تعطيل مناسب.

## 6. Negative paths, timeouts, revocations & unknowns

Rights unknown blocks the specific operation, not necessarily existence of record.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** QR-024 cross-source derivative restriction.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

Derivative rights across documents?

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Explicit deny and unknown paths protect source data and its AI-derived artifacts. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.
