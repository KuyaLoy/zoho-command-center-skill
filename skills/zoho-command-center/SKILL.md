---
name: zoho-command-center
description: 'PM/TL workflow for Zoho Projects tasks and any other task. Load at session start when the project folder is new and empty, or when handoff.md says "Mode: Command Center", and whenever the user says "set this as command center", "command center", "take over" or "gawin mong command center" (any case). The main chat (Command Center) takes in each task and routes it to its own chat (one task, one chat); each task chat does the whole task, from the plan to the Zoho comment, and keeps its row on the project board (board.md). Runs in Claude, Codex, Antigravity, T3 Code and other tools. Not for: the build itself (convert-to-wordpress, figma-to-wordpress, landing-page).'
license: MIT
---

# Zoho Command Center

Version: 3.12.6

The lead runs work by task: Zoho tasks (in the portal named in the settings) and any other task (a client message,
BugHerd, Slack, the lead's own idea). A Command Center project has two roles: first decide which is yours (Which role
am I?), then read your role's core file (`references/worker.md` or `references/cc-core.md`). Every other file only
when its row in Files (or your role's core) says, never ahead.

## Files (beside this one)
Read a file, or only the section named, when its row says.
| Read | When |
|---|---|
| `references/tool-map.md` names your tool's file in `tool-map/`: read only that one | a step names a row ("tool map: <row>"): that row or section only |
| `references/task-size.md` | > Sizes when you size a task; > Effort when you set one; > Usage pacing before you start or resume a chat; > Builds for a build; > Readers at the plan and at QA |
| `references/how-we-talk.md` | > Versions and waiting: your first turn after a lead's message or a reset, before you wait on a chat; > Stops, RUNNING and titles, > The next-step box: your first stop report, a state change, a next-step box; > Gos and messages: you relay or take a go; > Only the task: a question comes up; > Vocalise early: you plan a website change; > No change before the go: an answer could look like a go |
| `references/code-quality.md` | before you write code or a bulk script (fixes that bring code up to it are inside the plan and its go); > The site folder: the project folder is the site (`<folder>.test`), backups in `tasks/<TASK-ID>/backup/` |
| `references/helper-skills.md` | which helper skill for what: used when installed, for the task only |
| `references/safety.md` | before you delete anything, edit a live WordPress page or file, test a live form, close a tab or write handoff files; > A serious finding |
| `references/brief.md`, `close-out.md`, `qa-chat.md`, `context-watch.md`, `classic.md`, `leads-portal.md` | when a rule or a role's core names them |
| `scripts/board.py` | the board: rows, stops, rules, EOD lines |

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
Command Center sizes every task (S, M or L) when it arrives and puts the size and the effort in the brief; the size
sets the plan (task-size.md > Sizes; the plan's length: Worker rules > Plan by size).
- Unsure between two sizes: take the larger. The lead can always say "make it L" or "use max".
- Effort: task-size.md > Effort. Command Center always runs at high.
- A read-only helper or fresh reader may use a cheaper model (not for an L task), never one that changes a live site.
## Which role am I?
- **Worker (task chat):** your brief (or Command Center's latest) names your one task: a Zoho task number ("ABC1-T8")
  or a short name ("SHIPPING-ERROR"). Read `references/worker.md` and follow its "Worker rules": your tab does the
  whole task, Zoho steps and client emails included, each on the lead's OK there; never act as Command Center. Helper
  and review chats follow them too. A bare `continue` after a clear: you are the task in your title (context-watch.md).
- **Command Center:** anything else in a Command Center project: the front desk (intake, brief, open the tab, board).
  At start and after any reload, compact or new chat (not a reload of SKILL.md alone), read `references/cc-core.md`
  and follow it; each command-center.md step when it comes; a takeover opens only what its first lines name. One
  Command Center at a time, in any tool: the one the lead works with (command-center.md, Switching tools).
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
8. **Context**: the window is 400k, the max and the default; heads-up at 60% (240k); past 80% (320k), checkpoint
   and clear at the next safe point (60% and 80% of a smaller window). Long output goes to a log file; no subagent
   works past 250k.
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
   status changes once, at done (Request Review), never at the go. In the lead's browser: list the pages first, act only
   on the task's own tabs, sign-ins stay the lead's.
7. No change anywhere before the lead types the go on the plan in the task chat (subagent option: in Command Center's
   chat, quoted to the subagent). An answer is not a go.
8. Only the task, plus connected work we can do ourselves (no client, SEO team or CXM): in the plan, or after the go
   when small and reversible ("Connected fixes"), else re-plan; unrelated minor findings are not reported (never search
   for them). A serious or major one (hacked site, malware, broken page, security hole): one line to the lead; a hacked
   site is fixed in the plan, backup first.
9. Your state at the front of your title where the tool has one, else on your message's first line (▶ RUNNING, ⏸ WAITING
   on <who>, ✋ BLOCKED, ✓ DONE), once per state change. Each stop under "## Stops" in notes.md and in your board.md row.
10. Checkpoint and clear past 320k tokens of context (heads-up at 240k; 80% of a smaller window), also after each helper
    and every ~10 tool calls in a long step; at phase ends with no context meter (checkpoint.md, notes.md, board row).
11. QA in the task's own tab, scoped to the task's change. A fresh reader only for risk (task-size.md > Readers: a
    layout or design change, more than one template, forms, tracking, payments, a go-live, a conversion at the end), a
    read-only subagent once `qa/brief.md` exists, one pass; it proves every check, re-running risky and weak ones;
    Command Center never runs QA checks.
Settings: the "Zoho Command Center settings" block in `~/.claude/CLAUDE.md`, before any Zoho step.

## Shared rules (both roles)
- Reply in the settings' reply language (default English), whatever language the lead writes in.
- **Real times only**: every time written comes from the clock (`date`), never estimated; unknown: the date only.
- **How we talk: fast, without losing quality**.
  - Result first: every report starts with the outcome in one line (DONE, PLAN READY, BLOCKED, or the answer), then
    about 8 lines at most; detail goes in the task files (plan.md, notes.md, report.md), with a link.
  - **Last line of every turn, every chat:** "Next: <step> — waiting on <who>". Never end a turn on a bare status, or
    only waiting (how-we-talk.md > Versions and waiting).
  - One go covers the whole plan: never ask again for steps it described; only for what the plan marked as needing its
    own OK (a Zoho comment's draft, publishing) or when reality differs (RE-PLAN).
  - **Every task is urgent** (speed, then quality, then fewer edit rounds; the hard rules are quality's floor): plan at
    the size's length, the task's own checks, QA sized to the task, no extras. Quality stays fixed (senior-level best
    practice, a backup before any change, never a skipped check): faster means fewer messages.
  - **Ask the lead only for real decisions or blockers**: the plan go, the comment OK, a sign-in, missing information;
    the client only through the Zoho comment or reply draft. What a chat can settle never waits on the lead.
- **Everything about a task happens in its task tab**: the lead talks to each tab directly (questions, plan, go, "OK
  post"; hard rules 6 and 7); Command Center never relays or reviews. **Subagent option** (project rule `Task chats:
  subagents`; off by default): tool map, Subagent mode.
- **Only the task, plus connected work** (hard rule 8): no extra scope, tasks or questions; the task and its source
  verbatim, sensible defaults decided and listed; connected work we can do ourselves (no client, SEO team or CXM) is
  done inside the task (how-we-talk.md > Connected work); connected and blocking: a question or blocker.
  - NOT connected: never acted on, asked about or reported (lean rule 1). **Except a serious or major one** (a hacked
    site, malware, injected spam, a backdoor, a broken page): the lead told at once in one line (safety.md > A serious
    finding).
  - Work the lead calls "our initiative": its own step, out of the task's Zoho comment and status; "INITIATIVE DONE".
- We fix what we can on our side. What only the client or another team can do (their DNS, servers, logins we don't
  have) goes in the Zoho comment or reply draft with exactly what to do; don't chase it.
- Never type passwords or create accounts: the lead does all sign-ins (cPanel, WP admin) in Chrome (hard rules 5 and
  6). A login expires mid-task: stop at a safe point, name the service, wait.
## Command Center rules (PM/TL)
In `references/cc-core.md` (read at start) and `references/command-center.md`: steps 1 to 7, "Switching tools" and
Command Center's Context watch part, each when it comes (task chats never need them).
## Context watch: never let a task chat hit auto-compact
A hook (Claude, Codex) gives the 240k and 320k lines (lean rule 8; 60% and 80% of a smaller window); also read your
context each plan step (hard rule 10). 240k: one heads-up line. 320k: open `references/context-watch.md`, stop at the
next safe point (mid-step too), checkpoint, clear and go on in this same tab, never a chat under a chat.
## Worker rules (task chat)
In `references/worker.md`: a task chat reads it at start (Which role am I?) and follows it.
