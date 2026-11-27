# Classic mode (the 2.13.0 way)

Open this file only in a project whose handoff.md says `Mode: Command Center (classic)` (added in 3.0.0: the lead
keeps the 2.13.0 behaviour by one project rule line). Everything else in 3.0.0 applies; the parts below replace the
3.0.0 text they name and are 2.13.0's text, moved unchanged.

- Still from 3.0.0 in Classic: the intake (command-center.md step 1 "Look first", step 2 "Where and access",
  safety.md "No cPanel", code-quality.md "A local copy is outdated until shown otherwise"), PLAN READY shown in the
  task chat in at most 8 lines with numbered options, and the hard rules. Hard rule 6: in Classic, Command Center does
  the start transition. Hard rule 9: in Classic the board row is Command Center's, in handoff.md.
- Not used in Classic: `board.md` and `scripts/board.py` (the board stays in handoff.md's `## Task chats`, written by
  the handoff skill's stop script with `--task`), the start line for task chats (each tool's column of the tool map
  as in 2.13.0), and the task chat starting its own QA chat.
- Switching a Classic project to Lean: remove "(classic)" from the Mode line; Command Center's next turn runs
  `board.py migrate` (command-center.md step 1).

## Command Center's lifetime (replaces 3.0.0's "Stateless and short-lived")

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

## Subagent mode as the default in Antigravity and Codex (command-center.md step 2; replaces "Every other tool: one start line")

   - **Antigravity and Codex: subagent mode** (the lead's rule, 24 Nov 2026): the task runs as a subagent of this
     Command Center, not a new chat (tool map, Subagent mode): its plan comes back here, you show it with choices, the
     lead's go is typed here and you quote it to the subagent; QA is its own subagent. Show PLAN READY in at most 8
     lines (what, where, backup, check, rollback) with numbered options and the task files' paths; say RUNNING once per
     state change, never again while polling the same subagent. The brief below is the same; the board names the
     subagent and its state. A separate task chat only when the lead asks for one.

## When a chat stops (command-center.md step 3; replaces its first lines, "Wake notes off", "Context check", "The start transition is the task chat's" and "Record the stop in two calls")

3. **When a chat stops (its stop message or wake note):** tell the lead in 2 to 4 lines which chat (link), why it
   stopped, the decisions it took and the next step, once per stop. Never let a chat sit idle unreported, a usage
   pause included. Its question, options and plan stay in that chat (learned 10 Nov 2026): don't copy them here.
   - **One signal per stop** (learned 18 Nov 2026: each signal costs Command Center a full turn): a wake note and a
     stop message for the same stop are one; reply once, and don't reply to the chat. Task chats keep wake notes on
     (wake-note test, 19 Nov 2026: 4 of 29 wake notes had no stop message behind them, as the app holds some, e.g.
     from turns the lead drove); QA chats start without them (step 2).
   - **Context check:** check that chat's context % here, at its stops, and at PLAN READY (step 4), nowhere else
     (learned 18 Nov 2026: task chats check themselves at each step). Put the % in the board's Phase column.
   - **"GO: <TASK-ID>" means status at the go** (the lead's rule, 19 Nov 2026: the team only saw the work once it was
     done; replaces "the lead's go starts the work, NOT the Zoho status"). It is not a stop to report. Check the quoted
     go in its notes.md, then, for a Zoho task, click the start transition the task offers (standing permission):
     usually "Start Development", sometimes "Start Development Edits" or a tracking one such as "+Start Installing
     Tracking Codes"; read the real button, they differ by task type. On that page, re-check the task's comments
     (step 4). A chat that planned at max: set it to its work effort now (high for an L or live work, else medium),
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

## At PLAN READY (command-center.md step 4, first lines)

4. **At PLAN READY:** check the task chat's context %; past 50% it checkpoints and resets before the go (Context
   watch). A chat that planned at max stays at max for a re-plan before the go, and goes to its work effort at its go
   (step 3).

## QA start and QA 0 (command-center.md step 5; replaces its first lines and the loop bullet)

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
   - QA 0: read the last qa-<pass>.md; the OK message (step 6) opens with "QA 0 after <n> passes, <m> items fixed"
     and what is verified vs not; no separate report. Then go straight to the close-out (step 6).
     Clear up anything about the work or the Zoho comment with the task chat directly, not the lead (who approves the
     text).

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

## Worker rules: the go, QA and stops (SKILL.md; replaces "Stops go to the board", the start transition and "QA")

- Phase 2, work (at the brief's effort, follow-ups too): every change, local or live, only after the lead's go on
  the plan in this chat (or a go Command Center relays with the lead's quoted words; if your safety checks refuse a
  relayed go, ask the lead in one line to say it here). Quote the go verbatim in notes.md at once: Command Center reads
  it there. Then send Command Center one line "GO: <TASK-ID>" (after a re-plan's go: "GO: <TASK-ID> (re-plan)"; not a
  stop report) before your first step: it moves the Zoho status to development. Follow the plan; if reality differs,
  stop and report instead of improvising outside scope, and re-plan (below). A staging hand-over: the plan marks go-live
  as its own phase, planned and approved after the client's OK.
- **QA findings** (open `references/qa-chat.md` > The task chat's part when Command Center gives you the QA chat):
  fix every finding in one pass inside the plan, send FIXED to the QA chat, repeat until QA 0.
- **Talk to Command Center directly at each milestone** (learned 11 Nov 2026), without the lead having to ask:
  - Every stop (No silent idle), the lead's own turns included, as one message of at most 4 lines: "<TYPE>: <TASK-ID>
    <why it stopped>. Decisions: <defaults taken, or none>. Next: <step> — waiting on <who>". TYPE is PLAN READY (with
    the plan's path), WAITING, PART DONE, PAUSED, READY FOR QA, DONE, BLOCKED or CHECKPOINT (never RUNNING: not a
    stop, so no message; How we talk). Each stop also sets your title prefix (How we talk: "State at the front of
    the title"). A serious finding gets its one line to the lead and Command Center when found.

## QA chat (qa-chat.md; replaces "Start QA yourself", the QA brief template and where QA 0 goes)

- **QA findings** (before any Zoho post; Command Center gives you the QA chat's session id): the QA chat sends its
  findings to you directly. Fix every item in one pass inside the plan and its go, update checks.md and report.md, and
  send the QA chat (not Command Center) "FIXED: <TASK-ID> pass <n>" with each item's checks.md line; that turn is not a
  stop to report, and neither are the turns that get the QA link or QA 0. QA re-checks; repeat until it sends QA 0.
  An item you dispute, or one that needs more than the plan: tell the QA chat "paused", report PLAN READY to Command
  Center naming it and why; the lead decides here; then tell the QA chat to go on.

In the QA chat's part, QA 0 and QA STUCK go as 2.13.0 said:

  re-check covers the fixed items and what they touch. At 0 findings, send "QA 0: <TASK-ID> pass <n>: <path>" to
  Command Center and to the task chat. After 3 passes without 0, send Command Center "QA STUCK: <TASK-ID> pass <n>:
  <path>" and wait.

## Stops (how-we-talk.md "No silent idle")

- **No silent idle** (learned 17 Nov 2026): a turn that stops without the work going on (plan ready, waiting on
  someone, checkpoint, usage pause, blocked, a part done) ends with a short report: what was done, the state,
  decisions taken (defaults chosen) and the Next line; the recap opens with the stop reason. The stop also goes to
  Command Center as one message, whoever started the turn (Worker rules), except the turns inside a QA loop
  (findings, FIXED, QA 0), which go to the other chat of the loop; PAUSED, BLOCKED and CHECKPOINT always go to
  Command Center. No FYIs or duplicates.

## Starting a task chat in the Claude app (tool map, first row, Claude column)

| Start a task, QA or review chat | `start_session`: initiation "user_asked", context "fresh", use_worktree false, wake_when_done true (false for a QA chat), `name`, `title`, `background` (at least 80 characters; refused without it), `effort` from the brief ("medium", "high", or "max" for a plan that needs it; task-size.md > Effort). A read-only QA chat may set `model` to a Sonnet model id |
