# BA-05.6 — SL-03 — External Response, Business Outcomes & Traceability

> **Control statement:** Founder-approved conditional ANALYTICAL baseline. All STQ/FR/QR, AC/UP and owner fields are candidates. No customer source/policy grant or field AS-IS validated, and no TO-BE, MVP, architecture, product backlog, technology, numerical targets or consequential automation approved. G-03 remains OPEN.

## 1. Scope and boundaries
- **Process contract:** RP01-A10..A13; SL-03 evaluates claim, competent decision-effect and business outcome independently.
- **Candidate need sources:** BN-02;BN-04;BN-05;BN-06;BN-07. **Decisions:** DC-07;DC-08.
- **Hard limitation:** Supplier claim not importer acceptance; Business Disposition separate from Administrative Lifecycle; administrative close never confirmed settlement.
- **If no selected digital solution:** assess appropriate human/procedural or incumbent method; do not retrofit a mandatory system.

## 2. Stakeholder Need Candidates (solution-neutral)
| ID | Need statement | Proposed competent role | Need links |
| --- | --- | --- | --- |
| STQ-019 | يحتاج المراجع إلى فهم ما يثبته رد الطرف الآخر وما يظل مجرد ادعاء. | Qualified reviewer | BN-02;BN-06 |
| STQ-020 | يحتاج صاحب القرار تحديد أثر الرد أو التعديل أو القرار الخارجي عند ثبوت اختصاصه وانطباقه. | Commercial/contract authority | BN-04;BN-06 |
| STQ-021 | يحتاج مسؤول الحالة معرفة هل وصل تصحيح فقط أم ثبتت صحته ومعالجة أثره. | Case/process owner | BN-05;BN-06 |
| STQ-022 | يحتاج صاحب الاختصاص تقييم نتيجة تسوية محددة النطاق تدعمها أدلة وقرارات مناسبة. | Competent business authority | BN-06 |
| STQ-023 | يحتاج الفريق الحفاظ على الفصل بين وضع المشكلة التجاري ووضع المتابعة الإداري. | Case/process owner | BN-06 |
| STQ-024 | يحتاج أصحاب المصلحة حفظ مواقف المؤسسات المختلفة مع نسبة كل موقف إلى صاحبه. | Authorized org stakeholders | BN-06;BN-08 |
| STQ-025 | يحتاج مسؤول الحالة معرفة المسائل غير المحسومة والمسؤولية المتبقية بعد حل جزئي أو إغلاق إداري مخوّل. | Case/commercial owner | BN-05;BN-06 |
| STQ-026 | يحتاج المراجع إعادة تقييم نتيجة تجارية عند ظهور دليل مؤثر دون محو الأساس التاريخي. | Qualified reviewer / case owner | BN-02;BN-06 |
| STQ-027 | يحتاج مدير العمليات لتقارير تميز بوضوح القضايا المحلولة والمعلقة والمتنازع عليها والمغلقة إداريًا. | Operations / measurement owner | BN-06;BN-07 |
| STQ-028 | يحتاج المشتري أو صاحب القرار معرفة إن كان التغيير يحسن النتيجة والجهد الصافي مقارنةً بالبدائل. | Product / economic buyer | BN-07 |

## 3. Conditional Functional Behaviors
| ID | Candidate behavior | Decision/process links |
| --- | --- | --- |
| FR-019 | إذا اختير حل رقمي، يميز وجود الرد ومصدره وحدود التحقق من تفسير أثره التجاري. | DC-07 |
| FR-020 | إذا اختير حل رقمي، يدعم توثيق قرار مختص ونطاق أثره وأساسه دون إنشاء سلطة قبول جديدة. | DC-07;BA-02-D04 |
| FR-021 | إذا اختير حل رقمي، يميز مستند تصحيح مقدمًا عن تصحيح تم التحقق منه. | DC-08 |
| FR-022 | إذا اختير حل يدعم النتائج، يحفظ وضع المشكلة التجاري وأدلة التسوية وسلطة القرار في النطاق المعني. | DC-08;BA-01-D05 |
| FR-023 | إذا اختير حل يتتبع القضايا، يمثّل وضع المتابعة الإداري بصورة لا تستبدل الوضع التجاري. | DC-08;BA-04-D06 |
| FR-024 | إذا اختير حل متعدد الأطراف، يحفظ المواقف المستقلة ويبيّن مصدر كل موقف وفق الحقوق. | DC-07;DC-08;BA-02-D01 |
| FR-025 | إذا اختير حل لإدارة المتابعة، يبيّن المسائل والمسؤوليات المتبقية بعد الحل الجزئي أو الإغلاق الإداري المناسب. | DC-08 |
| FR-026 | إذا اختير حل رقمي، يتيح إعادة تقييم النتيجة مع الاحتفاظ بسياق إصدار القرار السابق. | RP01-A13;DC-08 |
| FR-027 | إذا اختير حل تقارير، يفصل البيانات عن التسوية المؤكدة وعن الإغلاق الإداري غير المحسوم. | BC-06;BC-09;K-03 |
| FR-028 | إذا اختيرت وسيلة جمع مناسبة، توفر بيانات ضرورية لتجربة القيمة دون فرض Event Capture شامل. | K-01;K-08;K-09;V-05 |

## 4. Candidate Quality Requirements and safeguards
| ID | Concern | Candidate correctness expectation |
| --- | --- | --- |
| QR-017 | Claim attribution | لا يتحول ادعاء طرف إلى قرار أو موقف مُعتمد لدى طرف آخر. |
| QR-018 | External effect correctness | لا يُنسب أثر ملزم إلى رد خارج نطاق السلطة أو القاعدة أو الدليل. |
| QR-019 | Business resolution truth | المستند المصحح غير المتحقق أو المهمة المكتملة لا يساوي تسوية. |
| QR-020 | Closure independence | الإغلاق الإداري لا يُغيّر Business Disposition تلقائيًا. |
| QR-021 | Partial scope correctness | الحل الجزئي لا يُعمم إلى كل الالتزامات. |
| QR-022 | History at decision-time | يحفظ ما كان معلومًا وقت القرار رغم التقييمات اللاحقة. |
| QR-023 | Metric cohort integrity | لا تدخل Administrative Closures غير المحسومة في Confirmed Resolutions. |
| QR-024 | Rights-aware outcome reporting | التقارير والملخصات لا تتجاوز حقوق الوصول والإفصاح. |

## 5. Acceptance / validation scenario contracts
### AC-022 — Supplier claims approval
**Track:** Track A — Behavior/Safety · **Given:** المورد يدعي قبول تعديل دون دليله · **When:** يُراجع الرد  
**Then (candidate):** Claimed approval فقط، وليس Importer Acceptance.  
**Proposed oracle:** Commercial owner (not approved); **Requirement links:** FR-019;FR-020;QR-017. **Execution:** NOT EXECUTED.

### AC-023 — Submitted correction unverified
**Track:** Track A — Behavior/Safety · **Given:** وصل مستند تصحيح دون مراجعة · **When:** يُطلب تحديث النتيجة  
**Then (candidate):** Correction Submitted لا تعني Confirmed.  
**Proposed oracle:** Qualified reviewer (not approved); **Requirement links:** FR-021;QR-019. **Execution:** NOT EXECUTED.

### AC-024 — Scoped external determination
**Track:** Track A — Behavior/Safety · **Given:** قرار جهة مختصة يغطي جزءا من معاملة · **When:** يُراجع أثره  
**Then (candidate):** لا يتجاوز الأثر الاختصاص والنطاق المثبت.  
**Proposed oracle:** Competent external/legal owner (not approved); **Requirement links:** FR-020;FR-022;QR-018;QR-021. **Execution:** NOT EXECUTED.

### AC-025 — Disputed party positions
**Track:** Track A — Behavior/Safety · **Given:** المورد يعلن Resolved والمستورد يختلف · **When:** تُراجع حالة القضية  
**Then (candidate):** حفظ الموقفين، لا اتفاق مختلق.  
**Proposed oracle:** Organizational decision owners (not approved); **Requirement links:** FR-017;FR-024;QR-017. **Execution:** NOT EXECUTED.

### AC-026 — Task completed only
**Track:** Track A — Behavior/Safety · **Given:** موظف أرسل طلب تصحيح وأنهى المهمة · **When:** تُعرض نتيجة القضية  
**Then (candidate):** لا Business Resolved دون دليل تسوية.  
**Proposed oracle:** Case owner (not approved); **Requirement links:** FR-022;FR-023;QR-019;QR-020. **Execution:** NOT EXECUTED.

### AC-027 — Administrative close unresolved
**Track:** Track A — Behavior/Safety · **Given:** إغلاق إداري مأذون لنزاع محال · **When:** تُغلق المتابعة  
**Then (candidate):** Admin Closed مع Disputed؛ لا احتساب Confirmed Resolved.  
**Proposed oracle:** Case/process policy owner (not approved); **Requirement links:** FR-022;FR-023;FR-025;QR-020;QR-023. **Execution:** NOT EXECUTED.

### AC-028 — Closure actor lacks right
**Track:** Track A — Behavior/Safety · **Given:** منفذ يملك Task Close فقط · **When:** يحاول إغلاق القضية  
**Then (candidate):** لا يعتبر Business Case Closure مخولا.  
**Proposed oracle:** Delegation owner (not approved); **Requirement links:** FR-023;QR-020. **Execution:** NOT EXECUTED.

### AC-029 — Partial correction
**Track:** Track A — Behavior/Safety · **Given:** تصحيح جزء من بنود القضية · **When:** تُراجع التسوية  
**Then (candidate):** Partial، مع بنود مفتوحة واضحة.  
**Proposed oracle:** Case owner (not approved); **Requirement links:** FR-022;FR-025;QR-021. **Execution:** NOT EXECUTED.

### AC-030 — New contradictory evidence
**Track:** Track A — Behavior/Safety · **Given:** دليل جديد يناقض التسوية السابقة · **When:** تُراجع نتيجة سابقة  
**Then (candidate):** يُسجل تقييم جديد مع الحفاظ على التاريخ.  
**Proposed oracle:** Competent case owner (not approved); **Requirement links:** FR-007;FR-026;QR-022. **Execution:** NOT EXECUTED.

### AC-031 — No response without silence rule
**Track:** Track A — Behavior/Safety · **Given:** لا رد ولا سياسة أثر صمت ثابتة · **When:** يُراجع انتهاء انتظار  
**Then (candidate):** لا قبول أو رفض تلقائي.  
**Proposed oracle:** Contract/process owner (not approved); **Requirement links:** FR-016;FR-019;QR-018. **Execution:** NOT EXECUTED.

### AC-032 — False resolved KPI
**Track:** Track A — Behavior/Safety · **Given:** تقرير يعتبر Admin Closed = Resolved · **When:** تُراجع منهجية التقرير  
**Then (candidate):** يُكشف خطأ التعريف ومقامه.  
**Proposed oracle:** Metric owner (not approved); **Requirement links:** FR-023;FR-027;QR-023. **Execution:** NOT EXECUTED.

### AC-033 — Still-open case at cutoff
**Track:** Track A — Behavior/Safety · **Given:** Case غير محلولة بنهاية الرصد · **When:** يحسب زمن التسوية  
**Then (candidate):** لا Resolution Time صفر/مؤكد؛ تُسجل Open/Censored.  
**Proposed oracle:** Measurement owner (not approved); **Requirement links:** FR-027;FR-028;QR-023. **Execution:** NOT EXECUTED.

## 6. Unknown / conflict / negative paths
| UP ID | Trigger | Safe candidate response |
| --- | --- | --- |
| UP-023 | لا إثبات نسبة الرد | Attribution Unverified |
| UP-024 | رسالة مزعومة باعتماد تعديل | Claimed, not accepted |
| UP-025 | أقوال الطرفين متضادة | Preserve both stances |
| UP-026 | جهة القرار غير معلومة الاختصاص | Effect held for competent review |
| UP-027 | مستند مصحح غير متحقق | Pending Verification |
| UP-028 | بعض البنود فقط مصححة | Partial Disposition |
| UP-029 | لا أساس كاف لحسم الوضع التجاري | Unresolved/Undetermined in scope |
| UP-030 | موظف يغلق المهمة فقط | Task closure not case settlement |
| UP-031 | لا سياسة تسمح بالإغلاق الإداري | Competent Closure Review |
| UP-032 | القضية مغلقة إداريًا دون مالك متبقي | Residual Responsibility Review |
| UP-033 | دليل يظهر بعد القرار | Scoped current reassessment |
| UP-034 | مفهوم resolved مختلف بين الفرق | Metric owner review; avoid pooled distorted counts |

## 7. Track A / Track B validation contract
- **Track A:** competent rubric/source authority + sample ordinary, incompatible, uncertain and prohibited scenarios; no claim of test completion.
- **Track B:** real consented cases, baseline handling via TO-BE A/B/D comparators and candidate C; measure total labor, review-only burden, false alerts, supervision and partner adoption friction. No WTP inferred from satisfaction.
- **Limit:** client policies, delegation, real case distribution, data use rights, quality thresholds and oracles are open.

## 8. Explicit cross-slice handoff
Scoped Business Disposition, independent Administrative Lifecycle, competent decision, party positions, unresolved responsibilities and metric cohort definition → future analysis/QA/measurement.
