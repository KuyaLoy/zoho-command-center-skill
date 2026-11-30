# Tool map

The skill's steps say what to do in plain words. This table gives each action's tool in the Claude desktop app (Code
tab, which has the session tools), in Antigravity and in Codex (their modes, below), and in every other tool (Claude
Code in an IDE or a terminal, T3 Code, Cursor, OpenCode, Cline and others): start-line mode (below).

**The start line** (3.0.0, re-plan 3): in every tool but the Claude app (there one button opens the tab, the start
line only on request or as the fallback, never both: 3.0.4, command-center.md step 2), Command Center writes the brief
and the board row and gives the lead one line with the brief's effort ("Open a new chat at <medium|high|max> and paste:";
a plan at max adds "After the go: set <high|medium>"); he opens a new chat in the project folder himself at that
effort and pastes it (Command Center never starts, links or messages a task tab):
`<ID> <short title>. Load the zoho-command-center skill (Worker rules). Read ai-handoff-summary.md and tasks/<ID>/brief.md. Plan first, show it in the chat, wait for my go.`
In Codex it starts with `$zoho-command-center `, in Antigravity with `/zoho-command-center `. Where a tool
has no subagents, a QA thread gets
`QA for <ID>. Load the zoho-command-center skill (QA thread rules). Read tasks/<ID>/qa/brief.md and follow it.`
(qa-chat.md). After an 80% checkpoint the tab gives the continue line itself (Claude app: its button; context-watch.md).

| Action | Claude desktop app | Antigravity (Antigravity mode, below) | Codex terminal (Codex mode, below) | Codex desktop app (Codex mode, below) | Claude Code (IDE, terminal), T3 Code and other tools (start-line mode, below) |
|---|---|---|---|---|---|
| Start a task tab (one way per reply, never a button and a paste line together; Classic: classic.md) | one button, no paste line (command-center.md step 2): on the lead's [Open it], `start_session` (initiation "user_asked", context "fresh", `use_worktree` false, `effort` the brief's level when at or below your own, `name` the task ID, title "<ID> <short title>", `prompt` the start line, `background` the brief's path, size and where it goes), then at once `detach_session` on the new id: a normal top-level chat in the project folder, not nested under Command Center, not archived with it, no wake notes; one line with its link. Either call refused (or an unattended session): one line why, then the start line for the lead to paste. It renames itself (row "Rename your own chat"). Effort: the tab reads its own (`get_session` "self") and asks the lead in one line to set the brief's level ("medium", "high", or "max" for a plan that needs it; task-size.md > Effort). QA: the tab's fresh reader (row "The fresh reader") | the lead opens a new conversation in the project folder and pastes the start line with `/zoho-command-center ` in front; it renames itself (row "Rename your own chat"); Command Center never calls CS `CreateConversation` for it. QA: the conversation's fresh reader, `wp-qa` (row below) | the lead opens a new session (`codex`, or a new chat in the IDE) in the project folder and pastes the start line with `$zoho-command-center ` in front; it renames itself (row "Rename your own chat"). QA: the session's fresh reader, `zcc-reviewer` (row below); a sandboxed read-only QA only on the lead's word: `codex exec -s read-only -C <project> -o tasks/<TASK-ID>/qa/qa-<pass>.md "$zoho-command-center Read tasks/<TASK-ID>/qa/brief.md and follow its fresh reader rules"`, only once qa/brief.md exists | the lead opens a new thread in the project folder and pastes the start line with `$zoho-command-center ` in front; it renames itself (row "Rename your own chat"); Command Center never calls `create_thread` for it. QA: the thread's fresh reader, as in the terminal | the lead opens a new chat (Claude Code: a new chat, or `/clear` first; T3: a new thread in the project checkout, never "New worktree") in the project folder and pastes the start line (the provider's prefix in T3); it renames itself (row "Rename your own chat"). QA: the tab's fresh reader where the tool has subagents (Claude Code: `Agent`), else a QA thread with the QA line |
| Run a task as a subagent (subagent option: project rule `Task chats: subagents`; Subagent mode) | not used: task chats (row above) | `invoke_subagent` with the `task-worker` agent and the brief's path | `spawn_agent` with the `zcc-task-worker` agent and the brief's path | the same as the terminal | not used |
| A subagent's plan and the lead's go (subagent option) | not used | its PLAN READY comes back to Command Center: show the short plan with numbered options; the lead types the go in Command Center's chat; quote it verbatim to the same subagent (`send_message`) and log it in notes.md | the same, with `request_user_input` choices where the session has them; quote the go with `send_message` or `followup_task` | the same as the terminal | not used |
| Follow-ups, re-plans and QA rounds to a subagent (subagent option) | not used | `send_message` to the same subagent (it keeps its context) | `send_message` or `followup_task`; `wait_agent` to wait, `list_agents` for state, `interrupt_agent` to stop one | the same as the terminal | not used |
| A subagent's state on the board (subagent option) | not used | the Chat cell names it (`Antigravity: task-worker / <id> (subagent)`), the Phase cell its state: planning, waiting on the lead's go, working, QA, done | the same (`Codex: zcc-task-worker / <id> (subagent)`) | the same as the terminal | not used |
| The fresh reader (QA at the end; it runs every check itself) | the task tab's `Agent` in the background with a read-only prompt and qa/brief.md; L: the main model | `invoke_subagent` with `wp-qa`, only after qa/brief.md exists; read-only by its tools, the sandbox and the rule | `spawn_agent` with `zcc-reviewer`, only after qa/brief.md exists; read-only by the rule alone (it keeps the parent's sandbox) | the same as the terminal | Claude Code: `Agent` as in the app; T3 and tools without subagents: a QA thread the lead opens with the QA line |
| Send a chat a message (task tabs: never; the lead pastes in the tab himself) | not for task tabs (Command Center is not linked to them); a background helper of its own: `SendMessage` | a top-level task conversation has no message call: add a dated "## Follow-up" to its brief.md and tell the lead to say "read your brief's follow-up" in it. A subagent (the QA agent, for its re-check rounds): `send_message` | add a dated "## Follow-up" to its brief.md; tell the lead to say "read your brief's follow-up" in that session | not for task tabs; a thread Command Center created for the lead on request: `send_message_to_thread` | Add a dated "## Follow-up" to its brief.md; tell the lead to say "read your brief's follow-up" in that chat |
| A task tab messages Command Center | never (3.0.0): every stop goes on the board (`board.py set`) and under "## Stops" in notes.md; the lead talks to the tab itself; Classic: `send_message` to "parent" (classic.md) | never (3.0.0): every stop goes on the board (`board.py set`) and under "## Stops" in notes.md; the lead talks to the tab itself; its title prefix shows its state | never (3.0.0): every stop goes on the board (`board.py set`) and under "## Stops" in notes.md; the lead talks to the tab itself | never (3.0.0): every stop goes on the board (`board.py set`) and under "## Stops" in notes.md; the lead talks to the tab itself; its title prefix shows its state | never (3.0.0): every stop goes on the board (`board.py set`) and under "## Stops" in notes.md; the lead talks to the tab itself |
| A chat's stop reaches Command Center | the board (`board.py show`) and the task's notes.md, when the lead asks ("board", "check <TASK-ID>"); Command Center is never woken; wake notes off | the board (`board.py show`) and the task's notes.md, when the lead asks ("board", "check <TASK-ID>"); Command Center is never woken | the board (`board.py show`) and the task's notes.md, when the lead asks ("board", "check <TASK-ID>"); Command Center is never woken | the board (`board.py show`) and the task's notes.md, when the lead asks ("board", "check <TASK-ID>"); Command Center is never woken | the board (`board.py show`) and the task's notes.md, when the lead asks ("board", "check <TASK-ID>"); Command Center is never woken |
| A chat's context % | `get_usage` with its `local_...` id ("self" for your own) | no meter in the App: a checkpoint at every phase end (rule 10); a long phase gets a fresh conversation | each session reads its own context left (Codex shows it) and checkpoints at a page end from 50%, at 75% at once, and at every phase end | as in the terminal: each thread checkpoints from its own context left and at every phase end | each chat reads its own tool's context meter and checkpoints itself |
| Usage limits (5-hour, weekly), any chat | `get_usage` (its plan part) | the App's quota, or ask the lead at each start; keep the 2-chat limit | `/status` in the session, or ask the lead at each start; keep the 2-chat limit | the app's usage view, or ask the lead at each start; keep the 2-chat limit | the tool's usage page, or ask the lead at each start; keep the 2-chat limit |
| Keep usage low (small plans) | the 2-chat limit, the size table (SKILL.md), wake notes off, and a Command Center the lead clears often | one conversation per task with the start line (it starts light: the Worker rules section and the brief; the brief names the effort, medium by default, the lead picks the setting); Command Center cleared often (it starts from the summary and the board); one task chat at a time on a small plan; heavy visual QA in a tool with a larger plan | one session per task with the start line; the session-start hook injects only the summary's essentials; Command Center cleared often; open only the sections you need (SKILL.md, Files) | the same as the terminal | one chat at a time on a small plan; Command Center cleared often |
| Long tool output (Worker rules: Lean tool output) | Bash: `<command> > tasks/<TASK-ID>/logs/<name>.log 2>&1`, then only the result line and the failures (`tail -n 5`, `grep -inE "fail\|error"`); `Read` with offset and limit when you need more | `run_command` with the same redirect into `tasks/<TASK-ID>/logs/`, then the result line and the failures (PowerShell: `Select-Object -Last 5`, `Select-String -Pattern fail,error`); `read_file` the log only when needed | the same redirect into `tasks/<TASK-ID>/logs/`, then `tail` and `rg -i "fail\|error"` on it; compact flags first (`--porcelain`, `-q`, `--format=json --fields=...`) | the same as the terminal | the same redirect into `tasks/<TASK-ID>/logs/`; show the result line and the failures only |
| A chat's state and effort | its board row and notes.md; `get_session` by the id in the board's Chat cell when the app allows it | CS `GetConversation`: `runState` (IDLE, RUNNING) and the title prefix; its notes.md | its notes.md (the stop lines) and the board | `read_thread`, the title prefix and its notes.md | its notes.md and the board |
| List the task tabs | the board (task tabs are not linked to Command Center); `get_session` by id where the app allows it | the board; CS `ListConversations` with `projectId` and `tags` ["<TASK-ID>"] where the tab tagged itself | the board (`codex resume` lists the lead's sessions) | the board; `list_threads` | the board |
| Set a chat's effort | the lead sets it in the tab (a detached tab is not linked to Command Center; a button start passes the brief's level when at or below Command Center's own); the tab reads its own with `get_session` ("self") and asks in one line when it differs from the brief | no effort setting: every conversation and subagent keeps the lead's current model and setting (Command Center's chat: high, the lead picks it); the brief names the level, a plan that needs more depth gets it from the brief (read the source in full, plan at the L length), and a different model only when the lead names it | Command Center's session at high (the lead sets it with `/model`); the agent files set the subagents' `model_reasoning_effort`: `zcc-task-worker` medium, `zcc-reviewer` high; a task that needs high or max says so in its brief and runs as a separate session at that level (`codex -c model_reasoning_effort=high`) | the same agent files as the terminal; Command Center's thread at high (the lead picks it); a task that needs high or max: its own thread at that level, said in one line | the lead sets the tool's reasoning or model setting: high for Command Center, its highest for a max plan or "use max", high for live or hard-to-undo work, else medium |
| Continue in a new tab after an 80% checkpoint | the tab stops at 80%, writes the checkpoint and offers one button [Open continuation tab], no paste line (context-watch.md): on the click, `start_session` as in "Start a task tab" (`prompt` the continue line, title "<TASK-ID> (2)") and `detach_session` at once, one line with its link, then it stops; refused: the continue line instead. The new tab renames itself "<TASK-ID> (2)" (then (3)); the old one: archived by the lead | the tab stops at 80%, writes the checkpoint and gives the lead the continue line (context-watch.md); the lead opens a new conversation with it, which renames itself "<TASK-ID> (2)"; the lead archives the old one | the tab stops at 80%, writes the checkpoint and gives the lead the continue line (context-watch.md); the lead opens a new session (`/new`, or a new `codex`) with it; its first line names it "<TASK-ID> (2)" for the lead | the tab stops at 80%, writes the checkpoint and gives the lead the continue line (context-watch.md); the lead opens a new thread with it, which renames itself "<TASK-ID> (2)" (`set_thread_title`); the lead archives the old one | the tab stops at 80%, writes the checkpoint and gives the lead the continue line (context-watch.md); the lead opens a new chat with it (Claude Code: a new chat or `/clear`); T3 renames it, elsewhere its first line names it |
| Replace Command Center when it is full (80%; never clear yourself) | at 80% Command Center brings the files up to date and says "Command Center is full: files are current." with one button [Open new Command Center], no paste line: on the click, `start_session` as in "Start a task tab" (`prompt` "take over", title "Command Center - <project>") and `detach_session` at once, one line with its link; refused: "Open a new chat and type: take over" instead, and the lead opens it (any model); the new chat reads, briefs and waits (Take over, below); never `clear_session` "self" | at 80% Command Center brings the files up to date and says "Command Center is full: files are current. Open a new chat and type: take over"; the lead opens a new conversation and types "take over" | at 80% Command Center brings the files up to date and says "Command Center is full: files are current. Open a new chat and type: take over"; the lead starts a new session (or `/new`) and types "take over" | at 80% Command Center brings the files up to date and says "Command Center is full: files are current. Open a new chat and type: take over"; the lead opens a new thread and types "take over" | at 80% Command Center brings the files up to date and says "Command Center is full: files are current. Open a new chat and type: take over"; the lead opens a new chat (T3: a new thread, any provider or model) and types "take over"; a model switch inside the same thread is not relied on [unverified] |
| Read-only helper (branch review, QA second read, release check, research, facts) | `Agent` in the background (read-only prompt; only its result comes back) | `invoke_subagent` with a read-only prompt | `spawn_agent` with `zcc-reviewer` | the same as the terminal | do it in this chat |
| The QA loop (fresh reader, or a QA thread) | the tab writes each returned list to qa/qa-<pass>.md, fixes every item in one pass, then starts a new fresh reader on the fixed items and what they touch, until 0 | the tab writes each returned list to qa/qa-<pass>.md, fixes every item in one pass, then starts a new fresh reader on the fixed items and what they touch, until 0 | the tab writes each returned list to qa/qa-<pass>.md, fixes every item in one pass, then starts a new fresh reader on the fixed items and what they touch, until 0 | the tab writes each returned list to qa/qa-<pass>.md, fixes every item in one pass, then starts a new fresh reader on the fixed items and what they touch, until 0 | the tab writes each returned list to qa/qa-<pass>.md, fixes every item in one pass, then starts a new fresh reader on the fixed items and what they touch, until 0; a QA thread writes qa-<pass>.md itself, the lead tells the tab "fix qa/qa-<n>.md" and the thread "re-check" |
| Stop a chat | `stop_session` (only when the lead asks) | the lead stops it | the lead stops it (Esc, or closes the session) | the lead stops it | the lead stops it |
| Archive or revive a chat | Command Center archives finished idle tabs (board DONE or IN REVIEW) and, by the id on the board; refused or failed (a chat it did not start may be refused [unverified]): nothing, silently. The old Command Center after a takeover: automatically, once, right after the takeover brief, once it is idle, its `reason` quoting the lead's takeover words (and his settings line that a takeover archives the old one, if present); refused or blocked (auto mode): one button [Archive old Command Center] in the box, the click archives once; that fails too: one line with its link for the lead, no retry. `archive_session`; revive: the lead (`unarchive_session` on his word) | Command Center archives finished idle tabs (board DONE or IN REVIEW) and, by the id on the board; refused or failed (a chat it did not start may be refused [unverified]): nothing, silently. The old Command Center after a takeover: automatically, once, right after the takeover brief, once it is idle; refused or failed: one line with its link for the lead, no retry. CS `UpdateConversation` `annotations.archived` true (false to revive) | `codex archive <id or name>` where the lead runs it; Command Center tries nothing here; revive: `codex unarchive`, then `codex resume <id or name>` | Command Center archives finished idle tabs (board DONE or IN REVIEW) and, by the id on the board; refused or failed (a chat it did not start may be refused [unverified]): nothing, silently. The old Command Center after a takeover: automatically, once, right after the takeover brief, once it is idle; refused or failed: one line with its link for the lead, no retry. `set_thread_archived` true (false to revive) | nothing (T3 and the other tools have no archive call): the lead closes or reopens the chat |
| Rename your own chat | on its first reply a task tab names itself "<TASK-ID> <short title>" (a continue tab "<TASK-ID> (2)", a QA thread "<TASK-ID> QA"), with its state prefix; `set_session_title` ("self") | on its first reply a task tab names itself "<TASK-ID> <short title>" (a continue tab "<TASK-ID> (2)", a QA thread "<TASK-ID> QA"), with its state prefix; CS `UpdateConversation` with `conversationId` $ANTIGRAVITY_CONVERSATION_ID and `annotations.title` | no title call [unverified]: the first line of the first reply names the chat "<TASK-ID> <short title>" for the lead to set | on its first reply a task tab names itself "<TASK-ID> <short title>" (a continue tab "<TASK-ID> (2)", a QA thread "<TASK-ID> QA"), with its state prefix; `set_thread_title` on your own thread; Command Center sets "Command Center - <project>" at step 1 and at a takeover without being asked | T3: the chat renames itself [verified 2026-11-27: the lead saw it in T3; the provider and the call are not known]; Claude Code in an IDE or terminal and other tools [unverified]: the first line names the chat for the lead to set |
| The state prefix in a title | `set_session_title` ("self") with "▶ RUNNING \| ", "⏸ WAITING on <who> \| ", "✋ BLOCKED \| " or "✓ DONE \| " before the title, once per state change | CS `UpdateConversation` `annotations.title` with the same prefixes, once per state change: the task conversation sets its own ($ANTIGRAVITY_CONVERSATION_ID) | skip: the first line of each message says the state (RUNNING, WAITING on <who>, BLOCKED, DONE) and the stop line goes into notes.md | `set_thread_title` with the same prefixes, once per state change (a thread sets its own) | skip (the RUNNING line and the stop types carry the state) |
| Open a chat beside Command Center (only when the lead asks) | `open_session_in` | the lead opens it | the lead opens it | the lead opens it | the lead opens it |
| The next-step box | `wrap_up` with `ask` and `actions` (only for a new decision) | a last line "Decide: <question> (<option 1> / <option 2>)" | a last line "Decide: <question> (<option 1> / <option 2>)" | `request_user_input` with the choices | a last line "Decide: <question> (<option 1> / <option 2>)" |
| The recap (sidebar status) | `wrap_up`'s `recap`: its first sentence is the sidebar status, so a turn ending while its own work runs opens it with the RUNNING line (how-we-talk.md "Stops, RUNNING and titles") | the first line of the last message, and the title prefix | the first line of the last message | the first line of the last message, and the title prefix | the first line of the last message |
| What is on the lead's screen | `get_window_layout` (read-only: the main pane, split panes and pop-out windows); `open_session_in` acts only while this chat is on screen | ask the lead | ask the lead | ask the lead | ask the lead |
| Wait for a chat to go idle | `get_session` now; still running: a `CronCreate` one-shot (load it first when deferred) 2 minutes ahead (recurring false) whose prompt names the exact step; never end a turn only "waiting" | CS `GetConversation` `runState` now; never end a turn only waiting: the lead says "check <TASK-ID>" when it stops | the lead says "check <TASK-ID>" when that session has stopped | `wait_threads` | the lead says "check <TASK-ID>" when that chat has stopped |
| Resume at a set time | `CronCreate` one-shot (load it first with the tool search when the tool list defers it; recurring false; minute, hour, day and month pinned to the reset) with the resume message; this chat must stay open, and idle at that time: a timer fires only between turns, so never leave a turn blocked on a call that waits for the lead | tell the lead the time (or the lead sets `/schedule`); resume on the lead's next message | tell the lead the time; resume on the lead's next message | tell the lead the time; resume on the lead's next message | tell the lead the time; resume on the lead's next message |
| Record a stop | the handoff skill's stop script, `scripts/record-stop.sh` (needs a shell) | the stop script through `run_command` | the stop script in the shell | the stop script in the shell | the same where the tool runs commands; else by hand |
| Record a stop on the board (task chats, 3.0.0) | `python <this skill's folder>/scripts/board.py set <project> <TASK-ID> --set "Phase=<TYPE>" --set "Waiting on=<who>" --set "Next=<step>"` (Bash) | the same through `run_command` | the same in the shell | the same in the shell | the same where the tool runs commands; else edit only your own row by hand |
| Read Zoho, post comments, change status (the task tab, close-out.md; Command Center reads only, at intake) | Claude in Chrome: page text and element search first, steps batched, a screenshot only to confirm something visual | the lead's own Chrome through the `chrome-devtools` MCP (`list_pages`, `select_page`, `navigate_page`, `click`, `fill`, `take_screenshot`), under the Browser rules below, at the task's own link only (rule 6); the built-in browser pane only when that MCP is unavailable; comment text, tags, transition and Request Review only on the lead's OK | Codex's browser control at the task's own link only, with the lead's sign-in; otherwise show the lead the comment, tags, transition and Request Review values, and the lead clicks them | as in the terminal | the tool's browser control with the lead's sign-in; without one, show the lead the comment, tags, transition and Request Review values, and the lead clicks them |
| Send a client email (only on the lead's "OK post" to its draft in the tab) | a mail connector when one is connected (its draft or send tool), else the draft for the lead to send | the draft for the lead to send | the draft for the lead to send | the draft for the lead to send | a mail connector when the tool has one, else the draft for the lead to send |
| Close a task's browser tabs | the browser tools' close-tab action (Chrome, the app's pane, the automation browser) | `close_page` (chrome-devtools) on the tabs the task opened, never others; else name them | the lead closes them; name them | the lead closes them; name them | the lead closes them; name them |
| Link a chat for the lead | its board name "<TASK-ID> <short title>" (task tabs are not linked); `[title](#local_...)` only for a chat Command Center started | its title and task ID | its task ID and folder | its thread title and task ID | its task ID and folder |
| Live form tests (bot checks) | the app's built-in browser pane | a browser with no AI control, or the lead submits | a browser with no AI control, or the lead submits | a browser with no AI control, or the lead submits | a browser with no AI extension, or the lead submits |
| Take over as Command Center (command-center.md, Switching tools) | the lead's phrase alone, no questions: read only (the summary, board.md, the holder line, and each open task's Zoho page as text: status, assignee, newer comments; no other site or file checks, no subagents; close the tabs you opened); write only the holder line "Active Command Center: Claude since <time> (chat: local_...)"; give the takeover brief (the lead's tasks: last done and new request; someone else's: closed for us) with its numbered options; archive the old Command Center once (row Archive or revive; blocked: its one button); wait for the lead's command | the same steps; holder line "Active Command Center: Antigravity since <time> (chat: <conversation id>)" | the same steps; holder line "Active Command Center: Codex since <time> (chat: <session name>)" | the same steps; holder line "Active Command Center: Codex since <time> (chat: <thread title>)"; set your own title | the same steps; the lead opens each continuation chat |
| Hand over to another tool | nothing to do: the next Command Center takes over from the files (Switching tools) | the same | the same | the same | the same |
| Checkpoint before auto-compact | the Context watch (`references/context-watch.md`) | phase-end checkpoints (the App compacts by itself, with no meter) | the Context watch, from Codex's context left | as in the terminal | the same, from the tool's own meter |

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
  QA thread the lead opens with the QA line (qa-chat.md); the loop runs through the files (the row above).
- Every stop goes on the board (`board.py set`) and into the task's notes.md ("## Stops" at the top).
- Context comes from the tool's own meter, with a checkpoint at each page end from 50% and at 75% at once; on
  "check <TASK-ID>" after a CHECKPOINT, Command Center gives the lead the resume message to paste into a new chat.
- Close-out: the task tab does it (close-out.md); the lead closes or archives the chat.
- The task tab always shows the draft (comment, tags, Request Review values, any email) and waits for the lead's OK
  on it, whatever standing OK a project records; the lead posts it when the tool cannot drive a browser.
- Every gate stays: the plan, the lead's go, the comment draft and its OK, backups, the review at done.

## Antigravity mode
Learned 24 Nov 2026 from a build run in Antigravity: skills there load only when the model judges them relevant, so a
task chat skipped them, guessed defaults, reported checks it had not run and opened the wrong Zoho page; one
conversation did everything. This mode makes those rules mechanical.
- **Setup, once per machine** (on the lead's OK): `python antigravity/install.py --dry-run`, then without
  `--dry-run`, from this repo's clone (README, "Use it in Antigravity"). It writes the hard rules ("rule <n>" in the
  table is its number) and the lead's settings block (copied from CLAUDE.md at install) as one marked block in
  `~/.gemini/GEMINI.md`, the only copy (2.11.0), and installs the `task-worker` and `wp-qa` agents and three hooks:
  the handoff brief injected at the start of each conversation, a write that puts a secret into a .md file denied, and
  the evidence gate at Stop (below).
- **Command Center** is the project's main conversation; the lead opens it with `/zoho-command-center`.
- **CS** in the table is Antigravity's ConversationService, called from the shell: `curl -sS -X POST
  "http://$ANTIGRAVITY_LS_ADDRESS/product.v1.ConversationService/<Method>" -H "Content-Type: application/json"
  -H "Connect-Protocol-Version: 1" -H "x-antigravity-csrf-token: $ANTIGRAVITY_CSRF_TOKEN" -d '<json>'`. When the
  terminal sandbox refuses it, rerun only that call outside the sandbox (the app may ask the lead).
- **Task chats are conversations** the lead opens with the start line (3.0.0; `/zoho-command-center ` in front), which
  the lead opens and steers himself; Command Center never creates them (re-plan 3). The brief names the build skill to
  open before each phase. Each task conversation names itself and keeps its title prefix current with CS
  `UpdateConversation` ($ANTIGRAVITY_CONVERSATION_ID), like `set_session_title` in the Claude app. Subagents only with
  the project rule `Task chats: subagents` (Subagent mode, below).
- **QA** is the task conversation's fresh reader, the `wp-qa` agent (qa-chat.md), started only after the task
  conversation wrote `qa/brief.md`; read-only by its rules plus a sandboxed shell (`commandExecutionPolicy`
  "sandbox") and no file-editing tools (the tool list alone is not the guard, as `run_command` can still write);
  the task conversation writes its result to qa/qa-<pass>.md verbatim and re-checks through `send_message`.
- **Context:** the App shows no context meter, so every phase end is a checkpoint (checkpoint.md, notes.md, the
  handoff files); "<task>-2" resumes from it.
- **Browser:** the lead's own Chrome through the `chrome-devtools` MCP (setup: README, "Antigravity and your
  Chrome"), under the Browser rules below; Antigravity's built-in browser pane (its own cookies, no sign-ins) only
  when that MCP is unavailable. Zoho only through the task's own link.
- **Models:** conversations and agents keep the lead's current model (`model: inherit`); another only when the
  lead names it. Agent tool names are the ones seen in real transcripts (a wrong name can hang a subagent):
  `read_file`, `edit_file`, `write_file`, `run_command`, `manage_task`, `update_steps`, `webview_browser`.
- **Evidence gate** (2.8.0): a Stop hook sends a chat back once when its DONE, PART DONE, READY FOR QA or QA report
  names a check with no command output in `tasks/<TASK-ID>/checks.md` (Worker rules: "Cheaper checks, with proof").
- Not verified yet (check on the first task): that a custom agent's `tools` list hides the write tools, that the
  secrets guard's empty answer leaves the app's own permission prompt as it is, how the App shows a subagent's card,
  and what a subagent costs against the lead's quota.

## Codex mode
Task chats are sessions (terminal, IDE) or threads (desktop app) the lead opens with the start line (3.0.0;
`$zoho-command-center ` in front), with the skill forced and the rules made mechanical (added 24 Nov 2026). The Codex
desktop app has thread tools (`create_thread`, `set_thread_title`, `send_message_to_thread`, `wait_threads`,
`list_threads`, `read_thread`, `set_thread_archived`) and `request_user_input` for choices; a task thread uses
`set_thread_title` to name itself, and Command Center never creates task threads (re-plan 3; the lead uses the
desktop app). Subagents (multi-agent tools `spawn_agent`, `send_message`, `followup_task`, `wait_agent`, `list_agents`,
`interrupt_agent`) only with the project rule `Task chats: subagents` (Subagent mode). It sets its own title at step 1
and at a takeover without being asked. The setup, hooks and rules below are the same for both.
- **Setup, once per machine** (on the lead's OK): `python codex/install.py --dry-run`, then without `--dry-run`, from
  this repo's clone (README, "Use it in Codex"). It adds a marked block with the hard rules and the lead's settings
  block (copied from CLAUDE.md at install) to `~/.codex/AGENTS.md`
  (all AGENTS.md files together are read up to 32 KiB), the `zcc-task-worker` and `zcc-reviewer` agents
  (`~/.codex/agents/`), and three hooks in `~/.codex/hooks.json`: the handoff brief at session start, a write that
  puts a secret into a .md file denied, and the evidence gate at Stop. Codex runs a hook only after the lead trusts it
  once in `/hooks` (again after it changes).
- **Force the skill** with `$zoho-command-center` (and `$convert-to-wordpress`, `$figma-to-wordpress`, `$handoff`):
  Codex opens a skill by itself only when it judges it relevant. Skills are read from `~/.agents/skills`.
- **Task work** runs in a session the lead opens with the start line in the project folder, with stops on the board
  and in notes.md ("## Stops") and the lead's "check <TASK-ID>" for the message types. Subagent option:
  `zcc-task-worker`.
- **QA** is a QA session the lead opens with the QA start line. Subagent option: `zcc-reviewer`, read-only by the rule
  alone (a subagent keeps its parent's sandbox, and an agent file cannot set its own). A sandboxed read-only QA only
  on the lead's word: `codex exec -s read-only`, with `-o` saving the final report to qa/qa-<pass>.md.
- **Evidence gate:** the same Stop hook as in Antigravity (it answers "block", and Codex prompts the session again
  with the reason). One push back per turn, so it never loops.
- **Hooks are a second line** (the rules are the first): before relying on them, run `python shared/hook_selftest.py`
  (README) to see that SessionStart, PreToolUse and Stop fire on this machine.
- Not verified yet (check on the first task): `-s read-only` with this machine's Windows sandbox setting, the hook
  field `additionalContextLimit`, and the session names `codex archive` and `codex resume` take.

## T3 Code
T3 Code (added 24 Nov 2026) is a desktop app that runs the real tools as its providers: Claude through the Claude Agent
SDK with the lead's login, Codex through `codex app-server` (its own `~/.codex`), Antigravity through `agy acp` with a
private profile folder. So each provider follows its own column above (start line with that provider's prefix: none
for Claude, `$zoho-command-center ` for Codex, `/zoho-command-center ` for Antigravity), with these limits:
| Provider in T3 | Skills | Always-on rules | Hooks | Custom agents |
|---|---|---|---|---|
| Claude | yes (`~/.claude/skills`, plugins) | `~/.claude/CLAUDE.md` | yes | n/a |
| Codex | yes (`~/.agents/skills`) | `~/.codex/AGENTS.md` (the zcc block) | only hooks already trusted in Codex `/hooks`; new or changed ones are skipped silently | yes |
| Antigravity | yes (`~/.gemini/config/skills`) | `~/.gemini/GEMINI.md` and `~/.gemini/AGENTS.md` only: the install writes the hard rules there as a marked block | no (hooks.json is not passed) | no |
- **Rules carry it in Antigravity:** inside T3 its hooks (handoff brief, secrets guard, evidence gate) and the
  `task-worker` and `wp-qa` agents do not run; the hard rules in GEMINI.md still load. Rule 2 (checks with their
  output in checks.md) is the evidence gate there, and Command Center's review checks it.
- **Codex hooks:** after installing or updating the Codex setup, open `codex` once and trust the "zcc:" hooks in
  `/hooks` before using Codex in T3.
- **Changing model or provider in T3:** open a new thread and
  type "take over" (Command Center) or paste the continue line (a task tab); switching model inside one thread is not
  relied on, as another provider may not get the history [unverified].
- **T3 adds its own instructions** on top of ours and they cannot be turned off; where they differ, the skill's rules
  and the lead's word win, and a chat that is unsure asks the lead.
- **Task chats are T3 threads**, one per task, started with the start line (the provider's prefix); the status prefix
  goes in the thread's name (T3's rename). No session tools in any provider, so Command Center never starts or
  messages a T3 thread: stops reach it through the board and the lead's "check <TASK-ID>". T3 shows no artifacts and
  no buttons: plans and the OK message are chat text (numbered options). Run every thread in the project checkout,
  never "New worktree": a T3 worktree has no local handoff files, `tasks/` or parent-folder CLAUDE.md.
- Stay on T3's stable release (not the nightly builds).
- **The trigger phrases work in T3 too** ("set this as command center", "command center", "take over"): T3 loads the
  same three always-loaded places as the tools themselves, the Claude skill description, the Antigravity
  `~/.gemini/GEMINI.md` block and the Codex `~/.codex/AGENTS.md` block, so the phrase sets up or takes over there the
  same way (command-center.md step 1).

## Claude Code in an IDE or terminal
Added in 3.0.0. The same skills, plugins and `~/.claude/CLAUDE.md` as the desktop app, but no session tools: it
runs in start-line mode. Command Center and each task chat are separate chats (VS Code: a new chat tab; terminal: a
new `claude` in the project folder, or `/clear` first) opened with the start line; `/context` shows a chat's context
%, `/usage` the limits, `/model` and the effort setting are the lead's. Hooks, the handoff brief and the evidence gate
work as in the app. `opusplan` (plan on Opus, build on Sonnet) is the lead's choice per chat.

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
- **QA** is its own subagent (`wp-qa`, `zcc-reviewer`) that runs every check itself (hard rule 11); Command Center
  briefs it and reads its report. In Codex its read-only state rests on the rule.
- **The board** lists each task's subagent (tool, agent, id) and its state; Command Center writes its rows (a
  subagent has no board call) and keeps its own title prefix.
- **The start transition:** the go is typed in Command Center's chat, so Command Center does it there (how-we-talk.md
  > The start transition), and sets the subagent's effort at the go.
- **Report once per state change** (learned 25 Nov 2026: a Command Center repeated its RUNNING line on every poll of
  the same subagent): one RUNNING line when a subagent starts working, then nothing until its state changes; never a
  repeat while waiting on the same subagent. Details live in the task files, not in the chat.
- **A separate task chat** instead: the lead opens it with the start line (the columns' "Start a task tab" row).

## Browser rules (any tool that drives the lead's own browser)
Learned 25 Nov 2026: Antigravity could only drive its own browser pane, so it now drives the lead's Chrome through the
Chrome DevTools MCP, which sees every tab of that browser.
- List the open pages first (titles and addresses only) and act only on the task's own tabs: its site, its local or
  staging copy, and Zoho by the task's own link. Never read, change or close any other tab.
- Never read or type a password, key or code; sign-ins stay the lead's. A page asks for one: stop and name the
  service (SKILL.md, the sign-in rule).
- Open the task's pages in new tabs and close only those at close-out.
- Live form tests stay in a browser with no AI control attached (the row above): a controlled browser is scored as
  a bot.

