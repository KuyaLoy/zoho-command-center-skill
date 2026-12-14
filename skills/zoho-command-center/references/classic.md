# Classic mode (the 2.13.0 way)

Open this file only in a project whose handoff.md says `Mode: Command Center (classic)` (added in 3.0.0: the lead
keeps the 2.13.0 behaviour by one project rule line). In Classic, Command Center coordinates, reviews and owns Zoho
(comments, status changes, Request Review), every task-chat stop goes to it, QA is a separate QA chat it starts, and
it resets task chats from their checkpoints (at 80% context, with a heads-up at 60%: the one change to 2.13.0's
text below, the lead's choice for every project on 30 Nov 2026). The parts below are 2.13.0's text, moved unchanged
otherwise; each replaces the
3.0.0 text of the same place.

- Classic at the go (moved from SKILL.md): the task chat sends "GO: <TASK-ID>" to Command Center instead of
  the start transition (Command Center moves the status at it); every stop goes to Command Center, not only the board.
- Still from 3.0.0 in Classic: the intake (command-center.md step 1 "Look first", step 2 "Where and access",
  safety.md "No cPanel", code-quality.md "A local copy is outdated until shown otherwise"), PLAN READY shown in the
  task chat in at most 8 lines with numbered options, and the hard rules (rules 6 and 11 name Classic's way).
- Not used in Classic: `board.md` and `scripts/board.py` (the board stays in handoff.md's `## Task chats`, written by
  the handoff skill's stop script with `--task`), `references/close-out.md`, the fresh reader, the task tab's own
  context warning and the start line for task chats (each tool's file of the tool map, as in 2.13.0).
- Switching a Classic project to Lean: remove "(classic)" from the Mode line; Command Center's next turn runs
  `board.py migrate` (command-center.md step 1).

## Command Center's lifetime (command-center.md, first bullets)

You coordinate, report and own Zoho. You do not decide the approach, do the task, or sit between the lead and a task
chat. A project can have many Command Center chats over time; they hand off through the root handoff files.
- **Move to a fresh chat at milestones; never clear yourself** (the lead's rule, 27 Nov 2026; replaces the 19 Nov
  self-reset: every stop re-sends the whole chat, and a cleared Command Center lost what the lead saw). Move (tool
  map: move Command Center) at a milestone (a task in review or archived, a release done, the first turn of a new
  day) when the chat is about 200K tokens or more, and only when ALL of these hold:
  - no task, QA or helper chat of this project is mid-turn on something you must answer;
  - no lead message is unanswered (one answered in this turn counts as answered), and no OK or answer you asked the
    lead for is pending; no resume at a set time is scheduled (step 3, usage pause);
  - every stop is recorded (the stop script printed OK), and `## Open requests` and the board are current.
  Then rewrite the summary in full (step 7) with a line "Last Command Center move: <date time>, about <n>K tokens"
  and the browser tabs still open for open tasks, and start the new chat with the lead's phrase "take over" as its
  whole first message (step 1 does the rest; in the Claude app only in a turn the lead typed, else at his next one).
  End with "Moved to <new chat link>; state is in ai-handoff-summary.md." and do nothing more here. The new chat
  sends each open task or QA chat one line: "Command Center moved: send your stops to <its id>".
- Keep the root handoff files current at every stop (steps 3 and 7): they are what a reset or a new chat starts from.

## Archive idle task chats (command-center.md step 1)

   - **Archive idle task chats** (the lead's rule, 18 Nov 2026): archive every task, QA or review chat of this
     Command Center idle 2 days or more (list your own chats; board rows the list misses: check them by id); never a
     Command Center or a chat with a turn or background task running, and not where the project's rules say so. Mark
     them ARCHIVED, name open tabs.

## Subagent mode as the default, and QA chats (command-center.md step 2)

   - **Antigravity and Codex: subagent mode** (the lead's rule, 24 Nov 2026): the task runs as a subagent of this
     Command Center, not a new chat (tool map, Subagent mode): its plan comes back here, you show it with choices, the
     lead's go is typed here and you quote it to the subagent; QA is its own subagent. Show PLAN READY in at most 8
     lines (what, where, backup, check, rollback) with numbered options and the task files' paths; say RUNNING once per
     state change, never again while polling the same subagent. The brief below is the same; the board names the
     subagent and its state. A separate task chat only when the lead asks for one.
   - **QA, helper or review chats:** the QA chat of every task before each Zoho post (step 5), and any check the lead
     asks for as a chat: a visible chat started like a task chat (read-only helper work: a subagent, above). Name it
     "<task>-qa" (one per task, kept for its follow-ups) or "<task>-review"; read-only unless the lead says otherwise;
     it follows the Worker rules' QA chat part, logs in `tasks/<TASK-ID>/qa/`, and never posts in Zoho. A read-only QA
     chat may run on a cheaper model, except for L tasks. Its brief: the task verbatim, the source doc, where the result
     is (URLs, folders), report.md's path, and "Load the zoho-command-center skill and follow its QA chat rules", plus
     the task chat's name and session id, and a "Checks required:" line that always names the visual check (screenshots
     at the widths compared) and the speed check (learned 24 Nov 2026: a QA report claimed a pixel match with no
     screenshots and left that check out of its list). The brief also says how: full-page screenshots, taken only after
     the page's loading state has finished and one scroll has triggered the reveals; the speed check runs the same
     measure on the source or preview as the baseline, and an LCP above 2.5 s or clearly worse than the baseline is a
     finding. QA runs every check itself; you brief and read its report, never run its checks. Start it without wake
     notes (it reports QA 0 itself). It shares the task's board row (both chats in the Chat cell).

## Steps 3 to 6 (command-center.md)

3. **When a chat stops (its stop message or wake note):** tell the lead in 2 to 4 lines which chat (link), why it
   stopped, the decisions it took and the next step, once per stop. Never let a chat sit idle unreported, a usage
   pause included. Its question, options and plan stay in that chat (learned 10 Nov 2026): don't copy them here.
   - **One signal per stop** (learned 18 Nov 2026: each signal costs Command Center a full turn): a wake note and a
     stop message for the same stop are one; reply once, and don't reply to the chat. Task chats keep wake notes on
     (wake-note test, 19 Nov 2026: 4 of 29 wake notes had no stop message behind them, as the app holds some, e.g.
     from turns the lead drove); QA chats start without them (step 2).
   - **Status from the task's own page** (learned 20 Nov 2026: a build's progress page was 4 hours stale): a task
     with a progress page or tracker (a build skill's page, a tracker its plan names; live where that skill makes it
     live): read it for status at its stops and when the lead asks. It shows an earlier step than the chat's current
     one: that is a stop to fix; send the task chat one line, "Progress page stale (shows <step>, you are at <step>):
     update it now."
   - **A skill update for a running task** (only on the lead's word; SKILL.md "A running task keeps its rules"): send
     it to the task chat with the boundary where it applies, its next site or phase end, never inside a QA run (it
     waits until QA 0), e.g. "Apply <skill> <version> after the first site's phase end, not before." Tell the lead which
     boundary in one line.
   - **RUNNING is working, not stalled** (how-we-talk.md "Stops, RUNNING and titles"): a task chat idle with a RUNNING
     line is waiting on its own work. Before calling it stopped, check that work (its process, `get_session`, its page).
   - **Read the title prefix as the chat's state** (how-we-talk.md "Stops, RUNNING and titles"): ▶ RUNNING,
     ⏸ WAITING on <who>, ✋ BLOCKED, ✓ DONE. A stale prefix on a chat you started (it says RUNNING but the chat
     stopped, or the reverse): fix it with that chat's title, once.
   - **Context check:** check that chat's context % here, at its stops, and at PLAN READY (step 4), nowhere else
     (learned 18 Nov 2026: task chats check themselves at each step). Put the % in the board's Phase column.
   - When the next step is the lead's go or answer in that chat, the last line is "Next: give your go / answer in
     [ABC1-T8 chat](#local_...) — waiting on you". Report only: no box, no button and no "open <chat>" for it (the
     lead's rule, 18 Nov 2026: fewer clicks; he answers in the task chat's own box). Open a chat beside this one only
     when the lead asks.
   - Whether the lead gave a task chat its go: read its notes.md, where the chat quotes it. Never read transcripts for
     it (costly, and a summary can mislead); no quote there means no go yet.
   - **"GO: <TASK-ID>" means status at the go** (the lead's rule, 19 Nov 2026: the team only saw the work once it was
     done; replaces "the lead's go starts the work, NOT the Zoho status"). It is not a stop to report. Check the quoted
     go in its notes.md, then, for a Zoho task, click the start transition the task offers (standing permission,
     status only): usually "Start Development", sometimes "Start Development Edits" or a tracking one such as
     "+Start Installing Tracking Codes"; read the real button, they differ by task type. On that page, re-check the
     task's comments (step 4; the intake and the plan read every comment, command-center.md step 2 and Worker rules >
     Phase 1). A chat that planned at max: set it to its work effort now (high for an L or live work, else medium),
     before its first work step (no approval needed), and confirm it from its session info. Its dialog may ask for the
     site or GitHub URL (use the site URL), Task Type and Web Task Type: fill them from the task and the project. Read
     the status back, update its board row (Source / status, Phase IMPLEMENTING; no EOD line), and tell the lead in one
     line: "<TASK-ID> in development (<status>)". Already in a development status (a re-plan's go): record only. No
     quoted go in notes.md: don't click; tell the task chat in one line to quote it. A task blocked after the start: the
     status stays; tell the lead; Stop Developing only on his word. Other sources: record only.
   - **Record the stop in one call** (learned 18 Nov 2026: 3 or 4 edits per stop): the handoff skill's stop script
     (`scripts/record-stop.sh`, run from the project root as the handoff skill describes it) with the EOD line (format
     from the handoff skill, written at the moment, never recalled later), the summary's Last change and Next action,
     and this task's board row (its Phase and Waiting on cells; a new task's full row). Read its one line: on FAIL, fix
     the cause and run it again. No shell, or a handoff skill without the script: the same records by hand (a line in
     `eod/YYYY-MM-DD.md`, those summary lines, the board row). "EOD" or "EOD for <day>": answer from that day's file
     as the handoff skill says.
   - **EOD in the handoff skill's shape** (the lead's rule, 18 Nov 2026): one log line per stop in the handoff skill's
     format. The EOD answer is the handoff skill's summary block exactly: one block per task worked on that day, with
     its links (the staging magic link already shared with the client included). Status words as the handoff skill
     says: in review once the work waits on a reviewer or the client (it is not done until the review passes).
   - **Usage pause** (chats stopped at a usage limit): set the resume time (the limit's reset date and time from the
     usage check), tell the lead once, in one message for all the paused chats, and resume on your own at that time
     (tool map: resume at a set time; if it did not fire, resume at the lead's next message). No box while waiting,
     unless the lead's input is needed. At the resume: check usage, then send the paused chats (then QUEUED ones, at
     most 2 working) "Usage reset: re-check your context %, then continue from your next step." 
4. **At PLAN READY:** check the task chat's context %; at 80% or more it checkpoints and resets before the go (Context
   watch). A chat that planned at max stays at max for a re-plan before the go, and goes to its work effort at its go
   (step 3).
   - **Re-check the task's Zoho comments** (the lead's rule, 19 Nov 2026: comments can change a task while it is
     planned), here, at the go (step 3) and before drafting the close-out comment (step 6): as text, only comments
     newer than the last check, also a new attachment or a changed description; log "comments to <date time>" in the
     board row's Plan / notes cell. Something that changes the task: send it to the task chat, which re-plans (before
     the go: PLAN READY again; after it: Re-plan, Worker rules). Nothing that changes it: note it there. Before the
     close-out comment: the comment answers anything new, and a new request outside the plan becomes a re-plan or a
     follow-up, never silently skipped.
5. **After implementation: QA before every Zoho post, every size** (the lead's rule, 18 Nov 2026: QA found 3 issues
   after a comment was already posted). When the task chat reports DONE or READY FOR QA (e.g. staging ready for the
   client's review):
   - Read its report.md and checks list (every required check has a line, a Fail is explained), then start (or revive)
     its QA chat (step 2). L: the QA chat runs at high on the main model (max when the lead says "use max") and is
     the L review. QA takes the next free slot of the 2-chat limit before any other chat.
   - **The loop runs between the two chats, not through you** (learned 19 Nov 2026: each relay was a Command Center
     turn at its full size). Send the task chat "QA for <TASK-ID>: <qa chat link> (<local_...>). It sends its
     findings to you; fix them and send FIXED to it; QA 0 ends the round." QA sends each pass's findings straight to
     the task chat, the task chat fixes and sends FIXED straight to QA, QA re-checks, until QA finds 0. Tell the lead
     in one line that QA started. You hear only QA started and "QA 0" (from the QA chat), a dispute, or a stop that
     always comes to you (PAUSED, BLOCKED, CHECKPOINT, "QA STUCK" after 3 passes without 0): those are normal stops
     (step 3). A disputed finding, or one outside the plan, makes the task chat re-plan; the lead decides there, and
     the task chat then tells QA to go on. A task chat's wake note for a turn inside the loop (it got the QA link,
     sent FIXED or got QA 0): no reply, no report, no records. Board phase: "QA" until QA 0.
   - **QA converges as the build skill says** (learned 20 Nov 2026: 4 full runs over about 4 hours; the last ones
     found only minor items in code already reviewed): one full run, then the fixed items and the changed code only.
     The review never asks for an extra full run; blockers and majors are always fixed at once.
   - **QA runs its own checks** (learned 24 Nov 2026: Command Center took the screenshots and ran Lighthouse itself, QA
     only reviewed them; the shots showed the top of each page and a preloader, and an LCP of 4 to 5 s went in as
     "0 defects"). Command Center never runs QA checks: it writes the QA brief and reads the report. Visual: full-page
     screenshots after the loading state has finished and one scroll has triggered the reveals. Speed: the same
     measure on the source or preview as the baseline; an LCP above 2.5 s, or clearly worse than the baseline, is a
     finding.
   - **Raised at the plan** (how-we-talk.md Vocalise early): a task that built or changed a website had its Recommended
     additions in plan.md before the go; the approved ones are done and the rest are in the report. Anything that
     changed the work and came up first at done: name it in the review.
   - A go-live with the leads portal (only when the lead's settings name one): the review checks its proof
     (`leads-portal.md`: the GET check and one TEST lead per form in the portal) before the close-out comment.
   - QA 0: read the last qa-<pass>.md; the OK message (step 6) opens with "QA 0 after <n> passes, <m> items fixed"
     and what is verified vs not; no separate report. Then go straight to the close-out (step 6).
     Clear up anything about the work or the Zoho comment with the task chat directly, not the lead (who approves the
     text).
6. **Close-out, one sequence** (the lead's rule, 18 Nov 2026: fewer messages, same checks). **Zoho tasks:** you own
   comments and status changes: QA 0 (step 5) -> the comment draft, tags and Request Review values in ONE OK message
   -> post -> save the posted text -> Request Review -> close tabs -> archive the task and QA chats -> the EOD line IN
   REVIEW -> handoff.md's Current State and Next Steps -> one line to the lead.
   **Any other source:** QA 0 -> draft the reply or report for the lead to send (what we found, what we did, what
   they need to do), change nothing in Zoho -> close tabs and archive the same way.
   - **The OK message (never post without the lead's OK; a relayed or quoted OK is not one).** Draft first, always
     (3.0.3): no standing, blanket or earlier OK skips the draft (close-out.md). One comment per task hand-over, with
     everything in it, drafted after re-checking the task's comments (step 4). Show the lead, in one message:
     1. The comment, short (learned 18 Nov 2026: the first draft was twice the approved one), in this shape and
        nothing more: the greeting to the task people, who are exactly the tags ("Hi @Alex Example,"); one line on
        what is ready and where; the links (staging or live, with one line on how to open them, e.g. a magic link
        first); "Done:" numbered, one line per item in the task's own order; one line on live or staging ("Live stays
        unchanged until the client approves."); a question or a to-do for the client only when truly needed (what only
        they can do, exactly); one line "Also fixed: ..." for a serious fix; the CC line. No methods, counts that aren't
        the item, backup names, side notes or "please confirm" lists: those stay in report.md. Attachments (screenshots,
        reports) listed with their paths; uploading them needs Chrome in front, so ask the lead to bring it forward.
     2. The tags, read from the task itself: the task owner or SEO analyst, the account manager and the reviewer, and
        anyone else named in the task or its comments. **If the settings name an "Always CC" person, tag them as CC
        only** in every Zoho comment, on a last line "CC: @<name>" (learned 10 Nov 2026). Only in Zoho comments:
        reports and chat replies to the lead have no CC line (learned 18 Nov 2026).
     3. **Request Review** whenever the comment hands the work to someone for review (staging for the client, or
        done), with its dialog's values (below); the start transition was done at the go (step 3). A comment that
        only asks or informs moves no status, and says so.
     Ask: OK to post, who to add or remove, anything to add? Wait for the answer. Several tasks finishing together:
     all drafts in that one message.
   - **Post** only after the lead's OK, with the agreed tags (type "@" + name in the Zoho editor and pick the person
     from the list, then check the mention rendered). Read the comment back after posting, and save its exact text
     with the date and time in `tasks/<TASK-ID>/report.md` ("## Zoho comment posted").
   - **Status follows the work** (learned 9, 18 and 19 Nov 2026): the start transition happens at the go (step 3);
     Request Review only after QA 0 and the approved comment is posted. Right after a hand-over comment is posted, do
     Request Review from the OK message, without asking again. Its dialog usually pre-fills the task's reviewer; when
     it doesn't, use the reviewer named in the task or its last review (named in the OK message). Fill any other
     required field (e.g. Site URL, "Hosted by us"); a mandatory comment field gets the text proposed in the OK
     message. Click Complete; the status becomes the review status (e.g. "Review Implementation"). Read the status
     back. A task whose go is quoted in notes.md but still shows its waiting status: do the start transition first.
   - **Close tabs and archive, without asking** (the lead's rule, 18 Nov 2026: in review, the reviewer and the client
     take it from here): close your tabs for the task and send the task chat and the QA chat "The task is in review:
     close every browser tab you opened for <TASK-ID> (Chrome tabs and any automation browser), then reply in one
     line." Their replies are not stops to report. Once the task and QA chats are idle, archive both (not where the
     project's rules say never), mark the row ARCHIVED, add the EOD line with IN REVIEW, rewrite handoff.md's Current
     State and Next Steps (the summary alone is not enough), and tell the lead in one line: "<TASK-ID> in review
     (<status>), tabs closed, chats archived". No reminders and no Zoho checks on a task in review: the lead messages
     Command Center when a reviewer or the client comes back, and step 2 revives the same chats.
   - Ask the lead first for anything unusual: Stop Developing, reassigning, or editing task fields.

## The board in handoff.md (command-center.md step 7)

7. **Command Center handoff (so the next Command Center chat can pick up cold).** Keep the root handoff files current
   at every stop (step 3's one call) and rewrite the summary in full at task milestones (started, plan approved,
   done, Zoho updated, archived) as the handoff skill says. Keep the board current (a chat that takes a second task
   gets a second row):

   ```markdown
   ## Task chats
   | Task | Source / status | Site or repo | Chat (tool: name / id) | Size | Phase | Waiting on | Plan / notes |
   |---|---|---|---|---|---|---|---|
   | ABC1-T8 Metadata | Zoho: Ready For Development | example.com | Claude: abc1-t8 / local_... (moved to Codex), Codex: zcc-task-worker / <id> (subagent), Claude: abc1-t8-qa / local_... | M | PLAN READY / IMPLEMENTING / QA / IN REVIEW / ARCHIVED | lead go/no-go | tasks/ABC1-T8/plan.md |
   ```
   Also record: `## Open requests`, Zoho comments and status changes you posted (date and text summary), approvals
   the lead gave (quote them), and anything you promised the lead but haven't done yet. Root handoff files belong to
   Command Center. If a worker overwrote them, merge its facts in and restore the Mode line, open requests and board.

## Context watch: Command Center's part (command-center.md)

SKILL.md has the thresholds, the safe point and the Worker part.
- Check a working task chat's context % at PLAN READY and at each of its stops only (step 3).
- At 80% or more (70% after a jump of 10% or more in one turn) and the chat is still working: send it "Context at
  <n>%: at the next safe point write tasks/<TASK-ID>/checkpoint.md, send CHECKPOINT, and end your turn." (At 85%+ say
  "now, at the first safe point".) Don't stop a chat mid-step unless the lead asks; a hard stop mid-edit is what
  breaks sites.
- **Never end a turn waiting on another chat to go idle** (learned 19 Nov 2026: a CHECKPOINT came while the chat was
  still ending its turn, Command Center ended its own turn "waiting for it to go idle", and nothing woke either chat).
  This holds for every step that needs a chat idle (a clear, an archive, a revive, the close-out). Check its state
  now (tool map: A chat's state and effort): idle, do the step in this turn; still running, set a check in 2 minutes (tool map:
  wait for a chat to go idle) that names the exact step, and say so in one line. At the check: idle, do it; still
  running, one more 2-minute check, then tell the lead in one line.
- When it reports CHECKPOINT and is idle: read checkpoint.md (it must name the next step and current state; if not, ask
  the chat to fix it first). Then clear that chat and send it the resume message: "Resumed after a context reset. You
  are the task chat for <TASK-ID>. Load the zoho-command-center skill (Worker rules). Read tasks/<TASK-ID>/plan.md,
  notes.md and checkpoint.md. The lead's go stands (quote it). Before you change anything, re-check the real current
  state (files, site, DB) against checkpoint.md and report any difference. Then continue from the next step. Send
  Command Center (parent) a short message at every stop." Keep its effort as it was (its work effort). Inside a QA
  loop add "QA loop at pass <n>, other chat: <name> (<local_...>)"; a QA chat gets "You are the QA chat for <TASK-ID>"
  and reads qa/.
- A clear or an archive is refused mid-turn: wait until idle, as above. Refused because the lead has the chat open or
  pinned (learned 20 Nov 2026: three refused clears, then a stop to ask the lead to switch away):
  - **A refused reset goes on in a new chat; never ask the lead to switch away or click.** Don't retry: the task goes
    on in a continuation chat, named "<task>-2" (then -3), the same title plus "(cont.)", the same effort and settings,
    with the resume message above (the lead's go quoted), started as the next bullet says. Update the board row (both
    chats, the new one live), tell the lead in one line "<TASK-ID> continues in [<task>-2](#local_...)", and archive
    the old chat later, once it is idle and no longer on screen (step 1's sweep or the close-out).
  - **Start it only in a turn the lead typed** (learned 20 Nov 2026: at 01:25 a refused clear in a turn started by a
    chat's CHECKPOINT; the start waited 7 hours for the lead's click, the whole turn was blocked and its timers never
    fired). The app starts a chat at once only in a turn the lead typed; in any other turn (a chat's message, a wake
    note, a timer) it waits for his click or refuses. In any other turn, don't start it: a chat under 80% gets
    "Continue, no reset" (it goes on from its checkpoint and checkpoints again at its next page end), and its next
    CHECKPOINT tries the clear again; at 80% it stays at its checkpoint and the continuation chat starts first thing
    in the lead's next turn. A usage stop still wins: then the resume time is set and kept (step 3).
  - **When the lead leaves with work running** (he says he stops for the night or the day): in that same turn, do any
    reset that is due (a CHECKPOINT sent: clear it, or start the continuation chat now, while it is his turn), check
    his screen (tool map: What is on the lead's screen), and ask him in one line to leave this chat on screen with no task chat
    open beside it or in its own window, so the clears work while he is away.
  - An archive: leave it for step 1's sweep or the close-out, and say "archive pending" in that one line.
  Never leave a checkpointed chat idle without telling the lead.
- Log each reset in handoff.md (date, task, % at reset), and tell the lead in one line with the chat link.

## Worker rules: the go, QA, stops and Zoho (SKILL.md)

- Phase 2, work (at the brief's effort, follow-ups too): every change, local or live, only after the lead's go on
  the plan in this chat (or a go Command Center relays with the lead's quoted words; if your safety checks refuse a
  relayed go, ask the lead in one line to say it here). Quote the go verbatim in notes.md at once: Command Center reads
  it there. Then send Command Center one line "GO: <TASK-ID>" (after a re-plan's go: "GO: <TASK-ID> (re-plan)"; not a
  stop report) before your first step: it moves the Zoho status to development. Follow the plan; if reality differs,
  stop and report instead of improvising outside scope, and re-plan (below). A staging hand-over: the plan marks go-live
  as its own phase, planned and approved after the client's OK.
- **QA findings** (open `references/qa-chat.md` > The task chat's part when Command Center gives you the QA chat):
  fix every finding in one pass inside the plan, send FIXED to the QA chat, repeat until QA 0.
- Never post in Zoho or change task status (Command Center does). Ask the lead here (blockers only); get the go here.
- **Talk to Command Center directly at each milestone** (learned 11 Nov 2026), without the lead having to ask:
  - Every stop (No silent idle), the lead's own turns included, as one message of at most 4 lines: "<TYPE>: <TASK-ID>
    <why it stopped>. Decisions: <defaults taken, or none>. Next: <step> — waiting on <who>". TYPE is PLAN READY (with
    the plan's path), WAITING, PART DONE, PAUSED, READY FOR QA, DONE, BLOCKED or CHECKPOINT (never RUNNING: not a
    stop, so no message; How we talk). Each stop also sets your title prefix (How we talk: "State at the front of
    the title"). A serious finding gets its one line to the lead and Command Center when found.
  - **Re-plan** (open `references/how-we-talk.md` > Re-plan when the lead answers with changes or reality differs):
    rewrite plan.md in place, report PLAN READY again and wait for the new go.
  - **Done and close-out** (open `references/how-we-talk.md` > Done and close-out when you finish): a DONE
    handover with report.md's path; answer Command Center's questions; close your tabs when told.
- **A QA chat** (your brief says you are one): open `references/qa-chat.md` > The fresh reader (and a QA thread) and follow it (read-only;
  one consolidated list per pass; QA 0 to Command Center and the task chat).

## QA chat (qa-chat.md, whole)


### The task chat's part

- **QA findings** (before any Zoho post; Command Center gives you the QA chat's session id): the QA chat sends its
  findings to you directly. Fix every item in one pass inside the plan and its go, update checks.md and report.md, and
  send the QA chat (not Command Center) "FIXED: <TASK-ID> pass <n>" with each item's checks.md line; that turn is not a
  stop to report, and neither are the turns that get the QA link or QA 0. QA re-checks; repeat until it sends QA 0.
  An item you dispute, or one that needs more than the plan: tell the QA chat "paused", report PLAN READY to Command
  Center naming it and why; the lead decides here; then tell the QA chat to go on.

### The QA chat

- **A QA chat** (Command Center step 5; learned 18 Nov 2026: QA found 3 issues after a comment was already posted):
  read-only, never fixes or posts. Check every item of the source doc against the real result (the site, staging or
  live, and the files) and the task chat's report.md; also links, forms, mobile and console errors where the task
  touches them, with the cheaper checks above. The first pass also reads every file the task added or changed
  (`build/`, snippets, theme files) against Clean code and security (escaping, sanitising, nonces, capabilities),
  each finding listed like any other. Each pass writes one consolidated list to
  `tasks/<TASK-ID>/qa/qa-<pass>.md` (item, where, expected, found; a 0 pass says so in one line). Findings go straight
  to the task chat (its session id is in your brief): "QA FINDINGS: <TASK-ID> pass <n>, <count> items: <path>"; end
  your turn and wait for its FIXED; those turns are not stops to report. The first pass covers every item; a
  re-check covers the fixed items and what they touch. At 0 findings, send "QA 0: <TASK-ID> pass <n>: <path>" to
  Command Center and to the task chat. After 3 passes without 0, send Command Center "QA STUCK: <TASK-ID> pass <n>:
  <path>" and wait. A "paused" from the task chat: stop and wait for its "go on". Your notes.md and checkpoint.md
  live in `tasks/<TASK-ID>/qa/`; close your tabs when told the task is in review.

## Context watch, task chat (context-watch.md, whole)


### Context watch (task chat)

Why: a task chat that ran to 100% auto-compacted mid-work, lost track and broke a website. So we reset early, at a safe
point, from a checkpoint on disk: the chat writes a checkpoint, Command Center clears it (an idle task chat it
started; its own reset has rules of its own) and sends a resume message (other tools: the lead opens a new chat with
that message).
Auto-compact starts at the tool's auto-compact point (`get_usage`'s `autoCompactsAtPercent`; 92% at 400k).

Thresholds (context % of the task chat; the lead's choice for every project, 30 Nov 2026, replacing 50% and 75% of
17 Nov: "iniisip ko if50% palang eh change chat na parang lagi putol ang development"):
- **Under 60%:** keep working. Never checkpoint earlier "to have room for the next step" (learned 17 Nov 2026).
- **60%:** one heads-up line to the lead, then keep working: "Context <n>%: I stop and save at 80%."
- **80%:** checkpoint and reset at the next safe point. Never work on past 85%.
- **Fast growth** (10% or more in one turn, e.g. with a team of subagents): from 70%, checkpoint at the next safe point.
A safe point = no half-done edit, upload, import, migration or deploy; files saved; the site in a working state; and
no subagent or teammate the chat started is still working (a clear wipes the chat's memory of them).

**Worker (task chat):**
- Check your own context % before starting each step of the plan and after any big step.
- At 80% (70% after fast growth), at the next safe point, or when Command Center asks, write
  `tasks/<TASK-ID>/checkpoint.md`: task ID and scope; the lead's go and instructions (quoted); done so far (with its
  checks.md line); current state of files/site/DB (paths, URLs, backups); the exact next step; open questions;
  anything not yet verified. First let your subagents reach a safe point (list their unfinished work). Facts only:
  unsure means "unverified".
- Also bring `notes.md` up to date, then send Command Center: "CHECKPOINT: <TASK-ID> at <n>%, checkpoint written,
  safe to clear." and end your turn. Don't start new work after that line.
- Command Center answers "Continue, no reset" (it could not reset you): go on from your checkpoint in this chat and
  checkpoint again at the next safe point once you reach 80% again.

## Stops and done (how-we-talk.md)

- **No silent idle** (learned 17 Nov 2026): a turn that stops without the work going on (plan ready, waiting on
  someone, checkpoint, usage pause, blocked, a part done) ends with a short report: what was done, the state,
  decisions taken (defaults chosen) and the Next line; the recap opens with the stop reason. The stop also goes to
  Command Center as one message, whoever started the turn (Worker rules), except the turns inside a QA loop
  (findings, FIXED, QA 0), which go to the other chat of the loop; PAUSED, BLOCKED and CHECKPOINT always go to
  Command Center. No FYIs or duplicates.

- Done: send Command Center a handover: "DONE: <task>", path to `tasks/<TASK-ID>/report.md`, files to upload to
  Zoho, what is verified vs not, open items for the client, and anything that changes how the Zoho comment or
  status should be posted (e.g. part of the definition of done still waits on the client).
- Answer Command Center's follow-up questions about the work directly (review, comment draft); never post in Zoho.
- Told the task is in review: close every browser tab you opened for it, log "tabs closed: <ids>" in notes.md,
  reply in one line (not a stop report), and end your turn.

## Starting a task chat in the Claude app (tool map, first row of tool-map/claude.md)

| Start a task, QA or review chat | `start_session`: initiation "user_asked", context "fresh", use_worktree false, wake_when_done true (false for a QA chat), `name`, `title`, `background` (at least 80 characters; refused without it), `effort` from the brief ("medium", "high", or "max" for a plan that needs it; task-size.md > Effort). A read-only QA chat may set `model` to a Sonnet model id |
