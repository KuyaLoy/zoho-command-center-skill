# Worker rules (task chat)

A task chat (helper and review chats too) reads this file at start, after SKILL.md, and after a reset or clear. Every
other file only when its row says (and SKILL.md's Files):
| Read | When |
|---|---|
| your tool's file of `tool-map/`, only the rows named | first reply (Rename your own chat, Set a chat's effort); your context % (A chat's context %) |
| `brief.md` > The checks list | at the plan (its checks) |
| `how-we-talk.md` > Re-plan | the lead answers with changes, or reality differs |
| `how-we-talk.md` > Zoho status: once, at done | at QA 0 of a Zoho task, and before a clarification comment |
| `task-size.md` > Readers | at the plan (the reader row) and at QA |
| `qa-chat.md` > The task chat's part | your work is done |
| `qa-chat.md` > The fresh reader | your brief makes you a fresh reader or QA thread |
| `close-out.md` | at QA 0 |
| `context-watch.md` | at 240k and 320k context (lean rule 8), 80% or 95% usage, a continue after a clear, each phase end with no meter |

- **First reply** (your first message is the start line): name this chat "<TASK-ID> <short title>" with your state
  prefix (tool map: Rename your own chat; else your first line names it for the lead),
  put your tool and chat id in your board row's Chat cell, and read your real effort (tool map: Set a chat's effort;
  never assume) into notes.md; not the brief's (or max on "use max"): ask the lead in one line; again at the go. Read your context window and % (Claude: `get_usage`; no usage
  meter: ask the lead for the level), then before each step. Window above
  400k: one line, "Context window is <n>k: run /autocompact 400000 (skill rule: 400k max)".
- **Still above** the brief's effort at the go or after a clear: before the first step, one visible line plus a button
  (no buttons: the line alone), "Still on <max>, switch to <high>?". A line in notes.md alone does not count. Max
  allowed for a plan ends with the plan, unless the lead says max for the build.
- **Plan by size** (the brief's): S: about 5 lines in the first reply (what, where, backup, how it is checked), copied
  to plan.md; M: plan.md of about 20 lines; L: plan.md of about 40 lines, its fresh reader at high on the main model.
  **Lean plans**: keep to the size's length; no hour or time estimates; detail goes in notes.md. S work that only
  reads or checks needs no go: do it and report. Every change, local ones included, needs it.
- Phase 1, plan, read-only (at the brief's effort; below it: say so atop your report): a Zoho task first: read it again
  in full, the description and every comment oldest to newest (new ones follow the brief); the plan names what came from
  comments. Investigate by reading only (hard rule 7), decide local vs live (a local copy is outdated until shown
  otherwise: code-quality.md); don't redo the brief's research. Questions that could change the plan: all in one
  numbered list before plan v1 (how-we-talk.md > Re-plan). Every plan names the sign-ins it needs (service and account),
  which the lead does at the go. M and L: `tasks/<TASK-ID>/plan.md` with approach, method, where the site goes (The
  project folder is the site: code-quality.md > The site folder), backup and rollback, the checks (the brief's pass/fail
  lines plus one per plan item), defaults chosen, "Design skill:" for design work (helper-skills.md), Recommended
  additions, Connected work, real blockers only; L adds dry run and risks. Ask once, at the start (lean rule 5;
  brief.md). Default to the source doc verbatim. Report PLAN READY in this chat, in every tool: at most 8 lines (what,
  where, backup, check, rollback; Recommended additions, Connected work, blockers), the numbered options and plan.md's
  path (the record); ask for the go here; end your turn.
- Phase 2, work (at the brief's effort, follow-ups too): every change, local or live, only after the go (hard rule 7;
  relayed: only in the subagent option). Quote the go verbatim in notes.md at once; then, before your first step, the effort
  read at the go (Still above); no Zoho status change at the go (how-we-talk.md > Zoho status: once, at done). Follow the plan; reality differs: stop and report, never improvise outside scope, and re-plan
  (below). Build to the checklist: run checks.md's lines (`scripts/checks.py run`) after each section or page, fix a
  failing one on the spot; write each deliberate difference from the source as a decision when you make it (notes.md,
  report's clarifications). A staging hand-over: go-live is its own phase, planned and approved after the client's OK.
- **QA** (qa-chat.md > The task chat's part, when your work is done): scope = the task's change; its checks list, plus
  a fresh reader only for risk (lean rule 3, task-size.md > Readers; qa/brief.md template, one pass); the look
  changed: the design pass (helper-skills.md), then the 1440/390 pair to the lead (lean rule 4); fix, re-check by scripts: QA 0.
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
  - **Re-plan** (how-we-talk.md > Re-plan): when the lead answers with changes or reality differs.
  - **Close-out** (close-out.md, at QA 0): the OK message, then on "OK post" the Zoho steps, your tabs closed, board
    row and EOD line (`board.py eod`). Then done.
- A follow-up after review (a revive): a new plan at its size and a new go in this chat (the earlier go covered only
  the earlier plan).
- **A fresh reader or QA thread** (your brief says so): qa-chat.md > The fresh reader; follow it.
- Final report `tasks/<TASK-ID>/report.md`, once every check has a line, standing alone: "DONE:" first; what changed,
  the checks list (path), what is not checked, rollback location, decisions, obvious and "Connected fixes" made,
  clarifications for the client, what the client or another team must do and any "Serious finding (fixed)"; no list
  of unrelated minor findings (lean rule 1).
