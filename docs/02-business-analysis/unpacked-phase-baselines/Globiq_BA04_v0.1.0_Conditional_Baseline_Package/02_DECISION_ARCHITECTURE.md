# BA-04.2 — Decision Architecture and Boundaries

## 1. Intent, reference and scope

BA-04-D01 selects **RP-01 Decision-chain First**. Decision decomposition aims to discover the rules and evidence needed for a truthful authorized decision; it does not prescribe workflow sequence, backend services or engine deployment. RP-01 derives from BA-03's hypothetical document discrepancy walkthrough, not an observed importing company's process. Business Policy & Authority Governance remains cross-cutting.

## 2. Decision inventory

| ID | Decision | Named question / core input | Candidate output / forbidden inference |
| --- | --- | --- | --- |
| DC-01 | Contextual Comparability | هل يمكن مقارنة الادعاءين مباشرة، أو المصالحة بينهما على أساس معتبر؟ | Direct eligible \| Qualified reconciliation eligible \| Not directly comparable \| Undetermined; NOT: لا يؤكد إخلال المورد أو أثره |
| DC-02 | Evidence Sufficiency & Provenance | ما الذي تثبته الأدلة للادعاء أو القرار المحدد؟ | Sufficient for named decision \| Limited support \| Insufficient \| Undetermined/conflicted; NOT: لا يثبت الحق في الإفصاح أو قبول تعديل |
| DC-03 | Context-sensitive Materiality | ما الأثر الفعلي أو المحتمل وأهميته وفق التزام وقاعدة مختصة؟ | Actual supported / Potential credible / Unknown; Material / Not-material-within-scope / Requires review; NOT: لا يقرر المسؤولية القانونية أو Threshold عالمي |
| DC-04 | Qualified Case Promotion | هل تتطلب الإشارة متابعة مسؤولة خارج Bounded Review؟ | Complete bounded review \| Create or link qualified case \| Competent review; NOT: فتح Case لا يثبت مخالفة أو Materiality |
| DC-05 | Authorized Next Action | ما الإجراء المناسب ومن المخول باختياره وتنفيذه الآن؟ | Routine authorized \| Needs specific approval \| Hold / Reassign \| Prohibited \| Unknown; NOT: اقتراح/موافقة الإجراء لا يعني التنفيذ أو التسوية |
| DC-06 | Scoped Disclosure | هل تجوز مشاركة هذا المحتوى لهذا المستفيد ولهذا الغرض؟ | Permitted within scope \| Needs approval \| Hold for rights \| Prohibited \| Revise scope; NOT: الرفع أو الموافقة التجارية لا يمنحان حق المشاركة |
| DC-07 | External Response & Decision Effect | ماذا يثبت الرد، وهل يترتب عليه أثر معتبر على الالتزام؟ | Claim received \| Effect supported in scope \| Awaiting \| Disputed \| Unverified; NOT: رد المورد لا يعد قبول المستورد؛ الصمت لا يعني قبولًا عامًا |
| DC-08 | Resolution, Disposition & Closure | ما وضع المشكلة التجاري؟ وهل يجوز الإغلاق الإداري مستقلا عنه؟ | No issue in scope \| Corrected confirmed \| Authorized acceptance \| Awaiting \| Disputed \| Partial; independent admin lifecycle; NOT: إغلاق المهمة/الإدارة ليس تسوية؛ نزاع الطرف الآخر محفوظ |


## 3. Dependencies and business effect separation

- DC-01 comparability may need DC-02 verification to assess version/applied allocation; iteration and reconsideration are permitted.
- DC-02 named-decision sufficiency is neither evidence ownership nor disclosure consent/entitlement; its outputs can support multiple limited conclusions, each explicitly scoped.
- DC-03 impact characterization (actual vs credible potential vs unknown) and authorized materiality are **not** one AI confidence value.
- DC-04 case coordination need can exist without confirmed materiality; no universal auto-promotion threshold follows.
- DC-05 may recommend or authorize an action under proper domain grant; DC-06 independently decides disclosure where relevant. Either may block affected external execution.
- DC-07 classifies response source/claim/external effect; a regulator's competent decision may have effect when proven, but supplier assertion is not necessarily importer assent.
- DC-08 tracks **business disposition separately from administrative lifecycle** and, where material, maintains independent organization positions.

## 4. Decision model contract

| Field | Purpose |
| --- | --- |
| Decision ID + Question | Business meaning; no system action implied |
| Decision Input / provenance | Required facts and source/temporal context |
| Policy source + applicability | Contract, stage, country, version as relevant; unknown remains open |
| Competent owner / delegated reviewer | Actual grant and decision-domain authority; unverified until elicited |
| Outcomes + unknown/conflict | Result vocabulary, bounded effect, no universal precedence |
| Forbidden inference + tests | Negative test cases prevent overly broad conclusions |
| Evidence / audit / change record | Time-of-decision evidence and later reassessment |
| Field validation + gate | What constitutes competence to approve/use the rule |


## 5. Architecture cautions

The decision flow diagram in `diagrams/01_DECISION_CHAIN` is conceptual. The architecture may later allocate checks across people/systems differently, subject to BA-05/06, security and owner decisions. No single global approver or AI is assigned the authority that BA-02 reserves for applicable organizations and competent domains. Cross-firm evidence access must be rights-constrained before consumption wherever applicable, regardless of diagram ordering.
