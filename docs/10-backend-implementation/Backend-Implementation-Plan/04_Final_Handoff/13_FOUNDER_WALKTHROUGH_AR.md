# شرح مبسط شامل — إزاي هنستخدم Implementation Plan عند بدء التنفيذ؟

يا بشمهندس، فكّر في `Backend-Architecture.zip` إنها «رسمة وقوانين المبنى»، و`Backend-Implementation-Plan.zip` إنها «ترتيب البنود، مين يبنيها، إمتى يتأكد إن البند اتنفذ صح»؛ مش هي الـBackend نفسها.

## ليه ما نديش Agent كل الملفات وتقولها نفّذي المشروع؟
لأن فيه 41 Logical Operation و32 Invariant وحقوق دقيقة تخص مستندات الناس. لو Agent بدأت بكود من غير معرفة نوع الصلاحية أوآخر إصدار أوالأدلة، ممكن تنتج API شغالة لكنها غير آمنة. عشان كده كل مهمة هتقرأ *المصادر المناسبة فقط* مع Approval Status وTest Oracle واضح.

## مثال عملي: Review Invoice
بعد تهيئة الأساس، أول مسار هيستقبل Commercial Invoice وPacking List صناعية. هنجهز DocumentVersion وFieldCandidates تجريبية. لما Reviewer تضغط Confirm، الـBackend لازم تتحقق من إنها مش Maker لنفس الإصدار، ومن Tenant/Role/Source Rights وCurrent Holds والـAudit، وتمنع الاعتماد لو أي شرط مش مؤهل. Claude Code هتاخد Task مثل `WP-M3-06`، فيها الـDependencies والاختبارات اللي تمنع الاستقلال المزيف. لو طلعت نجاح من غير اختبار Maker/Reviewer السلبي، **المهمة مش مقبولة**.

## ليه 53 + 9 بدل List قصيرة؟
الـ53 حزم تنفيذ قابلة للتوزيع على مسار `M0–M7` بعد الاعتماد. الـ9 مش Tasks تنفيذ مفتوحة؛ دي حاجات لازم يصدر لها قرار أوحق مستقل، زي نشر قواعد تجارية أومعالجة ملفات حقيقية. فصلهم بيمنع تسرب قرار قانوني/تجاري للكود بالغلط.

## إمتى نشتغل بالتوازي؟
QA تقدر تحضّر Negative Oracles بينما Backend بتجهز Infra، وRagab تجهز Synthetic Candidate Fixtures، ومصطفى يراجع DTO Contracts. لكن ما نديش Agents مختلفتين نفس State Machine أوMigration يغيروها بالتوازي بدون ضبط. ومسار Marketplace مستقل عن مسار مستندات الشحنة.

## مين مسؤول عن إنهاء المهمة؟
الـAgent تكتب كود وتعرض الأدلة، QA تتحقق، ومراجع بشري مستقل يساعد في Protected Changes، وإنت صاحب القرار النهائي الملائم للدور. نجاح Test في Reference Prototype شيء، وتشغيلها على PostgreSQL وBackend حقيقية شيء مختلف. وإقفال Task لا يساوي فتح Production.

## إمتى نبدأ CLAUDE.md؟
بعد اعتماد الخطة؛ نستورد الوثائق الصحيحة إلى Repo، ونعدّل Draft CLAUDE.md لتناسب حدود الـTask والأوامر المثبتة، ونراجع Branch Rules وCI. لحد الوقت ده هي Template فقط.

## ملخص تسلسل التنفيذ
**A/M0–M2** مصادر/CI/Framework/DB → **B/M3** رحلة Invoice/PL محمية → **C/M4–M5** Holds/Version/Worker/Storage/Marketplace → **D/M6–M7** Product Tests/Recovery/Decision Handoff. ده ترتيب مبني على الاعتماديات، مش مواعيد وهمية. فاضل الاعتماد البشري ثم تنفيذ المستقبل؛ **وثائق التخطيط مكتملة**.
