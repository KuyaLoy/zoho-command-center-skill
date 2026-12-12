# Tool map: shared (every tool)

Part of the tool map (`../tool-map.md`): what every tool needs. Your tool's own table is in its file next to
this one.

**The start line** (3.0.0, re-plan 3): in every tool but the Claude app (there one button opens the tab, the start
line only on request or as the fallback, never both: 3.0.4, command-center.md step 2), Command Center writes the brief
and the board row and gives the lead one line with the brief's effort ("Open a new chat at <medium|high|max> and paste:";
a plan at max adds "After the go: set <high|medium>"); he opens a new chat in the project folder himself at that
effort and pastes it (Command Center never starts, links or messages a task tab):
`<ID> <short title>. Load the zoho-command-center skill (Worker rules). Read ai-handoff-summary.md and tasks/<ID>/brief.md. Plan first, show it in the chat, wait for my go.`
In Codex it starts with `$zoho-command-center `, in Antigravity with `/zoho-command-center `. Where a tool
has no subagents, a QA thread gets
`QA for <ID>. Load the zoho-command-center skill (QA thread rules). Read tasks/<ID>/qa/brief.md and follow it.`
(qa-chat.md). After an 80% checkpoint the tab gives the continue line itself, in a code block (Claude app: before its
[Clear and continue here] button, with no new-tab paste line; the click only clears; context-watch.md).

## Start-line mode (every tool but the Claude app; was one-chat mode)
- Install: link the skill folder into the tool's skills folder (README); where a tool has no skills, a line in its
  rules file points to SKILL.md.
- Command Center keeps its own chat and never does the task. It keeps board.md (`## Open requests` and the task
  rows), the handoff files and the EOD log as usual; the lead may clear it any time, and it starts again from the
  summary and the board (step 1).
- Each task gets its own chat, which the lead opens with the start line (top of this file), and its own folder
  `tasks/<TASK-ID>/` (brief.md, plan.md, notes.md, checks.md, report.md). "Message Command Center" means the
  "## Stops" line in notes.md plus the board row, and the lead's "check <TASK-ID>" in Command Center.
- QA: the task chat's own checks, then a fresh reader where the tool has subagents (Claude Code: `Agent`); else a
  QA thread the lead opens with the QA line (qa-chat.md); the loop runs through the files (your tool's row "The QA
  loop").
- Every stop goes on the board (`board.py set`) and into the task's notes.md ("## Stops" at the top).
- Context comes from the tool's own meter, with a checkpoint at each page end from 50% and at 75% at once; on
  "check <TASK-ID>" after a CHECKPOINT, Command Center gives the lead the resume message to paste into a new chat.
- Close-out: the task tab does it (close-out.md); the lead closes or archives the chat.
- The task tab always shows the draft (comment, tags, Request Review values, any email) and waits for the lead's OK
  on it, whatever standing OK a project records; the lead posts it when the tool cannot drive a browser.
- Every gate stays: the plan, the lead's go, the comment draft and its OK, backups, the review at done.

## Subagent mode (option: Antigravity and Codex)
Off by default since 3.0.0: subagent plans, gos and results all flow into Command Center's chat, which then re-reads
them every turn (the cost the lead saw on 27 Nov 2026). On with the project rule `Task chats: subagents`. History:
the lead's rule of 24 Nov 2026 made it the default, as Antigravity conversations created for task chats came out
empty and mis-titled and, in Codex, a Command Center and two task chats used a small plan's limit in about 20
minutes; the start line (the lead opens the chat) avoids the first, and short chats the second.
- **Brief, then a subagent:** Command Center writes `tasks/<TASK-ID>/brief.md` and starts the task as a subagent
  (Antigravity: `task-worker`; Codex: `zcc-task-worker`) with the brief's path. It starts light: its agent prompt, the
  Worker rules section and the brief, at the brief's effort (Codex: its agent file sets it; Antigravity: the lead's
  setting).
- **Plan, then the go, in Command Center's chat:** the subagent plans by reading only and returns PLAN READY with the
  short plan inline. Command Center shows it in at most 8 lines (what, where, backup, check, rollback) plus the options
  as a numbered list (Codex `request_user_input` where the session has it), with the paths of plan.md, notes.md and
  checks.md for the details, and waits. The lead types the go in Command Center's chat; Command Center quotes it
  verbatim to the same subagent and logs it in notes.md (hard rule 7). Follow-ups, re-plans and QA rounds go the same
  way.
- **QA** is its own subagent (`wp-qa`, `zcc-reviewer`) that proves every check itself (hard rule 11); Command Center
  briefs it and reads its report. In Codex its read-only state rests on the rule.
- **The board** lists each task's subagent (tool, agent, id) and its state; Command Center writes its rows (a
  subagent has no board call) and keeps its own title prefix.
- **The start transition:** the go is typed in Command Center's chat, so Command Center does it there (how-we-talk.md
  > The start transition), and sets the subagent's effort at the go.
- **Report once per state change** (learned 25 Nov 2026: a Command Center repeated its RUNNING line on every poll of
  the same subagent): one RUNNING line when a subagent starts working, then nothing until its state changes; never a
  repeat while waiting on the same subagent. Details live in the task files, not in the chat.
- **A separate task chat** instead: the lead opens it with the start line (your tool's "Start a task tab" row).

## Browser rules (any tool that drives the lead's own browser)
Learned 25 Nov 2026: Antigravity could only drive its own browser pane, so it now drives the lead's Chrome through the
Chrome DevTools MCP, which sees every tab of that browser.
- List the open pages first (titles and addresses only) and act only on the task's own tabs: its site, its local or
  staging copy, and Zoho by the task's own link. Never read, change or close any other tab.
- Never read or type a password, key or code; sign-ins stay the lead's. A page asks for one: stop and name the
  service (SKILL.md, the sign-in rule).
- Open the task's pages in new tabs and close only those at close-out.
- Live form tests stay in a browser with no AI control attached (your tool's row "Live form tests"): a controlled
  browser is scored as a bot.
