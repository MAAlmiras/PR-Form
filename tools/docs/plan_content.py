"""Implementation plan for phase 1, English and Arabic. Edit here, then run build_docs.py."""
from __future__ import annotations

UPDATED = ("7 Dec 2026", "7 ديسمبر 2026")
STATUS = ("Draft v0.1, for the plan gate", "مسودة 0.1 لبوابة الخطة")

INTRO = (
    "Phase 1 is built in seven small build phases. Each one ends with something that runs on staging, its own tests and a short demo. "
    "The backend and the platform come first, because the screens wait for the GodUI theme (D-57) and the UI/UX gate. "
    "Requirement IDs refer to PRD v0.2.",
    "تُبنى المرحلة الأولى في سبع مراحل بناء صغيرة، تنتهي كل منها بشيء يعمل على بيئة الاختبار، مع اختباراته وعرض قصير. "
    "نبدأ بالنظام الخلفي وأساس المنصة، لأن الشاشات تنتظر مظهر GodUI ‏(D-57) وبوابة مراجعة الواجهات. "
    "وتشير أرقام المتطلبات إلى النسخة 0.2 من وثيقة المتطلبات.",
)

PRINCIPLES = [
    ("<b>Backend first.</b> Phases 1A to 1E deliver the API, the data and the documents, each tested end to end through the API. Screens follow in 1F once the theme arrives; they can start earlier for a module whose API is done.",
     "<b>النظام الخلفي أولًا.</b> تبني المراحل من 1A إلى 1E الواجهة البرمجية والبيانات والمستندات، وتُختبر كلها من طرف إلى طرف عبر الواجهة البرمجية. وتأتي الشاشات في 1F بعد وصول المظهر، ويمكن أن تبدأ قبل ذلك لأي وحدة اكتملت واجهتها البرمجية."),
    ("<b>Small and shippable.</b> Every phase is merged only when its exit criteria pass on staging, and nothing that worked before breaks.",
     "<b>صغيرة وقابلة للتسليم.</b> لا تُدمج مرحلة إلا إذا تحققت شروط إنجازها على بيئة الاختبار، دون أن يتعطل شيء كان يعمل."),
    ("<b>Reviews at the gates.</b> The senior full-stack engineer reviews every phase; the cybersecurity auditor reviews 1A and 1B (sign-in, codes, keys, secrets) and the go-live; the UI/UX reviewer reviews before 1F.",
     "<b>المراجعة عند البوابات.</b> يراجع المهندس الأول كل مرحلة، ويراجع مدقق الأمن السيبراني المرحلتين 1A و1B (الدخول والرموز والمفاتيح والأسرار) ثم الإطلاق، ويراجع مراجع الواجهات قبل 1F."),
    ("<b>No secrets in the repository.</b> Configuration comes from environment variables (listed below); real values live in Railway's secret store.",
     "<b>لا أسرار في المستودع البرمجي.</b> تأتي الإعدادات من متغيرات البيئة المذكورة أدناه، وتُحفظ قيمها الفعلية في خزنة الأسرار لدى Railway."),
]

# Each phase: id, title, goal, depends, scope[], prd ids, exit[], tests[], demo, needs[]
PHASES = [
    {
        "id": "1A",
        "title": ("Foundation", "الأساس"),
        "goal": ("The skeleton every later phase builds on: repository, API, three databases, Microsoft 365 sign-in, companies, users and roles, audit log, events and email, CI and staging.",
                 "الهيكل الذي تقوم عليه كل المراحل التالية: المستودع البرمجي، والواجهة البرمجية، وقواعد البيانات الثلاث، والدخول بحساب Microsoft 365، والشركات والمستخدمون والأدوار، وسجل التدقيق، والأحداث والبريد، والتكامل المستمر وبيئة الاختبار."),
        "depends": ("Plan gate passed.", "اجتياز بوابة الخطة."),
        "scope": [
            ("pnpm monorepo: <code>app/api</code> (TypeScript, Fastify), <code>app/web</code> (Vite React shell, sign-in only), <code>app/docs-service</code> (Python, health check only), <code>app/infra</code> (Docker Compose: PostgreSQL 16, MinIO, ClamAV, Mailpit).",
             "مستودع pnpm واحد: <code>app/api</code> ‏(TypeScript وFastify)، و<code>app/web</code> ‏(هيكل React بأداة Vite، للدخول فقط)، و<code>app/docs-service</code> ‏(Python، فحص صحي فقط)، و<code>app/infra</code> ‏(Docker Compose: ‏PostgreSQL 16 وMinIO وClamAV وMailpit)."),
            ("Databases <code>platform</code>, <code>procurement</code>, <code>store</code>, each with its own owner role and application role; versioned SQL migrations per database; a test proves one module's role cannot read another database.",
             "قواعد البيانات <code>platform</code> و<code>procurement</code> و<code>store</code>، لكل منها مستخدم مالك ومستخدم للتطبيق، وترحيلات SQL بإصدارات لكل قاعدة، واختبار يثبت أن مستخدم وحدة لا يقرأ قاعدة وحدة أخرى."),
            ("Platform data: the eight companies with codes and versioned settings (D-105), platform mailboxes erp@, pr@, store@ (D-103), departments, projects, users, role assignments across companies (D-90).",
             "بيانات المنصة: الشركات الثماني برموزها وإعدادات بإصدارات (D-105)، وصناديق بريد المنصة erp@ وpr@ وstore@ ‏(D-103)، والإدارات، والمشاريع، والمستخدمون، وإسناد الأدوار عبر الشركات (D-90)."),
            ("Sign-in with Entra ID (authorization code with PKCE, state, nonce, tenant check, registered users only); server-side sessions; CSRF protection; new-device email code and 30-day trusted device (A-05).",
             "الدخول عبر Entra ID ‏(رمز التفويض مع PKCE، وstate وnonce، والتحقق من المستأجر، وللمسجلين فقط)، وجلسات محفوظة في الخادم، وحماية من CSRF، ورمز بريد عند الدخول من جهاز جديد، واعتماد الجهاز ثلاثين يومًا (A-05)."),
            ("Insert-only, hash-chained audit log with a blocking trigger and a verify command.",
             "سجل تدقيق يقبل الإضافة فقط، بقيود مسلسلة ببصمات، ومشغّل يمنع التعديل، وأمر للتحقق من السلسلة."),
            ("Per-module <code>business_event</code>, outbox and inbox tables; an outbox dispatcher with retry and back-off.",
             "جداول <code>business_event</code> والصادر والوارد في كل وحدة، ومُرسِل للصادر يعيد المحاولة بفواصل متزايدة."),
            ("Email through the outbox: a Microsoft Graph transport sending from the configured mailbox, and a log transport for development and tests.",
             "البريد عبر الصادر: ناقل Microsoft Graph يرسل من الصندوق المحدد، وناقل يكتب في السجل للتطوير والاختبار."),
            ("Structured logs with request IDs, <code>/health</code> and <code>/ready</code>, security headers.",
             "سجلات منظمة بمعرّف لكل طلب، ونقطتا <code>/health</code> و<code>/ready</code>، وترويسات الأمان."),
            ("GitHub Actions: lint, type check, unit and integration tests against PostgreSQL, build. Staging on Railway.",
             "GitHub Actions: الفحص، والتحقق من الأنواع، واختبارات الوحدات والتكامل على PostgreSQL، والبناء. وبيئة اختبار على Railway."),
        ],
        "prd": "PLT-01, PLT-02, PLT-03, PLT-04, PLT-05 (landing rule), PLT-10 (transport), PLT-12, PLT-13 (string catalogues), PLT-15 (departments, projects), SEC-02, SEC-09, SEC-10, NFR-06, NFR-09, NFR-10",
        "exit": [
            ("A registered user signs in on staging with a Microsoft 365 account; an unregistered user and an outside tenant are refused.", "يدخل مستخدم مسجّل إلى بيئة الاختبار بحساب Microsoft 365، ويُرفض المستخدم غير المسجّل ومن هو خارج المستأجر."),
            ("A new browser asks for an email code; the same browser within 30 days does not.", "يُطلب رمز البريد في متصفح جديد، ولا يُطلب في المتصفح نفسه خلال ثلاثين يومًا."),
            ("The audit chain verifies; update and delete on audit rows fail.", "تُتحقق سلسلة التدقيق، ويفشل أي تعديل أو حذف لقيودها."),
            ("Migrations run from empty on all three databases in CI; CI is green.", "تعمل الترحيلات من الصفر على القواعد الثلاث في التكامل المستمر، وكل الفحوص ناجحة."),
        ],
        "tests": [
            ("Unit: code generation and hashing, lockout, hash chain, landing rule, settings versioning.", "وحدات: توليد الرموز وحفظ بصماتها، والإيقاف، وسلسلة البصمات، وقاعدة أول شاشة، وإصدارات الإعدادات."),
            ("Integration (real PostgreSQL): migrations, cross-database isolation, audit trigger, outbox retry, company scoping.", "تكامل على PostgreSQL حقيقية: الترحيلات، وعزل القواعد، ومشغّل التدقيق، وإعادة محاولة الصادر، وتقييد الشركة."),
            ("Sign-in flow against a local mock OpenID provider.", "مسار الدخول مقابل مزود OpenID تجريبي محلي."),
        ],
        "demo": ("Mohamed signs in on staging, receives the new-device code from erp@, and sees his role and companies; the audit log shows the sign-in.",
                 "يدخل محمد إلى بيئة الاختبار، ويصله رمز الجهاز الجديد من erp@، ويرى دوره وشركاته، ويظهر الدخول في سجل التدقيق."),
        "needs": [
            ("Entra ID app registration (tenant ID, client ID, client secret or certificate, redirect URIs for staging and production).", "تسجيل تطبيق في Entra ID ‏(معرّف المستأجر، ومعرّف التطبيق، وسر أو شهادة، وروابط العودة لبيئتي الاختبار والإنتاج)."),
            ("Graph Mail.Send for the app, limited to erp@, pr@ and store@ with RBAC for Applications, and the three mailboxes created.", "صلاحية Mail.Send للتطبيق عبر Graph، محصورة في erp@ وpr@ وstore@ عبر RBAC for Applications، مع إنشاء الصناديق الثلاثة."),
            ("Access to a Railway project for staging.", "صلاحية على مشروع في Railway لبيئة الاختبار."),
        ],
    },
    {
        "id": "1B",
        "title": ("Signing and documents", "التوقيع والمستندات"),
        "goal": ("Everything a signature needs, ready before any business flow uses it: signature images, files, the email-code signing service, the production PDF pipeline and the verification page.",
                 "كل ما يحتاجه التوقيع، جاهزًا قبل أن يستخدمه أي إجراء: صور التوقيع، والملفات، وخدمة التوقيع برمز البريد، وخط إنتاج ملفات PDF، وصفحة التحقق."),
        "depends": ("1A.", "1A."),
        "scope": [
            ("Files: S3-compatible storage, ClamAV scan before availability, short-lived signed links, image location metadata stripped, 25 MB limit, allowed types.",
             "الملفات: تخزين متوافق مع S3، وفحص ClamAV قبل الإتاحة، وروابط موقّعة قصيرة العمر، وإزالة بيانات الموقع من الصور، وحد 25 ميغابايت، وأنواع مسموحة."),
            ("Signature profile: drawn or photographed, background removed in the document service, every version kept.",
             "صورة التوقيع: مرسومة أو مصوّرة، تُزال خلفيتها في خدمة المستندات، وتُحفظ كل إصداراتها."),
            ("Signing service: statement, 6-digit code bound to user, revision and action, 10 minutes, single use, 5 tries then 15-minute lock; state re-checked on acceptance; evidence with the RFC 8785 fingerprint; the 15-minute signing window for store notes (D-106); separation of steps (D-97).",
             "خدمة التوقيع: إقرار، ورمز من ست خانات مرتبط بالمستخدم والنسخة والإجراء، صالح عشر دقائق ولمرة واحدة، وخمس محاولات ثم إيقاف ربع ساعة، وإعادة التحقق من الحالة عند القبول، ودليل توقيع ببصمة RFC 8785، ونافذة التوقيع لإيصالات المستودع (D-106)، والفصل بين الخطوات (D-97)."),
            ("Document service in production form: the request template with real pagination, the \"Applicant\" label (D-87), status \"With procurement\", draft watermark, seal footer only on the sealed final, the \"on behalf of\" line, lines to buy only (D-100), embedded image and PDF attachments (D-99).",
             "خدمة المستندات بصورتها النهائية: قالب الطلب بترقيم صفحات حقيقي، وعنوان «مقدّم الطلب» (D-87)، والحالة «لدى المشتريات»، وعلامة «مسودة» المائية، وحاشية الختم في الملف النهائي المختوم فقط، وسطر «نيابة عن»، وبنود الشراء وحدها (D-100)، وتضمين المرفقات من الصور وملفات PDF ‏(D-99)."),
            ("Sealing behind a signer interface with one key per company; two timestamp servers; never seal without a timestamp, queue and alert instead; SHA-256 stored; Almiras file names.",
             "الختم عبر واجهة توقيع بمفتاح لكل شركة، وخدمتان للختم الزمني، ولا ختم دون ختم زمني أبدًا، فيدخل الملف قائمة انتظار ويُطلق تنبيه، وتُحفظ بصمة SHA-256، وتتبع الأسماء معيار المراس."),
            ("Verification page API: public summary by token, full document after sign-in, hash comparison sent from the browser.",
             "واجهة صفحة التحقق: ملخص للجميع عبر الرمز، والمستند كاملًا بعد الدخول، ومقارنة بصمة يحسبها المتصفح."),
        ],
        "prd": "PLT-07, PLT-08, PLT-08a, PLT-11, PLT-14, PLT-17, DOC-01, DOC-03, DOC-05, SEC-03, SEC-05, SEC-06",
        "exit": [
            ("Golden PDF tests pass for 1, 25 and 120 lines, with and without embedded attachments.", "تنجح الاختبارات المرجعية لملفات من بند واحد و25 بندًا و120 بندًا، مع المرفقات المضمّنة ودونها."),
            ("With both timestamp servers down, no file is sealed; it is queued and an alert fires.", "حين تتعطل خدمتا الختم الزمني لا يُختم أي ملف، ويدخل قائمة الانتظار ويُطلق تنبيه."),
            ("Code rules hold: reuse, wrong document, expiry, lockout, and a state change while the code is in flight.", "تصمد قواعد الرمز: إعادة الاستخدام، والمستند الخطأ، وانتهاء الصلاحية، والإيقاف، وتغيّر الحالة أثناء انتظار الرمز."),
            ("A sealed sample validates in pyHanko; a changed copy shows \"does not match\" on the verification page.", "يجتاز الملف المختوم التحقق في pyHanko، وتظهر النسخة المعدّلة «غير مطابق» في صفحة التحقق."),
        ],
        "tests": [
            ("Fingerprint vectors shared by TypeScript and Python (same bytes, same hash).", "حالات اختبار مشتركة للبصمة بين TypeScript وPython: البيانات نفسها تعطي البصمة نفسها."),
            ("Contract tests between the API and the document service.", "اختبارات عقود بين الواجهة البرمجية وخدمة المستندات."),
            ("EICAR test file rejected by the scanner.", "ملف الاختبار EICAR يرفضه الفاحص."),
        ],
        "demo": ("Mohamed draws his signature, signs a sample request with a code from erp@, opens the sealed PDF with page numbers and an embedded drawing, and checks it on the verification page.",
                 "يرسم محمد توقيعه، ويوقّع طلبًا تجريبيًا برمز من erp@، ويفتح الملف المختوم بأرقام صفحاته ورسم مضمّن، ثم يتحقق منه في صفحة التحقق."),
        "needs": [
            ("OK to generate a self-issued seal key per company and keep it in Railway's secret store (D-51).", "الموافقة على إنشاء مفتاح ختم ذاتي لكل شركة وحفظه في خزنة الأسرار لدى Railway ‏(D-51)."),
            ("An S3-compatible bucket for staging (Railway bucket).", "حاوية تخزين متوافقة مع S3 لبيئة الاختبار (حاوية Railway)."),
        ],
    },
    {
        "id": "1C",
        "title": ("Catalogue, ledger and import", "دليل الأصناف والدفتر والاستيراد"),
        "goal": ("The store module's core: what items are, where stock sits, who owns it and what it costs, loaded from today's Excel register.",
                 "قلب وحدة المستودع: ما الأصناف، وأين المخزون، ومن يملكه، وكم يكلّف، محمّلًا من سجل Excel الحالي."),
        "depends": ("1A.", "1A."),
        "scope": [
            ("Items, aliases, units with categories, locations and zones, parties (D-38), condition values (D-79).", "الأصناف، والأسماء البديلة، والوحدات بفئاتها، والمواقع والمناطق، والأطراف (D-38)، وقيم حالة المادة (D-79)."),
            ("Stock ledger and balances by item, location, owner and condition, updated in one transaction with row locks; reserved never above on hand (constraint).", "دفتر المخزون والأرصدة حسب الصنف والموقع والمالك والحالة، تُحدَّث في عملية واحدة مع قفل السطور، ولا يتجاوز المحجوز الرصيد (قيد في القاعدة)."),
            ("Moving average cost per item and owner (ST-06).", "متوسط التكلفة المتحرك لكل صنف ومالك (ST-06)."),
            ("Catalogue search with normalised Arabic and trigram matching; create \"not stocked\" items and units (INT-01).", "البحث في الدليل مع توحيد الحروف العربية والبحث التقريبي، وإنشاء أصناف «غير مخزَّنة» ووحدات (INT-01)."),
            ("Excel import: upload, saved mapping (owner and condition included), row checks, preview, opening balances, repeat import with per-field differences, import log.", "الاستيراد من Excel: رفع الملف، وحفظ ربط الأعمدة (ومنه المالك والحالة)، وفحص الصفوف، والمعاينة، والأرصدة الافتتاحية، والاستيراد المكرر بفروقات لكل حقل، وسجل الاستيراد."),
            ("Merge by alias with a merge event (PLT-15, INT-09).", "الدمج بالأسماء البديلة مع حدث دمج (PLT-15، INT-09)."),
        ],
        "prd": "ST-01, ST-02, ST-03, ST-04, ST-05, ST-06, ST-07, PLT-15 (merge), PR-02 (search), INT-01, INT-09",
        "exit": [
            ("Lizam's real Excel register is imported on staging; Mohamed reviews the preview and the rejected rows.", "يُستورد سجل Excel الفعلي للزام على بيئة الاختبار، ويراجع محمد المعاينة والصفوف المرفوضة."),
            ("Importing the same file again reports no differences.", "استيراد الملف نفسه مرة أخرى يعطي «لا توجد فروقات»."),
            ("Search answers in under 500 ms on 20,000 items.", "يعود البحث في أقل من نصف ثانية على 20,000 صنف."),
        ],
        "tests": [
            ("Property test: the balance at any past date equals the sum of ledger lines up to it.", "اختبار خصائص: الرصيد في أي تاريخ سابق يساوي مجموع سطور الدفتر حتى ذلك التاريخ."),
            ("Moving average cases with decimals to 4 places.", "حالات المتوسط المتحرك بالكسور حتى أربع خانات."),
            ("Arabic search cases (hamza forms, taa marbuta, alef maqsura, Arabic-Indic digits).", "حالات البحث العربي (أشكال الهمزة، والتاء المربوطة، والألف المقصورة، والأرقام الهندية)."),
        ],
        "demo": ("Mohamed sees his store's items, quantities and values in the system after one import, and finds \"اسمنت\" by typing \"إسمنت\".",
                 "يرى محمد أصناف مستودعه وكمياتها وقيمها في النظام بعد استيراد واحد، ويجد «اسمنت» حين يكتب «إسمنت»."),
        "needs": [
            ("Lizam's current inventory Excel file.", "ملف Excel الحالي لمخزون لزام."),
        ],
    },
    {
        "id": "1D",
        "title": ("Purchase request and store check", "طلب الشراء وفحص المخزون"),
        "goal": ("The full request cycle through the API: draft, sign, store check, reservations, the sealed PDF to procurement, accept, return, correct and cancel.",
                 "دورة الطلب كاملة عبر الواجهة البرمجية: المسودة، والتوقيع، وفحص المخزون، والحجز، والملف المختوم إلى المشتريات، والقبول، والإرجاع، والتصحيح، والإلغاء."),
        "depends": ("1B and 1C.", "1B و1C."),
        "scope": [
            ("Requests, revisions and line quantities; numbering at first signature, gap-free per company and year.", "الطلبات ونسخها وكميات بنودها، والترقيم عند أول توقيع دون فجوات لكل شركة وسنة."),
            ("The transition table T-01 to T-12 as one state machine, with every transition re-reading state in its transaction.", "جدول الانتقالات من T-01 إلى T-12 آلة حالات واحدة، يقرأ كل انتقال فيها الحالة من جديد داخل عمليته."),
            ("Store check: matching suggestions, confirm up to available, signing that creates reservations and the event in one store transaction; procurement consumes it through its inbox.", "فحص المخزون: اقتراحات المطابقة، والتأكيد في حدود المتاح، وتوقيع يُنشئ الحجوزات والحدث في عملية واحدة في المستودع، وتستقبله المشتريات عبر صندوقها الوارد."),
            ("Procurement PDF of lines to buy, emailed from pr@; collection list emailed from store@.", "ملف بنود الشراء يُرسل من pr@، وقائمة الاستلام تُرسل من store@."),
            ("Accept, whole and partial return (next revision), correct and resubmit carrying reserved and issued quantities, withdraw and cancel releasing reservations.", "القبول، والإرجاع الكامل والجزئي (النسخة التالية)، والتصحيح وإعادة الإرسال مع ترحيل المحجوز والمصروف، والسحب والإلغاء مع الإفراج عن الحجوزات."),
            ("Lists: my requests, waiting for me, all by department and project, overdue; Excel export.", "القوائم: طلباتي، وما ينتظر إجرائي، والكل حسب الإدارة والمشروع، والمتأخرة، والتصدير إلى Excel."),
            ("Reassignment of a waiting step (D-101); named signers per project (D-91, D-93); nightly reconciliation of reservations.", "إعادة إسناد الخطوة المنتظرة (D-101)، والموقّعون بأسمائهم لكل مشروع (D-91، D-93)، والمطابقة الليلية للحجوزات."),
        ],
        "prd": "PR-01, PR-04, PR-05, PR-06, PR-07, PR-10, PR-11, PR-12, PR-13, PR-15, PR-16, ST-08, ST-09 (create, release), PLT-09, PLT-16, PLT-17, INT-02, INT-03, INT-04, INT-08, INT-10, DOC-04 (request events)",
        "exit": [
            ("The D-62 example runs end to end on staging: 10 requested, 3 confirmed, 3 reserved, 7 in the sealed PDF to procurement.", "يعمل مثال D-62 من طرف إلى طرف على بيئة الاختبار: طُلبت 10 وتأكدت 3، فحُجزت 3 وظهرت 7 في الملف المختوم إلى المشتريات."),
            ("Returning 2 of 5 lines opens revision 02; its store check never reserves the same stock twice.", "إرجاع بندين من خمسة يفتح النسخة 02، ولا يحجز فحصها المخزون نفسه مرتين."),
            ("Two store managers signing against the same stock at once never over-reserve.", "توقيع أميني مستودع على المخزون نفسه في اللحظة نفسها لا يتجاوز الرصيد أبدًا."),
        ],
        "tests": [
            ("Table-driven tests for every allowed and every forbidden transition.", "اختبارات مبنية على الجدول لكل انتقال مسموح وكل انتقال ممنوع."),
            ("Contract tests for INT-02 to INT-10; each event replayed twice changes nothing.", "اختبارات عقود من INT-02 إلى INT-10، وإعادة تمرير كل حدث مرتين لا تغيّر شيئًا."),
            ("Concurrency tests for numbering and reservations.", "اختبارات التزامن للترقيم والحجوزات."),
        ],
        "demo": ("A scripted request on staging: Mohamed receives the real store and procurement emails, opens the sealed PDF of lines to buy, and accepts it.",
                 "طلب مُعدّ مسبقًا على بيئة الاختبار: تصل محمد رسائل المستودع والمشتريات الفعلية، فيفتح الملف المختوم ببنود الشراء ويقبله."),
        "needs": [],
    },
    {
        "id": "1E",
        "title": ("Store notes and collection", "إيصالات المستودع والاستلام"),
        "goal": ("Materials physically move: goods received notes, material issue notes with on-the-spot signatures, and the reservation clock.",
                 "تتحرك المواد فعلًا: إيصالات الاستلام، وإيصالات الصرف بتوقيع في الموقع، ومدة الحجز."),
        "depends": ("1D.", "1D."),
        "scope": [
            ("Material issue notes from a reservation or on their own; goods received notes with owner, zone, condition and optional unit cost (D-102).", "إيصالات الصرف من حجز أو مستقلة، وإيصالات الاستلام بالمالك والمنطقة والحالة وسعر الوحدة الاختياري (D-102)."),
            ("On-the-spot signing: counterpart name, finger signature, one photo of materials and person (D-104), store manager inside the signing window (D-106).", "التوقيع في الموقع: اسم الطرف الآخر، وتوقيعه بالإصبع، وصورة واحدة للمواد والشخص (D-104)، وتوقيع أمين المستودع داخل نافذة التوقيع (D-106)."),
            ("Numbering at posting; posted notes immutable; correction by an opposite note; returns and transfers (ST-14).", "الترقيم عند الترحيل، والإيصال المُرحَّل لا يتغير، والتصحيح بإيصال معاكس، والمرتجعات والتحويلات (ST-14)."),
            ("Note PDFs in the request family (interim layout until the UI stage designs it).", "ملفات الإيصالات من عائلة ملف الطلب (بتخطيط مؤقت حتى تصممه مرحلة الواجهات)."),
            ("Reservation clock: day-10 reminder, day-14 Not collected, the applicant's three choices; closing requests (T-11).", "مدة الحجز: تذكير في اليوم العاشر، و«لم يُستلم» في اليوم الرابع عشر، وخيارات مقدّم الطلب الثلاثة، وإغلاق الطلبات (T-11)."),
        ],
        "prd": "ST-09 (expiry), ST-10, ST-11, ST-12, ST-13, ST-14, PR-17, DOC-02, INT-05, INT-07, DOC-04 (store events)",
        "exit": [
            ("A reserved line is collected with a signed, sealed material issue note; the request closes.", "يُستلم بند محجوز بإيصال صرف موقّع ومختوم، ويُغلق الطلب."),
            ("With the clock moved forward, the reminder goes on day 10 and the choice appears on day 14.", "عند تقديم الساعة يصل التذكير في اليوم العاشر ويظهر الاختيار في اليوم الرابع عشر."),
            ("Three notes signed with one code within 15 minutes; the fourth after that asks again.", "ثلاثة إيصالات توقَّع برمز واحد خلال ربع ساعة، والرابع بعدها يطلب رمزًا جديدًا."),
        ],
        "tests": [
            ("Ledger and average cost after receipts with and without unit cost.", "الدفتر ومتوسط التكلفة بعد استلام بسعر ودون سعر."),
            ("A note without name, signature or photo cannot post.", "لا يُرحَّل إيصال دون الاسم أو التوقيع أو الصورة."),
            ("Gap-free note numbers under concurrency.", "أرقام الإيصالات دون فجوات مع التزامن."),
        ],
        "demo": ("On a phone, the store manager issues reserved materials: the driver signs with a finger, one photo is taken, the note is sealed and the request closes.",
                 "على الجوال يصرف أمين المستودع مواد محجوزة: يوقّع السائق بإصبعه، وتُلتقط صورة واحدة، ويُختم الإيصال ويُغلق الطلب."),
        "needs": [],
    },
    {
        "id": "1F",
        "title": ("Screens and offline", "الشاشات والعمل دون اتصال"),
        "goal": ("The app people use: every phase 1 screen in GodUI, English and Arabic, mobile first, with offline drafts.",
                 "التطبيق الذي يستخدمه الناس: كل شاشات المرحلة الأولى بنظام GodUI، بالعربية والإنجليزية، للجوال أولًا، مع المسودات دون اتصال."),
        "depends": ("GodUI theme from Mohamed (D-57), UI/UX gate passed, and the API of the module concerned.", "وصول مظهر GodUI من محمد (D-57)، واجتياز بوابة الواجهات، واكتمال الواجهة البرمجية للوحدة المعنية."),
        "scope": [
            ("App shell: theme, right-to-left, language switch, role landing, module switch.", "هيكل التطبيق: المظهر، والاتجاه من اليمين لليسار، وتبديل اللغة، وأول شاشة حسب الدور، والتنقل بين الوحدات."),
            ("Applicant, store manager, procurement manager and super admin screens, including import review, reassignment, audit and signature certificate views.", "شاشات مقدّم الطلب وأمين المستودع ومدير المشتريات والمشرف العام، ومنها مراجعة الاستيراد وإعادة الإسناد وسجل التدقيق وشهادة التوقيع."),
            ("Installable app with offline drafts, catalogue snapshot and provisional items (PR-03).", "تطبيق قابل للتثبيت مع المسودات دون اتصال ونسخة من الدليل وأصناف مؤقتة (PR-03)."),
            ("Should and Could items: delegation (PLT-06), PDF at any stage (PR-14), item card (ST-16), standalone store mode (ST-18), reports (ST-17).", "المتطلبات المهمة والإضافية: التفويض (PLT-06)، وملف PDF في أي مرحلة (PR-14)، وبطاقة الصنف (ST-16)، وتشغيل المستودع منفردًا (ST-18)، والتقارير (ST-17)."),
        ],
        "prd": "PLT-05, PLT-06, PLT-13, PR-01, PR-03, PR-14, PR-15, ST-16, ST-17, ST-18, NFR-01, NFR-07, NFR-08",
        "exit": [
            ("A trained user creates a 5-line request on a phone in under 3 minutes; the store check of 5 lines takes under 2 minutes.", "يُنشئ المستخدم المدرَّب طلبًا من خمسة بنود على الجوال في أقل من ثلاث دقائق، ويستغرق فحص خمسة بنود أقل من دقيقتين."),
            ("UI/UX reviewer comments closed; automated accessibility checks pass in both languages.", "تُغلق ملاحظات مراجع الواجهات، وتنجح الفحوص الآلية لإمكانية الوصول باللغتين."),
        ],
        "tests": [
            ("End-to-end tests (Playwright) of the critical paths at 360 px and 1280 px, in English and Arabic.", "اختبارات شاملة (Playwright) للمسارات الأساسية على عرضي 360 و1280 بكسل، بالعربية والإنجليزية."),
            ("Offline test: a draft written in flight mode survives and syncs.", "اختبار دون اتصال: المسودة المكتوبة في وضع الطيران تبقى وتُزامَن."),
        ],
        "demo": ("Mohamed raises a request from his phone in Arabic, the store manager checks it on hers, and procurement accepts it on a laptop.",
                 "يرفع محمد طلبًا من جواله بالعربية، ويفحصه أمين المستودع على جواله، وتقبله المشتريات من الحاسوب."),
        "needs": [
            ("The GodUI theme and its link (D-57).", "مظهر GodUI ورابطه (D-57)."),
        ],
    },
    {
        "id": "1G",
        "title": ("Pilot and go-live (Lizam)", "التجربة والإطلاق (لزام)"),
        "goal": ("Lizam works in the system for real, with the security, backup and legal pieces in place.",
                 "تعمل لزام في النظام فعليًا، مع اكتمال جوانب الأمن والنسخ الاحتياطي والجانب النظامي."),
        "depends": ("1A to 1F (Must items).", "المراحل من 1A إلى 1F (المتطلبات الضرورية)."),
        "scope": [
            ("Production on Railway at erp.almiras.com; separate production secrets and seal keys.", "بيئة الإنتاج على Railway بعنوان erp.almiras.com، بأسرار ومفاتيح ختم مستقلة."),
            ("Security review before go-live; fixes for every critical and high finding.", "مراجعة أمنية قبل الإطلاق، ومعالجة كل ملاحظة حرجة أو عالية."),
            ("Nightly off-platform backups, object lock on sealed PDFs, a restore drill with reconciliation.", "نسخ احتياطي ليلي خارج منصة الاستضافة، وقفل الملفات المختومة، وتمرين استعادة مع فحص الاتساق."),
            ("Load test at ten times the monthly volume (NFR-03).", "اختبار حمل بعشرة أضعاف الحجم الشهري (NFR-03)."),
            ("Internal e-signature policy adopted by Lizam (D-02, Q-28); personal data register (SEC-08).", "اعتماد لزام لسياسة التوقيع الإلكتروني الداخلية (D-02، Q-28)، وسجل البيانات الشخصية (SEC-08)."),
            ("Production import, user setup, short training, a two-week pilot, then go-live.", "الاستيراد في بيئة الإنتاج، وإعداد المستخدمين، وتدريب قصير، وتجربة لأسبوعين، ثم الإطلاق."),
        ],
        "prd": "NFR-02, NFR-03, NFR-04, NFR-05, SEC-01, SEC-04, SEC-07, SEC-08",
        "exit": [
            ("Every Must requirement passes its acceptance criteria in production.", "يجتاز كل متطلب ضروري معيار قبوله في بيئة الإنتاج."),
            ("No open critical or high security finding.", "لا ملاحظة أمنية حرجة أو عالية مفتوحة."),
            ("A restore drill is recorded with its times.", "تمرين استعادة موثّق بأوقاته."),
        ],
        "tests": [
            ("Load test, restore drill, alert drill (mail, events, seal).", "اختبار الحمل، وتمرين الاستعادة، وتمرين التنبيهات (البريد، والأحداث، والختم)."),
        ],
        "demo": ("The first real Lizam request goes from applicant to accepted, and the store issues the first real material issue note.",
                 "يمر أول طلب فعلي في لزام من مقدّمه حتى القبول، ويصدر المستودع أول إيصال صرف فعلي."),
        "needs": [
            ("DNS for erp.almiras.com; an off-platform backup target (for example an S3 bucket in another account).", "سجلات DNS لعنوان erp.almiras.com، ووجهة للنسخ الاحتياطي خارج منصة الاستضافة (مثل حاوية S3 في حساب آخر)."),
            ("Legal review of the e-signature policy draft.", "مراجعة الإدارة القانونية لمسودة سياسة التوقيع الإلكتروني."),
        ],
    },
]

# (variable, phase, purpose_en, purpose_ar, secret?)
ENV = [
    ("NODE_ENV", "1A", "development, test or production.", "development أو test أو production.", False),
    ("APP_BASE_URL", "1A", "Public URL of the app, e.g. https://erp.almiras.com.", "عنوان التطبيق العام، مثل https://erp.almiras.com.", False),
    ("PORT", "1A", "API port (default 3000).", "منفذ الواجهة البرمجية (افتراضيًا 3000).", False),
    ("DATABASE_URL_PLATFORM", "1A", "Connection string of the platform database, with its application user.", "رابط الاتصال بقاعدة المنصة بمستخدم التطبيق الخاص بها.", True),
    ("DATABASE_URL_PROCUREMENT", "1A", "Connection string of the procurement database.", "رابط الاتصال بقاعدة المشتريات.", True),
    ("DATABASE_URL_STORE", "1A", "Connection string of the store database.", "رابط الاتصال بقاعدة المستودع.", True),
    ("MIGRATION_DATABASE_URL_*", "1A", "Owner connections used only by the migration job (one per database).", "اتصالات المستخدم المالك، لمهمة الترحيل وحدها (واحد لكل قاعدة).", True),
    ("SESSION_SECRET", "1A", "At least 32 random bytes for signing session and device cookies.", "32 بايتًا عشوائيًا على الأقل لتوقيع ملفات تعريف الجلسة والجهاز.", True),
    ("CODE_PEPPER", "1A", "Secret key for hashing email codes at rest.", "مفتاح سري لحفظ بصمات رموز البريد.", True),
    ("ENTRA_TENANT_ID", "1A", "The group's Microsoft 365 tenant ID.", "معرّف مستأجر المجموعة في Microsoft 365.", False),
    ("ENTRA_CLIENT_ID", "1A", "App registration client ID.", "معرّف التطبيق المسجّل.", False),
    ("ENTRA_CLIENT_SECRET", "1A", "App registration secret (a certificate is preferred later).", "سر التطبيق المسجّل (ويُفضّل لاحقًا استخدام شهادة).", True),
    ("ENTRA_REDIRECT_URI", "1A", "Sign-in callback, e.g. https://erp.almiras.com/auth/callback.", "رابط العودة بعد الدخول، مثل https://erp.almiras.com/auth/callback.", False),
    ("OIDC_ISSUER_OVERRIDE", "1A", "Tests only: a local mock OpenID provider.", "للاختبار فقط: مزود OpenID تجريبي محلي.", False),
    ("MAIL_TRANSPORT", "1A", "graph in staging and production, log in development and tests.", "graph في بيئتي الاختبار والإنتاج، وlog في التطوير والاختبارات الآلية.", False),
    ("LOG_LEVEL", "1A", "info by default.", "info افتراضيًا.", False),
    ("S3_ENDPOINT, S3_REGION, S3_BUCKET", "1B", "Object storage location.", "موقع خدمة التخزين.", False),
    ("S3_ACCESS_KEY_ID, S3_SECRET_ACCESS_KEY", "1B", "Object storage credentials.", "بيانات الدخول إلى خدمة التخزين.", True),
    ("CLAMAV_HOST, CLAMAV_PORT", "1B", "Malware scanner on the private network.", "فاحص البرمجيات الخبيثة على الشبكة الداخلية.", False),
    ("DOCS_SERVICE_URL", "1B", "Document service on the private network.", "خدمة المستندات على الشبكة الداخلية.", False),
    ("DOCS_SERVICE_TOKEN", "1B", "Shared token between the API and the document service.", "رمز مشترك بين الواجهة البرمجية وخدمة المستندات.", True),
    ("SEAL_KEY_&lt;CODE&gt;, SEAL_CERT_&lt;CODE&gt;", "1B", "Per-company seal key and certificate (PEM), e.g. SEAL_KEY_LZ.", "مفتاح الختم وشهادته لكل شركة (PEM)، مثل SEAL_KEY_LZ.", True),
    ("TSA_URLS", "1B", "Two or more RFC 3161 timestamp servers, comma separated.", "خدمتان أو أكثر للختم الزمني وفق RFC 3161، تفصل بينها فاصلة.", False),
    ("BACKUP_S3_*", "1G", "Off-platform backup target.", "وجهة النسخ الاحتياطي خارج منصة الاستضافة.", True),
]

LAYOUT = """app/
  api/              TypeScript, Fastify: platform, procurement and store modules
    src/modules/platform | procurement | store
    src/shared/       config, db, events (outbox/inbox), audit, mail, http
    migrations/platform | procurement | store   (SQL, versioned)
    test/
  web/              Vite + React single-page app (PWA), GodUI on shadcn/ui
  docs-service/     Python: render (Playwright), seal (pyHanko), background removal
  infra/            docker-compose.yml, init SQL for databases and roles
.github/workflows/  CI"""

GATES = [
    (("Plan gate", "بوابة الخطة"), ("Now: engineer, auditor and product manager review PRD v0.2 and this plan.", "الآن: يراجع المهندس الأول والمدقق الأمني ومدير المنتج النسخة 0.2 وهذه الخطة."), ("Mohamed approves.", "يعتمد محمد.")),
    (("Security review 1", "المراجعة الأمنية الأولى"), ("End of 1A and 1B: sign-in, sessions, codes, keys, secrets, files.", "نهاية 1A و1B: الدخول، والجلسات، والرموز، والمفاتيح، والأسرار، والملفات."), ("No open critical or high finding.", "لا ملاحظة حرجة أو عالية مفتوحة.")),
    (("UI/UX gate", "بوابة الواجهات"), ("Before 1F: screens, journeys and the clickable prototype in GodUI.", "قبل 1F: الشاشات ورحلات المستخدم والنموذج التفاعلي بنظام GodUI."), ("All UI/UX comments closed.", "إغلاق كل ملاحظات المراجعة.")),
    (("Phase review", "مراجعة كل مرحلة"), ("End of every build phase: senior full-stack engineer.", "نهاية كل مرحلة بناء: المهندس الأول."), ("Exit criteria met, no regressions.", "تحقق شروط الإنجاز دون تعطّل ما كان يعمل.")),
    (("Go-live review", "مراجعة الإطلاق"), ("1G: cybersecurity auditor, then Mohamed.", "1G: مدقق الأمن السيبراني، ثم محمد."), ("Go-live approved.", "الموافقة على الإطلاق.")),
]

DONE = [
    ("Code reviewed by the senior full-stack engineer; tests in CI, green.", "راجع المهندس الأول الشيفرة، والاختبارات في التكامل المستمر ناجحة."),
    ("Every new string in English and Arabic.", "كل نص جديد موجود بالعربية والإنجليزية."),
    ("Migrations forward-only and tested from an empty database.", "الترحيلات تسير إلى الأمام فقط، ومختبرة من قاعدة فارغة."),
    ("Audit entries and business events for every state change.", "قيد تدقيق وحدث تشغيلي لكل تغيير في الحالة."),
    ("Environment variables and runbook notes updated in this plan.", "تحديث متغيرات البيئة وملاحظات التشغيل في هذه الخطة."),
    ("Deployed to staging and demonstrated.", "منشورة على بيئة الاختبار، وعُرضت."),
]
