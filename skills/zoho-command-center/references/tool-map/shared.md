# Tool map: shared (every tool)

**Shared scripts** (any tool that runs commands): `python <this skill's folder>/scripts/<name>.py`: board.py,
takeover_brief.py, doc_check.py (a source doc vs a page; brief.md > The checks list).

Part of the tool map (`../tool-map.md`): what every tool needs. Your tool's own table is in its file next to
this one.

**The start line**: in every tool but the Claude app (there one button opens the tab, the start line only on request or
as the fallback, never both: command-center.md step 2), Command Center writes the brief and the board row and gives the
lead one line with the brief's effort ("Open a new chat at <medium|high|max> and paste:"; a plan at max adds "After the
go: set <high|medium>"); he opens a new chat in the project folder himself at that effort and pastes it (Command Center
never starts, links or messages a task tab): `<ID> <short title>. Load the zoho-command-center skill (Worker rules).
Read ai-handoff-summary.md and tasks/<ID>/brief.md. Plan first, show it in the chat, wait for my go.` In Codex it starts
with `$zoho-command-center `, in Antigravity with `/zoho-command-center `. Where a tool has no subagents, a QA thread
gets `QA for <ID>. Load the zoho-command-center skill (QA thread rules). Read tasks/<ID>/qa/brief.md and follow it.`
(qa-chat.md). After a 320k checkpoint the tab gives the continue line itself, in a code block (Claude app: before its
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
- Every stop goes on the board (`board.py stop`) and into the task's notes.md ("## Stops" at the top).
- Context comes from the tool's own meter: one heads-up line at 240k, a checkpoint at 320k (60% and 80% of a smaller window; read
  it also after each helper and every ~10 tool calls in a long step), then the same chat continues (context-watch.md);
  a tool with no meter checkpoints at every phase end.
- Close-out: the task tab does it (close-out.md); the lead closes or archives the chat.
- The task tab always shows the draft (comment, tags, Request Review values, any email) and waits for the lead's OK
  on it, whatever standing OK a project records; the lead posts it when the tool cannot drive a browser.
- Every gate stays: the plan, the lead's go, the comment draft and its OK, backups, the fresh reader at done.

## Subagent mode (option: Antigravity and Codex)
Off by default: subagent plans, gos and results all flow into Command Center's chat, which then re-reads them every
turn. On with the project rule `Task chats: subagents`.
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
- **Zoho status:** Command Center does the task's Zoho steps in its chat, once, at done (how-we-talk.md > Zoho
  status: once, at done), never at the go; it sets the subagent's effort at the go.
- **Report once per state change**: one RUNNING line when a subagent starts working, then nothing until its state
  changes; never a repeat while waiting on the same subagent. Details live in the task files, not in the chat.
- **A separate task chat** instead: the lead opens it with the start line (your tool's "Start a task tab" row).

## Browser rules (any tool that drives the lead's own browser)
Antigravity drives the lead's Chrome through the Chrome DevTools MCP, which sees every tab of that browser.
- List the open pages first (titles and addresses only) and act only on the task's own tabs: its site, its local or
  staging copy, and Zoho by the task's own link. Never read, change or close any other tab.
- Never read or type a password, key or code; sign-ins stay the lead's. A page asks for one: stop and name the
  service (SKILL.md, the sign-in rule).
- Open the task's pages in new tabs and close only those at close-out.
- Live form tests stay in a browser with no AI control attached (your tool's row "Live form tests"): a controlled
  browser is scored as a bot.
- Read Zoho and BugHerd as text first (the page text or an element search; a BugHerd card: its comment, page URL and
  element), batch the steps, and take a screenshot only for a visual item (a layout or design card, a rendered
  @mention, a dialog's fields before Complete); a long page goes to a file, never whole into the chat.

## Known limits (every tool, with the way around)
| Limit | Way around |
|---|---|
| The browser's file upload stops at 10 MB | split by folder into zips under 10 MB, upload and extract each on the server; bigger: the lead uploads it in cPanel File Manager (a step of his, named in the plan) |
| Browser downloads never land on the computer | keep the copy on the server outside the web root (`scripts/cpanel_backup.js`), proven by size; a file needed locally: the lead downloads it |
| A browser filter blocks returning code or file content from a page | compare inside the page (size, SHA-256 with `crypto.subtle`) and return only the result |
| T3: "Too many server browser tabs" | close your own preview tabs once a check is done; still blocked: the lead closes other threads' tabs, or use Chrome |
| The Zoho comment box is blocked from one IP | the approved comment goes in report.md for the lead to post from the office; Request Review after he posts |
