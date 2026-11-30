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
from render_bpmn import render
from shared import B, L, ROOT, esc, page, table

DOCS = ROOT / "docs"
UPD = L(*C.UPDATED)
STATUS = L("Draft v0.2", "مسودة 0.2")
PRI = {"now": ("now", "Now", "الآن"), "prd": ("prd", "Before PRD", "قبل PRD"), "later": ("later", "Later", "لاحقًا")}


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

    b.append(f'<h2 id="vision">{L("Vision and roadmap", "الرؤية وخريطة الطريق")}</h2>')
    b.append(B("p", "The procurement module is the first part of a larger internal operations platform for the group.",
               "وحدة المشتريات هي الجزء الأول من منصة تشغيل داخلية أكبر للمجموعة.", "lead"))
    road = "".join(f'<li class="{"cur" if cur else ""}"><b>{L(*t)}</b>{L(*d)}</li>' for t, d, cur in C.ROADMAP)
    b.append(f'<ol class="road">{road}</ol>')
    items = "".join(f"<li>{rich(e, a)}</li>" for e, a in C.ODOO_READY)
    b.append(f'<div class="panel"><b>{L("Design for the Odoo phase (D-26)", "التصميم الجاهز لمرحلة Odoo (D-26)")}</b><ul>{items}</ul></div>')

    b.append(f'<h2 id="decided">{L("Decided", "ما تقرر")}</h2>')
    b.append(table([("ID", "الرقم"), ("Decision", "القرار"), ("Source", "المصدر")],
                   [[i, L(e, a), L(se, sa)] for i, e, a, se, sa in C.DECIDED], col_cls=["id", "", "refs"]))

    b.append(f'<h2 id="assumptions">{L("Assumptions to confirm", "افتراضات تحتاج إلى تأكيد")}</h2>')
    b.append(table([("ID", "الرقم"), ("Assumption", "الافتراض"), ("If wrong", "إن لم يصح")],
                   [[i, L(e, a), L(we, wa)] for i, e, a, we, wa in C.ASSUMPTIONS], col_cls=["id", "", ""]))

    b.append(f'<h2 id="questions">{L("Open questions", "أسئلة مفتوحة")}</h2>')
    b.append(B("p", 'Now: shapes the process maps. Before PRD: must be answered before the PRD is written. Later: can wait for UI or build.',
               "«الآن»: يؤثر في مخططات الإجراءات. «قبل PRD»: يلزم حسمه قبل كتابة الوثيقة. «لاحقًا»: يمكن أن ينتظر مرحلة التصميم أو البناء.", "lead"))
    for (ge, ga), qs in C.QUESTIONS:
        b.append(f"<h3>{L(ge, ga)}</h3>")
        b.append(table([("ID", "الرقم"), ("Question", "السؤال"), ("Priority", "الأولوية")],
                       [[q, L(e, a), tag(p)] for q, e, a, p in qs], col_cls=["id", "", ""]))

    b.append(f'<h2 id="parking">{L("Parking lot: future modules", "مؤجَّل: وحدات المستقبل")}</h2>')
    b.append('<div class="panel"><ul>' + "".join(f"<li>{rich(e, a)}</li>" for e, a in C.PARKING) + "</ul></div>")

    allq = [q for _, qs in C.QUESTIONS for q in qs]
    counts = '<div class="counts">' + "".join(
        f"<div><b>{n}</b><span>{L(e, a)}</span></div>" for n, e, a in [
            (len(C.DECIDED), "decided", "قرارًا"), (len(C.ASSUMPTIONS), "assumptions", "افتراضًا"),
            (len(allq), "open questions", "سؤالًا مفتوحًا"), (sum(q[3] == "now" for q in allq), "needed now", "مطلوبًا الآن")]) + "</div>"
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
    pr, sign = P.purchase_request(), P.sign_with_code()
    xml = {
        "pr-en": pr.to_xml(("Internal purchase request", "طلب الشراء الداخلي"), "en"),
        "pr-ar": pr.to_xml(("Internal purchase request", "طلب الشراء الداخلي"), "ar", rtl=True),
        "sign-en": sign.to_xml(("Sign with email code", "التوقيع برمز البريد"), "en"),
        "sign-ar": sign.to_xml(("Sign with email code", "التوقيع برمز البريد"), "ar", rtl=True),
    }
    out = DOCS / "bpmn"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.bpmn"):
        old.unlink()
    names = {"pr": "purchase-request", "sign": "sign-with-email-code"}
    for k, v in xml.items():
        base, lang = k.split("-")
        (out / f"{names[base]}.{lang}.bpmn").write_text(v)
    svgs = render([(k, v, k.endswith("-ar")) for k, v in xml.items()])

    files = " · ".join(f'<a href="bpmn/{n}.{lg}.bpmn"><code>{n}.{lg}.bpmn</code></a>' for n in names.values() for lg in ("en", "ar"))
    b = []
    b.append(f'<h2>{L("1. Internal purchase request", "١. طلب الشراء الداخلي")}</h2>')
    b.append(B("p", "From \"materials needed\" to an approved, sealed request handed to the procurement cycle. Any return sends the request back to the requester and the whole cycle starts again.",
               "من لحظة الحاجة إلى المواد حتى يصبح الطلب معتمدًا ومختومًا وينتقل إلى دورة المشتريات. وأي إرجاع يعيد الطلب إلى مقدّمه لتبدأ الدورة من أولها.", "lead"))
    b.append(figure("pr", svgs, ("Internal purchase request, BPMN 2.0", "طلب الشراء الداخلي، مخطط BPMN 2.0")))
    b.append(steps_table(P.PR_STEPS))
    b.append(f'<h2>{L("2. Sign with email code", "٢. التوقيع برمز البريد")}</h2>')
    b.append(B("p", "Used three times in diagram 1 (steps 2, 6 and 9), where it appears as a call activity with a bold border.",
               "يتكرر ثلاث مرات في المخطط ١ (الخطوات ٢ و٦ و٩)، ويظهر هناك مربعًا بإطار عريض.", "lead"))
    b.append(figure("sign", svgs, ("Sign with email code, BPMN 2.0", "التوقيع برمز البريد، مخطط BPMN 2.0")))
    b.append(steps_table(P.SIGN_STEPS))
    b.append(f'<h2>{L("3. Still to model", "٣. ما بقي رسمه")}</h2>')
    items = "".join(f"<li>{L(e, a)}</li>" for e, a in P.STILL_TO_MODEL)
    b.append(f'<div class="panel"><b>{L("Step 11, the procurement cycle, is waiting for your description. Expected parts, to be confirmed:", "الخطوة ١١، دورة المشتريات، تنتظر وصفك. الأجزاء المتوقعة، وهي قابلة للتعديل:")}</b><ul>{items}</ul>'
             + B("p", "Open questions that will change diagram 1: Q-08, Q-09, Q-10, Q-11, Q-12, Q-13, Q-14, Q-15.",
                 "أسئلة مفتوحة ستغيّر المخطط ١: Q-08 وQ-09 وQ-10 وQ-11 وQ-12 وQ-13 وQ-14 وQ-15.") + "</div>")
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
                ("Business process maps in BPMN 2.0 for the procurement module. Version 0.2 covers the internal purchase request and signing as decided so far. The procurement cycle after approval is still to be described.",
                 "مخططات إجراءات وحدة المشتريات بترميز BPMN 2.0. تغطي النسخة 0.2 طلب الشراء الداخلي والتوقيع كما تقررا حتى الآن، أما دورة المشتريات بعد الاعتماد فتنتظر الوصف."),
                [("Status", "الحالة", STATUS), ("Updated", "آخر تحديث", UPD)],
                "\n".join(b), extra_head=extra)


# --- stakeholders -------------------------------------------------------------------
def build_stakeholders() -> str:
    scope = {"now": ("now", "Now", "الآن"), "later": ("later", "Later", "لاحقًا"), "open": ("later", "Open", "مفتوح")}
    b = []
    b.append(f'<h2>{L("Relationship map", "خريطة العلاقات")}</h2>')
    b.append(B("p", "People inside each company hand the request on in a fixed order. The super admin runs the whole platform. Microsoft 365 provides sign-in and email; accounting receives the year-end output.",
               "ينتقل الطلب بين موظفي الشركة بترتيب ثابت، ويدير المشرف العام المنصة كلها. يوفّر Microsoft 365 الدخول والبريد، وتستلم المحاسبة مخرجات نهاية السنة.", "lead"))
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
    b.append(f'<p class="lead">{keyline}. {L("Covers the internal purchase request; the procurement cycle is added once described.", "يغطي الجدول طلب الشراء الداخلي، وتُضاف دورة المشتريات بعد وصفها.")}</p>')
    rows = [[L(*step)] + [f'<b class="{v}">{v}</b>' if v else "" for v in vals] for step, vals in S.RACI]
    b.append(table([("Step", "الخطوة")] + S.RACI_COLS, rows, cls="raci", col_cls=[""] + ["c"] * 6))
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


def main() -> None:
    (DOCS / "concept.html").write_text(build_concept())
    (DOCS / "stakeholders.html").write_text(build_stakeholders())
    (DOCS / "process-procurement.html").write_text(build_process())
    print("Built docs/concept.html, docs/process-procurement.html, docs/stakeholders.html and docs/bpmn/*.bpmn")


if __name__ == "__main__":
    main()
