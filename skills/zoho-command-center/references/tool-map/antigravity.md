# Tool map: Antigravity

Part of the tool map (`../tool-map.md`); read only your tool's file. Steps say what to do in plain words; this table
gives each action's tool here. What every tool shares (the start line, Start-line mode, Subagent mode, Browser
rules): `shared.md`.
Three tables, read only yours: a task chat (or fresh reader) reads "Every chat" and "Task chats"; Command Center reads
"Every chat" and "Command Center". A pointer "tool map: <row>" names a row in one of them.

## Every chat

| Action | Antigravity (Antigravity mode, below) |
|---|---|
| A chat's context % | no meter in the App: a checkpoint at every phase end (rule 10); a long phase gets a fresh conversation |
| Shell commands (item 49) | foreground with a time limit and stdin closed (`< /dev/null`), wp-cli always `< /dev/null`; a command left running is read in the same turn and stopped after 2 minutes with no new output; never end a turn on it (the evidence gate's idle check sends such a turn back once) |
| Usage limits (5-hour, weekly), any chat | the App's quota, or ask the lead at each start; keep the 2-chat limit |
| Keep usage low (small plans) | one conversation per task with the start line (it starts light: the Worker rules section and the brief; the brief names the effort, medium by default, the lead picks the setting); Command Center cleared often (it starts from the summary and the board); one task chat at a time on a small plan; heavy visual QA in a tool with a larger plan |
| Set a chat's effort | no effort setting: every conversation and subagent keeps the lead's current model and setting (Command Center's chat: high, the lead picks it); the brief names the level, a plan that needs more depth gets it from the brief (read the source in full, plan at the L length), and a different model only when the lead names it; the first reply cannot read it: a brief at high or max gets one line asking the lead to confirm the setting |
| Stop a chat | the lead stops it |
| Archive or revive a chat | Command Center archives finished idle tabs (board DONE or IN REVIEW) and, by the id on the board; refused or failed (a chat it did not start may be refused [unverified]): nothing, silently. The old Command Center after a takeover: automatically, once, right after the takeover brief, once it is idle; refused or failed: one line with its link for the lead, no retry. CS `UpdateConversation` `annotations.archived` true (false to revive) |
| The old Command Center in another tool (takeover) | the takeover brief's "Old Command Center" line (takeover_brief.py: its tool and the one step there), given to the lead once; this tool cannot archive another tool's chat |
| The next-step box | a last line "Decide: <question> (<option 1> / <option 2>)" |
| What is on the lead's screen | ask the lead |
| Resume at a set time | tell the lead the time (or the lead sets `/schedule`); resume on the lead's next message |

## Task chats

| Action | Antigravity (Antigravity mode, below) |
|---|---|
| The fresh reader (QA at the end; it proves every check itself) | `invoke_subagent` with `wp-qa`, only after qa/brief.md exists; read-only by its tools, the sandbox and the rule |
| A task tab messages Command Center | never: every stop goes on the board (`board.py stop`) and under "## Stops" in notes.md; the lead talks to the tab itself; its title prefix shows its state |
| Long tool output (Worker rules: Lean tool output) | `run_command` with the same redirect into `tasks/<TASK-ID>/logs/`, then the result line and the failures (PowerShell: `Select-Object -Last 5`, `Select-String -Pattern fail,error`); `read_file` the log only when needed |
| Continue after a 320k checkpoint (one task, one tab) | the tab stops at 320k, writes the checkpoint and gives the lead the continue line in its own code block, so it copies in one click (context-watch.md); the lead opens a new conversation with it, which renames itself "<TASK-ID> (2)"; the lead archives the old one |
| Read-only helper (branch review, QA second read, release check, research, facts) | `invoke_subagent` with a read-only prompt |
| The QA loop (fresh reader, or a QA thread) | the tab writes each returned list to qa/qa-<pass>.md, pass 1 finds 0: QA 0; else it fixes every item in one pass and re-checks each fix by its script (`checks.py run`); a second reader only for a blocker or major, on those items and what their fixes touched; then the lead's list (qa-chat.md > The loop) |
| Rename your own chat | on its first reply a task tab names itself "<TASK-ID> <short title>" (a continue tab "<TASK-ID> (2)", a QA thread "<TASK-ID> QA"), with its state prefix; CS `UpdateConversation` with `conversationId` $ANTIGRAVITY_CONVERSATION_ID and `annotations.title` |
| The state prefix in a title | CS `UpdateConversation` `annotations.title` with the same prefixes, once per state change: the task conversation sets its own ($ANTIGRAVITY_CONVERSATION_ID) |
| The recap (sidebar status) | the first line of the last message, and the title prefix |
| Record a stop on the board (task chats) | `python <this skill's folder>/scripts/board.py stop <project> <TASK-ID> <TYPE> "<why>" --next "<step>" --waiting "<who>"` through `run_command` |
| Read Zoho, post comments, change status (the task tab, close-out.md; Command Center reads only, at intake) | the lead's own Chrome through the `chrome-devtools` MCP (`list_pages`, `select_page`, `navigate_page`, `click`, `fill`, `take_screenshot`), under the Browser rules (shared.md), at the task's own link only (rule 6); the built-in browser pane only when that MCP is unavailable; comment text, tags, transition and Request Review only on the lead's OK |
| Send a client email (only on the lead's "OK post" to its draft in the tab) | the draft for the lead to send |
| Close a task's browser tabs | `close_page` (chrome-devtools) on the tabs the task opened, never others; else name them |
| Live form tests (bot checks) | a browser with no AI control, or the lead submits |
| Checkpoint before auto-compact | phase-end checkpoints (the App compacts by itself, with no meter) |

## Command Center

| Action | Antigravity (Antigravity mode, below) |
|---|---|
| Start a task tab (one way per reply, never a button and a paste line together; Classic: classic.md) | the lead opens a new conversation in the project folder and pastes the start line with `/zoho-command-center ` in front; it renames itself (row "Rename your own chat"); Command Center never calls CS `CreateConversation` for it. QA: the conversation's fresh reader, `wp-qa` (row below) |
| Run a task as a subagent (subagent option: project rule `Task chats: subagents`; Subagent mode) | `invoke_subagent` with the `task-worker` agent and the brief's path |
| A subagent's plan and the lead's go (subagent option) | its PLAN READY comes back to Command Center: show the short plan with numbered options; the lead types the go in Command Center's chat; quote it verbatim to the same subagent (`send_message`) and log it in notes.md |
| Follow-ups, re-plans and QA rounds to a subagent (subagent option) | `send_message` to the same subagent (it keeps its context) |
| A subagent's state on the board (subagent option) | the Chat cell names it (`Antigravity: task-worker / <id> (subagent)`), the Phase cell its state: planning, waiting on the lead's go, working, QA, done |
| Send a chat a message (task tabs: never; the lead pastes in the tab himself) | a top-level task conversation has no message call: add a dated "## Follow-up" to its brief.md and tell the lead to say "read your brief's follow-up" in it. A subagent (the QA agent, for its re-check rounds): `send_message` |
| A chat's stop reaches Command Center | the board (`board.py show`) and the task's notes.md, when the lead asks ("board", "check <TASK-ID>"); Command Center is never woken |
| A chat's state and effort | CS `GetConversation`: `runState` (IDLE, RUNNING) and the title prefix; its notes.md |
| List the task tabs | the board; CS `ListConversations` with `projectId` and `tags` ["<TASK-ID>"] where the tab tagged itself |
| Command Center at 320k (same chat; cc-core.md, Full at 320k) | files current, then "Continue as Command Center: read ai-handoff-summary.md and the board, then carry on." in its own code block; the lead opens a new conversation with it and archives the old one |
| Open a chat beside Command Center (only when the lead asks) | the lead opens it |
| Wait for a chat to go idle | CS `GetConversation` `runState` now; never end a turn only waiting: the lead says "check <TASK-ID>" when it stops |
| Record a stop | the stop script through `run_command` |
| Link a chat for the lead | its title and task ID |
| Take over as Command Center (command-center.md, Switching tools) | the same steps; holder line "Active Command Center: Antigravity since <time> (chat: <conversation id>)" |
| Hand over to another tool | the same |

## Antigravity mode
Skills in Antigravity load only when the model judges them relevant, so a task chat may skip them, guess defaults,
report checks it has not run or open the wrong Zoho page. This mode makes those rules mechanical.
- **Setup, once per machine** (on the lead's OK): `python antigravity/install.py --dry-run`, then without `--dry-run`,
  from this repo's clone (README, "Use it in Antigravity"). It writes the hard rules ("rule <n>" in the table is its
  number) and the lead's settings block (copied from CLAUDE.md at install) as one marked block in `~/.gemini/GEMINI.md`,
  the only copy, and installs the `task-worker` and `wp-qa` agents and three hooks: the handoff brief injected at the
  start of each conversation, a write that puts a secret into a .md file denied, and the evidence gate at Stop (below).
- **Command Center** is the project's main conversation; the lead opens it with `/zoho-command-center`.
- **CS** in the table is Antigravity's ConversationService, called from the shell: `curl -sS -X POST
  "http://$ANTIGRAVITY_LS_ADDRESS/product.v1.ConversationService/<Method>" -H "Content-Type: application/json"
  -H "Connect-Protocol-Version: 1" -H "x-antigravity-csrf-token: $ANTIGRAVITY_CSRF_TOKEN" -d '<json>'`. When the
  terminal sandbox refuses it, rerun only that call outside the sandbox (the app may ask the lead).
- **Task chats are conversations** the lead opens with the start line (`/zoho-command-center ` in front), which the lead
  opens and steers himself; Command Center never creates them. The brief names the build skill to open before each
  phase. Each task conversation names itself and keeps its title prefix current with CS `UpdateConversation`
  ($ANTIGRAVITY_CONVERSATION_ID), like `set_session_title` in the Claude app. Subagents only with the project rule `Task
  chats: subagents` (Subagent mode, shared.md).
- **QA** is the task conversation's fresh reader, the `wp-qa` agent (qa-chat.md), started only after the task
  conversation wrote `qa/brief.md`; read-only by its rules plus a sandboxed shell (`commandExecutionPolicy`
  "sandbox") and no file-editing tools (the tool list alone is not the guard, as `run_command` can still write);
  the task conversation writes its result to qa/qa-<pass>.md verbatim and re-checks through `send_message`.
- **Context:** the App shows no context meter, so every phase end is a checkpoint (checkpoint.md, notes.md, the
  handoff files); "<task>-2" resumes from it.
- **Browser:** the lead's own Chrome through the `chrome-devtools` MCP (setup: README, "Antigravity and your
  Chrome"), under the Browser rules (shared.md); Antigravity's built-in browser pane (its own cookies, no sign-ins) only
  when that MCP is unavailable. Zoho only through the task's own link.
- **Models:** conversations and agents keep the lead's current model (`model: inherit`); another only when the
  lead names it. Agent tool names are the ones seen in real transcripts (a wrong name can hang a subagent):
  `read_file`, `edit_file`, `write_file`, `run_command`, `manage_task`, `update_steps`, `webview_browser`.
- **Evidence gate**: a Stop hook sends a chat back once when its DONE, PART DONE, READY FOR QA or QA report names a
  check with no command output in `tasks/<TASK-ID>/checks.md` (Worker rules: "Cheaper checks, with proof"), and a DONE
  whose task fails `scripts/checks.py` (the done-gate, 3.12.0).
- Not verified yet (check on the first task): that a custom agent's `tools` list hides the write tools, that the
  secrets guard's empty answer leaves the app's own permission prompt as it is, how the App shows a subagent's card,
  and what a subagent costs against the lead's quota.
