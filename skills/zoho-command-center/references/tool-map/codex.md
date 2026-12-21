# Tool map: Codex (terminal, IDE and desktop app)

Part of the tool map (`../tool-map.md`); read only your tool's file. Steps say what to do in plain words; this table
gives each action's tool here. What every tool shares (the start line, Start-line mode, Subagent mode, Browser
rules): `shared.md`.
Three tables, read only yours: a task chat (or fresh reader) reads "Every chat" and "Task chats"; Command Center reads
"Every chat" and "Command Center". A pointer "tool map: <row>" names a row in one of them.

## Every chat

| Action | Codex terminal (Codex mode, below) | Codex desktop app (Codex mode, below) |
|---|---|---|
| A chat's context % | each session reads its own context left (Codex shows it) and gives one heads-up line at 240k and checkpoints at 320k (read also after each helper and every ~10 tool calls in a long step), then the "Continue after a 320k checkpoint" row (context-watch.md) | as in the terminal: each thread does the same from its own context left |
| Shell commands (item 49) | foreground with a time limit (`timeout 600 <cmd>`) and stdin closed (`< /dev/null`), wp-cli always `< /dev/null`; a command left running is read in the same turn and stopped after 2 minutes with no new output; never end a turn on it (the Stop hook's idle gate sends such a turn back once) | the same |
| Usage limits (5-hour, weekly), any chat | `/status` in the session, or ask the lead at each start; keep the 2-chat limit | the app's usage view, or ask the lead at each start; keep the 2-chat limit |
| Keep usage low (small plans) | one session per task with the start line; the session-start hook injects only the summary's essentials; Command Center cleared often; open only the sections you need (SKILL.md, Files) | the same as the terminal |
| Set a chat's effort | Command Center's session at high (the lead sets it with `/model`); the agent files set the subagents' `model_reasoning_effort`: `zcc-task-worker` medium, `zcc-reviewer` high; a task that needs high or max says so in its brief and runs as a separate session at that level (`codex -c model_reasoning_effort=high`); its first reply reads its own level with `python <this skill's folder>/scripts/tool_status.py effort` (its rollout's turn context) and asks the lead only when it cannot be read or differs from the brief | the same agent files as the terminal; Command Center's thread at high (the lead picks it); a task that needs high or max: its own thread at that level, said in one line; its first reply reads its own level the same way (`tool_status.py effort`) |
| Stop a chat | the lead stops it (Esc, or closes the session) | the lead stops it |
| Archive or revive a chat | `codex archive <id or name>` where the lead runs it; Command Center tries nothing here; revive: `codex unarchive`, then `codex resume <id or name>` | Command Center archives finished idle tabs (board DONE or IN REVIEW) and, by the id on the board; refused or failed (a chat it did not start may be refused [unverified]): nothing, silently. The old Command Center after a takeover: automatically, once, right after the takeover brief, once it is idle; refused or failed: one line with its link for the lead, no retry. `set_thread_archived` true (false to revive) |
| The old Command Center in another tool (takeover) | the takeover brief's "Old Command Center" line (takeover_brief.py: its tool and the one step there), given to the lead once; this tool cannot archive another tool's chat | the same |
| The next-step box | a last line "Decide: <question> (<option 1> / <option 2>)" | `request_user_input` with the choices |
| What is on the lead's screen | ask the lead | ask the lead |
| Resume at a set time | tell the lead the time; resume on the lead's next message | tell the lead the time; resume on the lead's next message |

## Task chats

| Action | Codex terminal (Codex mode, below) | Codex desktop app (Codex mode, below) |
|---|---|---|
| The fresh reader (QA at the end; it proves every check itself) | `spawn_agent` with `zcc-reviewer`, only after qa/brief.md exists; read-only by the rule alone (it keeps the parent's sandbox) | the same as the terminal |
| A task tab messages Command Center | never: every stop goes on the board (`board.py stop`) and under "## Stops" in notes.md; the lead talks to the tab itself | never: every stop goes on the board (`board.py stop`) and under "## Stops" in notes.md; the lead talks to the tab itself; its title prefix shows its state |
| Long tool output (Worker rules: Lean tool output) | the same redirect into `tasks/<TASK-ID>/logs/`, then `tail` and `rg -i "fail\|error"` on it; compact flags first (`--porcelain`, `-q`, `--format=json --fields=...`) | the same as the terminal |
| Continue after a 320k checkpoint (one task, one tab) | the tab stops at 320k, writes the checkpoint and gives the lead the continue line in its own code block, so it copies in one click (context-watch.md); the lead opens a new session (`/new`, or a new `codex`) with it; its first line names it "<TASK-ID> (2)" for the lead | the tab stops at 320k, writes the checkpoint and gives the lead the continue line in its own code block, so it copies in one click (context-watch.md); the lead opens a new thread with it, which renames itself "<TASK-ID> (2)" (`set_thread_title`); the lead archives the old one |
| Read-only helper (branch review, QA second read, release check, research, facts) | `spawn_agent` with `zcc-reviewer` | the same as the terminal |
| The QA loop (fresh reader, or a QA thread) | the tab writes each returned list to qa/qa-<pass>.md, pass 1 finds 0: QA 0; else it fixes every item in one pass and re-checks each fix by its script (`checks.py run`); a second reader only for a blocker or major, on those items and what their fixes touched; then the lead's list (qa-chat.md > The loop) | the tab writes each returned list to qa/qa-<pass>.md, pass 1 finds 0: QA 0; else it fixes every item in one pass and re-checks each fix by its script (`checks.py run`); a second reader only for a blocker or major, on those items and what their fixes touched; then the lead's list (qa-chat.md > The loop) |
| Rename your own chat | no title call [unverified]: the first line of the first reply names the chat "<TASK-ID> <short title>" for the lead to set | on its first reply a task tab names itself "<TASK-ID> <short title>" (a continue tab "<TASK-ID> (2)", a QA thread "<TASK-ID> QA"), with its state prefix; `set_thread_title` on your own thread; Command Center sets "Command Center - <project>" at step 1 and at a takeover without being asked |
| The state prefix in a title | skip: a message's first line says the state (RUNNING, WAITING on <who>, BLOCKED, DONE) only when it changes, never a status line per step (it makes the model stop early), and the stop line goes into notes.md | `set_thread_title` with the same prefixes, once per state change (a thread sets its own) |
| The recap (sidebar status) | the first line of the last message | the first line of the last message, and the title prefix |
| Record a stop on the board (task chats) | `python <this skill's folder>/scripts/board.py stop <project> <TASK-ID> <TYPE> "<why>" --next "<step>" --waiting "<who>"` in the shell | the same in the shell |
| Read Zoho, post comments, change status (the task tab, close-out.md; Command Center reads only, at intake) | Codex's browser control at the task's own link only, with the lead's sign-in; otherwise show the lead the comment, tags, transition and Request Review values, and the lead clicks them | as in the terminal |
| Send a client email (only on the lead's "OK post" to its draft in the tab) | the draft for the lead to send | the draft for the lead to send |
| Close a task's browser tabs | the lead closes them; name them | the lead closes them; name them |
| Live form tests (bot checks) | a browser with no AI control, or the lead submits | a browser with no AI control, or the lead submits |
| Checkpoint before auto-compact | the Context watch, from Codex's context left | as in the terminal |

## Command Center

| Action | Codex terminal (Codex mode, below) | Codex desktop app (Codex mode, below) |
|---|---|---|
| Start a task tab (one way per reply, never a button and a paste line together; Classic: classic.md) | the lead opens a new session (`codex`, or a new chat in the IDE) in the project folder and pastes the start line with `$zoho-command-center ` in front; it renames itself (row "Rename your own chat"). QA: the session's fresh reader, `zcc-reviewer` (row below); a sandboxed read-only QA only on the lead's word: `codex exec -s read-only -C <project> -o tasks/<TASK-ID>/qa/qa-<pass>.md "$zoho-command-center Read tasks/<TASK-ID>/qa/brief.md and follow its fresh reader rules"`, only once qa/brief.md exists | the lead opens a new thread in the project folder and pastes the start line with `$zoho-command-center ` in front; it renames itself (row "Rename your own chat"); Command Center never calls `create_thread` for it. QA: the thread's fresh reader, as in the terminal |
| Run a task as a subagent (subagent option: project rule `Task chats: subagents`; Subagent mode) | `spawn_agent` with the `zcc-task-worker` agent and the brief's path | the same as the terminal |
| A subagent's plan and the lead's go (subagent option) | the same, with `request_user_input` choices where the session has them; quote the go with `send_message` or `followup_task` | the same as the terminal |
| Follow-ups, re-plans and QA rounds to a subagent (subagent option) | `send_message` or `followup_task`; `wait_agent` to wait, `list_agents` for state, `interrupt_agent` to stop one | the same as the terminal |
| A subagent's state on the board (subagent option) | the same (`Codex: zcc-task-worker / <id> (subagent)`) | the same as the terminal |
| Send a chat a message (task tabs: never; the lead pastes in the tab himself) | add a dated "## Follow-up" to its brief.md; tell the lead to say "read your brief's follow-up" in that session | not for task tabs; a thread Command Center created for the lead on request: `send_message_to_thread` |
| A chat's stop reaches Command Center | the board (`board.py show`) and the task's notes.md, when the lead asks ("board", "check <TASK-ID>"); Command Center is never woken | the board (`board.py show`) and the task's notes.md, when the lead asks ("board", "check <TASK-ID>"); Command Center is never woken |
| A chat's state and effort | its notes.md (the stop lines) and the board | `read_thread`, the title prefix and its notes.md |
| List the task tabs | the board (`codex resume` lists the lead's sessions) | the board; `list_threads` |
| Command Center at 320k (same chat; cc-core.md, Full at 320k) | files current, then "Continue as Command Center: read ai-handoff-summary.md and the board, then carry on." in its own code block; the lead types `/new` in the same terminal, then the line | the same line; the lead opens a new thread with it and archives the old one |
| Open a chat beside Command Center (only when the lead asks) | the lead opens it | the lead opens it |
| Wait for a chat to go idle | the lead says "check <TASK-ID>" when that session has stopped | `wait_threads` |
| Record a stop | the stop script in the shell | the stop script in the shell |
| Link a chat for the lead | its task ID and folder | its thread title and task ID |
| Take over as Command Center (command-center.md, Switching tools) | the same steps; holder line "Active Command Center: Codex since <time> (chat: <session name>)" | the same steps; holder line "Active Command Center: Codex since <time> (chat: <thread title>)"; set your own title |
| Hand over to another tool | the same | the same |

## Codex mode
Task chats are sessions (terminal, IDE) or threads (desktop app) the lead opens with the start line
(`$zoho-command-center ` in front), with the skill forced and the rules made mechanical. The Codex desktop app has
thread tools (`create_thread`, `set_thread_title`, `send_message_to_thread`, `wait_threads`, `list_threads`,
`read_thread`, `set_thread_archived`) and `request_user_input` for choices; a task thread uses `set_thread_title` to
name itself, and Command Center never creates task threads (the lead uses the desktop app). Subagents (multi-agent tools
`spawn_agent`, `send_message`, `followup_task`, `wait_agent`, `list_agents`, `interrupt_agent`) only with the project
rule `Task chats: subagents` (Subagent mode). It sets its own title at step 1 and at a takeover without being asked. The
setup, hooks and rules below are the same for both.
- **Setup, once per machine** (on the lead's OK): `python codex/install.py --dry-run`, then without `--dry-run`, from
  this repo's clone (README, "Use it in Codex"). It adds a marked block with the hard rules and the lead's settings
  block (copied from CLAUDE.md at install) to `~/.codex/AGENTS.md`
  (all AGENTS.md files together are read up to 32 KiB), the `zcc-task-worker` and `zcc-reviewer` agents
  (`~/.codex/agents/`), and four hooks in `~/.codex/hooks.json`: the handoff brief at session start, a write that puts
  a secret into a .md file denied, the evidence gate (with the item 49 idle check and the done-gate) at Stop, and the context watch (`zcc_context_watch.py`: 240k line,
  320k stop, after each tool call and message). Codex runs a hook only after the lead trusts it once in `/hooks` (again
  after it changes).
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
