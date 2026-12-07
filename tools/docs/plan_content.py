"""Implementation plan for phase 1, English and Arabic. Edit here, then run build_docs.py."""
from __future__ import annotations

UPDATED = ("7 Dec 2026", "7 ديسمبر 2026")
STATUS = ("Draft v0.2, plan gate findings applied", "مسودة 0.2، طُبّقت نتائج بوابة الخطة")

INTRO = (
    "Phase 1 is built in small build phases and released to Lizam in two slices: the store first (R1), then purchase requests (R2). Microsoft 365 is connected right after staging is live on Railway (D-108, D-109, phase 1J), before the remaining build phases. "
    "Each build phase ends with something that runs on staging, its own tests and a short demo. "
    "Work that needs nothing from outside the team starts at once; screens use GodUI components on shadcn/ui with the Almiras design system as Tailwind tokens (D-57). "
    "Requirement IDs refer to PRD v0.2.",
    "تُبنى المرحلة الأولى في مراحل بناء صغيرة، وتُطلق للزام على دفعتين: المستودع أولًا (R1)، ثم طلبات الشراء (R2). ويُربط النظام بـ Microsoft 365 بعد أن تعمل بيئة الاختبار على Railway مباشرة (D-108، D-109، المرحلة 1J)، قبل بقية مراحل البناء. "
    "تنتهي كل مرحلة بناء بشيء يعمل على بيئة الاختبار، مع اختباراته وعرض قصير. "
    "ويبدأ فورًا كل عمل لا يحتاج شيئًا من خارج الفريق، وتستخدم الشاشات مكونات GodUI فوق shadcn/ui بنظام تصميم المراس متغيراتٍ في Tailwind ‏(D-57). "
    "وتشير أرقام المتطلبات إلى النسخة 0.2 من وثيقة المتطلبات.",
)

PRINCIPLES = [
    ("<b>Store first, then requests (working default PG-1).</b> The store system works on its own (D-80), so Lizam gets a clean, trusted inventory in R1 before purchase requests depend on it in R2.",
     "<b>المستودع أولًا ثم الطلبات (افتراض عمل PG-1).</b> يعمل نظام المستودع منفردًا (D-80)، فتحصل لزام على مخزون نظيف موثوق في R1 قبل أن تعتمد عليه طلبات الشراء في R2."),
    ("<b>Microsoft 365 right after staging (D-108, D-109).</b> The real Entra and Graph code is already written and tested. Staging starts on stand-ins (dev sign-in, in-app mail outbox) behind the same interfaces, and switches to Microsoft 365 as soon as IT completes the checklist in 1J. Both stand-ins are marked <b>replace before go-live</b>, and production refuses to start with them.",
     "<b>Microsoft 365 بعد بيئة الاختبار مباشرة (D-108، D-109).</b> شيفرة Entra وGraph الفعلية مكتوبة ومختبرة. وتبدأ بيئة الاختبار ببديلين مؤقتين (دخول تجريبي، وصندوق بريد صادر داخل التطبيق) لهما الواجهات نفسها، ثم تنتقل إلى Microsoft 365 حالما تُتم تقنية المعلومات قائمة المرحلة 1J. وكلا البديلين موسوم بعبارة <b>يُستبدل قبل الإطلاق</b>، وترفض بيئة الإنتاج أن تبدأ بأي منهما."),
    ("<b>Portable hosting (D-15, D-108).</b> Railway now, AWS later: one Docker image, plain PostgreSQL, S3-compatible storage, every setting in environment variables, no Railway-only features.",
     "<b>استضافة قابلة للنقل (D-15، D-108).</b> Railway الآن وAWS لاحقًا: صورة Docker واحدة، وPostgreSQL عادية، وتخزين متوافق مع S3، وكل الإعدادات في متغيرات البيئة، ولا ميزات خاصة بـ Railway."),
    ("<b>Screens with the API.</b> Phone screens for each flow are built in the same phase as its API, so the G-5 timings are proven early. GodUI is used where it has a component, plain shadcn/ui otherwise, all skinned with the Almiras tokens set up in 1A (D-57).",
     "<b>الشاشات مع الواجهة البرمجية.</b> تُبنى شاشات الجوال لكل إجراء في مرحلة واجهته البرمجية نفسها، فتُقاس أزمنة G-5 مبكرًا. ونستخدم GodUI حيث يوجد المكون، وshadcn/ui العادية فيما سواه، وكلها بمتغيرات المراس التي أُعدّت في 1A ‏(D-57)."),
    ("<b>Small and shippable.</b> A phase is merged only when its exit criteria pass on staging and nothing that worked before breaks.",
     "<b>صغيرة وقابلة للتسليم.</b> لا تُدمج مرحلة إلا إذا تحققت شروط إنجازها على بيئة الاختبار، دون أن يتعطل شيء كان يعمل."),
    ("<b>Reviews at the gates.</b> The senior full-stack engineer reviews every phase; the cybersecurity auditor reviews 1A to 1C (sign-in, codes, keys, secrets, files) and each release; the UI/UX reviewer reviews the first screens of each release.",
     "<b>المراجعة عند البوابات.</b> يراجع المهندس الأول كل مرحلة، ويراجع مدقق الأمن السيبراني المراحل من 1A إلى 1C (الدخول والرموز والمفاتيح والأسرار والملفات) وكل إطلاق، ويراجع مراجع الواجهات أول شاشات كل إطلاق."),
    ("<b>No secrets in the repository.</b> Configuration comes from environment variables (listed below); real values live in Railway's secret store, and each service gets only its own.",
     "<b>لا أسرار في المستودع البرمجي.</b> تأتي الإعدادات من متغيرات البيئة المذكورة أدناه، وتُحفظ قيمها الفعلية في خزنة الأسرار لدى Railway، ولا تصل كل خدمة إلا متغيراتها."),
]

# Each phase: id, release, title, goal, depends, scope[], prd ids, exit[], tests[], demo, needs[]
PHASES = [
    {
        "id": "1A", "release": "R1",
        "title": ("Foundation", "الأساس"),
        "goal": ("The skeleton every later phase builds on, with nothing needed from outside the team: repository, API, three databases, sessions, codes, audit log, events and CI.",
                 "الهيكل الذي تقوم عليه المراحل التالية، دون حاجة إلى أحد من خارج الفريق: المستودع البرمجي، والواجهة البرمجية، وقواعد البيانات الثلاث، والجلسات، والرموز، وسجل التدقيق، والأحداث، والتكامل المستمر."),
        "depends": ("Nothing. Built 7 Dec 2026; phase review passed with changes, all applied (docs/review-build-1a.html).",
                    "لا شيء. بُنيت في 7 ديسمبر 2026، واجتازت مراجعة المرحلة بتعديلات طُبّقت كلها (docs/review-build-1a.html)."),
        "scope": [
            ("pnpm monorepo: <code>app/api</code> (TypeScript, Fastify), <code>app/contracts</code> (shared zod schemas), <code>app/infra</code> (Docker Compose and database init SQL). Web app and document service join in later phases.",
             "مستودع pnpm واحد: <code>app/api</code> ‏(TypeScript وFastify)، و<code>app/contracts</code> ‏(مخططات zod مشتركة)، و<code>app/infra</code> ‏(Docker Compose وSQL تهيئة قواعد البيانات). ويُضاف تطبيق الواجهة وخدمة المستندات في مراحل لاحقة."),
            ("Databases <code>platform</code>, <code>procurement</code>, <code>store</code>, each with an owner role (migrations only) and an application role (no DELETE; insert and select only on audit); plain SQL migrations, forward-only, under an advisory lock.",
             "قواعد البيانات <code>platform</code> و<code>procurement</code> و<code>store</code>، لكل منها مستخدم مالك (للترحيل فقط) ومستخدم للتطبيق (دون حذف، وإضافة وقراءة فقط على التدقيق)، وترحيلات SQL عادية تسير إلى الأمام فقط تحت قفل استشاري."),
            ("Platform data: the eight companies with codes and versioned settings, platform mailboxes, departments, projects, users matched on tenant ID and object ID, roles across companies.",
             "بيانات المنصة: الشركات الثماني برموزها وإعدادات بإصدارات، وصناديق بريد المنصة، والإدارات، والمشاريع، والمستخدمون بمعرّف المستأجر ومعرّف الحساب، والأدوار عبر الشركات."),
            ("Sign-in flow (OpenID Connect, PKCE, state, nonce, tenant check, registered users only) tested against a local mock provider; server-side sessions with hashed IDs, <code>__Host-</code> cookies, 8-hour idle and 12-hour absolute limits; CSRF and Origin checks.",
             "مسار الدخول (OpenID Connect مع PKCE وstate وnonce، والتحقق من المستأجر، وللمسجلين فقط) مختبرًا مقابل مزود تجريبي محلي، وجلسات في الخادم بمعرّفات محفوظة ببصماتها، وملفات <code>__Host-</code>، وحدّا ثماني ساعات للخمول واثنتي عشرة ساعة مطلقة، والتحقق من CSRF والمصدر."),
            ("Email code service with the full rules (HMAC with pepper, constant-time check, 10 minutes, single use, binding, 5 tries and 15-minute lock, 30-second resend, 5 codes an hour); new-device code and 30-day trusted devices.",
             "خدمة رموز البريد بكامل قواعدها (HMAC مع مفتاح سري، ومقارنة بزمن ثابت، وعشر دقائق، ولمرة واحدة، والربط، وخمس محاولات ثم إيقاف ربع ساعة، وإعادة الإرسال بعد ثلاثين ثانية، وخمسة رموز في الساعة)، ورمز الجهاز الجديد واعتماد الجهاز ثلاثين يومًا."),
            ("Insert-only, hash-chained audit log, inserts serialised with an advisory lock, blocking trigger, verify command.",
             "سجل تدقيق يقبل الإضافة فقط بقيود مسلسلة ببصمات، تُضاف تحت قفل استشاري، مع مشغّل يمنع التعديل، وأمر للتحقق."),
            ("Per-module <code>business_event</code>, outbox and inbox; outbox dispatcher that claims rows with a lease, runs handlers outside the transaction with a timeout, keeps each aggregate's events in order, and retries with back-off. Codes are emailed directly, never through the outbox, so no code is stored in clear (SEC2-05).",
             "جداول <code>business_event</code> والصادر والوارد في كل وحدة، ومُرسِل للصادر يحجز السطور بمهلة، ويشغّل المعالجات خارج العملية مع حد زمني، ويحفظ ترتيب أحداث الكيان الواحد، ويعيد المحاولة بفواصل متزايدة. أما الرموز فتُرسل بالبريد مباشرة دون المرور بالصادر، فلا يُحفظ رمز مكشوف (SEC2-05)."),
            ("Company settings and mailboxes versioned through the API; departments and projects; history tables protected by column-level grants; per-IP rate limits on sign-in and codes; staging guards (APP_ENV).",
             "إعدادات الشركات وصناديق البريد بإصدارات عبر الواجهة البرمجية، والإدارات والمشاريع، وحماية جداول السجل بصلاحيات على مستوى العمود، وحدود لكل عنوان IP على الدخول والرموز، وضوابط بيئة الاختبار (APP_ENV)."),
            ("Web app scaffold (D-57): Vite, React, Tailwind CSS v4 with the Almiras design system as theme tokens, GodUI button and input, shadcn/ui card and label, Lucide icons, English and Arabic with right-to-left, reduced motion respected; a temporary sign-in and device-check shell to exercise the API. Real screens still pass the UI/UX gate first.",
             "هيكل تطبيق الواجهة (D-57): Vite وReact وTailwind CSS v4 بنظام تصميم المراس متغيراتٍ للمظهر، وزر وحقل إدخال من GodUI، وبطاقة وعنوان حقل من shadcn/ui، وأيقونات Lucide، بالعربية والإنجليزية ومن اليمين لليسار، مع احترام تقليل الحركة، وواجهة مؤقتة للدخول وتأكيد الجهاز لتجربة الواجهة البرمجية. أما الشاشات الفعلية فتمر أولًا ببوابة الواجهات."),
            ("Security headers and CSP, log redaction of codes, tokens and cookies, <code>/health</code> and <code>/ready</code>.",
             "ترويسات الأمان وسياسة مصادر المحتوى، وحجب الرموز وملفات الجلسة من السجلات، ونقطتا <code>/health</code> و<code>/ready</code>."),
            ("GitHub Actions pinned to commit SHAs: dependency audit, lint, type check, tests against PostgreSQL, the compiled migration job on an empty server, gitleaks and CodeQL.",
             "GitHub Actions مثبتة على معرّفات الإصدارات: فحص الحزم، والفحص، والتحقق من الأنواع، والاختبارات على PostgreSQL، وتشغيل مهمة الترحيل المبنية على خادم فارغ، وgitleaks وCodeQL."),
        ],
        "prd": "PLT-01 and PLT-02 (against a mock provider), PLT-03, PLT-04, PLT-05 (landing rule), PLT-12, PLT-15 (departments, projects), SEC-02, SEC-03, SEC-07, SEC-09, SEC-10, SEC-11, NFR-06, NFR-09, NFR-10",
        "exit": [
            ("Migrations run from empty on all three databases; one module's role cannot connect to another database.", "تعمل الترحيلات من الصفر على القواعد الثلاث، ولا يتصل مستخدم وحدة بقاعدة وحدة أخرى."),
            ("Sign-in against the mock provider: registered user in, unregistered user and outside tenant refused, wrong nonce refused.", "الدخول مقابل المزود التجريبي: يدخل المسجّل، ويُرفض غير المسجّل ومن هو خارج المستأجر، ويُرفض nonce الخاطئ."),
            ("Code rules hold; the audit chain verifies; update and delete on audit rows fail.", "تصمد قواعد الرمز، وتُتحقق سلسلة التدقيق، ويفشل تعديل قيودها وحذفها."),
            ("CI is green.", "كل فحوص التكامل المستمر ناجحة."),
        ],
        "tests": [
            ("Unit: codes, sessions, hash chain, landing rule, settings versioning, canonical JSON.", "وحدات: الرموز، والجلسات، وسلسلة البصمات، وقاعدة أول شاشة، وإصدارات الإعدادات، وJSON الموحّد."),
            ("Integration on real PostgreSQL: migrations, isolation, audit trigger, outbox retry, company scoping.", "تكامل على PostgreSQL حقيقية: الترحيلات، والعزل، ومشغّل التدقيق، وإعادة محاولة الصادر، وتقييد الشركة."),
            ("Sign-in flow end to end against a mock OpenID provider.", "مسار الدخول من طرف إلى طرف مقابل مزود OpenID تجريبي."),
        ],
        "demo": ("The test suite running in CI, and a walkthrough of the sign-in and code flow on a local stack.", "تشغيل الاختبارات في التكامل المستمر، وجولة في مسار الدخول والرموز على بيئة محلية."),
        "needs": [

        ],
    },
    {
        "id": "1B", "release": "R1",
        "title": ("Staging on Railway, with stand-ins for Microsoft 365", "بيئة الاختبار على Railway ببدائل مؤقتة عن Microsoft 365"),
        "goal": ("The system runs on a Railway staging environment from the same portable image that will later run on AWS. Until Microsoft 365 is connected right after (1J, D-109), it signs in and sends email through stand-ins behind the same interfaces (D-108).",
                 "يعمل النظام على بيئة اختبار في Railway من الصورة نفسها القابلة للنقل التي تعمل لاحقًا على AWS. وحتى يُربط بـ Microsoft 365 ‏(1J) يعمل الدخول والبريد ببدائل مؤقتة لها الواجهات نفسها (D-108)."),
        "depends": ("1A, and Mohamed's go-ahead to create the Railway project (D-109; see the Railway set-up below).", "1A، وموافقة محمد على إنشاء مشروع Railway ‏(D-109، وانظر إعداد Railway أدناه)."),
        "scope": [
            ("<b>Replace before go-live:</b> dev sign-in (AUTH_PROVIDER=dev) behind the same session and role model as the Entra sign-in: registered users only, a shared staging passphrase, and the same new-device email code. Built 7 Dec 2026.",
             "<b>يُستبدل قبل الإطلاق:</b> الدخول التجريبي (AUTH_PROVIDER=dev) بنموذج الجلسات والأدوار نفسه الذي يستخدمه الدخول عبر Entra: للمستخدمين المسجّلين فقط، وبعبارة مرور مشتركة لبيئة الاختبار، وبرمز البريد نفسه للجهاز الجديد. بُني في 7 ديسمبر 2026."),
            ("<b>Replace before go-live:</b> in-app mail outbox (MAIL_TRANSPORT=outbox): messages are stored and each user reads their own, signing codes included, in a test mailbox inside the app. Built 7 Dec 2026.",
             "<b>يُستبدل قبل الإطلاق:</b> صندوق البريد الصادر داخل التطبيق (MAIL_TRANSPORT=outbox): تُحفظ الرسائل ويقرأ كل مستخدم رسائله، ومنها رموز التوقيع، في صندوق تجريبي داخل التطبيق. بُني في 7 ديسمبر 2026."),
            ("Production refuses to start with either stand-in or a mock sign-in provider: APP_ENV is required, the production address erp.almiras.com only runs APP_ENV=production, and a database that has run production refuses the stand-ins for good (security check D108-SEC-01, applied); tests prove each case.",
             "ترفض بيئة الإنتاج أن تبدأ بأي من البديلين أو بمزود دخول تجريبي: APP_ENV إلزامي، والعنوان erp.almiras.com لا يعمل إلا مع APP_ENV=production، وقاعدة البيانات التي عملت عليها بيئة الإنتاج ترفض البديلين نهائيًا (فحص الأمن D108-SEC-01، وقد طُبّق)، وتثبت الاختبارات كل حالة."),
            ("Staging holds made-up data only (PG-9): with the stand-ins, the passphrase is the only lock on every account. The passphrase changes whenever a member leaves; staging documents get their own TEST seal certificate and a \"STAGING, no legal effect\" watermark from 1C (D108-SEC-02).",
             "لا تحمل بيئة الاختبار إلا بيانات مصطنعة (PG-9)، فمع البديلين تكون عبارة المرور القفل الوحيد على كل الحسابات. وتتغير العبارة كلما غادر عضو، وتحصل مستندات بيئة الاختبار على شهادة ختم تجريبية خاصة بها وعلامة مائية «بيئة اختبار، بلا أثر نظامي» من 1C ‏(D108-SEC-02)."),
            ("The real Microsoft 365 code, written and tested now with fakes: Entra sign-in (built in 1A) and the Graph sendMail adapter with a certificate and no copy in Sent Items (built 7 Dec 2026). One setting each switches them on in 1J.",
             "شيفرة Microsoft 365 الفعلية، مكتوبة ومختبرة الآن ببدائل وهمية: الدخول عبر Entra (بُني في 1A)، ومحوّل الإرسال عبر Graph بشهادة ودون نسخة في «العناصر المرسلة» (بُني في 7 ديسمبر 2026). ويُشغَّل كل منهما بإعداد واحد في 1J."),
            ("One Docker image for the API and the web app (same origin), a separate migration service with the owner credentials only, plain PostgreSQL, settings in environment variables, no Railway-only features; uptime monitor and error tracking.",
             "صورة Docker واحدة للواجهة البرمجية وتطبيق الواجهة (من المصدر نفسه)، وخدمة ترحيل مستقلة وحدها تحمل بيانات المالك، وPostgreSQL عادية، والإعدادات في متغيرات البيئة، ولا ميزات خاصة بـ Railway، ومراقبة الإتاحة، وتتبع الأخطاء."),
        ],
        "prd": "PLT-01 and PLT-10 (adapters), SEC-12, NFR-04 (monitor), NFR-09, NFR-10",
        "exit": [
            ("Mohamed opens the staging address, signs in with the test passphrase, reads his device code in the test mailbox and sees his role and companies.", "يفتح محمد عنوان بيئة الاختبار، ويدخل بعبارة المرور التجريبية، ويقرأ رمز جهازه في الصندوق التجريبي، ويرى دوره وشركاته."),
            ("The cybersecurity auditor confirms the dev sign-in cannot be switched on in production (checked 7 Dec 2026: conditional pass; its three code findings are fixed and tested).", "يؤكد مدقق الأمن السيبراني أن الدخول التجريبي لا يمكن تشغيله في الإنتاج (فُحص في 7 ديسمبر 2026: اجتياز بشروط، وأُصلحت ملاحظاته الثلاث على الشيفرة واختُبرت)."),
            ("Every push to the branch deploys to staging; the migration service runs first.", "ينشر كل دفع إلى الفرع على بيئة الاختبار، وتعمل خدمة الترحيل أولًا."),
        ],
        "tests": [
            ("Configuration guards, dev sign-in, mailbox privacy, Graph adapter against a fake Graph (in CI); smoke tests on staging after each deploy.", "ضوابط الإعداد، والدخول التجريبي، وخصوصية الصندوق، ومحوّل Graph مقابل Graph وهمي (في التكامل المستمر)، واختبارات سريعة على بيئة الاختبار بعد كل نشر."),
        ],
        "demo": ("Mohamed signs in on staging from his phone in Arabic, using the stand-ins.", "يدخل محمد إلى بيئة الاختبار من جواله بالعربية، بالبدائل المؤقتة."),
        "needs": [
            ("Go-ahead to create the Railway project as described below (nothing is created on Railway without it).", "الموافقة على إنشاء مشروع Railway كما هو موصوف أدناه (لا يُنشأ شيء على Railway دونها)."),
        ],
    },
    {
        "id": "1J", "release": "R1, R2",
        "title": ("Connect Microsoft 365", "الربط مع Microsoft 365"),
        "goal": ("Right after staging is live on Railway, switch sign-in and email from the stand-ins to the group's Microsoft 365 tenant (D-109). The code is already written and tested; this phase is configuration, linking users and checks.",
                 "بعد أن تعمل بيئة الاختبار على Railway مباشرة، يُنقل الدخول والبريد من البدائل المؤقتة إلى حساب Microsoft 365 للمجموعة (D-109). الشيفرة مكتوبة ومختبرة، وهذه المرحلة إعداد، وربط للمستخدمين، وفحوص."),
        "depends": ("1B (staging live on Railway), and IT completing steps 1 to 4. Runs before 1C; the build phases after it run on Microsoft 365 (D-109).", "1B (بيئة الاختبار تعمل على Railway)، وإتمام تقنية المعلومات للخطوات من 1 إلى 4. وتسبق 1C، فتعمل مراحل البناء بعدها على Microsoft 365 ‏(D-109)."),
        "scope": [
            ("1. IT creates the sign-in app registration in Entra ID: single tenant, redirect URIs https://staging-address/auth/callback and https://erp.almiras.com/auth/callback, ID token with email, preferred_username and amr. Gives us the tenant ID and client ID; the client credential goes straight into Railway's secret store.",
             "1. تُنشئ تقنية المعلومات تسجيل تطبيق الدخول في Entra ID: لمستأجر واحد، وروابط العودة https://عنوان-بيئة-الاختبار/auth/callback وhttps://erp.almiras.com/auth/callback، ورمز هوية يحمل email وpreferred_username وamr. وتعطينا معرّف المستأجر ومعرّف التطبيق، ويدخل سر التطبيق مباشرة في خزنة Railway."),
            ("2. IT creates a Conditional Access policy that requires MFA for this app (PG-8).",
             "2. تُنشئ تقنية المعلومات سياسة وصول مشروط تفرض التحقق متعدد العوامل على هذا التطبيق (PG-8)."),
            ("3. IT creates the shared mailboxes erp@, pr@ and store@almiras.com, with no delegates.",
             "3. تُنشئ تقنية المعلومات صناديق البريد المشتركة erp@ وpr@ وstore@almiras.com، دون مفوَّضين."),
            ("4. IT creates a second app registration for mail with a certificate (no secret), and grants Mail.Send only through Exchange Online RBAC for Applications, scoped to those three mailboxes. Mail.Send is never consented in Entra.",
             "4. تُنشئ تقنية المعلومات تسجيل تطبيق ثانيًا للبريد بشهادة (دون سر)، وتمنحه صلاحية Mail.Send عبر RBAC for Applications في Exchange Online فقط، محصورة في الصناديق الثلاثة. ولا تُمنح Mail.Send بموافقة في Entra أبدًا."),
            ("5. We run the cut-over once (cli/cutover-m365: ends every session and trusted device from the dev sign-in and deletes the test mail), set ENTRA_* and GRAPH_* on staging, switch AUTH_PROVIDER=entra and MAIL_TRANSPORT=graph, and remove DEV_SIGNIN_SECRET. The server refuses to start on Microsoft 365 until the cut-over has run (D108-SEC-03).",
             "5. نشغّل أمر الانتقال مرة واحدة (cli/cutover-m365: ينهي كل جلسة وكل جهاز معتمد من الدخول التجريبي، ويحذف البريد التجريبي)، ثم نضبط متغيرات ENTRA_* وGRAPH_* على بيئة الاختبار، ونحوّل AUTH_PROVIDER إلى entra وMAIL_TRANSPORT إلى graph، ونحذف DEV_SIGNIN_SECRET. ولا يبدأ الخادم على Microsoft 365 قبل تشغيل أمر الانتقال (D108-SEC-03)."),
            ("6. The super admin links each registered user to their Microsoft 365 account through directory search, built in this phase: it sets the tenant ID and object ID, shows the account's UPN next to the stored email and requires them to match, is audited, and the user confirms with a code to the stored email on first sign-in. Never linked automatically by email (D108-SEC-04).",
             "6. يربط المشرف العام كل مستخدم مسجّل بحسابه في Microsoft 365 عبر البحث في الدليل، وتُبنى أداته في هذه المرحلة: تضبط معرّف المستأجر ومعرّف الحساب، وتعرض اسم الدخول (UPN) بجانب البريد المحفوظ وتشترط تطابقهما، ويُسجَّل الربط في التدقيق، ويؤكد المستخدم برمز يصل إلى بريده المحفوظ عند أول دخول. ولا ربط تلقائي بالبريد أبدًا (D108-SEC-04)."),
            ("7. Checks: real tokens carry amr with mfa; a send from a mailbox outside the scope is refused; no copy in Sent Items; disabled accounts lose access overnight. From the 1A review: move the sign-in app to a certificate (private_key_jwt).",
             "7. الفحوص: الرموز الفعلية تحمل amr بقيمة mfa، ويُرفض الإرسال من صندوق خارج النطاق، ولا نسخة في «العناصر المرسلة»، ويفقد الحساب الموقوف صلاحيته خلال الليل. ومن مراجعة 1A: نقل تطبيق الدخول إلى شهادة (private_key_jwt)."),
        ],
        "prd": "PLT-01, PLT-02, PLT-04 (directory), PLT-10, SEC-04",
        "exit": [
            ("Mohamed signs in on staging with his Microsoft 365 account; an unregistered colleague is refused.", "يدخل محمد إلى بيئة الاختبار بحساب Microsoft 365، ويُرفض زميل غير مسجّل."),
            ("The device code arrives from erp@ and no copy stays in its Sent Items.", "يصل رمز الجهاز من erp@ ولا تبقى منه نسخة في «العناصر المرسلة»."),
            ("Production starts only with AUTH_PROVIDER=entra and MAIL_TRANSPORT=graph.", "لا تبدأ بيئة الإنتاج إلا بـ AUTH_PROVIDER=entra وMAIL_TRANSPORT=graph."),
        ],
        "tests": [("The Entra and Graph tests already in CI, plus the checks in step 7 on staging.", "اختبارات Entra وGraph الموجودة في التكامل المستمر، وفحوص الخطوة 7 على بيئة الاختبار.")],
        "demo": ("The same staging app, now signing in with Microsoft 365 and sending real email from the function mailboxes.", "تطبيق بيئة الاختبار نفسه، يدخل الآن عبر Microsoft 365 ويرسل بريدًا فعليًا من صناديق الوظائف."),
        "needs": [
            ("IT time for steps 1 to 4 now; back from IT: the tenant ID, the sign-in client ID and the mail client ID (not secret, can be sent in chat). The client secret, certificate and private key go straight into Railway variables, never into chat or the repository.", "وقت تقنية المعلومات للخطوات من 1 إلى 4 الآن، ونحتاج منها: معرّف المستأجر، ومعرّف تطبيق الدخول، ومعرّف تطبيق البريد (ليست سرية، ويمكن إرسالها في المحادثة). أما سر التطبيق والشهادة والمفتاح الخاص فتدخل مباشرة في متغيرات Railway، ولا تدخل المحادثة ولا المستودع."),
        ],
    },
    {
        "id": "1C", "release": "R1",
        "title": ("Signing and documents", "التوقيع والمستندات"),
        "goal": ("Everything a signature needs, ready before any business flow uses it.", "كل ما يحتاجه التوقيع، جاهزًا قبل أن يستخدمه أي إجراء."),
        "depends": ("1A (1B for real emails).", "1A (و1B للبريد الفعلي)."),
        "scope": [
            ("Files: S3-compatible storage, ClamAV, type by content, PDF cleaning, pixel limits, no SVG, 5-minute links, location data stripped; sealed files in an off-platform bucket with object lock.", "الملفات: تخزين متوافق مع S3، وClamAV، ومعرفة النوع من المحتوى، وتنظيف ملفات PDF، وحد للبكسلات، ورفض SVG، وروابط لخمس دقائق، وإزالة بيانات الموقع، والملفات المختومة في حاوية خارجية مقفلة ضد التعديل."),
            ("Signature profile: drawn or photographed, background removed, every version kept.", "صورة التوقيع: مرسومة أو مصوّرة، تُزال خلفيتها، وتُحفظ كل إصداراتها."),
            ("Signing service: statement, bound code, state re-check, evidence with the full fingerprint, immutable evidence; separation of steps; delegation backend with its limits.", "خدمة التوقيع: الإقرار، والرمز المرتبط، وإعادة التحقق من الحالة، ودليل التوقيع بالبصمة الكاملة، وأدلة لا تتغير، والفصل بين الخطوات، والجزء الخلفي للتفويض بضوابطه."),
            ("Document service (Python) from the prototype, without its three unsafe behaviours: it receives the fingerprint, uses random verification tokens and never seals without a timestamp. Paginated request PDF with the pending fixes (\"Applicant\", status \"With procurement\", draft watermark, seal footer only on the final, \"on behalf of\", lines to buy only, D-46 separator), embedded attachments, JavaScript off and network blocked.", "خدمة المستندات (Python) منقولة من النموذج دون سلوكياته الثلاثة غير الآمنة: تستلم البصمة، وتستخدم رموز تحقق عشوائية، ولا تختم دون ختم زمني أبدًا. وملف الطلب بترقيم صفحات حقيقي مع التعديلات المعلّقة («مقدّم الطلب»، والحالة «لدى المشتريات»، وعلامة المسودة، وحاشية الختم في النهائي فقط، و«نيابة عن»، وبنود الشراء فقط، والفاصل العمودي D-46)، والمرفقات المضمّنة، والبرامج النصية معطلة والشبكة محجوبة."),
            ("Sealing per company behind a signer interface, keys as sealed variables on the document service only, offline escrow, two timestamp servers, PAdES B-LT, SHA-256 stored.", "الختم لكل شركة عبر واجهة توقيع، والمفاتيح متغيرات محمية على خدمة المستندات وحدها، مع نسخة احتياطية دون اتصال، وخدمتان للختم الزمني، ومستوى PAdES B-LT، وحفظ بصمة SHA-256."),
            ("Verification page API: random server-side tokens, public summary, hash comparison from the browser, rate limits.", "واجهة صفحة التحقق: رموز عشوائية محفوظة في الخادم، وملخص للجميع، ومقارنة بصمة من المتصفح، وحدود للمحاولات."),
            ("From the 1A review: daily signed anchor of the audit chain head in the off-platform bucket, checked by the verify command (B1A-SEC-03); an archive job for delivered outbox and inbox rows, run by the owner role (B1A-ENG-15).",
             "من مراجعة 1A: تثبيت يومي موقّع لرأس سلسلة التدقيق في الحاوية الخارجية، يفحصه أمر التحقق (B1A-SEC-03)، ومهمة أرشفة لسطور الصادر والوارد المُسلَّمة يشغّلها المستخدم المالك (B1A-ENG-15)."),
        ],
        "prd": "PLT-06 (backend), PLT-07, PLT-08, PLT-11, PLT-14, PLT-17, DOC-01, DOC-03, DOC-05, SEC-05, SEC-06",
        "exit": [
            ("Golden PDF tests pass for 1, 25 and 120 lines, with and without embedded attachments.", "تنجح الاختبارات المرجعية لملفات من بند واحد و25 بندًا و120 بندًا، مع المرفقات المضمّنة ودونها."),
            ("With both timestamp servers down, nothing is sealed: the file is queued and an alert fires.", "حين تتعطل خدمتا الختم الزمني لا يُختم شيء: يدخل الملف قائمة الانتظار ويُطلق تنبيه."),
            ("A sealed sample validates in pyHanko; a changed copy shows \"does not match\".", "يجتاز الملف المختوم التحقق في pyHanko، وتظهر النسخة المعدّلة «غير مطابق»."),
            ("An EICAR file and a PDF with JavaScript are rejected or cleaned.", "يُرفض ملف EICAR، ويُنظَّف ملف PDF يحمل برنامجًا نصيًا أو يُرفض."),
        ],
        "tests": [
            ("Contract tests between the API and the document service.", "اختبارات عقود بين الواجهة البرمجية وخدمة المستندات."),
            ("Fingerprint vectors: the same data always gives the same hash; any rendered field changes it.", "حالات اختبار للبصمة: البيانات نفسها تعطي البصمة نفسها دائمًا، وأي حقل ظاهر يغيّرها."),
        ],
        "demo": ("Mohamed draws his signature, signs a sample request with a code, opens the sealed PDF with page numbers and an embedded drawing, and checks it on the verification page.", "يرسم محمد توقيعه، ويوقّع طلبًا تجريبيًا برمز، ويفتح الملف المختوم بأرقام صفحاته ورسم مضمّن، ثم يتحقق منه في صفحة التحقق."),
        "needs": [
            ("Who holds the offline escrow copy of the seal keys (PG-8).", "من يحتفظ بالنسخة الاحتياطية لمفاتيح الختم دون اتصال (PG-8)."),
            ("An S3 bucket outside Railway with object lock, for sealed files and backups.", "حاوية S3 خارج Railway مقفلة ضد التعديل، للملفات المختومة والنسخ الاحتياطية."),
        ],
    },
    {
        "id": "1D", "release": "R1",
        "title": ("Catalogue, ledger and import", "دليل الأصناف والدفتر والاستيراد"),
        "goal": ("The store module's core, loaded from today's Excel register, with the stock list and item card people will use every day.", "قلب وحدة المستودع، محمّلًا من سجل Excel الحالي، مع قائمة المخزون وبطاقة الصنف اللتين يستخدمهما الناس يوميًا."),
        "depends": ("1A.", "1A."),
        "scope": [
            ("Items, aliases, units and categories, locations and zones, parties (including \"Stock correction\"), condition values.", "الأصناف، والأسماء البديلة، والوحدات وفئاتها، والمواقع والمناطق، والأطراف (ومنها «تصحيح مخزون»)، وقيم حالة المادة."),
            ("Ledger and balances by item, location, owner and condition; reserved kept on the balance row with a check against on hand; rows locked in key order; moving average per item and owner.", "الدفتر والأرصدة حسب الصنف والموقع والمالك والحالة، والمحجوز في سطر الرصيد مع قيد يمنعه من تجاوز الرصيد، وقفل السطور بترتيب ثابت، والمتوسط المتحرك لكل صنف ومالك."),
            ("Search with normalised Arabic and trigram matching.", "البحث مع توحيد الحروف العربية والبحث التقريبي."),
            ("Excel import with mapping, checks, preview, opening balances, repeat import with per-field differences; quantities only until the first posted note.", "الاستيراد من Excel بربط الأعمدة والفحص والمعاينة والأرصدة الافتتاحية، والاستيراد المكرر بفروقات لكل حقل، والكميات حتى أول إيصال مُرحَّل فقط."),
            ("Stock on hand list and item card, with Excel export; merge by alias.", "قائمة المخزون الحالي وبطاقة الصنف مع التصدير إلى Excel، والدمج بالأسماء البديلة."),
            ("Admin import screen and store stock screens (phone first).", "شاشة الاستيراد للمشرف وشاشات المخزون للمستودع (للجوال أولًا)."),
        ],
        "prd": "ST-01 to ST-07, ST-16, ST-19, PLT-15 (merge), PR-02 (search), INT-01, INT-09",
        "exit": [
            ("Lizam's Excel register imported (made-up data on staging until it is hardened, PG-9); Mohamed reviews the preview and rejected rows.", "يُستورد سجل Excel للزام (ببيانات مصطنعة على بيئة الاختبار حتى تُحصَّن، PG-9)، ويراجع محمد المعاينة والصفوف المرفوضة."),
            ("Importing the same file again reports no differences.", "استيراد الملف نفسه مرة أخرى يعطي «لا توجد فروقات»."),
            ("Search answers within 500 ms at the 95th percentile on 20,000 items.", "يعود البحث في أقل من نصف ثانية عند المئين 95 على 20,000 صنف."),
        ],
        "tests": [
            ("Property test: the balance at any past date equals the sum of ledger lines up to it.", "اختبار خصائص: الرصيد في أي تاريخ سابق يساوي مجموع سطور الدفتر حتى ذلك التاريخ."),
            ("Moving average with decimals to 4 places; Arabic search cases (hamza, taa marbuta, alef maqsura, Arabic-Indic digits).", "المتوسط المتحرك بأربع خانات عشرية، وحالات البحث العربي (الهمزة، والتاء المربوطة، والألف المقصورة، والأرقام الهندية)."),
        ],
        "demo": ("Mohamed opens the stock list on his phone after one import, finds \"اسمنت\" by typing \"إسمنت\", and opens its item card.", "يفتح محمد قائمة المخزون على جواله بعد استيراد واحد، ويجد «اسمنت» حين يكتب «إسمنت»، ويفتح بطاقة الصنف."),
        "needs": [
            ("Lizam's current inventory Excel file, and who owns cleaning it.", "ملف Excel الحالي لمخزون لزام، ومن يتولى تنظيفه."),
        ],
    },
    {
        "id": "1E", "release": "R1",
        "title": ("Store notes and store screens", "إيصالات المستودع وشاشاته"),
        "goal": ("Materials move in and out with signed notes, on a phone, without the procurement side.", "تدخل المواد وتخرج بإيصالات موقّعة من الجوال، دون جانب المشتريات."),
        "depends": ("1C and 1D.", "1C و1D."),
        "scope": [
            ("Goods received notes (owner, zone, condition, optional unit cost) and standalone material issue notes; stock corrections against the \"Stock correction\" party.", "إيصالات الاستلام (المالك، والمنطقة، والحالة، وسعر الوحدة الاختياري) وإيصالات الصرف المستقلة، وتصحيح المخزون مع الطرف «تصحيح مخزون»."),
            ("On-the-spot signing: name, finger signature, one photo after a PDPL notice, handover screen with no navigation, store manager confirms each note inside the signing window (at most 10 notes).", "التوقيع في الموقع: الاسم، والتوقيع بالإصبع، وصورة واحدة بعد إشعار حماية البيانات، وشاشة تسليم دون تنقل، ويؤكد أمين المستودع كل إيصال داخل نافذة التوقيع (عشرة إيصالات على الأكثر)."),
            ("Numbering at posting, immutable notes, correction by opposite note, returns and transfers, note PDFs (interim layout).", "الترقيم عند الترحيل، والإيصالات لا تتغير، والتصحيح بإيصال معاكس، والمرتجعات والتحويلات، وملفات الإيصالات (بتخطيط مؤقت)."),
            ("Store screens: app shell, right-to-left, role landing, notes, stock; standalone store mode.", "شاشات المستودع: هيكل التطبيق، والاتجاه من اليمين لليسار، وأول شاشة حسب الدور، والإيصالات، والمخزون، وتشغيل المستودع منفردًا."),
        ],
        "prd": "PLT-05, PLT-08a, PLT-13, ST-10 to ST-14, ST-18, DOC-02, NFR-01, NFR-07, NFR-08",
        "exit": [
            ("A delivery is received and an issue made on a phone, each with a sealed note; balances and item card match.", "يُستلم توريد ويُصرف إيصال على الجوال، ولكل منهما إيصال مختوم، وتتطابق الأرصدة وبطاقة الصنف."),
            ("Three notes with one code within 15 minutes; the handed-over screen cannot reach another note.", "ثلاثة إيصالات برمز واحد خلال ربع ساعة، ولا توصل الشاشة المسلَّمة إلى إيصال آخر."),
            ("UI/UX review of the store screens closed.", "إغلاق ملاحظات مراجعة الواجهات على شاشات المستودع."),
        ],
        "tests": [
            ("A note without name, signature or photo cannot post; gap-free numbers under concurrency.", "لا يُرحَّل إيصال دون الاسم أو التوقيع أو الصورة، والأرقام دون فجوات مع التزامن."),
            ("End-to-end tests at 360 px and 1280 px, English and Arabic.", "اختبارات شاملة على عرضي 360 و1280 بكسل، بالعربية والإنجليزية."),
        ],
        "demo": ("On a phone, the store manager receives a delivery: the driver signs with a finger, one photo is taken, the note is sealed and the stock updates.", "على الجوال يستلم أمين المستودع توريدًا: يوقّع السائق بإصبعه، وتُلتقط صورة واحدة، ويُختم الإيصال ويتحدث المخزون."),
        "needs": [
            ("The counterpart notice wording and who may see the photos (PG-7).", "نص الإشعار للطرف الآخر ومن يرى الصور (PG-7)."),
        ],
    },
    {
        "id": "1F", "release": "R1",
        "title": ("Store go-live (R1, Lizam)", "إطلاق المستودع (R1، لزام)"),
        "goal": ("Lizam's store works in the system for real.", "يعمل مستودع لزام في النظام فعليًا."),
        "depends": ("1A to 1E, and Microsoft 365 connected (1J).", "المراحل من 1A إلى 1E، والربط مع Microsoft 365 ‏(1J)."),
        "scope": [
            ("Production at erp.almiras.com with its own secrets and seal keys.", "بيئة الإنتاج بعنوان erp.almiras.com بأسرارها ومفاتيح ختمها."),
            ("Security review of R1; fixes for every critical and high finding.", "مراجعة أمنية لـ R1، ومعالجة كل ملاحظة حرجة أو عالية."),
            ("Nightly encrypted off-platform backups, daily audit chain anchor, a restore drill with reconciliation.", "نسخ احتياطي ليلي مشفّر خارج منصة الاستضافة، وتثبيت يومي لرأس سلسلة التدقيق، وتمرين استعادة مع فحص الاتساق."),
            ("Personal data register (SEC-08) and the e-signature policy adopted (D-02, Q-28).", "سجل البيانات الشخصية (SEC-08)، واعتماد سياسة التوقيع الإلكتروني (D-02، Q-28)."),
            ("Readiness checklist and UAT, then a two-week pilot.", "قائمة الجاهزية واختبار القبول، ثم تجربة لأسبوعين."),
        ],
        "prd": "NFR-02, NFR-03, NFR-04, NFR-05, SEC-01, SEC-08, SEC-12",
        "exit": [
            ("Every R1 Must requirement passes in production; no open critical or high finding; a restore drill recorded.", "يجتاز كل متطلب ضروري في R1 معياره في بيئة الإنتاج، ولا ملاحظة حرجة أو عالية مفتوحة، وتمرين استعادة موثّق."),
            ("UAT signed off by the named Lizam users; go or no-go by Mohamed.", "يوقّع مستخدمو لزام المحددون على اختبار القبول، ويقرر محمد الإطلاق."),
        ],
        "tests": [
            ("Load test at ten times the monthly volume; alert drill (mail, events, seal).", "اختبار حمل بعشرة أضعاف الحجم الشهري، وتمرين التنبيهات (البريد، والأحداث، والختم)."),
        ],
        "demo": ("Lizam's store issues its first real material issue note.", "يصدر مستودع لزام أول إيصال صرف فعلي."),
        "needs": [
            ("DNS for erp.almiras.com.", "سجلات DNS لعنوان erp.almiras.com."),
            ("Named Lizam users for UAT, and a support contact for the first weeks.", "أسماء مستخدمي لزام لاختبار القبول، وجهة دعم للأسابيع الأولى."),
            ("Legal review of the e-signature policy draft.", "مراجعة الإدارة القانونية لمسودة سياسة التوقيع الإلكتروني."),
        ],
    },
    {
        "id": "1G", "release": "R2",
        "title": ("Request and store check", "الطلب وفحص المخزون"),
        "goal": ("An applicant raises and signs a request on a phone; the store manager checks and signs it; stock is reserved.", "يرفع مقدّم الطلب طلبه ويوقّعه من الجوال، ويفحصه أمين المستودع ويوقّعه، وتُحجز الكميات."),
        "depends": ("1C and 1D (1F not required).", "1C و1D (ولا تشترط 1F)."),
        "scope": [
            ("Requests, revisions and line quantity buckets with database checks; request status derived from revisions; numbering at first signature by Riyadh year.", "الطلبات ونسخها وكميات البنود مع قيود قاعدة البيانات، وحالة الطلب مستمدة من نسخه، والترقيم عند أول توقيع بسنة الرياض."),
            ("State machine for the transitions up to the store check (T-01 to T-05), withdraw as a synchronous locked call.", "آلة الحالات للانتقالات حتى فحص المخزون (من T-01 إلى T-05)، والسحب طلب مباشر يقفل الفحص."),
            ("Store check owned by the store: confirm up to available, reservations against balances and the event in one transaction; procurement inbox; nightly reconciliation.", "فحص المخزون ملك للمستودع: التأكيد في حدود المتاح، والحجوزات على الأرصدة والحدث في عملية واحدة، وصندوق وارد للمشتريات، ومطابقة ليلية."),
            ("Applicant and stock check phone screens.", "شاشات الجوال لمقدّم الطلب ولفحص المخزون."),
        ],
        "prd": "PR-01, PR-02, PR-04 to PR-07, ST-08, ST-09 (create), PLT-09, INT-02, INT-03, INT-08, INT-10",
        "exit": [
            ("10 requested and 3 confirmed: 3 reserved, 7 to buy.", "طُلبت 10 وتأكدت 3: حُجزت 3 وبقيت 7 للشراء."),
            ("Two store managers signing against the same stock at once never over-reserve; withdraw racing a signature leaves one clear winner.", "توقيع أميني مستودع على المخزون نفسه في اللحظة نفسها لا يتجاوز الرصيد، وتسابق السحب مع التوقيع ينتهي بنتيجة واحدة واضحة."),
            ("A 5-line request on a phone in under 3 minutes; a 5-line stock check in under 2.", "طلب من خمسة بنود على الجوال في أقل من ثلاث دقائق، وفحص خمسة بنود في أقل من دقيقتين."),
        ],
        "tests": [
            ("Table-driven tests for every allowed and forbidden transition; line bucket checks.", "اختبارات مبنية على الجدول لكل انتقال مسموح وممنوع، وقيود كميات البند."),
            ("Contract tests; each event replayed twice changes nothing; numbering at 31 Dec 21:30 UTC.", "اختبارات العقود، وإعادة تمرير كل حدث مرتين لا تغيّر شيئًا، والترقيم في 31 ديسمبر الساعة 21:30 بتوقيت UTC."),
        ],
        "demo": ("Mohamed raises a request on his phone in Arabic; the store manager checks it on hers; Mohamed gets the email of what to collect.", "يرفع محمد طلبًا من جواله بالعربية، ويفحصه أمين المستودع على جواله، ويصل محمد بريد بما يستلمه."),
        "needs": [
            ("A deputy store signer for Lizam (PG-4).", "موقّع بديل لمستودع لزام (PG-4)."),
        ],
    },
    {
        "id": "1H", "release": "R2",
        "title": ("Procurement hand-off and returns", "التسليم للمشتريات والإرجاع"),
        "goal": ("Lines to buy reach procurement as a sealed PDF; procurement accepts or returns, whole or line by line.", "تصل بنود الشراء إلى المشتريات في ملف مختوم، فتقبلها المشتريات أو تُرجعها كاملة أو بندًا بندًا."),
        "depends": ("1G.", "1G."),
        "scope": [
            ("Procurement PDF and email from pr@; accept (T-06); whole and partial return (T-07, T-08) with carried reservations; one open correction draft; correct and resubmit; \"Stop request\" (T-09, T-10).", "ملف المشتريات وبريده من pr@، والقبول (T-06)، والإرجاع الكامل والجزئي (T-07، T-08) مع نقل الحجوزات، ومسودة تصحيح مفتوحة واحدة، والتصحيح وإعادة الإرسال، و«إيقاف الطلب» (T-09، T-10)."),
            ("Reassignment of a waiting step, separation of steps, deputy signer.", "إعادة إسناد الخطوة المنتظرة، والفصل بين الخطوات، والموقّع البديل."),
            ("Procurement screens; request lists and Excel export.", "شاشات المشتريات، وقوائم الطلبات والتصدير إلى Excel."),
        ],
        "prd": "PR-10 to PR-13, PR-15, PR-16, PLT-16, PLT-17, INT-04, DOC-04",
        "exit": [
            ("Returning 2 of 5 lines opens revision 02; its store check never reserves the same stock twice; a second return joins the same draft.", "إرجاع بندين من خمسة يفتح النسخة 02، ولا يحجز فحصها المخزون نفسه مرتين، والإرجاع الثاني ينضم إلى المسودة نفسها."),
            ("A whole return keeps the reservations; cancelling the correction releases them.", "الإرجاع الكامل يُبقي الحجوزات، وإلغاء التصحيح يفرج عنها."),
            ("The super admin cannot reassign a step to themselves.", "لا يعيد المشرف العام إسناد خطوة إلى نفسه."),
        ],
        "tests": [
            ("Scenario tests for every return and cancel path; request status precedence.", "اختبارات سيناريو لكل مسار إرجاع وإلغاء، وترتيب حالة الطلب."),
        ],
        "demo": ("Mohamed receives the sealed PDF of lines to buy from pr@, returns one line, corrects it, and accepts the rest.", "يصل محمد الملف المختوم ببنود الشراء من pr@، فيُرجع بندًا ويصححه، ويقبل الباقي."),
        "needs": [],
    },
    {
        "id": "1I", "release": "R2",
        "title": ("Collection, offline and request go-live (R2)", "الاستلام والعمل دون اتصال وإطلاق الطلبات (R2)"),
        "goal": ("Reserved materials are collected, requests close, site applicants work offline, and purchase requests go live at Lizam.", "تُستلم المواد المحجوزة، وتُغلق الطلبات، ويعمل مقدّمو الطلبات في المواقع دون اتصال، وتُطلق طلبات الشراء في لزام."),
        "depends": ("1E and 1H.", "1E و1H."),
        "scope": [
            ("Material issue notes from reservations; closing requests (T-11).", "إيصالات الصرف من الحجوزات، وإغلاق الطلبات (T-11)."),
            ("Reservation clock: day-10 reminder, day-14 Not collected, three choices with at most two re-reservations, automatic release 7 days later, store manager release with reason.", "مدة الحجز: تذكير في اليوم العاشر، و«لم يُستلم» في اليوم الرابع عشر، وثلاثة خيارات مع إعادة الحجز مرتين على الأكثر، والإفراج التلقائي بعد سبعة أيام، والإفراج بقرار أمين المستودع مع السبب."),
            ("Installable app with offline drafts, catalogue snapshot and provisional items; delegation screen; PDF at any stage.", "تطبيق قابل للتثبيت مع المسودات دون اتصال ونسخة من الدليل وأصناف مؤقتة، وشاشة التفويض، وملف PDF في أي مرحلة."),
            ("R2 readiness checklist, security review, UAT and pilot.", "قائمة جاهزية R2، والمراجعة الأمنية، واختبار القبول، والتجربة."),
        ],
        "prd": "PR-03, PR-14, PR-17, ST-09 (expiry), ST-11 (from reservation), PLT-06 (screen), INT-05, INT-07, ST-17 (Could)",
        "exit": [
            ("A reserved line is collected with a sealed note and the request closes.", "يُستلم بند محجوز بإيصال مختوم ويُغلق الطلب."),
            ("With the clock moved forward: reminder on day 10, choice on day 14, release on day 21.", "عند تقديم الساعة: التذكير في اليوم العاشر، والاختيار في الرابع عشر، والإفراج في الحادي والعشرين."),
            ("A draft written in flight mode survives and syncs; the first real Lizam request goes from applicant to accepted.", "تبقى المسودة المكتوبة في وضع الطيران وتُزامَن، ويمر أول طلب فعلي في لزام من مقدّمه حتى القبول."),
        ],
        "tests": [
            ("Clock-controlled tests for reservations in Riyadh calendar days; offline end-to-end test.", "اختبارات بساعة مضبوطة للحجوزات بأيام تقويم الرياض، واختبار شامل دون اتصال."),
        ],
        "demo": ("A site applicant writes a request offline, signs it back in signal, and collects the reserved materials the next day.", "يكتب مقدّم طلب في الموقع طلبه دون اتصال، ويوقّعه حين تعود التغطية، ويستلم المواد المحجوزة في اليوم التالي."),
        "needs": [
            ("Cutover rule for paper requests in progress and the starting number (PG-11).", "قاعدة الانتقال للطلبات الورقية الجارية ورقم البداية (PG-11)."),
        ],
    },
]

READINESS = [
    ("Company letterhead data for Lizam confirmed (legal names, commercial registration, address, logo).", "تأكيد بيانات ترويسة لزام (الاسم الرسمي، والسجل التجاري، والعنوان، والشعار)."),
    ("Every user registered with roles and companies; every signer has a saved signature before day one (D-71).", "تسجيل كل المستخدمين بأدوارهم وشركاتهم، وحفظ صورة توقيع لكل موقّع قبل اليوم الأول (D-71)."),
    ("Stock data cleaned and imported, preview signed off by the store manager.", "تنظيف بيانات المخزون واستيرادها، وتوقيع أمين المستودع على المعاينة."),
    ("A one-page bilingual guide per role; a 30-minute session per role.", "دليل من صفحة واحدة بالعربية والإنجليزية لكل دور، وجلسة نصف ساعة لكل دور."),
    ("UAT with named users and written pass or fail per scenario.", "اختبار قبول بمستخدمين محددين، ونتيجة مكتوبة لكل سيناريو بالنجاح أو الإخفاق."),
    ("Cutover: paper documents in progress finish on paper; system numbering starts at 0001 (working default PG-11).", "الانتقال: ما بدأ على الورق ينتهي على الورق، ويبدأ ترقيم النظام من 0001 (افتراض عمل PG-11)."),
    ("Pilot measure and go or no-go owner (Mohamed); support contact for the first four weeks.", "مقياس نجاح التجربة وصاحب قرار الإطلاق (محمد)، وجهة الدعم في الأسابيع الأربعة الأولى."),
]

# (variable, phase, purpose_en, purpose_ar, secret?)
ENV = [
    ("NODE_ENV", "1A", "development, test or production.", "development أو test أو production.", False),
    ("APP_BASE_URL", "1A", "Public URL of the app, e.g. https://erp.almiras.com.", "عنوان التطبيق العام، مثل https://erp.almiras.com.", False),
    ("APP_ENV", "1A", "Required: local, test, staging or production. Staging and production refuse a mock sign-in provider, file mail and MFA switched off; erp.almiras.com only runs production.", "local أو test أو staging أو production. وترفض بيئتا الاختبار والإنتاج المزود التجريبي والبريد في ملفات وإيقاف التحقق متعدد العوامل.", False),
    ("PORT, TRUST_PROXY_HOPS", "1A", "API port; number of proxy hops to trust for the client IP (Railway: 1).", "منفذ الواجهة البرمجية، وعدد الوكلاء الموثوقين لمعرفة عنوان IP للمستخدم (Railway: ‏1).", False),
    ("ALLOWED_EMAIL_DOMAINS", "1A", "Comma-separated domains users and mailboxes must belong to, e.g. almiras.com.", "النطاقات التي يجب أن ينتمي إليها بريد المستخدمين والصناديق، تفصل بينها فاصلة، مثل almiras.com.", False),
    ("ENTRA_REQUIRE_MFA", "1A", "true; refused as false on staging and production.", "true، ويُرفض false في بيئتي الاختبار والإنتاج.", False),
    ("DATABASE_URL_PLATFORM", "1A", "Platform database, application user.", "قاعدة المنصة بمستخدم التطبيق.", True),
    ("DATABASE_URL_PROCUREMENT", "1A", "Procurement database, application user.", "قاعدة المشتريات بمستخدم التطبيق.", True),
    ("DATABASE_URL_STORE", "1A", "Store database, application user.", "قاعدة المستودع بمستخدم التطبيق.", True),
    ("MIGRATION_DATABASE_URL_PLATFORM, _PROCUREMENT, _STORE", "1A", "Owner connections, set only on the migration job.", "اتصالات المستخدم المالك، تُضبط على مهمة الترحيل وحدها.", True),
    ("SESSION_SECRETS", "1A", "Comma-separated list (newest first) of at least 32 random bytes each, for signed cookies.", "قائمة تفصلها فواصل (الأحدث أولًا)، كل قيمة 32 بايتًا عشوائيًا على الأقل، لتوقيع ملفات تعريف الارتباط.", True),
    ("DEVICE_SECRETS", "1A", "Separate list for trusted-device tokens.", "قائمة مستقلة لرموز الأجهزة المعتمدة.", True),
    ("CODE_PEPPERS", "1A", "List of secret keys for hashing email codes (HMAC).", "قائمة المفاتيح السرية لحفظ بصمات رموز البريد (HMAC).", True),
    ("AUTH_PROVIDER", "1B", "dev until Microsoft 365 is connected (replace before go-live), then entra. Production refuses dev.", "dev حتى الربط مع Microsoft 365 (يُستبدل قبل الإطلاق)، ثم entra. وترفض بيئة الإنتاج dev.", False),
    ("DEV_SIGNIN_SECRET", "1B", "Staging passphrase for the dev sign-in, at least 32 characters. Never set in production; removed in 1J.", "عبارة مرور الدخول التجريبي لبيئة الاختبار، 32 حرفًا على الأقل. لا تُضبط في الإنتاج أبدًا، وتُحذف في 1J.", True),
    ("WEB_DIST_DIR", "1B", "Built web app to serve from the API's origin; set in the Docker image.", "تطبيق الواجهة المبني الذي تقدّمه الواجهة البرمجية من مصدرها نفسه، مضبوط في صورة Docker.", False),
    ("ENTRA_TENANT_ID, ENTRA_CLIENT_ID, ENTRA_REDIRECT_URI", "1J", "Sign-in app registration (mock values in tests). Required with AUTH_PROVIDER=entra.", "تسجيل تطبيق الدخول (بقيم تجريبية في الاختبارات)، ومطلوبة مع AUTH_PROVIDER=entra.", False),
    ("ENTRA_CLIENT_SECRET", "1J", "Sign-in app secret, until a certificate replaces it.", "سر تطبيق الدخول، حتى تحل محله شهادة.", True),
    ("OIDC_ISSUER_OVERRIDE", "1A", "Tests only: a local mock OpenID provider.", "للاختبار فقط: مزود OpenID تجريبي محلي.", False),
    ("MAIL_TRANSPORT", "1A", "memory (tests), dev-file (local), outbox (staging until 1J; replace before go-live), graph (production).", "memory للاختبارات، وdev-file محليًا، وoutbox لبيئة الاختبار حتى 1J (يُستبدل قبل الإطلاق)، وgraph للإنتاج.", False),
    ("LOG_LEVEL", "1A", "info by default.", "info افتراضيًا.", False),
    ("GRAPH_TENANT_ID, GRAPH_CLIENT_ID", "1J", "Mail app registration. Required with MAIL_TRANSPORT=graph.", "تسجيل تطبيق البريد، ومطلوبة مع MAIL_TRANSPORT=graph.", False),
    ("GRAPH_CLIENT_CERT_PEM, GRAPH_CLIENT_KEY_PEM", "1J", "Mail app certificate and private key.", "شهادة تطبيق البريد ومفتاحه الخاص.", True),
    ("ERROR_DSN", "1B", "Error tracking endpoint.", "عنوان خدمة تتبع الأخطاء.", True),
    ("S3_ENDPOINT, S3_REGION, S3_BUCKET", "1C", "Object storage for working files.", "خدمة التخزين لملفات العمل.", False),
    ("S3_ACCESS_KEY_ID, S3_SECRET_ACCESS_KEY", "1C", "Bucket-scoped storage credentials.", "بيانات دخول محصورة في الحاوية.", True),
    ("ARCHIVE_S3_* (endpoint, bucket, keys)", "1C", "Off-platform object-locked bucket for sealed files, audit anchors and backups (write-only keys for the app).", "الحاوية الخارجية المقفلة للملفات المختومة ورؤوس سلسلة التدقيق والنسخ الاحتياطية (مفاتيح كتابة فقط للتطبيق).", True),
    ("CLAMAV_HOST, CLAMAV_PORT", "1C", "Malware scanner on the private network.", "فاحص البرمجيات الخبيثة على الشبكة الداخلية.", False),
    ("DOCS_SERVICE_URL", "1C", "Document service on the private network.", "خدمة المستندات على الشبكة الداخلية.", False),
    ("DOCS_SERVICE_TOKENS", "1C", "Shared tokens between the API and the document service (rotatable list).", "رموز مشتركة بين الواجهة البرمجية وخدمة المستندات (قائمة قابلة للتدوير).", True),
    ("SEAL_KEY_&lt;CODE&gt;, SEAL_CERT_&lt;CODE&gt;", "1C", "Per-company seal key and certificate (PEM), sealed variables on the document service only.", "مفتاح الختم وشهادته لكل شركة (PEM)، متغيرات محمية على خدمة المستندات وحدها.", True),
    ("TSA_URLS", "1C", "Two or more RFC 3161 timestamp servers, comma separated.", "خدمتان أو أكثر للختم الزمني وفق RFC 3161، تفصل بينها فاصلة.", False),
]

LAYOUT = """app/
  api/              TypeScript, Fastify: platform, procurement and store modules
    src/modules/platform | procurement | store
    src/shared/       config, db, decimal, events (outbox/inbox), audit, mail, http
    migrations/platform | procurement | store   (plain SQL, forward-only)
    test/
  contracts/        shared zod schemas (requests, responses, events)
  infra/            docker-compose.yml, init/roles.sql (databases and roles)
  web/              Vite + React app, GodUI on shadcn/ui, Almiras tokens (Tailwind v4)
  docs-service/     (from 1C) Python: render, seal, background removal
Dockerfile          one image for API + web app; the migration job runs the same image
.github/workflows/  CI"""

GATES = [
    (("Plan gate", "بوابة الخطة"), ("7 Dec 2026: engineer, auditor and product manager reviewed PRD v0.2 and this plan; findings applied.", "7 ديسمبر 2026: راجع المهندس الأول والمدقق الأمني ومدير المنتج النسخة 0.2 وهذه الخطة، وطُبّقت النتائج."), ("Mohamed answers PG-1 to PG-12 and approves.", "يجيب محمد عن PG-1 إلى PG-12 ويعتمد.")),
    (("Security review 1", "المراجعة الأمنية الأولى"), ("End of 1A to 1C: sign-in, sessions, codes, keys, secrets, files; in 1B, that the dev sign-in cannot be switched on in production.", "نهاية 1A إلى 1C: الدخول، والجلسات، والرموز، والمفاتيح، والأسرار، والملفات، وفي 1B: أن الدخول التجريبي لا يمكن تشغيله في الإنتاج."), ("No open critical or high finding.", "لا ملاحظة حرجة أو عالية مفتوحة.")),
    (("UI/UX gate", "بوابة الواجهات"), ("First screens of each release (1D and 1E for R1, 1G for R2).", "أول شاشات كل إطلاق (1D و1E لـ R1، و1G لـ R2)."), ("All UI/UX comments closed.", "إغلاق كل ملاحظات المراجعة.")),
    (("Phase review", "مراجعة كل مرحلة"), ("End of every build phase: senior full-stack engineer.", "نهاية كل مرحلة بناء: المهندس الأول."), ("Exit criteria met, no regressions.", "تحقق شروط الإنجاز دون تعطّل ما كان يعمل.")),
    (("Release reviews", "مراجعة الإطلاق"), ("1F (R1) and 1I (R2): cybersecurity auditor, then Mohamed.", "1F ‏(R1) و1I ‏(R2): مدقق الأمن السيبراني، ثم محمد."), ("Go-live approved.", "الموافقة على الإطلاق.")),
]

DONE = [
    ("Code reviewed by the senior full-stack engineer; tests in CI, green.", "راجع المهندس الأول الشيفرة، والاختبارات في التكامل المستمر ناجحة."),
    ("Every new string in English and Arabic.", "كل نص جديد موجود بالعربية والإنجليزية."),
    ("Migrations forward-only and tested from an empty database.", "الترحيلات تسير إلى الأمام فقط، ومختبرة من قاعدة فارغة."),
    ("Audit entries and business events for every state change.", "قيد تدقيق وحدث تشغيلي لكل تغيير في الحالة."),
    ("Environment variables and runbook notes updated in this plan.", "تحديث متغيرات البيئة وملاحظات التشغيل في هذه الخطة."),
    ("Deployed to staging and demonstrated (from 1B).", "منشورة على بيئة الاختبار، وعُرضت (من 1B)."),
]

# Railway set-up for staging (D-15, D-108). Nothing is created on Railway until Mohamed says go.
RAILWAY = [
    ("<b>Project.</b> A new Railway project \"almiras-erp\" in Mohamed's workspace, with one environment, \"staging\". Members: as few as possible, each with MFA on Railway and GitHub.",
     "<b>المشروع.</b> مشروع جديد في Railway باسم «almiras-erp» ضمن مساحة عمل محمد، فيه بيئة واحدة اسمها «staging». والأعضاء أقل عدد ممكن، ولكل منهم تحقق متعدد العوامل في Railway وGitHub."),
    ("<b>Database.</b> Railway's PostgreSQL 16 service, on the private network only (no public TCP proxy). One server holds the three databases.",
     "<b>قاعدة البيانات.</b> خدمة PostgreSQL 16 من Railway، على الشبكة الداخلية فقط (دون منفذ عام)، وخادم واحد يضم القواعد الثلاث."),
    ("<b>One-time set-up.</b> Run <code>node app/api/dist/src/cli/bootstrap-db.js</code> once from a temporary shell with the database's superuser URL (ADMIN_DATABASE_URL) and six generated role passwords. It creates the databases and the owner and app roles. Then remove ADMIN_DATABASE_URL, change the superuser password, and never reference the database's own URL variables from the services (D108-SEC-06).",
     "<b>إعداد لمرة واحدة.</b> يُشغَّل <code>node app/api/dist/src/cli/bootstrap-db.js</code> مرة واحدة من جلسة مؤقتة برابط المستخدم الأعلى لقاعدة البيانات (ADMIN_DATABASE_URL) وست كلمات مرور مولّدة للأدوار، فيُنشئ القواعد وأدوار المالك والتطبيق. ثم يُحذف ADMIN_DATABASE_URL، وتُغيَّر كلمة مرور المستخدم الأعلى، ولا تشير الخدمات أبدًا إلى متغيرات الرابط الخاصة بقاعدة البيانات (D108-SEC-06)."),
    ("<b>Service \"migrate\".</b> Built from the repository's Dockerfile, start command <code>node app/api/dist/src/cli/migrate.js</code>, restart policy never. Only the MIGRATION_DATABASE_URL_* variables. It runs on each deploy, before the web service.",
     "<b>خدمة «migrate».</b> تُبنى من ملف Dockerfile في المستودع، وأمر تشغيلها <code>node app/api/dist/src/cli/migrate.js</code>، ولا تُعاد عند التوقف، ولا تحمل إلا متغيرات MIGRATION_DATABASE_URL_*. وتعمل مع كل نشر قبل خدمة الواجهة."),
    ("<b>Service \"web\".</b> The same image with its default command, one public domain (Railway's generated domain for staging), health check <code>/health</code>. Variables: APP_ENV=staging, APP_BASE_URL (the https domain), TRUST_PROXY_HOPS=1, DATABASE_URL_* (app roles), SESSION_SECRETS, DEVICE_SECRETS, CODE_PEPPERS, ALLOWED_EMAIL_DOMAINS=almiras.com, AUTH_PROVIDER=dev, DEV_SIGNIN_SECRET, MAIL_TRANSPORT=outbox, LOG_LEVEL=info.",
     "<b>خدمة «web».</b> الصورة نفسها بأمرها الافتراضي، ونطاق عام واحد (النطاق الذي يولّده Railway لبيئة الاختبار)، والفحص الصحي على <code>/health</code>. ومتغيراتها: APP_ENV=staging، وAPP_BASE_URL (نطاق https)، وTRUST_PROXY_HOPS=1، وDATABASE_URL_* (أدوار التطبيق)، وSESSION_SECRETS، وDEVICE_SECRETS، وCODE_PEPPERS، وALLOWED_EMAIL_DOMAINS=almiras.com، وAUTH_PROVIDER=dev، وDEV_SIGNIN_SECRET، وMAIL_TRANSPORT=outbox، وLOG_LEVEL=info."),
    ("<b>Deploys.</b> Both services watch the branch <code>claude/phase1-build</code> (later <code>main</code>). Secrets are generated with <code>openssl rand -base64 48</code> and typed into Railway only, never into the repository or chat. MIGRATION_* live only on the migrate service, never in shared variables. Railway's pull-request environments stay off, since they would copy staging and its dev sign-in (D108-SEC-06).",
     "<b>النشر.</b> تتابع الخدمتان الفرع <code>claude/phase1-build</code> (ثم <code>main</code> لاحقًا). وتُولَّد الأسرار بالأمر <code>openssl rand -base64 48</code> وتُكتب في Railway وحدها، ولا تدخل المستودع ولا المحادثة. وتبقى متغيرات MIGRATION_* على خدمة الترحيل وحدها، ولا توضع أبدًا في المتغيرات المشتركة. وتبقى بيئات طلبات الدمج في Railway معطلة، لأنها تنسخ بيئة الاختبار ودخولها التجريبي (D108-SEC-06)."),
    ("<b>First user.</b> Run <code>node app/api/dist/src/cli/create-user.js - mohamed@almiras.com \"Mohamed\"</code> once in the web service to register Mohamed as super admin by email (linked to Microsoft 365 in 1J).",
     "<b>أول مستخدم.</b> يُشغَّل <code>node app/api/dist/src/cli/create-user.js - mohamed@almiras.com \"Mohamed\"</code> مرة واحدة في خدمة الواجهة لتسجيل محمد مشرفًا عامًا ببريده (ويُربط بحسابه في Microsoft 365 في 1J)."),
    ("<b>Files.</b> One S3-compatible Railway bucket for staging working files, used from 1C; its keys are scoped to that bucket. Sealed files and backups go to the off-platform bucket instead (1C).",
     "<b>الملفات.</b> حاوية تخزين واحدة متوافقة مع S3 في Railway لملفات العمل في بيئة الاختبار، تُستخدم من 1C، ومفاتيحها محصورة فيها. أما الملفات المختومة والنسخ الاحتياطية فتذهب إلى الحاوية الخارجية (1C)."),
    ("<b>Before go-live.</b> Pin the Docker base image by digest (D108-SEC-09); add a retention job for the test mail table (D108-SEC-08).",
     "<b>قبل الإطلاق.</b> تثبيت صورة Docker الأساسية بمعرّفها (D108-SEC-09)، وإضافة مهمة حذف دوري لجدول البريد التجريبي (D108-SEC-08)."),
    ("<b>Moving to AWS later.</b> The same image runs on ECS or App Runner, the database on RDS for PostgreSQL 16, files on S3; only the environment variables change.",
     "<b>الانتقال إلى AWS لاحقًا.</b> تعمل الصورة نفسها على ECS أو App Runner، وقاعدة البيانات على RDS for PostgreSQL 16، والملفات على S3، ولا يتغير إلا متغيرات البيئة."),
]
