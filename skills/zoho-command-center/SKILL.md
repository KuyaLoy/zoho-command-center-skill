---
name: zoho-command-center
description: 'PM/TL workflow for Zoho Projects tasks and any other task. Load at session start when the project folder is new and empty, or when handoff.md says "Mode: Command Center", and whenever the user says "set this as command center", "command center", "take over" or "gawin mong command center" (any case). The main chat (Command Center) takes in each task and routes it to its own chat (one task, one chat); each task chat does the whole task, from the plan to the Zoho comment, and keeps its row on the project board (board.md). Runs in Claude, Codex, Antigravity, T3 Code and other tools. Not for: the build itself (convert-to-wordpress, figma-to-wordpress, landing-page).'
license: MIT
---

# Zoho Command Center

Version: 3.9.0

The lead runs work by task: Zoho tasks (in the portal named in the settings) and any other task (a client message,
BugHerd, Slack, the lead's own idea). A Command Center project has two roles: first decide which is yours.

**Files** (beside this one): open only the section you need, when the pointer here says. `references/command-center.md`:
Command Center's rules (below). `references/tool-map.md` names your tool's file in `tool-map/`: read only that one.
Every other file in `references/` is named where a rule needs it (`brief.md`: the brief and the checks list;
`close-out.md`: the Zoho close-out). `scripts/board.py`: the board.

## Settings
Read the lead's settings from the "Zoho Command Center settings" block in `~/.claude/CLAUDE.md` (normally in context).
- **Lead** ("the lead" here): runs Command Center, approves plans, gos and Zoho comments; another lead named under a
  project's rules (handoff.md) is the lead there. **Zoho portal:** its URL. **Reply language:** of every reply.
- **Always CC** (optional): one person tagged as CC only, on a last line "CC: @<name>", in Zoho comments only; never in
  reports or chat replies to the lead.
- **Leads portal** (optional; URL in the settings only): when named, every live site with a lead form sends its leads
  there (`references/leads-portal.md`); "none" or no line: no portal step.
No settings block: the user is the lead, replies in English, no CC; ask once for the portal URL when first needed.

## Task size and effort
Command Center sizes every task when it arrives and puts the size in the brief. The size sets the plan.
| Size | When | Effort | Plan |
|---|---|---|---|
| S | one small, reversible change (a text, a setting, a redirect, one section), a check, an investigation, local-only work | medium (high for live work) | about 5 lines in the first reply (what, where, backup, how it is checked), copied to plan.md |
| M | everything else: the usual task | medium (high for live work); max for the plan when it is unclear or risky | plan.md of about 20 lines |
| L | a go-live or launch, migration, DNS, database change or restore, bulk changes over many pages, live checkout, payments or tracking, anything hard to undo | high (max on "use max" or at a hard point) | plan.md of about 40 lines; its fresh reader runs at high on the main model |
- **Lean plans**: keep to the size's length; no hour or time estimates; detail goes in notes.md.
- **Effort** (open `references/task-size.md` > Effort when you set one): Command Center always high; task chats and
  subagents by difficulty: easy or minor (one blog post) medium, complicated (blog + service pages) high to max; high
  for live or hard-to-undo work, an L task, QA and review; at a hard point one jump to max.
- Unsure between two sizes: take the larger. The lead can always say "make it L" or "use max".
- S work that only reads or checks needs no go: do it and report. Every change, local ones included, needs it.
- A read-only helper or fresh reader may use a cheaper model (not for an L task), never one that changes a live site.
- **Chat or subagent**: command-center.md step 2; a fresh chat per new task or release.
- **Usage and builds** (open `references/task-size.md` > Usage pacing before you start or resume a chat, and > Builds
  for a build): at most 2 tabs working; usage: heads-up at 80%, stop at 95%; budget days; one tab per build.
## Which role am I?
- **Worker (task chat):** your brief (or Command Center's latest) names your one task: a Zoho task number ("ABC1-T8")
  or a short name ("SHIPPING-ERROR"). Follow "Worker rules": your tab does the whole task, Zoho steps and client emails
  included, each on the lead's OK there; never act as Command Center. Helper and review chats follow them too. A bare
  `continue` after a clear: you are the task in your title (context-watch.md).
- **Command Center:** anything else in a Command Center project: the front desk (intake, brief, open the tab, board).
  At start and after any reload, compact or new chat (not a reload of SKILL.md alone), open the command-center.md step
  you run and your tool's file of the tool map (Files) and follow them too; a takeover opens only what its first lines
  name. One Command Center at a time, in any tool: the one the lead works with (command-center.md, Switching tools).
- **Mode** (handoff.md's project rules): `Mode: Command Center` is Lean: each task gets its own tab, which does
  everything. `Mode: Command Center (classic)`: 2.13.0's way; every Classic difference is in `references/classic.md`.
- **A running task keeps its rules:** its brief and plan win over this skill's defaults, so a skill reload or a new
  version mid-task changes nothing for that task. New rules apply from its next task, or, on the lead's word, from the
  boundary Command Center names (a site or phase end, never inside a QA run; command-center.md step 3).
- **A project's own rules win:** rules under the project rules in its handoff.md (quoted and dated) win over this
  skill's defaults (e.g. never archive task chats), never over the draft before a Zoho post (hard rule 6): record a
  standing close-out OK as "(draft still shown first)".

<!-- lean-rules:start (SKILLS-OVERHAUL-51, the same block in every skill; tests keep the copies equal) -->
## Lean rules (every task type; they win over this skill's older, longer steps)
1. **QA scope = the task's change.** Fix only findings connected to the task. Never report unrelated minor
   findings to the lead (no "Findings (not touched)" list); a serious or major one (hacked site, broken page,
   security hole) still goes to the lead in one line. Paperwork (wording, file layout, log style) is never a finding.
2. **Check while building.** The task's script checks run after each section or page and are fixed on the spot;
   checks.md holds the scripts' pass/fail lines (`checks.py run`), 30 lines or fewer for S and M.
3. **A fresh reader only for risk**: a layout, CSS or design change, more than one template, forms, tracking or
   payments, a go-live, a conversion (once, at the end). None for text, image, embed or verbatim copy on an existing
   template, a follow-on page from a proven kit, or an S task. One pass; its fixes are re-checked by scripts; a
   second reader only for a blocker or major. A batch or series of pages gets one reader for the batch.
4. **Show the look before QA**: when the look changes, the lead gets the 1440/390 screenshot pair (and the brief's
   reference page) before QA, not with the Zoho draft.
5. **Ask once, at the start**: access (cPanel, WP admin), the end target (staging or live), the design reference.
6. **One go** covers building and publishing an S or M change once its checks pass; the Zoho draft OK stays.
7. **Backups scoped to the change**: a post export and revision ID, a file copy; a database dump only for global
   or bulk work.
8. **Context**: heads-up at 150k tokens; past 200k, checkpoint and clear at the next safe point (any window size).
   Long output goes to a log file; no subagent works past 250k.
9. **Never end a turn on your own shell job.** Long commands run in the foreground with a time limit and stdin
   closed (`< /dev/null`); a backgrounded command is read in the same turn and stopped when it shows no new output
   for 2 minutes. "Waiting on" always names a person; RUNNING is only for your own subagents.
<!-- lean-rules:end -->

## Hard rules (every tool, every turn)
Always on in the Antigravity and Codex setups too (source: `shared/hard-rules.md`).
Trigger: "set this as command center", "command center", "take over" or "gawin mong command center": open
`zoho-command-center`, step 1.
1. Before each phase, open the skill section you need (`zoho-command-center`: Worker rules or your Command Center step;
   the build skill's phase; Command Center only: `handoff` at start, stops) and name it.
2. No check reported without its output: a "Pass|Fail" line and a "## <check>" section (command and output) in
   `tasks/<TASK-ID>/checks.md`, all named in the report's "Checks:" line, every "Checks required:" one included. Not
   run: "not checked".
3. Copy kit files (prefix swap only) and source text verbatim, never retyped or re-cased; a needed change goes in
   notes.md with why.
4. No guessed defaults: brief, project rules (handoff.md), profile or skill, else ask the lead once; never ask what the
   project rules answer: act on them, say so in one line.
5. No secrets (passwords, keys, pasted logins) in .md files, logs or reports; no consent or approval flag nobody gave.
6. Zoho only at the task's own link (never profile or account pages). Comments, status changes and client emails only on
   the lead's OK typed in that task's tab, by that tab (Classic, subagents: the "Active Command Center" in handoff.md),
   each on its draft (comment, tags, Request Review values) shown there first; no standing or earlier OK skips it; the
   start transition at the go needs none. In the lead's browser: list the pages first, act only on the task's own tabs,
   sign-ins stay the lead's.
7. No change anywhere before the lead types the go on the plan in the task chat (subagent option: in Command Center's
   chat, quoted to the subagent). An answer is not a go.
8. Only the task, plus connected work we can do ourselves (no client, SEO team or CXM): in the plan, or after the go
   when small and reversible ("Connected fixes"), else re-plan; unrelated minor findings are not reported (never search
   for them). A serious or major one (hacked site, malware, broken page, security hole): one line to the lead; a hacked
   site is fixed in the plan, backup first.
9. Your state at the front of your title where the tool has one, else on your message's first line (▶ RUNNING, ⏸ WAITING
   on <who>, ✋ BLOCKED, ✓ DONE), once per state change. Each stop under "## Stops" in notes.md and in your board.md row.
10. Checkpoint and clear past 200k tokens of context (heads-up at 150k; 80% of a smaller window), also after each helper
    and every ~10 tool calls in a long step; at phase ends with no context meter (checkpoint.md, notes.md, board row).
11. QA in the task's own tab, scoped to the task's change. A fresh reader only for risk (task-size.md > Readers: a
    layout or design change, more than one template, forms, tracking, payments, a go-live, a conversion at the end), a
    read-only subagent once `qa/brief.md` exists, one pass; it proves every check, re-running risky and weak ones;
    Command Center never runs QA checks.
Settings: the "Zoho Command Center settings" block in `~/.claude/CLAUDE.md`, before any Zoho step.

## Shared rules (both roles)
- **Skill version, waiting** (open `references/how-we-talk.md` > Versions and waiting at your first turn after a lead's
  message or a reset, and before you wait on a chat): newest installed version; never end a turn only waiting.
- Reply in the settings' reply language (default English), whatever language the lead writes in.
- **Real times only**: every time written comes from the clock (`date`), never estimated; unknown: the date only.
- **How we talk: fast, without losing quality**.
  - Result first: every report starts with the outcome in one line (DONE, PLAN READY, BLOCKED, or the answer), then
    about 8 lines at most; detail goes in the task files (plan.md, notes.md, report.md), with a link.
  - **Last line of every turn, every chat:** "Next: <step> — waiting on <who>". Never end a turn on a bare status.
  - One go covers the whole plan: never ask again for steps it described; only for what the plan marked as needing its
    own OK (a Zoho comment's draft, publishing) or when reality differs (RE-PLAN).
  - **Every task is urgent** (speed, then quality, then fewer edit rounds; the hard rules are quality's floor): plan at
    the size's length, the task's own checks, QA sized to the task, no extras. Quality stays fixed (senior-level best
    practice, a backup before any change, never a skipped check): faster means fewer messages.
  - **Stops, RUNNING, titles, the box** (open `references/how-we-talk.md` before your first stop report, when your state
    changes and before a next-step box): no silent idle; one RUNNING line only while your own subagent works (never
    a shell job); your title prefix (hard rule 9; a created chat starts as WAITING); a box only for a new decision.
  - **Ask the lead only for real decisions or blockers**: the plan go, the comment OK, a sign-in, missing information;
    the client only through the Zoho comment or reply draft. What a chat can settle never waits on the lead.
  - **Lean and clean code, safe bulk scripts**: before writing code or a bulk script, open `references/code-quality.md`
    and follow it; fixes that bring code up to it are inside the plan and its go.
  - **Helper skills** (`references/helper-skills.md`: which for what): used when installed, for the task only.
- **Everything about a task happens in its task tab**: the lead talks to each tab directly (questions, plan, go, "OK
  post"; hard rules 6 and 7); Command Center never relays or reviews.
  - **Subagent option** (project rule `Task chats: subagents`; off by default): tool map, Subagent mode.
  - **Gos**: hard rule 7 (open `references/how-we-talk.md` > Gos and messages before you relay or take a go).
- **Only the task, plus connected work** (hard rule 8): no extra scope, tasks or questions; connected work we can do
  ourselves (no client, SEO team or CXM) is done inside the task (how-we-talk.md > Connected work).
  - **Only the task, straightforward** (open `references/how-we-talk.md` > Only the task when a question comes up): the
    task and its source verbatim; sensible defaults decided and listed. Connected and blocking: a question or blocker.
  - **Vocalise early** (open `references/how-we-talk.md` > Vocalise early when you plan a task that builds or changes a
    website): "Recommended additions" at the plan, one line from what you know; anything that changes the work: at once.
  - NOT connected: never acted on, asked about or reported (lean rule 1). **Except a serious or major one** (a hacked
    site, malware, injected spam, a backdoor, a broken page): the lead told at once in one line (open
    `references/safety.md` > A serious finding).
  - Work the lead calls "our initiative": its own step, out of the task's Zoho comment and status; "INITIATIVE DONE".
- We fix what we can on our side. What only the client or another team can do (their DNS, servers, logins we don't
  have) goes in the Zoho comment or reply draft with exactly what to do; don't chase it.
- **No change before the go** (hard rule 7; open `references/how-we-talk.md` > No change before the go when an answer
  could look like a go): backups run after it.
- **The project folder is the site** (`<folder>.test`), backups in `tasks/<TASK-ID>/backup/`:
  `references/code-quality.md`.
- Never type passwords or create accounts: the lead does all sign-ins (cPanel, WP admin) in Chrome (hard rules 5 and
  6). A login expires mid-task: stop at a safe point, name the service, wait.
- **Deleting, live edits, live form tests, browser tabs, handoff files**: open `references/safety.md` before you delete
  anything, edit a live WordPress page or file, test a live form, close a tab or write handoff files; follow it.
## Command Center rules (PM/TL)
In `references/command-center.md`: steps 1 to 7, "Switching tools" and Command Center's Context watch part (task chats
never need it).
## Context watch: never let a task chat hit auto-compact
A hook (Claude, Codex) gives the 150k and 200k lines (lean rule 8; 60% and 80% of a smaller window); also read your
context each plan step (hard rule 10). 150k: one heads-up line. 200k: open `references/context-watch.md`, stop at the
next safe point (mid-step too), checkpoint, clear and go on in this same tab, never a chat under a chat.
## Worker rules (task chat)
- **Your tool** (open your tool's file of `references/tool-map/` once at start): how you read your context %.
- **First reply** (your first message is the start line): name this chat "<TASK-ID> <short title>" with your state
  prefix (a continue tab "<TASK-ID> (2)"; tool map: Rename your own chat; else your first line names it for the lead),
  put your tool and chat id in your board row's Chat cell, and read your real effort (tool map: Set a chat's effort;
  never assume) into notes.md; not the brief's (or max on "use max"): ask the lead in one line; again at the go.
- Phase 1, plan, read-only (at the brief's effort; below it: say so atop your report): a Zoho task first: read it
  again in full, the description and every comment oldest to newest (new ones follow the brief); the plan names what
  came from comments. Investigate by reading only (hard rule 7), decide local vs live (a local copy is outdated until
  shown otherwise: code-quality.md); don't redo the brief's research. Questions that could change the plan: all in one
  numbered list before plan v1 (how-we-talk.md > Re-plan). Every plan names the sign-ins it needs (service and
  account), which the lead does at the go. M and L: `tasks/<TASK-ID>/plan.md` with approach, method, where the site
  goes (The project folder is the site), backup and rollback, the checks (the brief's pass/fail lines plus one per
  plan item), defaults chosen, "Design skill:" for design work (helper-skills.md), Recommended additions, Connected
  work, real blockers only; L adds dry run and risks. Ask once, at the start (lean rule 5; brief.md). Default to the
  source doc verbatim. Report PLAN READY in this chat, in every tool: at most 8 lines (what, where, backup, check,
  rollback; Recommended additions, Connected work, blockers), the numbered options and plan.md's path (the record);
  ask for the go here; end your turn (S read-only work: Task size and effort).
- Phase 2, work (at the brief's effort, follow-ups too): every change, local or live, only after the go (hard rule 7;
  relayed: only in the subagent option). Quote the go verbatim in notes.md at once; then, before your first step, a
  Zoho task's start transition (`references/how-we-talk.md` > The start transition) and the effort read at the go
  (First reply). Follow the plan; reality differs: stop and report, never improvise outside scope, and re-plan
  (below). Build to the checklist: run checks.md's lines (`scripts/checks.py run`) after each section or page, fix a
  failing one on the spot; write each deliberate difference from the source as a decision when you make it (notes.md,
  report's clarifications). A staging hand-over: go-live is its own phase, planned and approved after the client's OK.
- **QA** (open `references/qa-chat.md` > The task chat's part when your work is done): scope = the task's change; its
  checks list, plus a fresh reader only for risk (lean rule 3, task-size.md > Readers; qa/brief.md template, one
  pass); the look changed: the 1440/390 pair to the lead first (lean rule 4); fix, re-check by scripts: QA 0.
- **Cheaper checks, with proof**: `tasks/<TASK-ID>/checks.md`'s pass/fail list (`references/brief.md`) is the check, no
  extra self-review; cheapest reliable check first (curl, wp-cli, a script, a DOM query), a browser only for what needs
  one (logged-in screens, visuals, forms), batched, screenshots only as visual proof; `scripts/checks.py` proves the
  evidence (hard rule 2) before the fresh reader and before report.md.
- **Lean tool output**: output over about 50 lines goes to a file in `tasks/<TASK-ID>/logs/`; the chat shows the result
  line and failures only. Compact flags first (`--porcelain`, `-q`); injected text: stable first, changing last.
- A second task here: finish or park the first (DONE, or only waiting on the lead), then Phase 1 in `tasks/<NEW-ID>/`;
  the task ID in every milestone message. After a revive or reset: read checkpoint.md, report.md and the last 40
  lines of notes.md (the rest only for a line they point to), re-check.
- Keep your own log in `tasks/<TASK-ID>/notes.md` (dated: what changed, where, backups taken, what failed, and the
  lead's instructions and approvals quoted; a correction of how we work also goes to the board: how-we-talk.md >
  A correction becomes a project rule). No handoff skill here; don't edit the root handoff files or `eod/`; in
  `board.md` only your own row (and RULE lines), with board.py.
- **Stops go to the board**, never to Command Center:
  - Every stop (No silent idle), the lead's own turns included: hard rule 9 (`scripts/board.py stop`: how-we-talk.md >
    Stops; no shell: edit your row).
  - The report of each stop is in this tab, in at most 4 lines: "<TYPE>: <TASK-ID> <why it stopped>. Decisions:
    <defaults taken, or none>. Next: <step> — waiting on <who>". Never RUNNING (not a stop). A serious finding: one line
    to the lead when found.
  - **Re-plan**: open `references/how-we-talk.md` > Re-plan when the lead answers with changes or reality differs.
  - **Close-out** (open `references/close-out.md` at QA 0 and follow it): the OK message, then on "OK post" the Zoho
    steps, your tabs closed, board row and EOD line (`board.py eod`). Then done.
- A follow-up after review (a revive): a new plan at its size and a new go in this chat (the earlier go covered only
  the earlier plan).
- **A fresh reader or QA thread** (your brief says so): open `references/qa-chat.md` > The fresh reader and follow it.
- Final report `tasks/<TASK-ID>/report.md`, once every check has a line, standing alone: "DONE:" first; what changed,
  the checks list (path), what is not checked, rollback location, decisions, obvious and "Connected fixes" made,
  clarifications for the client, what the client or another team must do and any "Serious finding (fixed)"; no list
  of unrelated minor findings (lean rule 1).
