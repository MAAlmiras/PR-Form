"""Review reports (English, Markdown source rendered to HTML at build time). Edit here, then run build_docs.py."""

TITLE = ("PRD v0.1 review", "مراجعة وثيقة المتطلبات 0.1")
DATE = ("6 Dec 2026", "6 ديسمبر 2026")

TRIAGE = r"""
## Outcome

Both reviewers say **ready with changes**. They agree on the main problem: the request, revision and
reservation lifecycle is not fully defined (ENG-01, PM-01, PM-02, PM-03). Both also want an
explicit priority order and smaller release slices.

| Group | Findings | What happens |
|---|---|---|
| Lifecycle and states | ENG-01, ENG-03, ENG-04, PM-01, PM-02, PM-03, PM-11, PM-17, PM-19 | Rewritten in PRD v0.2: request status and line status separated, full transition table with actors, Closed and Not collected states, quantities carried across revisions. Needs decisions D1, D2, D5. |
| Architecture | ENG-02, ENG-05, ENG-14, ENG-17, ENG-20, plus the adjustments list | Accepted: one TypeScript API with platform, procurement and store modules, each with its own database and database user; Python document service and malware scanner as satellites; append-only business event table per system; off-platform nightly backups; signer interface ready for a key service. React single-page app instead of Next.js. |
| Data model | ENG-06, ENG-07, ENG-08, ENG-09, ENG-10, ENG-15, PM-12, PM-13 | Accepted: balances by item, location, owner and condition; moving average cost per item and owner; operator company and owner company columns; empty Odoo ID on mapped tables; unit categories; merge by alias; canonical fingerprint computed in one place; numbers given at posting. Needs decision D10. |
| Documents | ENG-11, ENG-12, PM-05, PM-08, ENG-18 | Accepted: paginated PDF with repeating header and real page numbers, status watermark on drafts, never seal without a timestamp, hash compare in the browser. Needs decisions D6 and D7. |
| Offline | ENG-13, PM-09 | Accepted: drafts and a catalogue snapshot work offline; the applicant signs once back online. |
| Approval and signing rules | PM-04, PM-06, PM-10, PM-18 | Need decisions D3, D4, D8, D9. |
| Scope, priorities, testability | PM-07, PM-14, PM-15, PM-16, coverage gaps | Accepted: every requirement tagged Must, Should or Could; release slices R1 and R2; reports marked Could; mailboxes moved to platform settings; numbers added to vague criteria; missing decisions covered. |
| Consistency fixes | ENG-21, PM-20 | Fixed in the maps, stakeholder table and PDF template in the same pass. |
| Language | PM-21 | Needs decision D11. |
"""

DECISIONS = r"""
## Decisions needed from Mohamed

| # | Question | Proposed default |
|---|---|---|
| D1 | Partial return by procurement: how do the returned lines come back? | Returned lines become revision N+1 under the same request number; procurement keeps revision N with those lines marked returned; resubmitted lines reach procurement in their own sealed PDF. |
| D2 | A reservation expires because nobody collected. | 14 days, reminder on day 10. Then the applicant chooses: reserve again, or send the line to purchase. |
| D3 | What the approval threshold measures (Q-54). | Average stock price where known; the applicant enters an estimated price for lines with no price. |
| D4 | Can one person complete two steps of the same request (for example a store manager who is also the applicant)? | No. Another named signer or the super admin completes the second step. |
| D5 | Does procurement accept a request? | Yes: one tap "Accept" closes the request in phase 1; returns are allowed until then. |
| D6 | Attachments inside the PDF? | Images and PDFs are embedded inside the sealed file; other files are listed only. |
| D7 | What the procurement PDF lists. | Only lines with something to buy; "Available in store" is the confirmed quantity; to buy = quantity minus available. |
| D8 | Absences without a delegation. | The super admin can reassign a waiting step, with an audit record. |
| D9 | Can the general manager return single lines? | No, only the whole request; single-line returns stay with procurement. |
| D10 | Cost of received items with no purchase order. | Optional unit cost on the goods received note line, otherwise the current average. Quantities may have decimals. |
| D11 | Arabic version of the PRD. | Approve in English, then add Arabic for version 1.0. |
| D12 | Mailbox for sign-in codes and delegation emails. | A platform address, erp@almiras.com; module emails keep pr@ and store@. |
| D13 | Batch-confirm the working defaults Q-55, Q-59 to Q-62, and send document codes for the other seven companies (Q-56). | As listed in PRD section 15. |
"""

ENGINEER = r"""
**Verdict: approve with changes.** Feasible for a small team if the topology is simplified (four networked deployables is too much for about 100 users) and one blocker plus the majors are closed before the implementation plan.

| ID | Sev | Location | Issue | Recommendation |
|---|---|---|---|---|
| ENG-01 | Blocker | §7.1, PR-11, PR-12, ST-09 | Partial return gives one number two live revisions; a re-run store check can reserve twice or re-check issued quantities; an expired reservation on a fulfilled request has no target state; "Closed" not listed. | Per-line quantities (requested, confirmed, reserved, issued, to buy, returned) with request status derived; revision N+1 holds only returned lines; carry issued and reserved forward; add Closed and Not collected; full transition table. |
| ENG-02 | Major | §5, §14 | Separate network services add auth propagation, partial failures and deploy ordering. | Modular monolith with separate databases and roles; interface-only access. |
| ENG-03 | Major | PR-06, ST-08, PLT-08 | Store-check signing spans three databases without an atomic boundary. | Store owns the step: platform verifies the code and returns an evidence ID; store commits check, reservations and outbox event in one transaction; procurement consumes idempotently; lock balance rows; check reserved ≤ on hand. |
| ENG-04 | Major | §9 | Missing events (stock check superseded, reservation expired, item merged); no ordering. | Add events; per-aggregate sequence numbers; consumer inbox; shared versioned schemas. |
| ENG-05 | Major | §14 | pg-boss deletes completed jobs, so it cannot be the replayable event log. | Append-only business event table per system; pg-boss only for delivery. |
| ENG-06 | Major | ST-01, ST-04, ST-06 | Condition and value on the item; cost source for receipts undefined; average method ambiguous. | Balances by item, location, owner and condition; perpetual moving average per item and owner; optional cost on goods received lines. |
| ENG-07 | Major | §11, ST-05 | Operator company and owner company mixed. | Two columns; nullable Odoo ID on mapped tables. |
| ENG-08 | Major | PR-01, ST-08 | No unit conversions, but units can differ. | Confirm only in the item's unit; unit categories now. |
| ENG-09 | Major | PLT-15 | Merging rewrites references across databases. | Never rewrite; alias plus merge event. |
| ENG-10 | Major | PLT-08 | Fingerprint serialisation differs between Python and TypeScript. | Canonical JSON (RFC 8785), decimals as strings, NFC, version stored, computed only in the platform. |
| ENG-11 | Major | DOC-01, template | Single fixed page cuts lines; no watermark or approval line. | Paginate; real page numbers; golden tests. |
| ENG-12 | Major | DOC-03, seal | Seals without a timestamp when the timestamp server fails. | Never downgrade; retry across two servers; store PDF hashes. |
| ENG-13 | Major | PR-03 | iOS limits make "sent once online" impossible as written. | Draft syncs when reopened online, then sign; catalogue snapshot; provisional new items; install the app on site phones. |
| ENG-14 | Major | NFR-05, NFR-06 | Platform backups unverified; three databases drift on restore. | Nightly dumps to off-platform storage, object lock on sealed PDFs, reconciliation after restore, quarterly drill. |
| ENG-15 | Minor | ST-13 | Numbering at creation leaves gaps. | Number at posting. |
| ENG-16 | Minor | SEC-07 | Database owner can rebuild the hash chain. | Insert-only role, blocking trigger, daily timestamp of the chain head. |
| ENG-17 | Minor | PLT-14 | Malware scanner memory. | Separate small service; files pending until clean. |
| ENG-18 | Minor | PLT-11 | Public PDF upload invites abuse. | Hash in the browser, send only the hash. |
| ENG-19 | Minor | PR-02 | Arabic search not normalised. | Normalised column with trigram search and aliases. |
| ENG-20 | Minor | SEC-05, NFR-09 | Seal key handling differs on AWS. | Signer interface; keep retired certificates. |
| ENG-21 | Minor | process maps | Stale note M1; signing without a code in the movement map. | Align with the PRD. |

**Risks:** two products in one phase (release in slices); Microsoft Graph throttling and mail delay; Chromium memory and cold start; self-issued seal warnings in Adobe Reader; Railway has no Saudi region (confirm with legal).
"""

PRODUCT = r"""
**Verdict: ready with changes.** Traceability is good and revised decisions are applied correctly. Four things block UI and data-model design: holes in the state machine, the reservation lifecycle across revisions, a bypassable threshold default, and no prioritisation.

| ID | Sev | Location | Issue | Recommendation |
|---|---|---|---|---|
| PM-01 | Blocker | 7.1, PR-06/07/10 | Request and line status mixed; no state for "with procurement and still waiting for collection"; Submitted and Closed undefined; "With procurement" never ends. | Separate request and line status; define Closed; transition table with actors. |
| PM-02 | Blocker | PR-11, PR-12, A-29 | Partial return: two live revisions under one number; which PDF procurement holds is unclear. | Decide the model (D1). |
| PM-03 | Major | ST-09, PR-12, PR-13 | Re-reserving issued quantities; expiry is a dead end; no expiry email. | Carry issued quantities; on expiry notify and ask the applicant (D2). |
| PM-04 | Major | PR-08 | Unpriced new items estimate at 0 and skip approval. | Estimated price on unpriced lines (D3). |
| PM-05 | Major | PR-10, DOC-01 | PDF content and "Available" meaning undefined. | Only lines to buy; Available = confirmed (D7). |
| PM-06 | Major | §4, PLT-06, PLT-09, PR-09 | One person could sign two steps or approve their own request. | Separation rule and fallback signer (D4). |
| PM-07 | Major | Whole PRD | No priorities or build order. | Must, Should, Could; order: platform and signing, import and catalogue, request and store check, notes, counts and item card, reports. |
| PM-08 | Major | DOC-01, PLT-14 | D-68 implies embeddable files go inside the PDF. | Embed images and PDFs (D6). |
| PM-09 | Major | PR-03 | Offline criterion contradicts signing; offline catalogue and attachments missing. | Rewrite offline behaviour. |
| PM-10 | Major | PLT-04, PLT-09 | Absence without delegation blocks everything. | Super admin reassigns a waiting step (D8). |
| PM-11 | Major | 7.1, step 14 | No accept action; returns allowed forever. | One-tap Accept (D5). |
| PM-12 | Minor | ST-01 | Condition and value on the item; damaged stock could be offered. | Move to balances; exclude damaged and scrap. |
| PM-13 | Minor | ST-05 | Ownership rule written from the store's side. | Match only stock owned by the requesting company. |
| PM-14 | Minor | ST-17 | Reports built now although D-40 says later. | Mark Could. |
| PM-15 | Minor | PLT-03, PLT-15 | Mailboxes per company contradict D-89. | Platform settings. |
| PM-16 | Minor | Testability | Vague criteria; sections 9, 10, 12, 13 lack checks. | Numbers and pass/fail checks. |
| PM-17 | Minor | PLT-08, PLT-09 | Races between withdraw and signing, and between two signers. | Re-check state when the code is verified. |
| PM-18 | Minor | PR-11 | General manager can return single lines. | Whole request only (D9). |
| PM-19 | Minor | 7.1 | Draft deletion conflicts with "nothing is deleted". | Unsent, unnumbered drafts may be discarded. |
| PM-20 | Minor | Maps, stakeholders, template | Stale notes, numbering mismatch, missing general manager return, single mailbox on the map, fixed page count, "Requested by" wording, status wording, footer on drafts, no "on behalf of" or approval line, a sample remark implying a post-signing edit. | Fix in the same pass. |
| PM-21 | Minor | §17 | English-only approval conflicts with CLAUDE.md. | Arabic before approval, or Mohamed's explicit OK (D11). |

**Coverage gaps:** D-02 e-signature policy as a go-live prerequisite; D-16 and D-57 app theme (GodUI theme still owed); D-26 Odoo ID field and replayable event log; D-38 party list; D-41 no Almiras branding on company PDFs and email branding; D-45 signer job title source; D-46 separator; D-51 system record as the official copy and seal key creation; D-61 viewer role and its dashboards; D-66 "no urgent flag" in out of scope; D-80 switch to turn procurement off per company; D-84 defaults for new companies; D-55 owner column in the import.
"""
