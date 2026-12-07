"""Build all project documents into docs/ (bilingual, Almiras design system).

Usage (needs Playwright + Chromium for the BPMN drawings):
    python tools/docs/build_docs.py

Outputs:
    docs/concept.html
    docs/process-procurement.html      (BPMN drawn as inline SVG, English and Arabic)
    docs/stakeholders.html
    docs/bpmn/*.en.bpmn, *.ar.bpmn     (BPMN 2.0 XML for BPMN tools)
"""
from __future__ import annotations

from pathlib import Path

import concept_content as C
import process_content as P
import stakeholders_content as S
import reviews_content as RV
import plan_content as PL
import review_plan_content as RP
import review_build_1a_content as RB1A
from render_bpmn import render
from shared import B, L, ROOT, esc, page, rid, table

DOCS = ROOT / "docs"
UPD = L(*C.UPDATED)
STATUS = L("Draft v0.3", "مسودة 0.3")
PRI = {"now": ("now", "Now", "الآن"), "prd": ("prd", "Before PRD", "قبل PRD"), "later": ("later", "Later", "لاحقًا"), "done": ("done", "Answered", "أُجيب")}


def tag(key: str) -> str:
    cls, en, ar = PRI[key]
    return f'<span class="tag {cls}">{L(en, ar)}</span>'


def rich(en: str, ar: str) -> str:
    return L(en, ar, raw=True)


# --- concept board ------------------------------------------------------------------
def build_concept() -> str:
    b = []
    b.append(f'<h2 id="process">{L("How we work", "طريقة العمل")}</h2>')
    b.append(table([("Stage", "المرحلة"), ("Output", "المخرجات"), ("Who reviews", "من يراجع"), ("Gate to move on", "شرط الانتقال")],
                   [[f"<b>{L(*s)}</b>", L(*o) if o[0] != "docs/prd.html" else "<code>docs/prd.html</code>", L(*r), L(*g)] for s, o, r, g in C.STAGES]))
    b.append(B("p", "Reviewers are only called at the stages above, or when Mohamed asks.", "لا يُستدعى المراجعون إلا في المراحل المذكورة أعلاه، أو عندما يطلب محمد ذلك.", "lead"))

    b.append(f'<h2 id="team">{L("The team", "فريق العمل")}</h2>')
    b.append(table([("Agent", "الوكيل"), ("Role", "الدور"), ("Called at", "متى يُستدعى")],
                   [[f"<b>{L(*a)}</b>", L(*r), L(*w)] for a, r, w in C.TEAM]))
    b.append(B("p", "The agents will be set up as Claude Code subagents in .claude/agents/. Each reads this board, the PRD and the process maps first, so they share full context.",
               "سنُعدّ الوكلاء داخل Claude Code في المجلد ‎.claude/agents/‎، ويقرأ كل منهم هذه اللوحة ووثيقة المتطلبات ومخططات الإجراءات قبل أي مهمة، ليعملوا جميعًا على السياق نفسه.", "lead"))

    b.append(f'<h2 id="vision">{L("Vision and phases", "الرؤية والمراحل")}</h2>')
    b.append(B("p", "Procurement is the first part of a larger internal operations platform for the group, built in three phases (D-28).",
               "المشتريات هي الجزء الأول من منصة تشغيل داخلية أكبر للمجموعة، تُبنى على ثلاث مراحل (D-28).", "lead"))
    road = "".join(f'<li class="{"cur" if cur else ""}"><b>{L(*t)}</b>{L(*d)}</li>' for t, d, cur in C.ROADMAP)
    b.append(f'<ol class="road">{road}</ol>')
    b.append(f'<h3 id="companies">{L("Group companies (D-83)", "شركات المجموعة (D-83)")}</h3>')
    b.append(table([("#", "#"), ("English name", "الاسم بالإنجليزية"), ("Arabic name", "الاسم بالعربية"), ("Short name", "الاسم المختصر"), ("English short name", "الاسم المختصر بالإنجليزية"), ("Code", "الرمز"), ("Role", "الصفة")],
                   [[str(n), esc(en), f'<span lang="ar" dir="rtl">{esc(ar)}</span>', f'<span lang="ar" dir="rtl">{esc(sh)}</span>', esc(sen), f"<b>{esc(code)}</b>", L(*role)] for n, en, ar, sh, role, code, sen in C.COMPANIES],
                   col_cls=["id", "", "", "", "", "", ""]))
    items = "".join(f"<li>{rich(e, a)}</li>" for e, a in C.ODOO_READY)
    b.append(f'<div class="panel"><b>{L("Design for the Odoo phase (D-26)", "التصميم الجاهز لمرحلة Odoo (D-26)")}</b><ul>{items}</ul></div>')

    b.append(f'<h2 id="decided">{L("Decided", "ما تقرر")}</h2>')
    b.append(table([("ID", "الرقم"), ("Decision", "القرار"), ("Source", "المصدر")],
                   [[i, L(e, a), L(se, sa)] for i, e, a, se, sa in C.DECIDED], col_cls=["id", "", "refs"]))

    b.append(f'<h2 id="assumptions">{L("Assumptions", "الافتراضات")}</h2>')
    def a_status(i):
        cls, en, ar = C.ASSUMPTION_STATUS.get(i, ("done", "Confirmed: D-88", "تأكد: D-88"))
        return f'<span class="tag {cls}">{L(en, ar)}</span>'
    b.append(table([("ID", "الرقم"), ("Assumption", "الافتراض"), ("If wrong", "إن لم يصح"), ("Status", "الحالة")],
                   [[i, L(e, a), L(we, wa), a_status(i)] for i, e, a, we, wa in C.ASSUMPTIONS], col_cls=["id", "", "", ""]))

    b.append(f'<h2 id="questions">{L("Open questions", "أسئلة مفتوحة")}</h2>')
    b.append(B("p", 'Now: shapes the process maps. Before PRD: must be answered before the PRD is written. Later: can wait for UI or build. Answered: kept for the record.',
               "«الآن»: يؤثر في مخططات الإجراءات. «قبل PRD»: يلزم حسمه قبل كتابة الوثيقة. «لاحقًا»: يمكن أن ينتظر مرحلة التصميم أو البناء. «أُجيب»: يبقى للتوثيق.", "lead"))
    for (ge, ga), qs in C.QUESTIONS:
        b.append(f"<h3>{L(ge, ga)}</h3>")
        b.append(table([("ID", "الرقم"), ("Question", "السؤال"), ("Priority", "الأولوية")],
                       [[q, L(e, a), tag(p)] for q, e, a, p in qs], col_cls=["id", "", ""]))

    b.append(f'<h2 id="suggestions">{L("Suggestions for store management", "مقترحات لإدارة المستودع")}</h2>')
    b.append(B("p", "Features you did not mention that most store systems need. Recommended phase shown on the right; tell me which to keep.",
               "خصائص لم تُذكر ويحتاجها أغلب أنظمة المستودعات، مع المرحلة المقترحة لكل منها. أخبرني بما تريد الإبقاء عليه.", "lead"))
    b.append(table([("Suggestion", "المقترح"), ("Phase", "المرحلة")],
                   [[rich(e, a), f'<span class="tag {"now" if ph == "1" else "later"}">{L("Phase 1", "المرحلة الأولى") if ph == "1" else L("Later", "لاحقًا")}</span>'] for e, a, ph in C.SUGGESTIONS]))
    b.append(f'<h2 id="parking">{L("Parking lot: future modules", "مؤجَّل: وحدات المستقبل")}</h2>')
    b.append('<div class="panel"><ul>' + "".join(f"<li>{rich(e, a)}</li>" for e, a in C.PARKING) + "</ul></div>")

    allq = [q for _, qs in C.QUESTIONS for q in qs]
    counts = '<div class="counts">' + "".join(
        f"<div><b>{n}</b><span>{L(e, a)}</span></div>" for n, e, a in [
            (len(C.DECIDED), "decided", "قرارًا"), (len(C.ASSUMPTIONS), "assumptions", "افتراضًا"),
            (sum(q[3] != "done" for q in allq), "open questions", "سؤالًا مفتوحًا"), (sum(q[3] == "now" for q in allq), "needed now", "مطلوبًا الآن")]) + "</div>"
    extra = """<style>
ol.road{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px;padding:0;margin:0 0 16px;list-style:none;counter-reset:r}
ol.road li{background:var(--surface-sand);border-radius:14px;padding:16px;counter-increment:r}
ol.road li::before{content:counter(r);display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--ink);color:var(--surface);font-weight:600;font-size:14px;margin-bottom:8px}
ol.road li.cur::before{background:var(--orange);color:#fff}
ol.road b{display:block}
</style>"""
    return page("concept.html", ("Concept board", "لوحة المفهوم"),
                ("Procurement module. What we have decided, what is assumed and still needs a yes or no, and what is open. This is the input for the PRD. IDs stay stable, so we can refer to them in chat, for example \"Q-14: yes\".",
                 "وحدة المشتريات: ما تقرر، وما نفترضه وينتظر التأكيد، وما زال مفتوحًا. هذه اللوحة هي مدخل وثيقة المتطلبات. أرقام البنود ثابتة لنشير إليها في المحادثة، مثل «Q-14: نعم»."),
                [("Status", "الحالة", STATUS), ("Updated", "آخر تحديث", UPD)],
                "\n".join(b), extra_head=extra, counts=counts)


# --- process maps -------------------------------------------------------------------
LEGEND = [
    ('<circle cx="26" cy="18" r="14" fill="#fff" stroke="#0b2a3c" stroke-width="1.5"/>', ("Start event", "حدث البداية"), ("What triggers the process.", "ما يطلق الإجراء.")),
    ('<circle cx="26" cy="18" r="14" fill="#fff" stroke="#0b2a3c" stroke-width="4"/>', ("End event", "حدث النهاية"), ("How the process ends.", "كيف ينتهي الإجراء.")),
    ('<rect x="4" y="4" width="44" height="28" rx="6" fill="#fff" stroke="#0b2a3c" stroke-width="1.5"/><circle cx="12" cy="11" r="3" fill="none" stroke="#0b2a3c"/>', ("User task", "مهمة مستخدم"), ("A person does this in the app.", "يؤديها شخص داخل التطبيق.")),
    ('<rect x="4" y="4" width="44" height="28" rx="6" fill="#ffeee8" stroke="#0b2a3c" stroke-width="1.5"/><circle cx="12" cy="11" r="3.5" fill="none" stroke="#0b2a3c" stroke-dasharray="2 1.5"/>', ("System task", "مهمة النظام"), ("The system does this automatically (sand).", "ينفذها النظام تلقائيًا (باللون الرملي).")),
    ('<rect x="4" y="4" width="44" height="28" rx="6" fill="#fff" stroke="#0b2a3c" stroke-width="4"/>', ("Call activity", "استدعاء إجراء"), ("Runs another process (here: signing).", "يشغّل إجراءً آخر، وهو هنا التوقيع.")),
    ('<rect x="4" y="4" width="44" height="28" rx="6" fill="#ffd0be" stroke="#0b2a3c" stroke-width="1.5"/><rect x="21" y="22" width="10" height="9" fill="#fff" stroke="#0b2a3c"/><path d="M26 24v5M23.5 26.5h5" stroke="#0b2a3c"/>', ("Collapsed sub-process", "إجراء فرعي مطوي"), ("A whole process in one box, detailed later.", "إجراء كامل في مربع واحد، يُفصَّل لاحقًا.")),
    ('<path d="M26 3l15 15-15 15-15-15z" fill="#fff" stroke="#0b2a3c" stroke-width="1.5"/>', ("Exclusive gateway", "بوابة قرار"), ("A decision: exactly one path is taken.", "نقطة قرار يُسلك فيها مسار واحد فقط.")),
    ('<path d="M26 3l15 15-15 15-15-15z" fill="#fff" stroke="#0b2a3c" stroke-width="1.5"/><circle cx="26" cy="18" r="6" fill="none" stroke="#0b2a3c" stroke-width="2"/>', ("Inclusive gateway", "بوابة شاملة"), ("One or more paths can be taken.", "قد يُسلك مسار واحد أو أكثر.")),
    ('<path d="M4 18h40" stroke="#0b2a3c" stroke-width="1.5"/><path d="M44 13l6 5-6 5z" fill="#0b2a3c"/>', ("Sequence flow", "تسلسل الخطوات"), ("The order of steps.", "ترتيب الخطوات.")),
    ('<rect x="4" y="4" width="44" height="28" rx="6" fill="#f9e4dd" stroke="#9b3317" stroke-width="1.5"/><path d="M4 33h44" stroke="#9b3317" stroke-width="1.5"/>', ("Return path", "مسار الإرجاع"), ("Returns, rejections and lockouts (red).", "الإرجاع والرفض والإيقاف (بالأحمر).")),
    ('<path d="M18 6h-8v24h8" fill="none" stroke="#5e7580" stroke-width="1.5"/><path d="M30 18h18" stroke="#5e7580" stroke-dasharray="2 2"/>', ("Annotation", "ملاحظة"), ("A note or an open question.", "ملاحظة أو سؤال مفتوح.")),
    ('<rect x="2" y="4" width="48" height="28" fill="#fff" stroke="#0b2a3c" stroke-width="1.5"/><path d="M10 4v28M10 18h40" stroke="#0b2a3c"/>', ("Pool and lanes", "الحوض والمسارات"), ("Each lane shows who does the step.", "كل مسار يبيّن من يؤدي الخطوة.")),
]


def steps_table(rows) -> str:
    return table([("Step", "الخطوة"), ("Name", "الاسم"), ("Who", "المسؤول"), ("What happens", "ما يحدث"), ("Board refs", "مراجع اللوحة")],
                 [[s, f"<b>{L(ne, na)}</b>", L(we, wa), L(de, da), r] for s, ne, na, we, wa, de, da, r in rows],
                 col_cls=["id", "", "", "", "refs"])


def figure(key: str, svgs: dict, title: tuple[str, str]) -> str:
    en = svgs[f"{key}-en"].replace(f'aria-label="{key}-en"', f'aria-label="{esc(title[0])}"')
    ar = svgs[f"{key}-ar"].replace(f'aria-label="{key}-ar"', f'aria-label="{esc(title[1])}"')
    return f"""<div class="figbox">
<label class="fitctl"><input type="checkbox" class="fit"> {L("Fit to width", "ملاءمة العرض")}</label>
<div class="fig en" dir="ltr">{en}</div><div class="fig ar" dir="rtl">{ar}</div>
</div>
<p class="hint">{L("Scroll sideways to follow the process, or tick Fit to width for the overview.", "مرّر أفقيًا لتتبع الإجراء، أو اختر «ملاءمة العرض» لرؤيته كاملًا.")}</p>"""


def build_process() -> str:
    procs = {"pr": P.purchase_request(), "sign": P.sign_with_code(), "move": P.store_movement(), "import": P.inventory_import()}
    xml = {}
    for key, proc in procs.items():
        xml[f"{key}-en"] = proc.to_xml(proc.pool_name, "en")
        xml[f"{key}-ar"] = proc.to_xml(proc.pool_name, "ar", rtl=True)
    out = DOCS / "bpmn"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.bpmn"):
        old.unlink()
    names = {"pr": "purchase-request", "sign": "sign-with-email-code", "move": "receive-or-issue-materials", "import": "inventory-import"}
    for k, v in xml.items():
        base, lang = k.rsplit("-", 1)
        (out / f"{names[base]}.{lang}.bpmn").write_text(v)
    svgs = render([(k, v, k.endswith("-ar")) for k, v in xml.items()])

    files = " · ".join(f'<a href="bpmn/{n}.{lg}.bpmn"><code>{n}.{lg}.bpmn</code></a>' for n in names.values() for lg in ("en", "ar"))
    b = []
    b.append(f'<h2>{L("1. Internal purchase request", "١. طلب الشراء الداخلي")}</h2>')
    b.append(B("p", "From \"materials needed\" to the procurement manager accepting the signed request, where phase 1 ends. Each line is issued from the store, bought, or both. The store manager confirms and passes the request on; only procurement can return it, whole or line by line.",
               "من لحظة الحاجة إلى المواد حتى يقبل مدير المشتريات الطلب الموقّع، وعندها تنتهي المرحلة الأولى. ويُصرف كل بند من المستودع أو يُشترى أو الاثنان معًا. ويؤكد أمين المستودع المتوفر ويمرر الطلب، ولا يُرجعه إلا المشتريات، كاملًا أو بندًا بندًا.", "lead"))
    b.append(figure("pr", svgs, ("Internal purchase request, BPMN 2.0", "طلب الشراء الداخلي، مخطط BPMN 2.0")))
    b.append(steps_table(P.PR_STEPS))
    b.append(f'<h2>{L("2. Sign with email code", "٢. التوقيع برمز البريد")}</h2>')
    b.append(B("p", "Used in diagram 1 for the applicant (step 2) and the store manager (step 5). It appears there as a call activity with a bold border.",
               "يُستخدم في المخطط ١ لتوقيع مقدّم الطلب (الخطوة ٢) وتوقيع أمين المستودع (الخطوة ٥)، ويظهر هناك مربعًا بإطار عريض.", "lead"))
    b.append(figure("sign", svgs, ("Sign with email code, BPMN 2.0", "التوقيع برمز البريد، مخطط BPMN 2.0")))
    b.append(steps_table(P.SIGN_STEPS))
    b.append(f'<h2>{L("3. Receive or issue materials", "٣. استلام المواد أو صرفها")}</h2>')
    b.append(B("p", "One flow for every store movement, in or out, with any party on either side. The counterpart has no account and signs with a finger on the store manager's phone.",
               "إجراء واحد لكل حركة مخزنية، استلامًا أو صرفًا، مع أي طرف في الجانبين. الطرف الآخر لا يملك حسابًا، فيوقّع بإصبعه على جوال أمين المستودع.", "lead"))
    b.append(figure("move", svgs, ("Receive or issue materials, BPMN 2.0", "استلام المواد أو صرفها، مخطط BPMN 2.0")))
    b.append(steps_table(P.MOVE_STEPS))
    b.append(f'<h2>{L("4. Load inventory from Excel", "٤. تحميل المخزون من Excel")}</h2>')
    b.append(B("p", "The admin loads today's Excel register into the inventory, maps its columns once, and checks a preview before anything changes.",
               "يحمّل المشرف سجل Excel الحالي إلى المخزون، ويربط أعمدته مرة واحدة، ويراجع المعاينة قبل أي تغيير.", "lead"))
    b.append(figure("import", svgs, ("Load inventory from Excel, BPMN 2.0", "تحميل المخزون من Excel، مخطط BPMN 2.0")))
    b.append(steps_table(P.IMPORT_STEPS))
    b.append(f'<h2>{L("5. Still to model", "٥. ما بقي رسمه")}</h2>')
    items = "".join(f"<li>{L(e, a)}</li>" for e, a in P.STILL_TO_MODEL)
    b.append(f'<div class="panel"><ul>{items}</ul></div>')
    b.append(f'<h2>{L("How to read the diagrams", "كيف تُقرأ المخططات")}</h2>')
    b.append('<div class="legend">' + "".join(
        f'<div><svg viewBox="0 0 52 36" aria-hidden="true">{s}</svg><span><b>{L(*t)}</b>{L(*d)}</span></div>' for s, t, d in LEGEND) + "</div>")
    b.append(f'<h2>{L("Source files", "الملفات المصدرية")}</h2>')
    b.append(B("p", "BPMN 2.0 XML, in English and Arabic. They open in Camunda Modeler, bpmn.io and other BPMN tools. The Arabic diagrams run right to left.",
               "ملفات BPMN 2.0 بصيغة XML بالعربية والإنجليزية، تفتح في Camunda Modeler وbpmn.io وغيرها من أدوات BPMN. وتسير المخططات العربية من اليمين إلى اليسار.", "lead"))
    b.append(f"<p>{files}</p>")
    extra = """<style>
.figbox{position:relative;border:1px solid var(--line);border-radius:14px;background:#fff;overflow:hidden}
.fig{overflow:auto;max-height:78vh}
.fig svg{display:block;max-width:none;height:auto}
.figbox:has(.fit:checked) .fig svg{width:100%}
.fitctl{position:absolute;top:10px;inset-inline-end:12px;z-index:2;display:inline-flex;gap:8px;align-items:center;background:#fff;color:#0b2a3c;border:1px solid #d9dfe2;border-radius:10px;padding:6px 12px;font-size:14px;font-weight:600;cursor:pointer}
.fitctl input{accent-color:#0b2a3c;width:18px;height:18px;margin:0}
.hint{font-size:14px;color:var(--ink-muted);margin:8px 0 0}
.legend{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px;margin-top:12px}
.legend div{display:flex;gap:12px;align-items:center;background:var(--surface-sand);border-radius:12px;padding:10px 14px;font-size:15px}
.legend svg{flex:0 0 52px;height:36px}
.legend b{display:block;font-weight:600}
</style>"""
    return page("process-procurement.html", ("Procurement process", "إجراءات المشتريات"),
                ("Business process maps in BPMN 2.0 for phase 1: the internal purchase request, signing, receiving and issuing materials, and loading the inventory. Purchasing itself is phase 2.",
                 "مخططات إجراءات المرحلة الأولى بترميز BPMN 2.0: طلب الشراء الداخلي، والتوقيع، واستلام المواد وصرفها، وتحميل المخزون. أما الشراء نفسه فمكانه المرحلة الثانية."),
                [("Status", "الحالة", STATUS), ("Updated", "آخر تحديث", UPD)],
                "\n".join(b), extra_head=extra)


# --- stakeholders -------------------------------------------------------------------
def build_stakeholders() -> str:
    scope = {"now": ("now", "Now", "الآن"), "later": ("later", "Later", "لاحقًا"), "open": ("later", "Open", "مفتوح")}
    b = []
    b.append(f'<h2>{L("Relationship map", "خريطة العلاقات")}</h2>')
    b.append(B("p", "People inside each company hand the request on in a fixed order. The super admin runs the whole platform. Microsoft 365 provides sign-in and email; accounting receives the year-end output.",
               "ينتقل الطلب بين موظفي الشركة بترتيب ثابت. السائقون والفنيون لا يملكون حسابات، ويوقّعون مستندات المستودع في الموقع. ويدير المشرف العام المنصة كلها، ويوفّر Microsoft 365 الدخول والبريد.", "lead"))
    b.append(f'<div class="map"><div class="en">{S.map_svg("en")}</div><div class="ar">{S.map_svg("ar")}</div></div>')
    b.append('<div class="key">' + "".join(f"<span>{svg}{L(*t)}</span>" for svg, t in S.KEY) + "</div>")
    b.append(f'<h2>{L("Who they are and what they need", "من هم وماذا يحتاجون")}</h2>')
    rows = []
    for name, who, does, matters, sc, refs in S.PEOPLE:
        c, e, a = scope[sc]
        rows.append([f"<b>{L(*name)}</b>", L(*who), L(*does), L(*matters), f'<span class="tag {c}">{L(e, a)}</span>', refs])
    b.append(table([("Stakeholder", "صاحب العلاقة"), ("Who", "من هو"), ("What they do in the system", "دوره في النظام"),
                    ("What matters to them", "ما يهمه"), ("Scope", "النطاق"), ("Board refs", "مراجع اللوحة")], rows,
                   col_cls=["", "", "", "", "", "refs"]))
    b.append(f'<h2>{L("Responsibility by step", "المسؤوليات في كل خطوة")}</h2>')
    keyline = " · ".join(f"<b>{k}</b> {L(*v)}" for k, v in S.RACI_KEY.items())
    b.append(f'<p class="lead">{keyline}. {L("Covers phase 1: the purchase request and the store.", "يغطي الجدول المرحلة الأولى: طلب الشراء والمستودع.")}</p>')
    rows = [[L(*step)] + [f'<b class="{v}">{v}</b>' if v else "" for v in vals] for step, vals in S.RACI]
    b.append(table([("Step", "الخطوة")] + S.RACI_COLS, rows, cls="raci", col_cls=[""] + ["c"] * len(S.RACI_COLS)))
    extra = """<style>
.map{overflow-x:auto;border:1px solid var(--line);border-radius:14px;background:#fff}
.map svg{display:block;width:100%;min-width:900px;height:auto}
.key{display:flex;flex-wrap:wrap;gap:8px 20px;font-size:14px;color:var(--ink-muted);margin-top:10px}
.key span{display:inline-flex;align-items:center;gap:8px}
.raci b{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;font-size:13px}
.raci b.R{background:var(--ink);color:var(--surface)}
.raci b.A{background:var(--orange);color:#fff}
.raci b.C{border:1.5px solid var(--ink)}
.raci b.I{color:var(--ink-muted);border:1px dashed var(--ink-muted)}
</style>"""
    return page("stakeholders.html", ("Stakeholders", "أصحاب العلاقة"),
                ("Who takes part in the procurement module, how they relate to each other and to the system, and who is responsible for each step.",
                 "من يشارك في وحدة المشتريات، وكيف يرتبط بعضهم ببعض وبالنظام، ومن المسؤول عن كل خطوة."),
                [("Status", "الحالة", STATUS), ("Updated", "آخر تحديث", UPD)],
                "\n".join(b), extra_head=extra)


def build_prd() -> str:
    here = Path(__file__).resolve().parent
    en, ar = (here / "prd_en.html").read_text(), (here / "prd_ar.html").read_text()
    extra = ("<style>.prd-body h2{margin-top:44px}.prd-body ul,.prd-body ol,.prd-body p{max-width:90ch}"
             ".prd-body ul,.prd-body ol{padding-inline-start:22px}</style>")
    return page("prd.html", ("PRD: phase 1", "وثيقة المتطلبات: المرحلة الأولى"),
                ("Product requirements for phase 1: the internal purchase request and the store management system. Version 0.2 folds in every decision up to D-107 and the accepted v0.1 review findings.",
                 "متطلبات المنتج للمرحلة الأولى: طلب الشراء الداخلي ونظام إدارة المستودع. تضم النسخة 0.2 كل القرارات حتى D-107 وما قُبل من مراجعة النسخة 0.1."),
                [("Status", "الحالة", L("Draft v0.2", "مسودة 0.2")), ("Updated", "آخر تحديث", L("7 Dec 2026", "7 ديسمبر 2026")),
                 ("Owner", "المالك", L("Mohamed, with the product manager agent", "محمد مع وكيل مدير المنتج"))],
                f'<div class="en prd-body" lang="en">{en}</div><div class="ar prd-body" lang="ar" dir="rtl">{rid(ar)}</div>', extra_head=extra)


def build_review() -> str:
    import markdown
    md = lambda s: markdown.markdown(s, extensions=["tables"])
    en = (md(RV.TRIAGE) + md(RV.DECISIONS)
          + '<h2>Senior full-stack engineer report</h2>' + md(RV.ENGINEER)
          + '<h2>Product manager report</h2>' + md(RV.PRODUCT))
    ar = (md(RV.TRIAGE_AR) + md(RV.DECISIONS_AR)
          + '<h2>تقرير المهندس الأول</h2>' + md(RV.ENGINEER_AR)
          + '<h2>تقرير مدير المنتج</h2>' + md(RV.PRODUCT_AR))
    extra = "<style>.prd-body table{display:block;overflow-x:auto}.prd-body h2{margin-top:44px}</style>"
    return page("review-prd-v0.1.html", RV.TITLE,
                ("Product manager and senior full-stack engineer reviews of PRD v0.1, with the outcome and the decisions needed.",
                 "مراجعة مدير المنتج والمهندس الأول لوثيقة المتطلبات 0.1، مع النتيجة والقرارات المطلوبة."),
                [("Status", "الحالة", L("Reviews complete", "اكتملت المراجعة")), ("Date", "التاريخ", L(*RV.DATE))],
                f'<div class="en prd-body" lang="en">{en}</div><div class="ar prd-body" lang="ar" dir="rtl">{rid(ar)}</div>', extra_head=extra)


# --- implementation plan ---------------------------------------------------------------
def build_plan() -> str:
    b = []
    b.append(B("p", *PL.INTRO, cls="lead"))
    b.append(f'<h2 id="principles">{L("How we build", "طريقة البناء")}</h2>')
    b.append('<div class="panel"><ul>' + "".join(f"<li>{rich(e, a)}</li>" for e, a in PL.PRINCIPLES) + "</ul></div>")
    b.append(f'<h2 id="overview">{L("Build phases at a glance", "مراحل البناء في لمحة")}</h2>')
    b.append(table([("Phase", "المرحلة"), ("Release", "الإطلاق"), ("Name", "الاسم"), ("Goal", "الهدف"), ("Depends on", "تعتمد على")],
                   [[f"<b>{p['id']}</b>", p["release"], f"<b>{L(*p['title'])}</b>", L(*p["goal"]), L(*p["depends"])] for p in PL.PHASES],
                   col_cls=["id", "id", "", "", ""]))
    b.append(B("p", "R1: the store system goes live at Lizam on its own (D-80). R2: purchase requests join it.",
               "R1: يُطلق نظام المستودع في لزام منفردًا (D-80). R2: تنضم إليه طلبات الشراء.", "lead"))
    for p in PL.PHASES:
        b.append(f'<h2 id="phase-{p["id"]}">{p["id"]}. {L(*p["title"])}</h2>')
        b.append(B("p", *p["goal"], cls="lead"))
        def ul(items):
            return "<ul>" + "".join(f"<li>{rich(e, a)}</li>" for e, a in items) + "</ul>"
        rows = [
            [L("Release", "الإطلاق"), p["release"]],
            [L("Depends on", "تعتمد على"), L(*p["depends"])],
            [L("Scope", "النطاق"), ul(p["scope"])],
            [L("PRD requirements", "متطلبات الوثيقة"), f'<span class="ids">{rid(esc(p["prd"]))}</span>'],
            [L("Exit criteria", "شروط الإنجاز"), ul(p["exit"])],
            [L("Tests", "الاختبارات"), ul(p["tests"])],
            [L("Demo", "العرض"), L(*p["demo"])],
            [L("Needed from Mohamed", "المطلوب من محمد"), ul(p["needs"]) if p["needs"] else L("Nothing new.", "لا شيء جديد.")],
        ]
        b.append(table([("Item", "البند"), ("Detail", "التفاصيل")], rows, cls="phase", col_cls=["k", ""]))
    b.append(f'<h2 id="gates">{L("Gates and reviews", "البوابات والمراجعات")}</h2>')
    b.append(table([("Gate", "البوابة"), ("When and who", "متى ومن"), ("Passes when", "تُجتاز حين")],
                   [[f"<b>{L(*g)}</b>", L(*w), L(*c)] for g, w, c in PL.GATES]))
    b.append(f'<h2 id="done">{L("Definition of done for every phase", "تعريف الإنجاز لكل مرحلة")}</h2>')
    b.append('<div class="panel"><ul>' + "".join(f"<li>{L(e, a)}</li>" for e, a in PL.DONE) + "</ul></div>")
    b.append(f'<h2 id="readiness">{L("Go-live readiness (1F and 1I)", "جاهزية الإطلاق (1F و1I)")}</h2>')
    b.append('<div class="panel"><ul>' + "".join(f"<li>{L(e, a)}</li>" for e, a in PL.READINESS) + "</ul></div>")
    b.append(f'<h2 id="layout">{L("Repository layout", "هيكل المستودع البرمجي")}</h2>')
    b.append(f'<pre class="code" dir="ltr">{esc(PL.LAYOUT)}</pre>')
    b.append(f'<h2 id="env">{L("Environment variables", "متغيرات البيئة")}</h2>')
    b.append(B("p", "Real values never go into the repository. Secrets are set in Railway's secret store; app/api/.env.example lists every name with a placeholder.",
               "لا تدخل القيم الفعلية المستودع البرمجي أبدًا. تُضبط الأسرار في خزنة Railway، ويضم الملف app/api/.env.example كل الأسماء بقيم بديلة.", "lead"))
    b.append(f'<h2 id="railway">{L("Railway set-up for staging", "إعداد Railway لبيئة الاختبار")}</h2>')
    b.append(B("p", "Prepared, not created: nothing is created or changed on Railway until Mohamed gives the go-ahead (D-108).",
               "مُعدّ وغير مُنشأ: لا يُنشأ شيء ولا يُغيَّر على Railway حتى يوافق محمد (D-108).", "lead"))
    b.append('<div class="panel"><ol>' + "".join(f"<li>{rich(e, a)}</li>" for e, a in PL.RAILWAY) + "</ol></div>")
    b.append(f'<h3>{L("All environment variables", "كل متغيرات البيئة")}</h3>')
    b.append(table([("Variable", "المتغير"), ("From", "من المرحلة"), ("Purpose", "الغرض"), ("Secret", "سري")],
                   [[f"<code>{v}</code>", ph, L(e, a), L("Yes", "نعم") if sec else L("No", "لا")] for v, ph, e, a, sec in PL.ENV],
                   col_cls=["", "id", "", ""]))
    extra = """<style>
table.phase td.k{width:190px;font-weight:600;white-space:nowrap}
table.phase ul{margin:0;padding-inline-start:20px}
.ids{font-size:14px;color:var(--ink-muted)}
pre.code{background:var(--surface-sand);border-radius:14px;padding:16px 20px;overflow-x:auto;font-size:14px;line-height:1.5;text-align:left}
@media(max-width:600px){table.phase td.k{width:auto;white-space:normal}}
</style>"""
    return page("plan-phase1.html", ("Implementation plan: phase 1", "خطة التنفيذ: المرحلة الأولى"),
                ("Phase 1 split into small build phases and two releases (store first, then requests), with Microsoft 365 connected last (D-108). Each phase has scope, PRD requirements, exit criteria, tests and a demo.",
                 "تقسيم المرحلة الأولى إلى مراحل بناء صغيرة وإطلاقين (المستودع أولًا ثم الطلبات)، مع الربط بـ Microsoft 365 في النهاية (D-108). ولكل مرحلة نطاقها ومتطلباتها من الوثيقة وشروط إنجازها واختباراتها وعرضها."),
                [("Status", "الحالة", L(*PL.STATUS)), ("Updated", "آخر تحديث", L(*PL.UPDATED)),
                 ("Owner", "المالك", L("Mohamed, with the agent team", "محمد مع فريق الوكلاء"))],
                "\n".join(b), extra_head=extra)


def build_plan_review() -> str:
    import markdown
    md = lambda s: markdown.markdown(s, extensions=["tables"])
    en = (md(RP.TRIAGE) + md(RP.DECISIONS)
          + '<h2>Senior full-stack engineer report</h2>' + md(RP.ENGINEER)
          + '<h2>Cybersecurity auditor report</h2>' + md(RP.SECURITY)
          + '<h2>Product manager report</h2>' + md(RP.PRODUCT))
    ar = (md(RP.TRIAGE_AR) + md(RP.DECISIONS_AR)
          + '<h2>تقرير المهندس الأول</h2>' + md(RP.ENGINEER_AR)
          + '<h2>تقرير مدقق الأمن السيبراني</h2>' + md(RP.SECURITY_AR)
          + '<h2>تقرير مدير المنتج</h2>' + md(RP.PRODUCT_AR))
    extra = "<style>.prd-body table{display:block;overflow-x:auto}.prd-body h2{margin-top:44px}</style>"
    return page("review-plan-gate.html", RP.TITLE,
                ("Senior full-stack engineer, cybersecurity auditor and product manager reviews of PRD v0.2 and the phase 1 plan, what was applied, and the questions for Mohamed.",
                 "مراجعة المهندس الأول ومدقق الأمن السيبراني ومدير المنتج للنسخة 0.2 من وثيقة المتطلبات ولخطة المرحلة الأولى، وما طُبّق منها، والأسئلة الموجهة إلى محمد."),
                [("Status", "الحالة", L("Findings applied, 11 questions open", "طُبّقت الملاحظات، و11 سؤالًا مفتوحًا")), ("Date", "التاريخ", L(*RP.DATE))],
                f'<div class="en prd-body" lang="en">{en}</div><div class="ar prd-body" lang="ar" dir="rtl">{rid(ar)}</div>', extra_head=extra)


def build_review_1a() -> str:
    import markdown
    md = lambda s: markdown.markdown(s, extensions=["tables"])
    en = md(RB1A.OUTCOME) + "<h2>Senior full-stack engineer</h2>" + md(RB1A.ENGINEER) + "<h2>Cybersecurity auditor</h2>" + md(RB1A.SECURITY)
    ar = md(RB1A.OUTCOME_AR) + "<h2>المهندس الأول</h2>" + md(RB1A.ENGINEER_AR) + "<h2>مدقق الأمن السيبراني</h2>" + md(RB1A.SECURITY_AR)
    extra = "<style>.prd-body table{display:block;overflow-x:auto}.prd-body h2{margin-top:44px}</style>"
    return page("review-build-1a.html", RB1A.TITLE,
                ("Phase review of build phase 1A (foundation) by the senior full-stack engineer and the cybersecurity auditor, and what was done about each finding.",
                 "مراجعة مرحلة البناء 1A (الأساس) من المهندس الأول ومدقق الأمن السيبراني، وما عُمل في كل ملاحظة."),
                [("Status", "الحالة", L("Passed, findings applied", "اجتازت، وطُبّقت الملاحظات")), ("Date", "التاريخ", L(*RB1A.DATE))],
                f'<div class="en prd-body" lang="en">{en}</div><div class="ar prd-body" lang="ar" dir="rtl">{rid(ar)}</div>', extra_head=extra)


def main() -> None:
    (DOCS / "concept.html").write_text(build_concept())
    (DOCS / "prd.html").write_text(build_prd())
    (DOCS / "review-prd-v0.1.html").write_text(build_review())
    (DOCS / "plan-phase1.html").write_text(build_plan())
    (DOCS / "review-plan-gate.html").write_text(build_plan_review())
    (DOCS / "review-build-1a.html").write_text(build_review_1a())
    (DOCS / "stakeholders.html").write_text(build_stakeholders())
    (DOCS / "process-procurement.html").write_text(build_process())
    print("Built docs/concept.html, docs/prd.html, docs/plan-phase1.html, docs/process-procurement.html, docs/stakeholders.html and docs/bpmn/*.bpmn")


if __name__ == "__main__":
    main()
