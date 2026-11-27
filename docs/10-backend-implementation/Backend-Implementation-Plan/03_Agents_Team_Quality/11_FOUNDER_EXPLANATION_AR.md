# شرح مبسط لقائد التنفيذ — Stage 12.3

يا بشمهندس، إحنا لسه **بنخطط للـBackend فقط**. ما دخلناش في بناء الواجهة كلها أو تدريب موديلات AI أو نشر الـSystem، ومش بنشغل Claude Code دلوقتي.

**إيه اللي اتعمل؟** حددنا علاقة واضحة بينك وبين الـAI Coding Agent والفريق: إنت تدي الـAgent مهمة صغيرة ومعاها مصادرها المعتمدة والاختبارات المطلوبة وحدود التغيير. الـAgent تقرأ وتقترح، وبعد اعتماد الخطة تكتب الكود والاختبارات في فرع منفصل. الاختبارات الفعلية وQA والمراجع البشري يقيموا النتيجة. إنت تقبل المهمة أو ترجعها. ده لا يجعل الـArchitecture كلها Accepted.

**ليه خمس أدوار Agents بدل Agent واحدة؟** ده توصيف مسؤوليات ممكن تتحقق حتى من خلال Agent واحدة بالتتابع: Plan، Implement، Architecture Review، Security Review، Test Analysis. مش لازم نشغّل خمس نسخ ولا نعتبر إن رأي Agent ثانية مراجعة بشرية مستقلة. غالبًا نبدأ Agent تنفذ ومراجع read-only، ونزوّد فقط لو عندنا سبب حقيقي.

**ليه حطينا قواعد للصلاحيات؟** لأنك مش عايز AI تشوف `.env`، أو ترفع مستند عميل، أو تنشر Endpoint خطيرة، أو تعمل Push/Merge من غير إذن. التعليمات في `CLAUDE.md` وحدها مش ضمان؛ لازم CI وBranch Rules وCredentials محدودين وSandbox فعليين.

**هل الخطة بتشمل Mostafa/Ragab؟** فقط في حواف الـBackend: Ragab يسلّم Extraction Candidates وSynthetic Dataset بنسخ وحقوق واضحة، والـBackend يتحقق من ويدير الحالة المؤثرة. Mostafa يستهلك API وViewer DTO ويتحقق من الواجهة مع الـBackend؛ عمل صفحات الـFrontend نفسها خارج خطة Backend. QA وDevOps دورهم متعلق بالـBackend وتجاربها.

**مثال:** `WP-M3-06` مراجعة Invoice: قبل كود Review لازم الـIdentity والـMaker Provenance والـCurrent Hold Guard والـAudit جاهزين. Claude تعمل `ConfirmReview` وترفض Self-Review أوTenant مختلفة أوحق مسحوب، وتكتب اختبارات فعلية. حتى لو كل الاختبارات عدت، فيه Reviewer بشرية تقرأ الـPR، وبعدها أنت تقبلها. لو العثور على Maker Unknown مازال ممكن، العملية ترفض ولا تترك ثغرة مؤقتة.

**إيه اللي اترحّل؟** اختيار Django vs FastAPI، قواعد RLS الفعلية، سياسة Finding Closure، نشر Rules، D1.31، حقوق العملاء، استرجاع Admin، Cloud/Queue/RPO/RTO. ولا خيار منهم اتوافق عليه تلقائيًا.

**إيه التالي؟** Stage12.4 تجمع Stage12.1 + Stage12.2 + Stage12.3 في `Backend-Implementation-Plan.zip` نهائية **للمراجعة**، وتتحقق من الاتساق والاعتماديات، وبعد توقيعك تبدأ الـAgents التنفيذ خطوة خطوة. لا يوجد أي تنفيذ حصل في هذه المرحلة.
