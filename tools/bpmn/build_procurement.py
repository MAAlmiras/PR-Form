"""Build the procurement process maps.

Outputs:
  docs/bpmn/purchase-request.bpmn      BPMN 2.0 XML (opens in any BPMN tool)
  docs/bpmn/sign-with-email-code.bpmn
  docs/process-procurement.html        self-contained viewer page

Usage: python tools/bpmn/build_procurement.py
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from bpmn_gen import Process

ROOT = Path(__file__).resolve().parents[2]
VENDOR = Path(__file__).resolve().parent / "vendor"


# --- 1. Internal purchase request ---------------------------------------------------
def purchase_request() -> Process:
    p = Process("Process_PR", "Internal purchase request", [
        ("Lane_Req", "Requester", 1),
        ("Lane_Sys", "PR system", 1),
        ("Lane_Store", "Store manager", 1),
        ("Lane_Proc", "Procurement", 1),
    ])
    n = p.node
    n("S1", "startEvent", "Materials needed", "Lane_Req", 0)
    n("T1", "userTask", "1. Fill in purchase request", "Lane_Req", 1)
    n("T2", "callActivity", "2. Sign request (email code)", "Lane_Req", 2, attrs={"calledElement": "Process_Sign"})
    n("T3", "serviceTask", "3. Number request, notify store manager", "Lane_Sys", 3)
    n("T4", "userTask", "4. Check stock, enter quantity available", "Lane_Store", 4)
    n("G1", "exclusiveGateway", "5. Request OK?", "Lane_Store", 5)
    n("T5", "callActivity", "6. Sign stock check (email code)", "Lane_Store", 6, attrs={"calledElement": "Process_Sign"})
    n("T6", "userTask", "7. Review request and stock check", "Lane_Proc", 7)
    n("G2", "exclusiveGateway", "8. Approve?", "Lane_Proc", 8)
    n("T7", "callActivity", "9. Sign approval (email code)", "Lane_Proc", 9, attrs={"calledElement": "Process_Sign"})
    n("T8", "serviceTask", "10. Generate PDF, seal, time-stamp, email signers", "Lane_Sys", 10)
    n("P1", "subProcess", "11. Procurement cycle (to be modelled)", "Lane_Proc", 11)
    n("E1", "endEvent", "Materials ordered", "Lane_Proc", 12)
    n("TV", "serviceTask", "R1. Void signatures, notify requester with reason", "Lane_Sys", 6)
    n("TR", "userTask", "R2. Revise request", "Lane_Req", 4)

    f = p.flow
    f("F1", "S1", "T1")
    f("F2", "T1", "T2")
    f("F3", "T2", "T3", route="vh")
    f("F4", "T3", "T4", route="vh")
    f("F5", "T4", "G1")
    f("F6", "G1", "T5", "Yes")
    f("F7", "G1", "TV", "No: return", route="vh")
    f("F8", "T5", "T6", route="vh")
    f("F9", "T6", "G2")
    f("F10", "G2", "T7", "Yes")
    f("F11", "G2", "TV", "No: return", route="vh")
    f("F12", "TV", "TR", route="vh")
    f("F13", "TR", "T2")
    f("F14", "T7", "T8", route="vh")
    f("F15", "T8", "P1", route="vh")
    f("F16", "P1", "E1")

    p.note("N1", "Project, items, units, quantities, required-by date", "T1", dx=-40, dy=95, w=190, h=44)
    p.note("N2", "Whole cycle restarts; earlier signatures are voided (D-08)", "TR", dx=-30, dy=95, w=200, h=44)
    p.note("N3", "Open: if everything is in stock, does the request stop here? (Q-08)", "G1", dx=-60, dy=120, w=210, h=44)
    return p


# --- 2. Sign with email code --------------------------------------------------------
def sign_with_code() -> Process:
    p = Process("Process_Sign", "Sign with email code", [
        ("Lane_Signer", "Signer", 1),
        ("Lane_Sys2", "PR system", 2),
    ])
    n = p.node
    n("SS", "startEvent", "Signer taps Sign", "Lane_Signer", 0)
    n("A1", "userTask", "1. Confirm statement, check saved signature", "Lane_Signer", 1)
    n("A2", "sendTask", "2. Email 6-digit code from shared mailbox", "Lane_Sys2", 2)
    n("A3", "userTask", "3. Enter code", "Lane_Signer", 3)
    n("G3", "exclusiveGateway", "4. Code correct and not expired?", "Lane_Sys2", 4)
    n("A4", "serviceTask", "5. Record signature: fingerprint, time, IP, device, image", "Lane_Sys2", 5)
    n("ES", "endEvent", "Signed", "Lane_Sys2", 6)
    n("G4", "exclusiveGateway", "6. Fewer than 5 wrong tries?", "Lane_Sys2", 4, row=1)
    n("A5", "serviceTask", "7. Lock signing for 15 minutes, alert user", "Lane_Sys2", 5, row=1)
    n("EF", "endEvent", "Not signed", "Lane_Sys2", 6, row=1)

    f = p.flow
    f("H1", "SS", "A1")
    f("H2", "A1", "A2", route="vh")
    f("H3", "A2", "A3", route="vh")
    f("H4", "A3", "G3", route="hv")
    f("H5", "G3", "A4", "Yes")
    f("H6", "A4", "ES")
    f("H7", "G3", "G4", "No")
    f("H8", "G4", "A3", "Yes: try again", route="hv")
    f("H9", "G4", "A5", "No")
    f("H10", "A5", "EF")

    p.note("M1", "No saved signature image: block or use typed name? (Q-25)", "A1", dx=-60, dy=95, w=200, h=44)
    p.note("M2", "Code valid 10 minutes; 5 wrong tries lock signing for 15 minutes (Q-24)", "A2", dx=-75, dy=110, w=220, h=44)
    return p


# --- Step tables for the page --------------------------------------------------------
PR_STEPS = [
    ("1", "Fill in purchase request", "Requester", "Chooses the project, adds items with unit and quantity, required-by date and notes. Mobile-first form.", "D-13, D-14, Q-04, Q-05, Q-18 to Q-21"),
    ("2", "Sign request", "Requester", "Signs with a 6-digit email code (see diagram 2). Their saved signature image is placed on the PDF.", "D-03, D-06"),
    ("3", "Number request, notify store manager", "PR system", "Gives the PR its number, records the signature and content fingerprint, emails the store manager from the shared mailbox.", "D-09, A-09"),
    ("4", "Check stock, enter quantity available", "Store manager", "Enters the quantity available in store for every line before anything is bought.", "D-07, A-07, Q-09"),
    ("5", "Request OK?", "Store manager", "Decision. No: returns the request with a reason. Yes: signs.", "D-08, Q-08, Q-10, Q-11"),
    ("6", "Sign stock check", "Store manager", "Signs with an email code.", "D-03"),
    ("7", "Review request and stock check", "Procurement", "Reviews the lines, the quantities available and what remains to buy.", "D-07"),
    ("8", "Approve?", "Procurement", "Decision. No: returns the request with a reason. Yes: signs.", "D-08, Q-12, Q-14"),
    ("9", "Sign approval", "Procurement", "Signs with an email code. The request is now approved.", "D-03"),
    ("10", "Generate PDF, seal, time-stamp, email signers", "PR system", "Builds the PDF from the company template, applies the digital seal and timestamp, emails it to everyone on the request.", "D-01, D-10, D-11"),
    ("11", "Procurement cycle", "Procurement", "Quotations, purchase order, receipt, supplier invoice and the year-end output for accounting. Not modelled yet: next to describe.", "D-21, D-23, Q-15"),
    ("R1", "Void signatures, notify requester", "PR system", "On any return: clears every signature on this revision, keeps them in the history, emails the requester with the reason.", "D-08"),
    ("R2", "Revise request", "Requester", "Edits the request; it becomes a new revision and goes back to step 2, so the whole cycle restarts.", "D-08"),
]
SIGN_STEPS = [
    ("1", "Confirm statement, check saved signature", "Signer", "Ticks the statement (for example \"I confirm the quantities available in store are correct\"). The app checks a signature image is saved.", "D-06, Q-25"),
    ("2", "Email 6-digit code", "PR system", "Sends a one-time code to the signer's Microsoft 365 address from the shared mailbox.", "D-03, D-09, Q-24"),
    ("3", "Enter code", "Signer", "Types or pastes the code.", "D-03"),
    ("4", "Code correct and not expired?", "PR system", "Checks the code and its 10-minute validity.", "Q-24"),
    ("5", "Record signature", "PR system", "Stores the content fingerprint, time, IP address, device and signature image against this revision.", "D-01"),
    ("6", "Fewer than 5 wrong tries?", "PR system", "Yes: the signer tries again. No: signing is locked.", "Q-24"),
    ("7", "Lock signing", "PR system", "Locks signing for this user for 15 minutes and alerts them by email.", "Q-24"),
]


def table(rows) -> str:
    body = "".join(
        f"<tr><td class='id'>{html.escape(a)}</td><td><b>{html.escape(b)}</b></td><td>{html.escape(c)}</td>"
        f"<td>{html.escape(d)}</td><td class='refs'>{html.escape(e)}</td></tr>" for a, b, c, d, e in rows)
    return ("<div class='scroll'><table><thead><tr><th>Step</th><th>Name</th><th>Who</th><th>What happens</th>"
            f"<th>Board refs</th></tr></thead><tbody>{body}</tbody></table></div>")


def main() -> None:
    pr, sign = purchase_request(), sign_with_code()
    pr_xml = pr.to_xml("Internal purchase request")
    sign_xml = sign.to_xml("Sign with email code")
    out = ROOT / "docs" / "bpmn"
    out.mkdir(parents=True, exist_ok=True)
    (out / "purchase-request.bpmn").write_text(pr_xml)
    (out / "sign-with-email-code.bpmn").write_text(sign_xml)

    page = (Path(__file__).resolve().parent / "process_page.html").read_text()
    page = (page
            .replace("/*__BPMN_CSS__*/", (VENDOR / "diagram-js.css").read_text() + (VENDOR / "bpmn-js.css").read_text())
            .replace("/*__BPMN_JS__*/", (VENDOR / "bpmn-navigated-viewer.production.min.js").read_text())
            .replace("__PR_STEPS__", table(PR_STEPS))
            .replace("__SIGN_STEPS__", table(SIGN_STEPS))
            .replace('"__PR_XML__"', json.dumps(pr_xml).replace("</", "<\\/"))
            .replace('"__SIGN_XML__"', json.dumps(sign_xml).replace("</", "<\\/")))
    (ROOT / "docs" / "process-procurement.html").write_text(page)
    print("Wrote docs/bpmn/*.bpmn and docs/process-procurement.html")


if __name__ == "__main__":
    main()
