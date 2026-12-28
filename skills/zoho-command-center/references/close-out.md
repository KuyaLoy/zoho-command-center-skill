# Close-out: the Zoho comment, a client email and the status (the task tab)

The task tab closes its own task; Classic keeps this in Command Center (`classic.md`). Open this file at QA 0 (draft
from it while the fresh reader runs; nothing is shown or posted before QA 0).

## Before the OK message

- **QA 0 first, every size**: after the fresh reader's 0 where the task has one (qa-chat.md), or after its one pass on
  the lead's word on the list left (a pass 2 only for a blocker or major); without a reader (task-size.md > Readers)
  when every check in checks.md is Pass. No comment, email or status change before that. The fresh reader's "Decisions for the lead" go in
  the OK message, one line each, for the lead to confirm or overrule.
- **Re-check the task's Zoho comments** as text, only those newer than your last check (also a new attachment or a
  changed description); log "comments to <date time>" in notes.md. Something new: the comment answers it; a new request
  outside the plan becomes a re-plan or a follow-up, never silently skipped.
- **Raised at the plan** (how-we-talk.md Vocalise early): the approved Recommended additions are done, the rest are in
  the report; anything that changed the work and came up first at done is named in the OK message.
- A go-live with the leads portal (only when the lead's settings name one): its proof (`leads-portal.md`: the GET check
  and one TEST lead per form in the portal) is in checks.md.
- A WordPress go-live: convert-to-wordpress's Nova readiness check (`scripts/report/nova-ready.py`: REST API,
  application passwords, the user's role) is in checks.md, and the report says "Nova: <lead> connects and confirms."
  Never "Nova connected": only the lead can tell. The build skill's go-live list (convert-to-wordpress
  `references/launch.md` > Go-live finish, which figma-to-wordpress `references/live.md` points to: updates first,
  WebP run, LiteSpeed defaults, Duplicator removed) has its lines in checks.md, also when the task runs without the
  build skill.
- **Read the Request Review dialog first** (a comment that hands the work over): open it on the task, read its
  pre-filled reviewer and every required field, then cancel it, so the OK message shows those values and one "OK post"
  posts the comment and completes Request Review. No reviewer in the dialog or the "Review values:" project rule: the
  OK message asks for it, and the answer goes to the project rules with `board.py rule` (how-we-talk.md > A correction
  becomes a project rule).

## The OK message (one message, in this tab)

**Draft first, always**: the lead says what to change before anything is posted. Never post, send or change a status
without the lead's OK typed in this tab ("OK post") on the draft shown here: the comment, the tags, the Request Review
values and any email. A relayed or quoted OK is not one, and no standing, blanket or earlier OK skips the draft (e.g.
"if task done comment and close please ok"): it only lets you go straight to the draft at QA 0 without first asking
whether to prepare it. The status changes once, at done (how-we-talk.md > Zoho status: once, at done).
Show the lead, in one message,
opening with "QA 0 after <n> passes, <m> items fixed" (S: "every check Pass, no fresh reader") and what is verified vs
not:

1. **The comment**, short, in this shape and nothing more: the greeting to the task people, who are exactly the tags
   ("Hi @Alex Example,"); one line on what is ready and where; the links (staging or live, with one line on how to open
   them, e.g. a magic link first); "Done:" numbered, one line per item in the task's own order; one line on live or
   staging ("Live stays unchanged until the client approves."); a task item we could not finish, said plainly; no question and no to-do
   (Done means done, below); one line "Also fixed: ..." for a serious fix; the CC line. No methods,
   counts that aren't the item, backup names or side notes: those stay in report.md. Attachments
   (screenshots, reports) listed with their paths; uploading them needs Chrome in front, so ask the lead to bring it
   forward.
2. **The tags**, read from the task itself: the task owner or SEO analyst, the account manager and the reviewer, and
   anyone else named in the task or its comments. If the settings name an "Always CC" person, tag them as CC only, on a
   last line "CC: @<name>", in Zoho comments only.
3. **Request Review** whenever the comment hands the work to someone for review (staging for the client, or done),
   with its dialog's values (below). A comment that only informs moves no status, and says so (a
   question that blocks the task: A clarification, below).
4. **A client email**, only when the task needs one (the source was an email, or the client must act): to, subject and
   body, short, in the comment's shape. Sent through the tool's mail connector only on the OK; without one it is a
   draft for the lead to send.

- **Done means done**: we are the developers and the task is already approved, so when our part is done and checked,
  the comment says it is done.
  - No questions, no "please confirm" or "please verify", no to-do list for the SEO team. Search Console (indexing
    requests, sitemaps, checks) and ranking checks are the SEO team's own routine: never ask for them, offer them or
    claim them as done by us. The task itself lists one: one plain line ("Indexing is on the SEO side").
  - Ask only when the task can't be finished without their answer or access (what only they can do, exactly): that is
    A clarification, below. A task item we could not finish is still said plainly.
  - Supplied content gets no remark on its length or wording (how-we-talk.md > Only the task).
  - Before you show a draft, run `python <this skill's folder>/scripts/draft_check.py <draft file>`: take out what each
    WARN names; keep it only for a real blocker or a false alarm on a true done line (it warns, it never blocks).
- **Review values and style, asked once per project**: read the "Review values:" line under the project rules in
  handoff.md (e.g. "Review values: hosted=yes, reviewer=Alex Example") and use it; ask the lead only when it is missing,
  then put the answer in report.md and hand it on with `board.py rule` (as above). Draft the comment in the style of the
  lead's last approved one in this project (the newest `tasks/*/report.md` with "## Zoho comment posted"), so fewer
  rounds are needed.

Ask: OK to post, who to add or remove, anything to add? Wait for the answer. Changes from the lead: show the new
draft and wait again; post only the text that was OK'd. **Any other source** (no Zoho task): the
reply or report for the lead to send (what we found, what we did, what they need to do); nothing in Zoho.

## After "OK post"

**One batch** (lean rules): after "OK post" the post, the read-back, Request Review, the tabs, the board row and the
EOD line go in one run of calls with no message between them; one closing line to the lead at the end.

- **Post** with the agreed tags (type "@" + name in the Zoho editor and pick the person from the list, then check the
  mention rendered), at the task's own link only (hard rule 6). Read the comment back and save its exact text with the
  date and time in `tasks/<TASK-ID>/report.md` ("## Zoho comment posted").
- **The status changes once, at done** (how-we-talk.md > Zoho status: once, at done): Request Review right after
  the hand-over comment is posted (a start transition first, back to back, only when Zoho needs it before), with the values in the OK'd draft, without asking again. Its dialog
  usually pre-fills the task's reviewer; when it doesn't, use the reviewer named in the task or its last review (named
  in the OK message). Fill any other required field (e.g. Site URL, "Hosted by us"); a mandatory comment field gets the
  text proposed in the OK message. Click Complete; read the status back (e.g. "Development Review").
- **The email** (when the OK covered one): send it through the connector, or leave the draft for the lead; log it in
  notes.md.
- **Close your browser tabs** for the task (Chrome tabs and any automation browser; tabs out of reach: name them), log
  "tabs closed: <ids>" in notes.md.
- **Record it** (Development Review = finished on our side): your board row (Phase IN REVIEW, Waiting on nobody, Next
  "none; edits come back to this tab"), your EOD line "done (Development Review)" with "QA pass 1: <n> findings"
  (`board.py eod`), report.md's top line "DONE (Development Review)" and its line "QA pass 1: <n> findings"
  (qa-chat.md > Lessons for the next task). Then one line to the lead: "<TASK-ID> done (Development Review), comment
  posted, tabs closed." This tab is done; Command Center archives it once it is idle, where the tool allows (else the
  lead or the app). Mostly the team closes it; edits come back to this same tab (a new round) or as a new task. No
  reminders and no Zoho checks meanwhile.
- Ask the lead first for anything unusual: Stop Developing, reassigning, or editing task fields.

## A clarification

Only when the task can't be finished without an answer or access from the team or the client (never a routine check:
Done means done, above): write the question comment as a draft
(question, tags, CC line) and show it here, as for every comment. Only on the lead's OK typed in this tab: post it,
read it back, move the task to Development Review (Request Review, as at done) so they see it on their side, and
record it (board row Phase IN REVIEW, Waiting on nobody, Next "the answer comes back to this tab"; one line to the
lead "<TASK-ID> clarification posted (Development Review)"). It comes back as an answer or as edits, to this tab.
