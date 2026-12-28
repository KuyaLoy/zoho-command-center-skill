# Takeover (Command Center)

A takeover starts from the lead's phrase alone (command-center.md > Step 1), or a first turn in an existing project, in
any tool and from any skill version; all its history stays. No questions unless a real blocker, no handover from the
old chat, no waiting on it. No handoff.md, ai-handoff-summary.md or board.md: a
new project, set it up (Step 1). **Read only, then wait for the lead's
command**, but for step 2's writes.

1. **Read light: one command**, before step 2 overwrites the holder line:
   `python <this skill's folder>/scripts/takeover_brief.py <project folder> --full`
   It writes nothing and prints all a takeover needs, so read none of it by itself first: the brief's draft, the old chat's full id, whether the summary is
   stale, the open board, each open task's last stop, ai-handoff-summary.md and the usage. **Nothing else before the
   lead's command**: not handoff.md, memory files, a list of chats, task files, a Zoho page, the site or other parts of
   command-center.md; no subagents. No Python: read ai-handoff-summary.md (stale: handoff.md
   has a newer dated entry), handoff.md's project rules (old ones: "resets at 35%", "relay the go", "a box every turn",
   "reset yourself", "move to a fresh chat" by tokens or milestones, subagent mode as the default), board.md's open part, the holder line
   and each open task's notes.md "## Stops" yourself.
2. **Write, without asking** (one line each in the brief). "Mode: none" in the output: write nothing, ask the lead once
   whether to make it a Command Center project; yes: add `Mode: Command Center` under the project rules, then go on.
   - This chat's title, "Command Center - <project>" (Claude app: load `set_session_title`, `get_session`, `get_usage`
     and `archive_session` in one tool search; Codex, Antigravity, T3: tool map, Rename your own chat, Archive or
     revive). No such tool in this chat: one line for the lead with what to do by hand, no search for it.
   - The holder line (handoff.md, the line number is in the output; read only that line): `Active Command Center: <Claude|Antigravity|Codex|T3 Code>
     since <YYYY-MM-DD HH:MM> (chat: <id or name>)` (in Claude your id is in `get_session` "self").
   - "Board: none" in the output (never in Classic, whose board stays in handoff.md): `board.py migrate <project>` (it
     backs up handoff.md first and moves the board verbatim).
   - "Summary: stale", or the board just moved: Catch up from the board (command-center.md > After the first command)
     and the handoff skill's full summary rewrite.
   The board's "moved to <tool>" marks and handoff.md's "taken over from <tool>" line wait for the first command.
3. **The takeover brief** (also at a first turn in an existing project): at most 10 lines, always in this order, facts
   only from the output, "from the files, not re-checked"; unsure: "unverified".
   - Project: name, site, mode, the holder now (one line).
   - Last jobs: the last 1 or 2 finished or stopped jobs: task ID, what was done, state, date (one line each).
   - Open now: each open task, one line, by its assigned developer against the lead's name (settings, `Lead:`):
     - The lead's: "<TASK-ID>: Last we did: <its last stop>. New request: <from the board or the last stop, or none
       known>".
     - Someone else's: "<TASK-ID>: Last done: <...>. Now assigned to <name>: closed for us." Never act on it, never
       give a start line for it; mark its board row "handed to <name>" only on the lead's OK.
   - Next: one line.
   - The output's "Standing close-out OK" line, when there is one, as it is; record any new one as "(draft still shown
     first)". Its "Old rules" line (project rules this skill has replaced): name them in one line, and replace them
     only on the lead's word.
   - After a move from your own earlier chat: only "Moved from <old chat>; nothing changed", unless the lead asks.
   Below it, the numbered options that apply, each done only when the lead picks it:
   1. Re-check the open tasks' Zoho pages, files and site (checkpoint.md, the live or local page; read only).
   2. Block board.md and handoff-archive.md from the web: only when the output's "Board files" line says "served, not
      blocked", never offered from a guess (backup first, each checked for 403).
4. **Archive the old Command Center**, right after the brief, without asking: the chat on the "Old chat" line, by its id
   (never from a list of chats), once it is idle; housekeeping, not task work. Its reason quotes the lead's own takeover
   words and, when his settings have one, the line that a takeover archives the old chat too; never words he did not
   type. Try once. Refused or blocked (auto mode): in the Claude app one button [Archive old Command Center] (the
   click is the lead's word: archive once); that fails too: its link for the lead. It lives in another tool: the
   output's "Old Command Center" step for the lead (archive it there: T3 Code thread, Codex chat, Antigravity
   conversation, Claude app session). No retry; auto mode's click is the app's call.
5. **Wait for the lead's command**: an option's number, a task or a question. Nothing else until then; never restart a
   task that has a chat. With his first command, open command-center.md > After the first command.
