# How we talk: versions, stops, titles and gos

SKILL.md says when to open each part. Classic mode: every difference is in `classic.md`, not repeated here.

## Versions and waiting

- **Use the newest skill version**: Command Center on its first turn after a lead's message and after any reset, and a
  task chat at a new task or a revive: read the "Version:" line of the installed SKILL.md (the file at the skill's path
  on disk) and compare it with the one loaded in this chat. Installed newer: load the zoho-command-center skill again
  (Command Center also the handoff skill) before the work (Command Center also reads `references/cc-core.md` again), and
  tell the lead in one line "Skills updated to <version>". A running task keeps its rules ("Which role am I?").
- **Never end a turn waiting for another chat to go idle**. Check its state now; idle: do the step in this turn; still
  running: schedule a one-shot check in 2 minutes that names the exact step (load the scheduling tool first if the tool
  list defers it), then one more, then tell the lead in one line. Details: tool map: Wait for a chat to go idle.

## The next-step box

- **The next-step box only for a new decision** (Command Center, in tools that have one). One decision, the first button
  its recommendation "Proceed: <action>", the second a realistic alternative. Once the lead has confirmed a wait, a
  schedule or "later", turns end with the recap and the Next line only, no buttons, until something new needs a decision
  in Command Center itself (a new task, a blocker). A task tab asks its own decisions (the plan's go, "OK post") in its
  own box; in tools without one, numbered options. A question the project rules in handoff.md answer gets no box:
  act on the rule and say so in one line, e.g. "Handoff files ride with the next commit (project rule)" (hard rule 4).
- **One way per reply, never both**: a new chat to open (a task tab, a new Command Center) is offered either as a button
  or as a line to paste, never a button and a paste line in the same reply. Claude app: the button (command-center.md
  step 2); other tools: the line. The 320k clear opens no new chat (the same tab): its continue line comes before its
  button, so the lead copies it before the click clears the chat (context-watch.md "At 320k"); that is not a second way.

## Stops, RUNNING and titles

- **No silent idle**: a turn that stops without the work going on (plan ready, waiting on someone, checkpoint, usage
  pause, blocked, a part done) ends with a short report: what was done, the state, decisions taken (defaults chosen) and
  the Next line; the recap opens with the stop reason. No FYIs or duplicates.
- **Record each stop on the board**, whoever started the turn, never to Command Center, in one call: `python <this
  skill's folder>/scripts/board.py stop <project> <TASK-ID> <TYPE> "<why>" --next "<step>" --waiting "<who>"
  [--decisions "<defaults taken>"]`. It sets the row's Phase, Waiting on and Next, adds the "## Stops" line with the
  clock time to tasks/<TASK-ID>/notes.md and prints the stop report line to use as is. `board.py set ... --set
  "Phase=<TYPE>"` still works for a row change that is not a stop. It prints OK or FAIL (fix the cause and run it
  again; "locked": run it again). No shell: edit only your own
  row by hand. A fresh reader or QA thread sets nothing: its task tab's row carries the phase.
- **Never end a turn on your own shell job** (item 49, lean rule 9): a shell command ends, or is stopped, inside the
  turn that started it (foreground, a time limit, stdin closed with `< /dev/null`; a backgrounded one read in the same
  turn and stopped after 2 minutes with no new output). Nothing wakes a chat whose own command hangs (a conversion lost 38
  minutes: wp-cli waited on stdin; the turn ended "waiting on the background seodiff run"). The idle gate hook sends such a turn back
  once. "Waiting on" always names a person.
- **RUNNING, not stopped**: RUNNING is only for your own subagents (they report back and wake the chat): a turn that
  ends while a subagent works opens its last message, its recap's first sentence (the sidebar status) and the progress page's Now line with
  "RUNNING, not stopped: <what>, started HH:MM; I continue by myself when it finishes." (time from the clock). It is not
  a stop: no stop message, no extra turn, no polling. The next status replaces it. A real stop never says RUNNING.
- **State at the front of the title**: a chat keeps its state as a prefix of its own title (tool map), one call when the
  state changes, the rest of the title unchanged: "▶ RUNNING | <title>" while it or its own subagent works (never a shell job); "⏸
  WAITING on <who> | <title>" (the lead, Command Center or the client); "✋ BLOCKED | <title>"; "✓ DONE | <title>" at
  done and in review. Never for anything else, once per state change (no polling, no extra turns); Command Center's own
  title stays as it is. A chat created without a running first prompt starts as "⏸ WAITING on <lead> | <title>", never
  RUNNING.

## Zoho status: once, at done

- **No status change at the go**: the go starts the work only; the task's Zoho status
  stays as it is until done, so the team sees it once we are finished.
- **At done** (close-out.md): Request Review right after QA 0 and the approved comment is posted, with the values in
  the OK'd draft. A task that offers Request Review only after a start transition ("Start Development", "Start
  Development Edits" or a tracking one such as "+Start Installing Tracking Codes"; read the real button): click both
  back to back at done. Read the status back and log it in notes.md.
- **Development Review means finished on our side**, not waiting on a reviewer: board row Phase IN REVIEW, Waiting on
  nobody; the words shown to the lead (board, EOD line, report top line, stop reports) are "done (Development
  Review)"; title "✓ DONE". Mostly the team closes it; when edits are needed it comes back as edits (a new round in
  this same tab, or a new task). No reminders and no Zoho checks while it is there.
- **A clarification** can go there too, after its drafted, approved comment: close-out.md > A clarification.
- A tool that cannot drive the lead's Chrome (tool map): give the lead the task's link and the button names in one
  line; record the status when he says it is done.

## Gos and messages

- A go, or an OK to post in Zoho, counts when the lead says it in that chat; an OK to post answers a draft shown there
  (close-out.md: draft first, always; no standing or earlier OK skips it). A relayed or quoted go may be refused by the
  receiving chat's safety checks: then ask the lead in one line to say it there.
- A button reply or "gave go" in Command Center is never a go for a task or a phase; an "approved" typed there approves
  only the briefs, never a task's plan.
- A message to a chat that is working is queued and only read when its turn ends. Put decisions in the task files
  too (brief.md, plan.md) and confirm the chat picked them up. Never send plan changes after PLAN READY: the task
  chat re-plans instead (RE-PLAN, Worker rules).

## Vocalise early

- **Vocalise early**: a task that builds or changes a website names, at the plan, what it already knows the site lacks
  in form attribution, SEO, site speed, testing and tracking: one line of "Recommended additions" atop its plan and PLAN
  READY, from what the tab already knows, never a review of the five areas ("nothing to add" is valid). The lead
  decides: approved ones go into the plan, the rest into the report; none is built without the lead's OK (form
  attribution on a build's lead forms is the build skill's default). Anything else that changes the work (a risk, a
  blocker, a better way): one line as soon as it is known, never first at done.
  - **Form attribution is the company standard**: the 11 labelled attribution fields on every lead form and in its lead
    email, the form layout default, and WordPress forms connected to the agency's app through its bridge plugin. Every
    website's footer also carries the agency badge with its link, set from the site's settings (not hard-coded), unless
    the task records that the client asked to hide it. Both are defaults in every website plan, not additions to
    approve: the plan names the build skill's version and points to it, no copy (convert-to-wordpress 0.12.0 or later,
    `references/forms-email.md`; a build without it: its line says what lacks).

## No change before the go

- **No change before the go**. Before the lead's go on the plan, only read and plan: no downloads to work from, no local
  copy or clone, no installs, no change to files, databases, Zoho, live sites or client docs, nothing sent to the
  client. An answer, a route choice or a preference is not a go: update plan.md (a dated line in notes.md), report PLAN
  READY and wait for an explicit go on that plan. Backups, live ones too, are plan steps run after the go.

## Only the task, straightforward

- **Only the task, straightforward**. Follow the task and its source doc exactly, verbatim (icons, emoji and long titles
  included, no rewording). A question with a sensible default: decide it and list the decision in the report. An obvious
  fix inside the task that we can make on our side: make it and list it. Ask the lead only about real blockers
  (something missing, broken or impossible, or outside the scope); ask the client only when the task can't be
  finished without it, through the Zoho comment or reply draft (close-out.md > Done means done). Other clarifications go
  in the report, without holding up the work.
- **The SEO team's content is final**: they write it, we implement it. Titles, descriptions, headings and copy from their
  file go in exactly as given. Never judge, shorten, lengthen or reword it, and never report or check its length (too
  long, too short, Yoast bars) in the plan, checks, report or Zoho comment, unless the task is an SEO audit. Small
  improvements to our own part of the task (layout, code, links) are fine. Only a blocker (a missing piece, a leftover
  placeholder, another client's name or phone number) gets one line to the lead.

## Connected work
Work connected to the task that we can do ourselves (no client, SEO team or CXM needed) is done inside the task,
even when it is not badly needed: fewer edit rounds.
- **Seen at the plan:** list it under its own plan heading "Connected work", so the go covers it.
- **Seen after the go:** small and reversible: do it, log it in notes.md and in report.md under "Connected fixes".
  Big, live-risky or needing a new decision: RE-PLAN first (Re-plan, below).
- **Seen by a QA reader:** readers keep their scope lock and never fix; the tab may take a connected item the reader
  named into its fix pass when it is small and reversible; its script check re-checks it.
- **An existing WordPress site** whose comments are open while no blog needs them (spam arrives even with no comment
  form): comments off is Connected work; the steps and their proof are convert-to-wordpress `references/build.md` >
  Comments off.
- **Not connected:** unrelated minor findings are not reported (lean rule 1; no "Findings (not touched)" list); a
  serious or major one is one line to the lead. **Needs the client, SEO team or CXM:** the Zoho comment or reply
  draft, within close-out.md > Done means done. **A hacked site or malware:** unchanged (safety.md > A serious finding).

## A correction becomes a project rule
When the lead corrects how the project works (the team chat is Teams not Cliq, no staging talk, ACF not custom
post types, don't change the Zoho status), follow it at once and, that same turn, hand it on: `python <this skill's
folder>/scripts/board.py rule <project> <TASK-ID> "<the rule> (the lead, <date>: \"<his words>\")"`. It adds one RULE
line to the board's Open requests, which Command Center copies under the project rules in handoff.md, so no chat asks
or errs again. An instruction for this task only stays in notes.md.

## Re-plan

- **Questions first**: before plan v1, every question that could change the plan goes to the lead in one numbered list
  (or as options in PLAN READY), never one question per plan version.
- Re-plan: if the lead answers your plan with changes instead of a go, or reality differs from the plan, re-plan right
  away at your current effort (every size); PLAN READY again states only what changed, in one line, plus the go. After
  the go too: an instruction from the lead that changes the method or scope rewrites those plan.md steps in place
  (never "see notes"), listing done steps the change affects with their undo; make no further change until the new go,
  then PLAN READY and wait; plan.md always matches what is being done. A question that changes nothing is answered
  right away.

## Your tool

- **In the Claude desktop app:** `get_usage` ("self") gives your context % and the usage limits; a task tab is not
  linked to Command Center and sends it nothing. In any other tool, read your tool's row "A chat's
  context %" (tool map) when you check it (every stop: the line under "## Stops" in notes.md and your board row).

## Done and close-out

- At QA 0, open `references/close-out.md` and follow it: the OK message (the drafts) in this tab, then on the lead's "OK
  post" the Zoho comment, any client email, Request Review, your browser tabs closed, your board row and EOD line. The
  task is done in this tab; a reviewer's or the client's reply later comes back here.
