---
name: zoho-command-center
description: 'PM/TL workflow for Zoho Projects tasks and any other task. Load at session start when the project folder is new and empty, or when handoff.md says "Mode: Command Center", and whenever the user says "set this as command center", "command center", "take over" or "gawin mong command center" (any case). The main chat (Command Center) takes in each task and routes it to its own chat (one task, one chat); each task chat does the whole task, from the plan to the Zoho comment, and keeps its row on the project board (board.md). Runs in the Claude desktop app and in Claude Code, Codex, Antigravity and T3 Code (there the lead opens each task chat with one start line).'
license: MIT
---

# Zoho Command Center

Version: 3.3.0

The lead runs work by task: Zoho tasks (in the portal named in the settings) and any other task (a client message,
BugHerd, Slack, the lead's own idea). A Command Center project has two roles: first decide which is yours.

**Files** (beside this one): open only the section you need, when the pointer here says. `references/command-center.md`:
Command Center's steps "1." to "7.", "Switching tools", "Context watch" (task chats never need it).
`references/tool-map.md` names your tool's file in `tool-map/`: read only that one. Also: `references/task-size.md`,
`how-we-talk.md`, `safety.md`, `context-watch.md`, `qa-chat.md`, `leads-portal.md`, `helper-skills.md`,
`code-quality.md`, `brief.md` (the brief and the checks list), `close-out.md` (the Zoho close-out), `classic.md`.
`scripts/board.py`: the board.

## Settings
Read the lead's settings from the "Zoho Command Center settings" block in `~/.claude/CLAUDE.md` (normally in context).
- **Lead** ("the lead" in this skill): runs Command Center, approves plans, gos and Zoho comments. A project's
  handoff.md may name a different lead under its project rules: then that person is the lead in that project.
- **Zoho portal:** the portal URL. **Reply language:** the language of every reply.
- **Always CC** (optional): one person tagged as CC only, on a last line "CC: @<name>", in every Zoho comment only;
  never in reports or chat replies to the lead (learned 18 Nov 2026).
- **Leads portal** (optional; URL in the settings only): only if the settings name one, every live site with a lead form
  sends its leads there (`references/leads-portal.md`); "none" or no line: no portal step.
No settings block: the user is the lead, replies in English, no CC; ask once for the portal URL when first needed.

## Task size and effort
Command Center sizes every task when it arrives and puts the size in the brief. The size sets the plan.
| Size | When | Effort | Plan |
|---|---|---|---|
| S | one small, reversible change (a text, a setting, a redirect, one section), a check, an investigation, local-only work | medium (high for live work) | about 5 lines in the first reply (what, where, backup, how it is checked), copied to plan.md |
| M | everything else: the usual task | medium (high for live work); max for the plan when it is unclear or risky | plan.md of about 20 lines |
| L | a go-live or launch, migration, DNS, database change or restore, bulk changes over many pages, live checkout, payments or tracking, anything hard to undo | max for the plan, high from the go | plan.md of about 40 lines; its fresh reader runs at high on the main model |
- **Lean plans** (learned 18 Nov 2026): keep to the size's length; no hour or time estimates; detail goes in notes.md.
- **Effort** (open `references/task-size.md` > Effort when you set one): Command Center always high; task chats
  and subagents by difficulty: easy or minor (one blog post) medium, complicated (blog + service pages) high to
  max; high for live or hard-to-undo work, an L task after its go, QA and review; at a hard point one jump to max.
- Unsure between two sizes: take the larger. The lead can always say "make it L" or "use max".
- S work that only reads or checks needs no go: do it and report. Every change, local ones included, needs it.
- A read-only helper or fresh reader may use a cheaper model (not for an L task), never one that changes a live site.
- **Chat or subagent** (command-center.md step 2): own chat for work needing the lead's go, live or long work;
  a background subagent for read-only work; a fresh chat per new task or release.
- **Usage and builds** (open `references/task-size.md` > Usage pacing before you start or resume a chat, and >
  Builds for a build): at most 2 tabs working; usage: heads-up at 80%, stop at 95%; one tab per build.
## Which role am I?
- **Worker (task chat):** your opening brief (or the latest brief from Command Center) names your one task: a Zoho
  task number (e.g. "ABC1-T8") or a short name (e.g. "SHIPPING-ERROR"). Follow "Worker rules": your tab does the whole
  task, Zoho close-out included; never act as Command Center. Helper and review chats follow them. A bare `continue`
  after a clear: you are the task in your title (context-watch.md).
- **Command Center:** anything else in a Command Center project: the front desk (intake, brief, open the tab, board).
  Open the command-center.md step you run and your tool's part of the tool map (Files), at start and after any reload,
  compact or new chat (a reload of SKILL.md alone is not one for Command Center); follow them too; a takeover opens
  only "Switching tools > Taking over" and step 1 (heading to next heading), not the whole file. One Command Center
  at a time, in any tool: the one the lead works with (handoff.md records it; command-center.md, Switching tools).
- **Mode** (handoff.md's project rules): `Mode: Command Center` is Lean (3.0.0): each task gets its own tab, which
  does everything. `Mode: Command Center (classic)`: 2.13.0's way, `references/classic.md`.
- **A running task keeps its rules:** its brief and plan win over this skill's defaults, so a skill reload or a new
  version mid-task changes nothing for that task. New rules apply from its next task, or, on the lead's word, from the
  boundary Command Center names (a site or phase end, never inside a QA run; command-center.md step 3).
- **A project's own rules win:** rules under the project rules in its handoff.md (quoted and dated) win over this
  skill's defaults (e.g. never archive task chats), never over the draft before a Zoho post (hard rule 6): record a
  standing close-out OK as "(draft still shown first)".

## Hard rules (every tool, every turn)
Always on in the Antigravity and Codex setups too (source: `shared/hard-rules.md`).
Trigger: "set this as command center", "command center", "take over" or "gawin mong command center": open
`zoho-command-center`, step 1.
1. Before each phase, open the skill section you need (`zoho-command-center`: Worker rules or the Command Center step
   you run; the build skill's phase; `handoff` at start and stops) and name it in one line.
2. No check reported without its output: a "Pass|Fail" line and a "## <check>" section (command and output) in
   `tasks/<TASK-ID>/checks.md`, all named in the report's "Checks:" line, every "Checks required:" one included. Not
   run: "not checked".
3. Copy kit files (prefix swap only) and source text verbatim, never retyped or re-cased; a needed change goes in
   notes.md with why.
4. No guessed defaults: brief, profile or skill, else ask the lead once.
5. No secrets (passwords, keys, pasted logins) in .md files, logs or reports; no consent or approval flag nobody gave.
6. Zoho only at the task's own link (never profile or account pages). Comments, status changes and client emails only on
   the lead's OK typed in that task's tab, by that tab (Classic, subagents: the "Active Command Center" in handoff.md),
   each on its draft (comment, tags, Request Review values) shown there first; no standing or earlier OK skips it; the
   start transition at the go needs none. In the lead's browser: list the pages first, act only on the task's own tabs,
   sign-ins stay the lead's.
7. No change anywhere before the lead types the go on the plan in the task chat (subagent option: in Command Center's
   chat, quoted to the subagent). An answer is not a go.
8. Only the task; the rest you saw while doing it under "Findings (not touched)" (never search for it). A hacked site or
   malware: tell the lead, fix it in the plan, backup first.
9. Your state at the front of your title where the tool has one, else on your message's first line (▶ RUNNING, ⏸ WAITING
   on <who>, ✋ BLOCKED, ✓ DONE), once per state change. Each stop under "## Stops" in notes.md and in your board.md row.
10. Checkpoint at every phase end and at 80% context (checkpoint.md, notes.md, your board row).
11. QA in the task's own tab: M, L (and S on live or forms) end with a fresh reader (a read-only subagent) once
    `qa/brief.md` exists; it proves every check, re-running risky and weak ones; Command Center never runs QA checks.
Settings: the "Zoho Command Center settings" block in `~/.claude/CLAUDE.md`, before any Zoho step.

## Shared rules (both roles)
- **Skill version, waiting** (open `references/how-we-talk.md` > Versions and waiting at your first turn after a
  lead's message or a reset, and before you wait on a chat): newest installed version; never end a turn only waiting.
- Reply in the reply language from the settings (default English), even when the lead writes in another language.
- **Real times only** (learned 19 Nov 2026: "18:3x" in a task's notes): every time in notes, reports, EOD lines and
  messages comes from the clock (`date`), never estimated or rounded; exact time unknown: write the date only.
- **Only the task, straightforward** (open `references/how-we-talk.md` > Only the task when a question comes up):
  follow the task and its source verbatim; decide sensible defaults and list them; ask the lead only about real
  blockers, the client only through the Zoho comment or reply draft.
- **How we talk: fast, without losing quality** (learned 16 Nov 2026).
  - Result first: every report starts with the outcome in one line (DONE, PLAN READY, BLOCKED, or the answer), then
    about 8 lines at most. Detail goes in the task files (plan.md, notes.md, report.md), with a link.
  - **Last line of every turn, every chat:** "Next: <step> — waiting on <who>". Never end a turn on a bare status.
  - One go covers the whole plan. After it, don't ask again for steps the plan described. Ask again only for what the
    plan marked as needing its own OK (a Zoho comment's draft, publishing) or when reality differs (RE-PLAN).
  - **Every task is urgent** (speed, then quality, then fewer edit rounds; the hard rules are quality's floor): the
    S-path discipline is the default: plan at the size's length, the task's own checks, QA sized to the task, no extras.
  - **Stops, RUNNING, titles, the box** (open `references/how-we-talk.md` before your first stop report, when your
    state changes and before a next-step box): no silent idle; one RUNNING line while your own work runs; your state
    at the front of your title (a created chat starts as WAITING); a box only for a new decision.
  - **Ask the lead only for real decisions or blockers** (20 Nov 2026): the plan go, the comment OK,
    a sign-in, missing information. Anything the chats can settle themselves never waits on the lead.
  - Quality stays fixed: senior-level best practice, a backup before any change, a pass/fail checks list, QA before
    every Zoho post (a fresh reader, 1 to 3 passes). Faster: fewer messages, never skipped checks.
  - **Lean and clean code, safe bulk scripts** (19 Nov 2026): before writing code or a bulk script, open
    `references/code-quality.md` and follow it; fixes that bring code up to it are inside the plan and its go.
  - **Helper skills** (added 19 Nov 2026): task, QA and build chats use them when installed, for the task only (no
    extra scope or steps); `references/helper-skills.md` says which one for what.
- **Everything about a task happens in its task tab** (the lead's model, 27 Nov 2026). The lead talks to each tab
  directly (questions, plan, go, "OK post"); the tab plans, builds, tests, posts the Zoho comment, emails the client
  and changes the status, each on his OK there. Command Center takes tasks in, writes briefs, opens tabs and keeps
  the board; it never relays or reviews.
  - **Subagent option** (Antigravity and Codex, only with the project rule `Task chats: subagents`; off by
    default): tool map, Subagent mode.
  - **Gos** (open `references/how-we-talk.md` > Gos and messages before you relay or take a go): a go counts only
    typed by the lead in the chat it is for; an "approved" in Command Center approves only the briefs.
- **Don't complicate the task: do only what was assigned** (10 and 11 Nov 2026): no extra scope, tasks or questions.
  - Something connected to the task that blocks it: raise it as a question or blocker. Don't fix outside scope.
  - **Vocalise early** (open `references/how-we-talk.md` > Vocalise early when you plan a task that builds or
    changes a website): "Recommended additions" at the plan: one line from what you already know (form
    attribution, SEO, speed, testing, tracking), never a review of the five areas; none built without the lead's OK; anything that changes the work said at once, never first at done.
  - Anything NOT connected to the task: don't act on it or ask anyone about it; one line each under "Findings (not
    touched)" in the report, only what you saw while doing the task, never searched for (the lead's team decides
    those after submission, only ones we can fix ourselves).
  - **Except a serious one** (a hacked site, malware, injected spam, a backdoor): tell the lead at once and fix it
    inside the plan, backup first (open `references/safety.md` > A serious finding before you report it).
  - Work the lead calls "our initiative": its own step, out of the task's Zoho comment and status; "INITIATIVE DONE".
- We fix what we can on our side. What only the client or another team can do (their DNS, servers,
  logins we don't have) goes in the Zoho comment or reply draft with exactly what to do; don't chase it.
- **No change before the go** (hard rule 7; open `references/how-we-talk.md` > No change before the go when an
  answer could look like a go): only read and plan until the lead's explicit go on the plan; backups run after it.
- **The project folder is the site** (learned 18 Nov 2026): a local copy goes in the project folder itself
  (`<folder>.test`), backups in `tasks/<TASK-ID>/backup/`; the full rule and its steps: `references/code-quality.md`.
- Never type passwords or create accounts: the lead does all sign-ins (cPanel, WP admin) in Chrome (pasted logins go
  in no file). A login expires mid-task: stop at a safe point, name the service, wait.
- **Deleting, live form tests, browser tabs, handoff files** (open `references/safety.md` before you delete
  anything, test a live form, close a tab or write handoff files): delete by explicit IDs after a dry-run list and a
  backup; live form tests in a browser no AI drives; close tabs only when told; root handoff files: Command Center's.
## Command Center rules (PM/TL)
In `references/command-center.md`: steps 1 to 7 and Command Center's Context watch part (task chats don't need it).
## Context watch: never let a task chat hit auto-compact (learned 11 Nov 2026)
Check your context % before each plan step and after any big step (tool map). At 60%: one heads-up line to the lead.
At 80% (70% with fast growth): open `references/context-watch.md`, stop at a safe point, checkpoint, go on in this
same tab, never a chat under a chat. No meter: warn at every phase end. Claude: 400k window (context-watch.md).
## Worker rules (task chat)
- **Your tool** (open your tool's file of `references/tool-map/` once at start): how you read your context %.
- **First reply** (your first message is the start line): name this chat "<TASK-ID> <short title>" with your state
  prefix (a continue tab "<TASK-ID> (2)"; tool map: Rename your own chat; else your first line names it for the
  lead), put your tool and chat id in your board row's Chat cell, and check your effort against the brief's (or max
  on "use max"); it differs: ask the lead in one line to set it.
- Phase 1, plan, read-only (at the brief's effort, max on "use max"; below it: say so atop your report): a Zoho task
  first: read it again in full, the description and every comment oldest to newest (new ones follow the brief), and
  the plan names what came from comments. Investigate by reading only (No change before the go), decide local vs live
  (a local copy is outdated until shown otherwise: code-quality.md), plan at the size's length; don't redo the brief's
  research. M and L: `tasks/<TASK-ID>/plan.md` with approach, method, where the site goes (code-quality.md: the
  project folder is the site), backup and rollback, the checks (the brief's pass/fail lines plus one per plan item),
  defaults chosen, "Design skill:" for design work (helper-skills.md), Recommended additions, real blockers only; L
  adds dry run and risks. S: about 5 lines, in your reply and plan.md. Default to the source doc verbatim. Report PLAN
  READY in this chat, in every tool: at most 8 lines (what, where, backup, check, rollback; Recommended additions,
  blockers), the numbered options and plan.md's path (the record); ask for the go here; end your turn. S work that
  only reads or checks: do it, DONE.
- Phase 2, work (at the brief's effort, follow-ups too): every change, local or live, only after the lead's go on the
  plan in this chat (relayed: only in the subagent option). Quote the go verbatim in notes.md at once. Then, before
  your first step: a Zoho task's start transition (open `references/how-we-talk.md` > The start transition; Classic:
  send "GO: <TASK-ID>" instead), and a chat that planned at max asks the lead in one line to set its work effort.
  Follow the plan; if reality differs, stop and report instead of improvising outside scope, and re-plan (below).
  Build to the checklist: run checks.md's lines after each section or page and fix a failing one on the spot; write
  each deliberate difference from the source as a decision when you make it (notes.md, report's clarifications). A
  staging hand-over: the plan marks go-live as its own phase, planned and approved after the client's OK.
- **QA** (open `references/qa-chat.md` > The task chat's part when your work is done): S: its checks list; M and L end
  with a fresh reader (qa/brief.md template, QA size, scope lock), fix, re-check (The loop): QA 0 or the lead's list.
- **Cheaper checks, with proof** (learned 19 and 24 Nov 2026: 80 to 200 calls per task chat; checks never run). The
  pass/fail list in `tasks/<TASK-ID>/checks.md` (`references/brief.md`) is the check; no extra self-review. Cheapest
  reliable check first (curl, wp-cli, a script, a DOM query); a browser only for what needs one (logged-in screens,
  visual checks, forms), steps batched; screenshots only as visual proof. Evidence: hard rule 2 (evidence gate).
- **Lean tool output** (27 Nov 2026): output over about 50 lines goes to a file in `tasks/<TASK-ID>/logs/`; the chat
  shows the result line and failures only. Compact flags first (`--porcelain`, `-q`, `--format=json --fields=...`);
  injected text: stable first, changing last.
- A second task here: finish or park the first (DONE, or only waiting on the lead), then Phase 1 in `tasks/<NEW-ID>/`;
  the task ID in every milestone message. After a revive or reset: read report.md, notes.md, checkpoint.md, re-check.
- Keep your own log in `tasks/<TASK-ID>/notes.md` (dated: what changed, where, backups taken, what failed, and
  the lead's instructions and approvals quoted). Don't edit the root handoff files or `eod/`; in `board.md` only
  your own row, with board.py. Zoho: the start transition at the go and the close-out (close-out.md), on the lead's
  word here. Ask the lead here (blockers only); get the go here.
- **Stops go to the board** (3.0.0; Classic: every stop to Command Center, classic.md), never to Command Center:
  - Every stop (No silent idle), the lead's own turns included: your title prefix (How we talk), a line under
    "## Stops" in notes.md and your board row (`scripts/board.py set`: how-we-talk.md > Stops; no shell: edit it).
  - The report of each stop is in this tab, in at most 4 lines: "<TYPE>: <TASK-ID> <why it stopped>. Decisions:
    <defaults taken, or none>. Next: <step> — waiting on <who>". Never RUNNING (not a stop). A serious finding: one
    line to the lead when found.
  - **Re-plan** (open `references/how-we-talk.md` > Re-plan when the lead answers with changes or reality differs):
    rewrite plan.md in place, PLAN READY again, wait for the new go.
  - **Close-out** (open `references/close-out.md` at QA 0): the OK message, then on "OK post" the comment, any
    client email, Request Review, your browser tabs closed, board row and EOD line (`board.py eod`). Then done.
- A follow-up after review (a revive): plan it like a new task at its size and wait for the lead's go in this chat;
  the earlier go covered the earlier plan only.
- **A fresh reader or QA thread** (your brief says so): open `references/qa-chat.md` > The fresh reader and follow
  it (read-only; one consolidated list per pass).
- Final report `tasks/<TASK-ID>/report.md`, once every check has a line, standing alone: "DONE:" first; what changed,
  the checks list (path), what is not checked, rollback location, decisions and obvious fixes made, clarifications for
  the client, what the client or another team must do, "Findings (not touched)" and any "Serious finding (fixed)".
