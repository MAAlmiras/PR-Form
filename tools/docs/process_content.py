"""Procurement process maps (BPMN 2.0), English and Arabic. Edit here, then run build_docs.py."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bpmn"))
from bpmn_gen import Process  # noqa: E402

REQ = ("Requester", "مقدّم الطلب")
SYS = ("Procurement and store systems", "نظاما المشتريات والمستودع")
STORE_SYS = ("Store system", "نظام المستودع")
PLATFORM = ("Platform (shared)", "المنصة (مشتركة)")
STORE = ("Store manager", "أمين المستودع")
PROC = ("Procurement manager", "مدير المشتريات")


# --- 1. Internal purchase request -----------------------------------------------------
def purchase_request() -> Process:
    p = Process("Process_PR", ("Internal purchase request", "طلب الشراء الداخلي"), [
        ("Lane_Req", REQ, 1), ("Lane_Sys", SYS, 1), ("Lane_Store", STORE, 1), ("Lane_Proc", PROC, 1)])
    n = p.node
    sign = {"calledElement": "Process_Sign"}
    n("S1", "startEvent", ("Materials needed", "الحاجة إلى مواد"), "Lane_Req", 0)
    n("T1", "userTask", ("1. Fill in request", "١. تعبئة الطلب"), "Lane_Req", 1)
    n("T2", "callActivity", ("2. Sign request (email code)", "٢. توقيع الطلب برمز البريد"), "Lane_Req", 2, attrs=sign)
    n("T3", "serviceTask", ("3. Match items to inventory, notify store", "٣. مطابقة الأصناف بالمخزون وتنبيه المستودع"), "Lane_Sys", 3)
    n("T4", "userTask", ("4. Check matches, confirm what is available", "٤. مراجعة المطابقة وتأكيد المتوفر"), "Lane_Store", 4)
    n("G1", "exclusiveGateway", ("5. Request OK?", "٥. هل الطلب سليم؟"), "Lane_Store", 5)
    n("T5", "callActivity", ("6. Sign stock check", "٦. توقيع فحص المخزون"), "Lane_Store", 6, attrs=sign)
    n("T6", "serviceTask", ("7. Split lines, reserve stock, notify requester", "٧. فرز البنود وحجز المتوفر وإبلاغ مقدّم الطلب"), "Lane_Sys", 7)
    n("G5", "inclusiveGateway", ("8. For each line", "٨. لكل بند"), "Lane_Sys", 8)
    n("T7", "userTask", ("9. Review signed request", "٩. مراجعة الطلب الموقّع"), "Lane_Proc", 9)
    n("P1", "subProcess", ("10. Purchase (phase 2)", "١٠. الشراء (المرحلة الثانية)"), "Lane_Proc", 10)
    n("E1", "endEvent", ("Shortfall ordered", "طُلب النقص من المورد"), "Lane_Proc", 11)
    n("P2", "callActivity", ("11. Issue materials from store", "١١. صرف المواد من المستودع"), "Lane_Store", 10, attrs={"calledElement": "Process_Move"})
    n("E2", "endEvent", ("In-stock items issued", "صُرفت المواد المتوفرة"), "Lane_Store", 11)
    n("TV", "serviceTask", ("R1. Void signatures, notify requester with reason", "ر١. إلغاء التواقيع وإبلاغ مقدّم الطلب بالسبب"), "Lane_Sys", 5, ret=True)
    n("TR", "userTask", ("R2. Revise request", "ر٢. تعديل الطلب"), "Lane_Req", 4, ret=True)

    f = p.flow
    f("F1", "S1", "T1"); f("F2", "T1", "T2")
    f("F3", "T2", "T3", route="vh"); f("F4", "T3", "T4", route="vh"); f("F5", "T4", "G1")
    f("F6", "G1", "T5", ("Yes", "نعم"))
    f("F7", "G1", "TV", ("No: return", "لا: إرجاع"), ret=True)
    f("F12", "TV", "TR", route="vh", ret=True)
    f("F13", "TR", "T2", ret=True)
    f("F8", "T5", "T6", route="vh"); f("F9", "T6", "G5")
    f("F10", "G5", "P2", ("In stock", "متوفر"), route="vh")
    f("F11", "G5", "T7", ("To buy", "للشراء"), route="hv")
    f("F14", "P2", "E2"); f("F15", "T7", "P1"); f("F16", "P1", "E1")

    p.note("N1", ("Project, items, units, quantities, required-by date", "المشروع والأصناف والوحدات والكميات وتاريخ الحاجة"), "T1", dx=-40, dy=95, w=190, h=44)
    p.note("N2", ("Whole cycle restarts; earlier signatures are voided (D-08)", "تبدأ الدورة من أولها وتُلغى التواقيع السابقة، انظر D-08"), "TR", dx=-75, dy=95, w=150, h=58)
    p.note("N3", ("Matched by item code or name; unmatched lines mapped by hand (D-32)", "مطابقة برقم الصنف أو اسمه، والبنود غير المطابقة تُربط يدويًا، انظر D-32"), "T4", dx=-90, dy=95, w=190, h=58)
    p.note("N4", ("Saved signature and email code (D-52)", "التوقيع المحفوظ ورمز البريد، انظر D-52"), "T5", dx=-80, dy=95, w=170, h=44)
    p.note("N5", ("A line can go both ways: issue what is in stock, buy the shortfall (A-12)", "قد يسلك البند المسارين: يُصرف المتوفر ويُشترى النقص، انظر A-12"), "G5", dx=30, dy=-100, w=200, h=58)
    return p


# --- 2. Sign with email code ------------------------------------------------------------
def sign_with_code() -> Process:
    p = Process("Process_Sign", ("Sign with email code", "التوقيع برمز البريد"), [
        ("Lane_Signer", ("Signer", "الموقّع"), 1), ("Lane_Sys2", PLATFORM, 2)])
    n = p.node
    n("SS", "startEvent", ("Signer taps Sign", "يضغط الموقّع «توقيع»"), "Lane_Signer", 0)
    n("A1", "userTask", ("1. Confirm statement, check saved signature", "١. تأكيد الإقرار والتحقق من التوقيع المحفوظ"), "Lane_Signer", 1)
    n("A2", "sendTask", ("2. Email 6-digit code from shared mailbox", "٢. إرسال رمز من ست خانات من البريد المشترك"), "Lane_Sys2", 2)
    n("A3", "userTask", ("3. Enter code", "٣. إدخال الرمز"), "Lane_Signer", 3)
    n("G3", "exclusiveGateway", ("4. Code correct and not expired?", "٤. هل الرمز صحيح وما زال صالحًا؟"), "Lane_Sys2", 4)
    n("A4", "serviceTask", ("5. Record signature: fingerprint, time, IP, device, image", "٥. تسجيل التوقيع: البصمة والوقت وعنوان IP والجهاز والصورة"), "Lane_Sys2", 5)
    n("ES", "endEvent", ("Signed", "اكتمل التوقيع"), "Lane_Sys2", 6)
    n("G4", "exclusiveGateway", ("6. Fewer than 5 wrong tries?", "٦. هل المحاولات الخاطئة أقل من خمس؟"), "Lane_Sys2", 4, row=1, label="below")
    n("A5", "serviceTask", ("7. Lock signing for 15 minutes, alert user", "٧. إيقاف التوقيع ربع ساعة وتنبيه المستخدم"), "Lane_Sys2", 5, row=1, ret=True)
    n("EF", "endEvent", ("Not signed", "لم يكتمل التوقيع"), "Lane_Sys2", 6, row=1)

    f = p.flow
    f("H1", "SS", "A1"); f("H2", "A1", "A2", route="vh"); f("H3", "A2", "A3", route="vh")
    f("H4", "A3", "G3", route="hv")
    f("H5", "G3", "A4", ("Yes", "نعم")); f("H6", "A4", "ES")
    f("H7", "G3", "G4", ("No", "لا"), ret=True)
    f("H8", "G4", "A3", ("Yes: try again", "نعم: إعادة المحاولة"), route="hv", ret=True)
    f("H9", "G4", "A5", ("No", "لا"), ret=True); f("H10", "A5", "EF", ret=True)

    p.note("M1", ("No saved signature image: block or use typed name? (Q-25)", "لا توجد صورة توقيع محفوظة: نمنع التوقيع أم نستخدم الاسم مطبوعًا؟ انظر Q-25"), "A1", dx=-150, dy=95, w=210, h=48)
    p.note("M2", ("Code valid 10 minutes; 5 wrong tries lock signing for 15 minutes (Q-24)", "الرمز صالح عشر دقائق، وخمس محاولات خاطئة توقف التوقيع ربع ساعة، انظر Q-24"), "A2", dx=-75, dy=110, w=220, h=48)
    return p


# --- 3. Receive or issue materials (store movement note) -------------------------------
def store_movement() -> Process:
    p = Process("Process_Move", ("Receive or issue materials", "استلام المواد أو صرفها"), [
        ("Lane_Keeper", ("Store manager (preparer)", "أمين المستودع (المُعِد)"), 1),
        ("Lane_Cp", ("Driver, technician or courier (no account)", "السائق أو الفني أو المندوب (بلا حساب)"), 1),
        ("Lane_Sys3", STORE_SYS, 1)])
    n = p.node
    n("MS", "startEvent", ("Materials arrive or are collected", "وصول المواد أو حضور من يستلمها"), "Lane_Keeper", 0)
    n("B1", "userTask", ("1. Create note: type, from, to", "١. إنشاء الإيصال: النوع، من، إلى"), "Lane_Keeper", 1)
    n("B2", "userTask", ("2. Add items and quantities", "٢. إضافة الأصناف والكميات"), "Lane_Keeper", 2)
    n("B3", "userTask", ("3. Inspect materials together", "٣. فحص المواد معًا"), "Lane_Cp", 3)
    n("G6", "exclusiveGateway", ("4. Matches the note?", "٤. هل تطابق الإيصال؟"), "Lane_Cp", 4)
    n("B4", "userTask", ("5. Type their name, hand over phone", "٥. كتابة اسمه وتسليمه الجوال"), "Lane_Keeper", 5)
    n("B5", "userTask", ("6. Sign with finger", "٦. التوقيع بالإصبع"), "Lane_Cp", 6)
    n("B6", "userTask", ("7. Sign as preparer", "٧. التوقيع بصفته المُعِد"), "Lane_Keeper", 7)
    n("B7", "serviceTask", ("8. Post to inventory, issue PDF", "٨. الترحيل إلى المخزون وإصدار PDF"), "Lane_Sys3", 8)
    n("ME", "endEvent", ("Inventory updated", "تحدّث المخزون"), "Lane_Sys3", 9)

    f = p.flow
    f("K1", "MS", "B1"); f("K2", "B1", "B2")
    f("K3", "B2", "B3", route="vh"); f("K4", "B3", "G6")
    f("K5", "G6", "B2", ("No: correct", "لا: تصحيح"), route="vh", ret=True)
    f("K6", "G6", "B4", ("Yes", "نعم"), route="hv")
    f("K7", "B4", "B5", route="hv")
    f("K8", "B5", "B6", route="hv")
    f("K9", "B6", "B7", route="hv"); f("K10", "B7", "ME")

    p.note("O1", ("From and to can be any party: store, supplier, subsidiary, project, buyer (D-38)", "«من» و«إلى» أي طرف: مستودع أو مورد أو شركة تابعة أو مشروع أو مشترٍ، انظر D-38"), "B1", dx=-60, dy=95, w=210, h=58)
    p.note("O2", ("The counterpart has no account; the store's phone is used (D-39)", "الطرف الآخر بلا حساب، ويوقّع على جوال المستودع، انظر D-39"), "B5", dx=-60, dy=95, w=200, h=58)
    p.note("O3", ("Incoming: the preparer is also the receiver", "في الاستلام يكون المُعِد هو المستلم أيضًا"), "B6", dx=10, dy=95, w=150, h=44)
    return p


# --- 4. Load inventory from Excel -------------------------------------------------------
def inventory_import() -> Process:
    p = Process("Process_Import", ("Load inventory from Excel", "تحميل المخزون من Excel"), [
        ("Lane_Admin", ("Admin", "المشرف"), 1), ("Lane_Sys4", STORE_SYS, 1)])
    n = p.node
    n("IS", "startEvent", ("Current Excel register", "سجل Excel الحالي"), "Lane_Admin", 0)
    n("I1", "userTask", ("1. Upload Excel file", "١. رفع ملف Excel"), "Lane_Admin", 1)
    n("I2", "serviceTask", ("2. Read columns, suggest mapping", "٢. قراءة الأعمدة واقتراح الربط"), "Lane_Sys4", 2)
    n("I3", "userTask", ("3. Confirm column mapping", "٣. تأكيد ربط الأعمدة"), "Lane_Admin", 3)
    n("I4", "serviceTask", ("4. Check rows: units, numbers, duplicates", "٤. فحص الصفوف: الوحدات والأرقام والتكرار"), "Lane_Sys4", 4)
    n("G7", "exclusiveGateway", ("5. Problems found?", "٥. هل توجد مشكلات؟"), "Lane_Sys4", 5)
    n("I5", "userTask", ("6. Fix mapping or skip rows", "٦. تصحيح الربط أو استبعاد صفوف"), "Lane_Admin", 5, ret=True)
    n("I6", "userTask", ("7. Review preview: new and changed items", "٧. مراجعة المعاينة: الأصناف الجديدة والمعدّلة"), "Lane_Admin", 6)
    n("I7", "serviceTask", ("8. Import items and opening balances", "٨. استيراد الأصناف والأرصدة الافتتاحية"), "Lane_Sys4", 7)
    n("IE", "endEvent", ("Inventory loaded", "اكتمل تحميل المخزون"), "Lane_Sys4", 8)

    f = p.flow
    f("J1", "IS", "I1"); f("J2", "I1", "I2", route="vh"); f("J3", "I2", "I3", route="vh"); f("J4", "I3", "I4", route="vh")
    f("J5", "I4", "G7")
    f("J6", "G7", "I5", ("Yes", "نعم"), ret=True)
    f("J7", "I5", "I4", route="hv", ret=True)
    f("J8", "G7", "I6", ("No", "لا"), route="hv")
    f("J9", "I6", "I7", route="vh"); f("J10", "I7", "IE")
    p.note("Q1", ("One-time load or repeated? (Q-41)", "تحميل لمرة واحدة أم يتكرر؟ انظر Q-41"), "I1", dx=-60, dy=95, w=170, h=44)
    return p


# (step, name_en, name_ar, who_en, who_ar, what_en, what_ar, refs)
PR_STEPS = [
    ("1", "Fill in request", "تعبئة الطلب", "Requester", "مقدّم الطلب",
     "Chooses the project, adds items with unit and quantity, required-by date and notes. Mobile-first form.",
     "يختار المشروع، ويضيف الأصناف بوحداتها وكمياتها، وتاريخ الحاجة والملاحظات، من نموذج مصمم للجوال أولًا.", "D-13, D-14, Q-04, Q-05"),
    ("2", "Sign request", "توقيع الطلب", "Requester", "مقدّم الطلب",
     "Signs with a 6-digit email code (diagram 2). Their saved signature image goes on the PDF.",
     "يوقّع برمز من ست خانات يصله بالبريد (المخطط ٢)، وتظهر صورة توقيعه المحفوظة على ملف PDF.", "D-03, D-06"),
    ("3", "Number request, match items to inventory, email store manager", "ترقيم الطلب ومطابقة الأصناف وتنبيه أمين المستودع", "Procurement and store systems", "نظاما المشتريات والمستودع",
     "The procurement system numbers the request and sends its lines to the store system, which compares each one with the inventory by item code or name and emails the store manager.",
     "يرقّم نظام المشتريات الطلب ويرسل بنوده إلى نظام المستودع، فيقارن كل بند بالمخزون حسب رقم الصنف أو اسمه، ثم يرسل بريدًا إلى أمين المستودع.", "D-32, D-33"),
    ("4", "Check matches, map unmatched items, confirm quantity available", "مراجعة المطابقة وربط غير المطابق وتأكيد المتوفر", "Store manager", "أمين المستودع",
     "Checks the suggested matches. Where nothing matched, searches the inventory by name or item code and links the line. Sees the quantity on hand and confirms how much can be given.",
     "يراجع المطابقات المقترحة. وإذا لم يجد النظام مطابقة، يبحث في المخزون بالاسم أو برقم الصنف ويربط البند به، ثم يرى الكمية المتوفرة ويؤكد ما يمكن صرفه.", "D-32, Q-37"),
    ("5", "Request OK?", "هل الطلب سليم؟", "Store manager", "أمين المستودع",
     "Decision. No: returns the request with a reason. Yes: signs.", "نقطة قرار: إن لم يكن سليمًا يُرجَع مع ذكر السبب، وإن كان سليمًا يوقّع.", "D-08"),
    ("6", "Sign stock check", "توقيع فحص المخزون", "Store manager", "أمين المستودع",
     "Signs with the saved signature and an email code (diagram 2).", "يوقّع بتوقيعه المحفوظ وبرمز البريد (المخطط ٢).", "D-52"),
    ("7", "Split lines, reserve stock, notify requester", "فرز البنود وحجز المتوفر وإبلاغ مقدّم الطلب", "Procurement and store systems", "نظاما المشتريات والمستودع",
     "Lines fully in stock go to the store. For partly available lines, the available quantity goes to the store and the shortfall to purchase. The store system reserves the stock promised, and the requester is told what comes from the store and what will be bought.",
     "البنود المتوفرة كاملة تذهب إلى المستودع. وفي البنود المتوفرة جزئيًا يذهب المتوفر إلى المستودع والنقص إلى الشراء. ويحجز نظام المستودع الكمية الموعودة، ويُبلَّغ مقدّم الطلب بما سيُصرف من المستودع وما سيُشترى.", "D-30, A-12, A-13"),
    ("8", "For each line", "لكل بند", "Procurement and store systems", "نظاما المشتريات والمستودع",
     "Inclusive gateway: one or both paths are taken. If every line is in stock, nothing reaches procurement.",
     "بوابة شاملة: قد يُسلك مسار واحد أو المساران معًا. وإذا توفرت البنود كلها لا يصل شيء إلى المشتريات.", "D-30"),
    ("9", "Review request signed by requester and store manager", "مراجعة الطلب الموقّع من مقدّمه وأمين المستودع", "Procurement manager", "مدير المشتريات",
     "Receives the shortfall lines automatically, with both signatures, and starts the purchase. Does not sign the request.",
     "تصله بنود النقص تلقائيًا موقّعة من الطرفين، فيبدأ إجراءات الشراء دون أن يوقّع على الطلب.", "D-34, D-53"),
    ("10", "Purchase (phase 2)", "الشراء (المرحلة الثانية)", "Procurement manager", "مدير المشتريات",
     "Quotations, purchase order, receipt and supplier invoice. Modelled in phase 2.", "عروض الأسعار وأمر الشراء والاستلام وفاتورة المورد، وتُرسم في المرحلة الثانية.", "D-28"),
    ("11", "Issue materials from store", "صرف المواد من المستودع", "Store manager", "أمين المستودع",
     "The store system issues the in-stock lines with a material issue note (diagram 3).", "تُصرف البنود المتوفرة بإيصال صرف مواد (المخطط ٣).", "D-31"),
    ("R1", "Void signatures, notify requester", "إلغاء التواقيع وإبلاغ مقدّم الطلب", "Procurement and store systems", "نظاما المشتريات والمستودع",
     "On a return: clears every signature on this revision, keeps them in the history, emails the requester with the reason.",
     "عند الإرجاع يلغي النظام تواقيع هذه النسخة ويحتفظ بها في السجل، ثم يبلغ مقدّم الطلب بالسبب عبر البريد.", "D-08"),
    ("R2", "Revise request", "تعديل الطلب", "Requester", "مقدّم الطلب",
     "Edits the request; it becomes a new revision and goes back to step 2.", "يعدّل الطلب فيصبح نسخة جديدة تعود إلى الخطوة ٢.", "D-08"),
]

SIGN_STEPS = [
    ("1", "Confirm statement, check saved signature", "تأكيد الإقرار والتحقق من التوقيع المحفوظ", "Signer", "الموقّع",
     "Ticks the statement (for example \"I confirm the quantities available in store are correct\"). The app checks a signature image is saved.",
     "يؤشر على الإقرار، مثل «أقر بأن الكميات المتوفرة في المستودع صحيحة»، ويتحقق التطبيق من وجود صورة توقيع محفوظة.", "D-06, Q-25"),
    ("2", "Email 6-digit code", "إرسال رمز من ست خانات", "Platform", "المنصة",
     "Sends a one-time code to the signer's Microsoft 365 address from the shared mailbox.",
     "يرسل رمزًا لمرة واحدة إلى بريد الموقّع في Microsoft 365 من صندوق البريد المشترك.", "D-03, D-09, Q-24"),
    ("3", "Enter code", "إدخال الرمز", "Signer", "الموقّع", "Types or pastes the code.", "يكتب الرمز أو يلصقه.", "D-03"),
    ("4", "Code correct and not expired?", "هل الرمز صحيح وما زال صالحًا؟", "Platform", "المنصة",
     "Checks the code and its 10-minute validity.", "يتحقق من الرمز ومن أنه ما زال ضمن مدة الصلاحية، وهي عشر دقائق.", "Q-24"),
    ("5", "Record signature", "تسجيل التوقيع", "Platform", "المنصة",
     "Stores the content fingerprint, time, IP address, device and signature image against this revision.",
     "يحفظ بصمة المحتوى والوقت وعنوان IP والجهاز وصورة التوقيع مرتبطة بهذه النسخة.", "D-01"),
    ("6", "Fewer than 5 wrong tries?", "هل المحاولات الخاطئة أقل من خمس؟", "Platform", "المنصة",
     "Yes: the signer tries again. No: signing is locked.", "إن كانت أقل يعيد الموقّع المحاولة، وإلا يُوقف التوقيع.", "Q-24"),
    ("7", "Lock signing", "إيقاف التوقيع", "Platform", "المنصة",
     "Locks signing for this user for 15 minutes and alerts them by email.", "يوقف التوقيع لهذا المستخدم ربع ساعة وينبهه بالبريد.", "Q-24"),
]

MOVE_STEPS = [
    ("1", "Create note", "إنشاء الإيصال", "Store manager", "أمين المستودع",
     "Chooses a goods received note or a material issue note, the from and to parties, and the date. The store system gives the next number for that type.",
     "يختار نوع الإيصال (استلام مواد أو صرف مواد)، والطرف المرسل والطرف المستلم، والتاريخ، ويمنح النظام الإيصال رقمه التالي حسب نوعه.", "D-37, D-38, D-47"),
    ("2", "Add items", "إضافة الأصناف", "Store manager", "أمين المستودع",
     "Pulls the lines from an approved request, or picks items from the inventory. Enters quantity, unit, area or zone, and remarks. On incoming materials, picks the owner: the company or a subsidiary from the list.",
     "يجلب البنود من طلب معتمد أو يختارها من المخزون، ويدخل الكمية والوحدة والمنطقة والملاحظات. وفي المواد الواردة يختار المالك: الشركة أو شركة تابعة من القائمة.", "D-37, A-17, D-55"),
    ("3", "Inspect materials together", "فحص المواد معًا", "Counterpart", "الطرف الآخر",
     "The driver, technician or courier checks the materials against the note with the store manager.",
     "يطابق السائق أو الفني أو المندوب المواد مع الإيصال بحضور أمين المستودع.", "D-39"),
    ("4", "Matches the note?", "هل تطابق الإيصال؟", "Counterpart", "الطرف الآخر",
     "Decision. No: the store manager corrects quantities or remarks. Yes: signing starts.",
     "نقطة قرار: إن لم تطابق يصحح أمين المستودع الكميات أو الملاحظات، وإن طابقت يبدأ التوقيع.", ""),
    ("5", "Type counterpart's name, hand over the phone", "كتابة اسم الطرف الآخر وتسليمه الجوال", "Store manager", "أمين المستودع",
     "Types the counterpart's name (and any extra details we decide to keep) and hands the phone over.",
     "يكتب اسم الطرف الآخر، وأي بيانات إضافية نقرر حفظها، ثم يسلّمه الجوال.", "D-39, Q-42"),
    ("6", "Sign with finger", "التوقيع بالإصبع", "Counterpart", "الطرف الآخر",
     "Signs on the touchscreen. The system stores the drawing with time and device.",
     "يوقّع على الشاشة بإصبعه، ويحفظ النظام التوقيع مع الوقت والجهاز.", "D-39"),
    ("7", "Sign as preparer", "التوقيع بصفته المُعِد", "Store manager", "أمين المستودع",
     "Signs with the saved signature. On an incoming note this is also the \"received by\" signature.",
     "يوقّع بتوقيعه المحفوظ. وفي مستند الاستلام يُعدّ هذا التوقيع أيضًا توقيع المستلم.", "D-39, A-16"),
    ("8", "Number note, post to inventory, issue PDF", "ترقيم الإيصال وترحيله وإصدار PDF", "Store system", "نظام المستودع",
     "Records the movement in the inventory ledger, updates quantities, releases any reservation, and issues the signed PDF.",
     "يسجّل الحركة في دفتر المخزون، ويحدّث الكميات، ويفك أي حجز مرتبط، ثم يصدر ملف PDF موقّعًا.", "A-13, A-14"),
]

IMPORT_STEPS = [
    ("1", "Upload Excel file", "رفع ملف Excel", "Admin", "المشرف", "Uploads the current inventory register.", "يرفع سجل المخزون الحالي.", "D-35"),
    ("2", "Read columns, suggest mapping", "قراءة الأعمدة واقتراح الربط", "Store system", "نظام المستودع",
     "Reads the header row and suggests which column is item number, name, unit, quantity and so on.",
     "يقرأ صف العناوين ويقترح العمود المقابل لكل حقل: رقم الصنف والاسم والوحدة والكمية وغيرها.", "D-35, D-36"),
    ("3", "Confirm column mapping", "تأكيد ربط الأعمدة", "Admin", "المشرف",
     "Confirms or corrects the mapping. The mapping is saved for the next import.", "يؤكد الربط أو يصححه، ويُحفظ الربط للاستيراد القادم.", "D-35"),
    ("4", "Check rows", "فحص الصفوف", "Store system", "نظام المستودع",
     "Flags missing units, text in number columns, duplicate item numbers and unknown locations.",
     "ينبّه إلى الوحدات الناقصة، والنصوص في أعمدة الأرقام، وأرقام الأصناف المكررة، والمواقع غير المعروفة.", "D-36"),
    ("5", "Problems found?", "هل توجد مشكلات؟", "Store system", "نظام المستودع",
     "Decision. Yes: back to the admin. No: preview.", "نقطة قرار: إن وُجدت تعود إلى المشرف، وإلا تُعرض المعاينة.", ""),
    ("6", "Fix mapping or mark rows to skip", "تصحيح الربط أو استبعاد صفوف", "Admin", "المشرف",
     "Corrects the mapping or marks rows to leave out, then the rows are checked again.", "يصحح الربط أو يحدد الصفوف المستبعدة، ثم تُفحص الصفوف من جديد.", ""),
    ("7", "Review preview", "مراجعة المعاينة", "Admin", "المشرف",
     "Sees which items are new and which would change, with old and new values side by side.",
     "يرى الأصناف الجديدة والأصناف التي ستتغير، مع القيم القديمة والجديدة متجاورة.", "Q-41"),
    ("8", "Import", "الاستيراد", "Store system", "نظام المستودع",
     "Creates or updates items, records the quantities as opening-balance movements, and keeps a log of who imported what and when.",
     "ينشئ الأصناف أو يحدّثها، ويسجّل الكميات حركاتٍ افتتاحية، ويحفظ سجلًا بمن استورد وماذا ومتى.", "A-14"),
]

STILL_TO_MODEL = [
    ("Phase 2: suppliers, quotations, purchase orders, receipts against POs, supplier invoices and the year-end output for accounting.",
     "المرحلة الثانية: الموردون وعروض الأسعار وأوامر الشراء والاستلام مقابلها وفواتير الموردين ومخرجات نهاية السنة للمحاسبة."),
    ("Stock count and adjustments, returns from projects, transfers between stores (see suggestions on the concept board).",
     "جرد المخزون والتسويات، والمرتجعات من المشاريع، والتحويل بين المستودعات (انظر المقترحات في لوحة المفهوم)."),
    ("Selling materials to a buyer (Q-45).", "بيع المواد لمشترٍ (Q-45)."),
]
