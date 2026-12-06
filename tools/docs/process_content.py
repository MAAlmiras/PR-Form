"""Procurement process maps (BPMN 2.0), English and Arabic. Edit here, then run build_docs.py."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bpmn"))
from bpmn_gen import Process  # noqa: E402

APPLICANT = ("Applicant", "مقدّم الطلب")
GM = ("General manager", "المدير العام")
SYS = ("Procurement and store systems", "نظاما المشتريات والمستودع")
STORE_SYS = ("Store system", "نظام المستودع")
PLATFORM = ("Platform (shared)", "المنصة (مشتركة)")
STORE = ("Store manager", "أمين المستودع")
PROC = ("Procurement manager", "مدير المشتريات")


# --- 1. Internal purchase request -----------------------------------------------------
def purchase_request() -> Process:
    p = Process("Process_PR", ("Internal purchase request", "طلب الشراء الداخلي"), [
        ("Lane_Req", APPLICANT, 1), ("Lane_Sys", SYS, 1), ("Lane_Store", STORE, 1),
        ("Lane_GM", GM, 1), ("Lane_Proc", PROC, 1)])
    n = p.node
    sign = {"calledElement": "Process_Sign"}
    n("S1", "startEvent", ("Materials needed", "الحاجة إلى مواد"), "Lane_Req", 0)
    n("T1", "userTask", ("1. Fill in request, attach files", "١. تعبئة الطلب وإرفاق الملفات"), "Lane_Req", 1)
    n("T2", "callActivity", ("2. Sign request (email code)", "٢. توقيع الطلب برمز البريد"), "Lane_Req", 2, attrs=sign)
    n("T3", "serviceTask", ("3. Match items to inventory, notify store", "٣. مطابقة الأصناف بالمخزون وتنبيه المستودع"), "Lane_Sys", 3)
    n("T4", "userTask", ("4. Confirm quantity available per line", "٤. تأكيد الكمية المتوفرة لكل بند"), "Lane_Store", 4)
    n("T5", "callActivity", ("5. Sign stock check (email code)", "٥. توقيع فحص المخزون برمز البريد"), "Lane_Store", 5, attrs=sign)
    n("T6", "serviceTask", ("6. Split lines, reserve stock, notify applicant", "٦. فرز البنود وحجز المتوفر وإبلاغ مقدّم الطلب"), "Lane_Sys", 6)
    n("G5", "inclusiveGateway", ("7. For each line", "٧. لكل بند"), "Lane_Sys", 7)
    n("P2", "callActivity", ("8. Issue when the collector arrives", "٨. الصرف عند حضور المستلم"), "Lane_Store", 8, attrs={"calledElement": "Process_Move"})
    n("E2", "endEvent", ("In-stock items issued", "صُرفت المواد المتوفرة"), "Lane_Store", 9)
    n("G6", "exclusiveGateway", ("9. Above approval threshold?", "٩. هل يتجاوز حد الاعتماد؟"), "Lane_Sys", 9)
    n("T7", "userTask", ("10. Approve request", "١٠. اعتماد الطلب"), "Lane_GM", 10)
    n("G7", "exclusiveGateway", ("11. Approved?", "١١. هل اعتُمد؟"), "Lane_GM", 11)
    n("T8", "sendTask", ("12. Email signed PDF to procurement manager", "١٢. إرسال الطلب الموقّع بالبريد إلى مدير المشتريات"), "Lane_Sys", 12)
    n("T9", "userTask", ("13. Review request", "١٣. مراجعة الطلب"), "Lane_Proc", 13)
    n("G8", "exclusiveGateway", ("14. Accept?", "١٤. هل يُقبل؟"), "Lane_Proc", 14)
    n("E1", "endEvent", ("With procurement: phase 1 ends", "لدى المشتريات: نهاية المرحلة الأولى"), "Lane_Proc", 15)
    n("TR", "userTask", ("R. Correct, change or cancel", "ر. تصحيح أو تعديل أو إلغاء"), "Lane_Req", 11, ret=True)

    f = p.flow
    f("F1", "S1", "T1"); f("F2", "T1", "T2")
    f("F3", "T2", "T3", route="vh"); f("F4", "T3", "T4", route="vh"); f("F5", "T4", "T5")
    f("F6", "T5", "T6", route="vh"); f("F7", "T6", "G5")
    f("F8", "G5", "P2", ("In stock", "متوفر"), route="vh"); f("F9", "P2", "E2")
    f("F10", "G5", "G6", ("To buy", "للشراء"))
    f("F11", "G6", "T7", ("Yes", "نعم"), route="hv"); f("F12", "T7", "G7")
    f("F13", "G6", "T8", ("No", "لا"))
    f("F14", "G7", "T8", ("Yes", "نعم"), route="hv")
    f("F15", "T8", "T9", route="hv"); f("F16", "T9", "G8")
    f("F17", "G8", "E1", ("Yes", "نعم"))
    f("F18", "G7", "TR", ("No: return", "لا: إرجاع"), ret=True)
    f("F19", "G8", "TR", ("No: return request or lines", "لا: إرجاع الطلب أو بنود منه"), route="vh", ret=True)
    f("F20", "TR", "T2", ("Resubmit", "إعادة الإرسال"), ret=True)

    p.note("N1", ("Items from the list or added new; files with title and note", "أصناف من القائمة أو جديدة، وملفات بعنوان وملاحظة"), "T1", dx=-40, dy=95, w=190, h=58)
    p.note("N3", ("Up to what is on hand; that quantity is issued, the rest bought (D-62)", "في حدود الرصيد، فيُصرف المتوفر ويُشترى الباقي، انظر D-62"), "T4", dx=-90, dy=95, w=190, h=58)
    p.note("N5", ("A line can go both ways (A-12)", "قد يسلك البند المسارين، انظر A-12"), "G5", dx=20, dy=-100, w=170, h=44)
    p.note("N6", ("Threshold set by the super admin (D-65, Q-54)", "حد يضبطه المشرف العام، انظر D-65 وQ-54"), "G6", dx=-80, dy=105, w=170, h=44)
    p.note("N7", ("The applicant can also withdraw or cancel at any time; the request is kept (D-64)", "يستطيع مقدّم الطلب سحب طلبه أو إلغاءه في أي وقت، ويبقى محفوظًا، انظر D-64"), "TR", dx=-200, dy=95, w=210, h=58)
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
    n("B5", "userTask", ("6. Sign with finger, take photo", "٦. التوقيع بالإصبع والتقاط صورة"), "Lane_Cp", 6)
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
        ("Lane_Admin", ("Super admin", "المشرف العام"), 1), ("Lane_Sys4", STORE_SYS, 1)])
    n = p.node
    n("IS", "startEvent", ("Current Excel register", "سجل Excel الحالي"), "Lane_Admin", 0)
    n("I1", "userTask", ("1. Upload Excel file", "١. رفع ملف Excel"), "Lane_Admin", 1)
    n("I2", "serviceTask", ("2. Read columns, suggest mapping", "٢. قراءة الأعمدة واقتراح الربط"), "Lane_Sys4", 2)
    n("I3", "userTask", ("3. Confirm column mapping", "٣. تأكيد ربط الأعمدة"), "Lane_Admin", 3)
    n("I4", "serviceTask", ("4. Check rows: units, numbers, duplicates", "٤. فحص الصفوف: الوحدات والأرقام والتكرار"), "Lane_Sys4", 4)
    n("G7", "exclusiveGateway", ("5. Problems found?", "٥. هل توجد مشكلات؟"), "Lane_Sys4", 5)
    n("I5", "userTask", ("6. Fix mapping or skip rows", "٦. تصحيح الربط أو استبعاد صفوف"), "Lane_Admin", 5, ret=True)
    n("I6", "userTask", ("7. Review differences, choose per field", "٧. مراجعة الفروقات والاختيار لكل حقل"), "Lane_Admin", 6)
    n("I7", "serviceTask", ("8. Import items and opening balances", "٨. استيراد الأصناف والأرصدة الافتتاحية"), "Lane_Sys4", 7)
    n("IE", "endEvent", ("Inventory loaded", "اكتمل تحميل المخزون"), "Lane_Sys4", 8)

    f = p.flow
    f("J1", "IS", "I1"); f("J2", "I1", "I2", route="vh"); f("J3", "I2", "I3", route="vh"); f("J4", "I3", "I4", route="vh")
    f("J5", "I4", "G7")
    f("J6", "G7", "I5", ("Yes", "نعم"), ret=True)
    f("J7", "I5", "I4", route="hv", ret=True)
    f("J8", "G7", "I6", ("No", "لا"), route="hv")
    f("J9", "I6", "I7", route="vh"); f("J10", "I7", "IE")
    p.note("Q1", ("One-time job; a repeat shows the differences (D-76)", "مهمة لمرة واحدة، وإن تكررت تُعرض الفروقات، انظر D-76"), "I1", dx=-60, dy=95, w=190, h=58)
    return p


# (step, name_en, name_ar, who_en, who_ar, what_en, what_ar, refs)
PR_STEPS = [
    ("1", "Fill in request, attach files", "تعبئة الطلب وإرفاق الملفات", "Applicant", "مقدّم الطلب",
     "Chooses the department and, if any, the project. Picks items from the list or adds a new one, with unit and quantity. Adds files, each with a title and a short note. Works offline on site and sends when back online.",
     "يختار الإدارة والمشروع إن وُجد، ويختار الأصناف من القائمة أو يضيف صنفًا جديدًا بوحدته وكميته، ويرفق الملفات بعنوان وملاحظة قصيرة لكل منها. ويستطيع العمل دون اتصال في الموقع ثم الإرسال عند عودة الاتصال.", "D-45, D-67, D-68, D-85"),
    ("2", "Sign request", "توقيع الطلب", "Applicant", "مقدّم الطلب",
     "Signs with the saved signature image and a 6-digit email code (diagram 2).", "يوقّع بصورة توقيعه المحفوظة وبرمز من ست خانات يصله بالبريد (المخطط ٢).", "D-03, D-70, D-71"),
    ("3", "Match items to inventory, notify store", "مطابقة الأصناف بالمخزون وتنبيه المستودع", "Systems", "الأنظمة",
     "The procurement system numbers the request and sends its lines to the store system, which matches each one with the inventory by item code or name and emails the store manager.",
     "يرقّم نظام المشتريات الطلب ويرسل بنوده إلى نظام المستودع، فيطابق كل بند مع المخزون حسب رقم الصنف أو اسمه، ثم يرسل بريدًا إلى أمين المستودع.", "D-32, D-33, D-48"),
    ("4", "Confirm quantity available per line", "تأكيد الكمية المتوفرة لكل بند", "Store manager", "أمين المستودع",
     "Checks the matches and links any unmatched line by searching name or item code. For each line, confirms how much can come from the store, up to the quantity on hand. The store manager never returns a request.",
     "يراجع المطابقات ويربط البنود غير المطابقة بالبحث بالاسم أو برقم الصنف، ثم يؤكد لكل بند ما يمكن صرفه من المستودع في حدود الرصيد. ولا يُرجع أمين المستودع الطلب أبدًا.", "D-62, D-63"),
    ("5", "Sign stock check", "توقيع فحص المخزون", "Store manager", "أمين المستودع",
     "Signs with the saved signature and an email code (diagram 2).", "يوقّع بتوقيعه المحفوظ وبرمز البريد (المخطط ٢).", "D-52"),
    ("6", "Split lines, reserve stock, notify applicant", "فرز البنود وحجز المتوفر وإبلاغ مقدّم الطلب", "Systems", "الأنظمة",
     "Available quantities go to the store and are reserved; shortfalls go to purchase. The applicant is told what to collect from the store and what will be bought.",
     "تذهب الكميات المتوفرة إلى المستودع وتُحجز، ويذهب النقص إلى الشراء. ويُبلَّغ مقدّم الطلب بما يستلمه من المستودع وما سيُشترى.", "D-30, A-12, A-13, D-78"),
    ("7", "For each line", "لكل بند", "Systems", "الأنظمة",
     "Inclusive gateway: one or both paths. If every line is in stock, nothing reaches procurement.", "بوابة شاملة: مسار واحد أو المساران. وإذا توفرت البنود كلها لا يصل شيء إلى المشتريات.", "D-30"),
    ("8", "Issue when the collector arrives", "الصرف عند حضور المستلم", "Store manager", "أمين المستودع",
     "The applicant sends someone to collect. The store manager issues the reserved materials with a material issue note (diagram 3).",
     "يرسل مقدّم الطلب من يستلم المواد، فيصرف أمين المستودع الكميات المحجوزة بإيصال صرف مواد (المخطط ٣).", "D-78, D-47"),
    ("9", "Above approval threshold?", "هل يتجاوز حد الاعتماد؟", "Systems", "الأنظمة",
     "Compares the lines to buy with the threshold the super admin set. What the threshold measures is still open.", "يقارن بنود الشراء بالحد الذي ضبطه المشرف العام، وما زال مقياس الحد مفتوحًا.", "D-65, Q-54"),
    ("10", "Approve request", "اعتماد الطلب", "General manager", "المدير العام",
     "Receives the request by email and approves it, or returns it to the applicant.", "يصله الطلب بالبريد فيعتمده أو يعيده إلى مقدّمه.", "D-65"),
    ("11", "Approved?", "هل اعتُمد؟", "General manager", "المدير العام",
     "Decision. No: back to the applicant. Yes: on to procurement.", "نقطة قرار: إن لم يُعتمد يعود إلى مقدّمه، وإن اعتُمد ينتقل إلى المشتريات.", "D-65"),
    ("12", "Email signed PDF to procurement manager", "إرسال الطلب الموقّع إلى مدير المشتريات", "Systems", "الأنظمة",
     "Seals the PDF with the applicant's and store manager's signatures and emails it to the procurement manager.", "يختم ملف PDF الموقّع من مقدّم الطلب وأمين المستودع، ويرسله بالبريد إلى مدير المشتريات.", "D-44, D-51, D-66"),
    ("13", "Review request", "مراجعة الطلب", "Procurement manager", "مدير المشتريات",
     "Reads the request from the email or the system. Does not sign it.", "يقرأ الطلب من البريد أو من النظام دون أن يوقّع عليه.", "D-53"),
    ("14", "Accept?", "هل يُقبل؟", "Procurement manager", "مدير المشتريات",
     "Yes: the purchase starts outside phase 1. No: returns the whole request or single lines to the applicant.", "إن قُبل يبدأ الشراء خارج نطاق المرحلة الأولى، وإن لم يُقبل يعيد الطلب كاملًا أو بنودًا منه إلى مقدّمه.", "D-63, D-66, A-29"),
    ("R", "Correct, change or cancel", "تصحيح أو تعديل أو إلغاء", "Applicant", "مقدّم الطلب",
     "Fixes and resubmits, which starts the cycle again with fresh signatures, or cancels. Withdrawn and cancelled requests are kept with their status.", "يصحح الطلب ويعيد إرساله فتبدأ الدورة من أولها بتواقيع جديدة، أو يلغيه. وتبقى الطلبات المسحوبة والملغاة محفوظة بحالتها.", "D-08, D-64"),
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
     "Types the counterpart's name and hands the phone over.",
     "يكتب اسم الطرف الآخر ثم يسلّمه الجوال.", "D-39, D-77"),
    ("6", "Sign with finger", "التوقيع بالإصبع", "Counterpart", "الطرف الآخر",
     "Signs on the touchscreen; a photo is taken. The system stores both with time and device.",
     "يوقّع على الشاشة بإصبعه وتُلتقط صورة، ويحفظ النظام الاثنين مع الوقت والجهاز.", "D-39, D-77"),
    ("7", "Sign as preparer", "التوقيع بصفته المُعِد", "Store manager", "أمين المستودع",
     "Signs with the saved signature. On an incoming note this is also the \"received by\" signature.",
     "يوقّع بتوقيعه المحفوظ. وفي مستند الاستلام يُعدّ هذا التوقيع أيضًا توقيع المستلم.", "D-39, A-16"),
    ("8", "Number note, post to inventory, issue PDF", "ترقيم الإيصال وترحيله وإصدار PDF", "Store system", "نظام المستودع",
     "Records the movement in the inventory ledger, updates quantities, releases any reservation, and issues the signed PDF.",
     "يسجّل الحركة في دفتر المخزون، ويحدّث الكميات، ويفك أي حجز مرتبط، ثم يصدر ملف PDF موقّعًا.", "A-13, A-14"),
]

IMPORT_STEPS = [
    ("1", "Upload Excel file", "رفع ملف Excel", "Super admin", "المشرف العام", "Uploads the current inventory register.", "يرفع سجل المخزون الحالي.", "D-35"),
    ("2", "Read columns, suggest mapping", "قراءة الأعمدة واقتراح الربط", "Store system", "نظام المستودع",
     "Reads the header row and suggests which column is item number, name, unit, quantity and so on.",
     "يقرأ صف العناوين ويقترح العمود المقابل لكل حقل: رقم الصنف والاسم والوحدة والكمية وغيرها.", "D-35, D-36"),
    ("3", "Confirm column mapping", "تأكيد ربط الأعمدة", "Super admin", "المشرف العام",
     "Confirms or corrects the mapping. The mapping is saved for the next import.", "يؤكد الربط أو يصححه، ويُحفظ الربط للاستيراد القادم.", "D-35"),
    ("4", "Check rows", "فحص الصفوف", "Store system", "نظام المستودع",
     "Flags missing units, text in number columns, duplicate item numbers and unknown locations.",
     "ينبّه إلى الوحدات الناقصة، والنصوص في أعمدة الأرقام، وأرقام الأصناف المكررة، والمواقع غير المعروفة.", "D-36"),
    ("5", "Problems found?", "هل توجد مشكلات؟", "Store system", "نظام المستودع",
     "Decision. Yes: back to the admin. No: preview.", "نقطة قرار: إن وُجدت تعود إلى المشرف، وإلا تُعرض المعاينة.", ""),
    ("6", "Fix mapping or mark rows to skip", "تصحيح الربط أو استبعاد صفوف", "Super admin", "المشرف العام",
     "Corrects the mapping or marks rows to leave out, then the rows are checked again.", "يصحح الربط أو يحدد الصفوف المستبعدة، ثم تُفحص الصفوف من جديد.", ""),
    ("7", "Review differences, choose per field", "مراجعة الفروقات والاختيار لكل حقل", "Super admin", "المشرف العام",
     "Sees new items and every changed name, price or quantity, old and new side by side, and chooses per field: add, keep the old value or take the new one.",
     "يرى الأصناف الجديدة وكل تغيّر في الاسم أو السعر أو الكمية، والقيمتين القديمة والجديدة متجاورتين، ثم يختار لكل حقل: الإضافة، أو الإبقاء على القديم، أو أخذ الجديد.", "D-76"),
    ("8", "Import", "الاستيراد", "Store system", "نظام المستودع",
     "Creates or updates items, records the quantities as opening-balance movements, and keeps a log of who imported what and when.",
     "ينشئ الأصناف أو يحدّثها، ويسجّل الكميات حركاتٍ افتتاحية، ويحفظ سجلًا بمن استورد وماذا ومتى.", "A-14"),
]

STILL_TO_MODEL = [
    ("Phase 2: suppliers, quotations, purchase orders, receipts against POs, supplier invoices and the year-end output for accounting.",
     "المرحلة الثانية: الموردون وعروض الأسعار وأوامر الشراء والاستلام مقابلها وفواتير الموردين ومخرجات نهاية السنة للمحاسبة."),
    ("Stock count and adjustments, returns from projects, transfers between the main store and a project's site store (D-86).",
     "جرد المخزون والتسويات، والمرتجعات من المشاريع، والتحويل بين المستودع الرئيسي ومستودع الموقع المؤقت (D-86)."),
    ("Delegation (D-60) and the general manager's approval in detail (D-65).", "التفويض (D-60)، واعتماد المدير العام بالتفصيل (D-65)."),
    ("Selling materials to a buyer: outside phase 1 (D-79).", "بيع المواد لمشترٍ: خارج المرحلة الأولى (D-79)."),
]
